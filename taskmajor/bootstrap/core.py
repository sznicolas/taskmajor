"""
Core logic for TaskMajor server, separated from CLI and package entrypoints.

Orchestrates initialization by delegating to:
- bootstrap.cli        — argument parsing
- bootstrap.initializers — resource creation (telemetry, proxy, sync engine)
"""

from __future__ import annotations

import atexit
import logging
import uuid
from pathlib import Path
from typing import Literal, cast

from fastmcp import FastMCP
from fastmcp.resources import FunctionResource
from pydantic import AnyUrl
from taskwarrior.dto.uda_dto import UdaConfig, UdaType

from taskmajor.domains.observability import AgentErrorLog
from taskmajor.domains.profiles import ProfileConflictError, ProfileManager
from taskmajor.domains.tasks import TaskService
from taskmajor.domains.taskwarrior import TaskMajorConfig, config
from taskmajor.domains.taskwarrior.config import SyncConfig
from taskmajor.domains.taskwarrior.init import init_taskwarrior
from taskmajor.mcp import register_all
from taskmajor.utils.taskwarrior_proxy import TaskWarriorProxy

from .cli import (
    merge_sync_cli_overrides,
    parse_profile_args,
    parse_server_args,
    verbosity_to_log_level,
)
from .initializers import create_sync_engine, create_taskwarrior_proxy, setup_telemetry

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Backward-compatibility re-exports (tests and external code import from here)
# ---------------------------------------------------------------------------
__all__ = [
    "create_mcp",
    "main",
    "merge_sync_cli_overrides",
    "parse_profile_args",
    "resolve_sync_config",
    "start_mcp",
]

# Alias preserved for tests importing the old name
resolve_sync_config = merge_sync_cli_overrides


def _apply_sync_config(sync_cfg: SyncConfig, tw_client: TaskWarriorProxy) -> None:
    """Write SyncConfig into TaskWarrior (taskrc + in-memory adapter state) via the proxy.

    An empty sync_map clears any stale sync.* keys (handles --no-sync / unconfigured).
    Must be called after proxy creation and before SyncEngine start so that
    ``is_sync_configured()`` returns the correct value for the engine.

    For remote sync without an explicit client_id, a stable UUID is preserved across
    restarts: an existing taskrc value is reused, or a new one is generated and persisted.

    For local sync, the server_dir is created if it does not exist.
    """
    sync_map: dict[str, str | None] = {}
    if sync_cfg.local:
        server_dir = Path(sync_cfg.local.server_dir).expanduser()
        server_dir.mkdir(parents=True, exist_ok=True)
        log.debug("Local sync server dir ready: %s", server_dir)
        sync_map["sync.local.server_dir"] = str(server_dir)
    if sync_cfg.remote:
        sync_map["sync.server.origin"] = sync_cfg.remote.origin
        if sync_cfg.remote.client_id:
            sync_map["sync.server.client_id"] = sync_cfg.remote.client_id
        else:
            # Preserve a stable client_id across restarts: reuse any existing value in
            # the taskrc, otherwise generate a new UUID and persist it now.
            existing = tw_client.config_store.get_sync_config().get("sync.server.client_id")
            sync_map["sync.server.client_id"] = existing or str(uuid.uuid4())
        if sync_cfg.remote.encryption_secret:
            sync_map["sync.encryption.secret"] = sync_cfg.remote.encryption_secret
    tw_client.config_store.set_sync_config(sync_map)
    log.info("[SyncConfig] Applied (local=%s, remote=%s)", bool(sync_cfg.local), bool(sync_cfg.remote))


def _apply_profile_tw_config(
    task_service: TaskService, profile_manager: ProfileManager
) -> None:
    """Apply UDAs and contexts from all loaded profiles to TaskWarrior."""
    manifests = profile_manager.get_loaded_profiles()
    if not manifests:
        return

    for manifest in manifests:
        log.info("Applying profile: %s (v%s)", manifest.name, manifest.version)

        for uda in manifest.udas:
            try:
                task_service.task_config.add_uda(
                    UdaConfig(
                        name=uda.name,
                        uda_type=cast(UdaType, uda.type),
                        label=uda.label,
                        values=uda.values or None,
                        default=uda.default or None,
                    )
                )
                log.debug("Registered UDA '%s' from profile '%s'", uda.name, manifest.name)
            except Exception as exc:
                log.warning(
                    "Failed to register UDA '%s' from profile '%s': %s",
                    uda.name,
                    manifest.name,
                    exc,
                )

        for ctx in manifest.contexts:
            try:
                from taskwarrior.dto.context_dto import ContextDTO

                task_service.task_config.define_context(
                    ContextDTO(
                        name=ctx.name,
                        read_filter=ctx.read_filter,
                        write_filter=ctx.write_filter,
                    )
                )
                log.debug("Defined context '%s' from profile '%s'", ctx.name, manifest.name)
            except Exception as exc:
                log.warning(
                    "Failed to define context '%s' from profile '%s': %s",
                    ctx.name,
                    manifest.name,
                    exc,
                )


def _register_profile_mcp(mcp: FastMCP, profile_manager: ProfileManager) -> None:
    """Register prompts and resources from all loaded profiles on the MCP server."""
    prompt_loader = profile_manager.get_prompt_loader()
    for prompt_name in prompt_loader.list_prompts():
        if not prompt_name or not prompt_name.strip():
            log.warning("Skipping registration of prompt with empty name")
            continue
        definition = prompt_loader.get_prompt_definition(prompt_name)
        if definition is None:
            log.warning("Skipping empty prompt %s", prompt_name)
            continue
        log.info(
            "Registering prompt '%s' from profile '%s'", prompt_name, definition.source_profile
        )

        def _make_prompt_callable(name: str):
            def _dynamic_prompt() -> str:
                prompt = prompt_loader.get_prompt(name)
                if prompt is None:
                    raise KeyError(f"Prompt not found: {name}")
                return prompt

            return _dynamic_prompt

        mcp.prompt(name=prompt_name, description=f"Prompt: {prompt_name}")(
            _make_prompt_callable(prompt_name)
        )

    resource_mapper = profile_manager.get_resource_mapper()
    for uri in resource_mapper.list_resources():
        resource_def = resource_mapper.get_resource(uri)
        if resource_def is None:
            continue
        handler = resource_mapper.create_handler(uri)
        log.info("Registering resource '%s' from profile", uri)
        mcp.add_resource(
            FunctionResource(
                uri=cast(AnyUrl, uri),
                name=resource_def.name,
                description=resource_def.description,
                mime_type="application/json",
                fn=handler,
            )
        )


def _bootstrap_taskwarrior(
    tw_client: TaskWarriorProxy,
    sync_cfg: SyncConfig,
    profile_manager: ProfileManager,
    task_service: TaskService,
) -> None:
    """Apply all TaskWarrior configuration in a single pass: sync, UDAs, contexts.

    Analogous to _apply_profile but focused on the TaskWarrior runtime state,
    not MCP registration. Must be called after proxy creation and before SyncEngine start.
    """
    _apply_sync_config(sync_cfg, tw_client)
    _apply_profile_tw_config(task_service, profile_manager)


def _apply_profile(
    mcp: FastMCP, task_service: TaskService, profile_manager: ProfileManager
) -> None:
    """Apply all profile contributions: UDAs/contexts to TaskWarrior, prompts/resources to MCP.

    Preserved for backward compatibility. Internally delegates to
    _apply_profile_tw_config and _register_profile_mcp.
    """
    _apply_profile_tw_config(task_service, profile_manager)
    _register_profile_mcp(mcp, profile_manager)


def create_mcp(
    cfg: TaskMajorConfig | None = None,
    cli_profile: str | None = None,
) -> tuple[FastMCP, TaskService, AgentErrorLog]:
    """Factory that creates and initializes the FastMCP server and related services.

    This moves import-time side-effects into an explicit function so importing
    the package does not perform heavy initialization. If cfg is None the
    module-level `config` is used.

    Order of operations:
    1. Setup telemetry and instrument MCP
    2. Initialize TaskWarrior client + proxy
    3. Load profiles
    4. Create TaskService and apply profile TW config (UDAs, contexts)
    5. Start SyncEngine if configured
    6. Register all MCP tools and profile resources
    """
    cfg = cfg or config

    mcp = FastMCP(name=cfg.server_name)
    setup_telemetry(cfg, mcp)
    init_taskwarrior(cfg)

    taskwarrior_client = create_taskwarrior_proxy(cfg)
    atexit.register(taskwarrior_client.shutdown)

    profile_manager = ProfileManager(cfg, cli_profile=cli_profile)
    error_log = AgentErrorLog(cfg.agent_errors_path)

    try:
        profile_manager.load_all()
    except ProfileConflictError as exc:
        log.error("Profile conflict: %s", exc)
        raise

    task_service = TaskService(taskwarrior_client=taskwarrior_client)
    profile_manager.set_task_service(task_service)
    profile_manager.load_components()
    mcp.instructions = profile_manager.get_instructions()

    _bootstrap_taskwarrior(taskwarrior_client, cfg.sync, profile_manager, task_service)

    sync_engine = create_sync_engine(taskwarrior_client, cfg.sync)
    if sync_engine is not None:
        atexit.register(sync_engine.stop)

    tool_whitelist: set[str] = set()
    for manifest in profile_manager.get_loaded_profiles():
        tool_whitelist.update(manifest.tools)
    log.info("Effective tool whitelist (%d tools): %s", len(tool_whitelist), sorted(tool_whitelist))

    register_all(mcp, task_service, error_log, tool_whitelist=tool_whitelist, sync_engine=sync_engine)
    _register_profile_mcp(mcp, profile_manager)

    return mcp, task_service, error_log


async def start_mcp(config_override: TaskMajorConfig | None = None) -> None:
    """Main function to run the TaskMajor server.

    Prefer using create_mcp() directly in tests to avoid starting the server.
    """
    import sys

    args = parse_server_args()

    # --config / -c: reload config from a specific file or workspace directory.
    # This takes precedence over the module-level singleton and any config_override.
    if args.config:
        cfg = TaskMajorConfig.load(args.config)
    else:
        cfg = (config_override or config).model_copy(deep=True)

    # --profiles-dir / -D: explicit extra profiles directory (highest precedence).
    # Falls back to auto-detection of <config-dir>/profiles/ when --config is a workspace dir.
    # config.yaml's extra_profiles_dir is already in cfg after load(); CLI overrides it.
    if getattr(args, "profiles_dir", None):
        cfg.extra_profiles_dir = args.profiles_dir
    elif not cfg.extra_profiles_dir and args.config:
        config_path = Path(args.config).expanduser()
        if config_path.is_dir():
            auto_profiles = config_path / "profiles"
            if auto_profiles.exists() and auto_profiles.is_dir():
                cfg.extra_profiles_dir = str(auto_profiles)

    if args.taskrc:
        cfg.taskrc = args.taskrc
    if args.taskdata:
        cfg.taskdata = args.taskdata
    if args.server_port:
        cfg.server_port = args.server_port
    if args.server_host:
        cfg.server_host = args.server_host
    # -v/-vv/-vvv overrides --log-level; --log-level overrides config.
    verbosity_level = verbosity_to_log_level(getattr(args, "verbosity", 0))
    if verbosity_level is not None:
        cfg.log_level = verbosity_level
    elif args.log_level:
        cfg.log_level = args.log_level

    cfg.sync = merge_sync_cli_overrides(cfg.sync, args)

    if args.profile:
        cli_profile = args.profile
    elif not args.no_profiles and cfg.profile:
        cli_profile = cfg.profile
    else:
        cli_profile = None

    transport = args.transport or cfg.server_transport
    log.info("Using MCP transport: %s", transport)

    try:
        mcp, task_service, _ = create_mcp(cfg, cli_profile=cli_profile)
    except Exception as exc:
        try:
            from taskwarrior import TaskConfigurationError  # type: ignore
        except Exception:
            raise
        if isinstance(exc, TaskConfigurationError):
            msg = (
                "TaskMajor cannot start because the TaskWarrior 'task' command was not found.\n"
                "Please ensure TaskWarrior is installed and available in PATH, and that\n"
                "pytaskwarrior is correctly configured. See the build instructions:\n"
                "https://pytaskwarrior.readthedocs.io/en/latest/building-taskwarrior/\n\n"
                "Original error: "
            )
            print(msg, file=sys.stderr)
            print(str(exc), file=sys.stderr)
            raise SystemExit(1) from exc
        raise

    info = task_service.taskwarrior_client.get_info()
    if info.get("backend_type", "") != "taskchampion":
        version = info.get("backend_version", "")
        if not (isinstance(version, str) and version.startswith("3")):
            msg = (
                "TaskMajor cannot start because the TaskWarrior 'task' version should be '3.*.*'.\n"
                "If your TaskWarrior version is older, please ensure TaskWarrior is installed and "
                "available in PATH, and that pytaskwarrior is correctly configured. See:\n"
                "https://pytaskwarrior.readthedocs.io/en/latest/building-taskwarrior/\n\n"
            )
            print(msg, file=sys.stderr)
            raise SystemExit(1)

    cast_transport = cast(Literal["stdio", "http", "sse", "streamable-http"] | None, transport)
    if transport == "stdio":
        await mcp.run_async(transport=cast_transport)
    else:
        await mcp.run_async(transport=cast_transport, port=cfg.server_port, host=cfg.server_host)


async def main():
    """Main entry point for the TaskMajor server."""
    await start_mcp()

