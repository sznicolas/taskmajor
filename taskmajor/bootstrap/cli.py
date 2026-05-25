"""CLI argument parsing for the TaskMajor server.

All argparse concerns live here so that bootstrap/core.py focuses purely on
server construction and orchestration.
"""

from __future__ import annotations

import argparse
from copy import deepcopy

from taskmajor.domains.taskwarrior.config import SyncConfig

# Verbosity flag → Python logging level name.
_VERBOSITY_LEVELS = {
    0: None,        # unset — use config/--log-level
    1: "INFO",
    2: "DEBUG",
    3: "NOTSET",    # -vvv: show every record including library internals
}


def _build_server_parser() -> argparse.ArgumentParser:
    """Build the full argument parser for the TaskMajor server."""
    from importlib.metadata import version as _pkg_version

    try:
        _version = _pkg_version("taskmajor")
    except Exception:
        _version = "unknown"

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"%(prog)s {_version}",
        help="Show program version and exit",
    )
    parser.add_argument(
        "-v",
        dest="verbosity",
        action="count",
        default=0,
        help=(
            "Increase log verbosity. "
            "-v=INFO, -vv=DEBUG, -vvv=NOTSET. "
            "Overrides --log-level."
        ),
    )
    parser.add_argument("--taskrc", help="TaskWarrior config file path")
    parser.add_argument("--taskdata", help="TaskWarrior data directory path")
    parser.add_argument(
        "--port", "--server-port",
        dest="server_port",
        type=int,
        metavar="PORT",
        help="Server port number",
    )
    parser.add_argument(
        "--host", "-H", "--server-host",
        dest="server_host",
        metavar="HOST",
        help="Server host address",
    )
    parser.add_argument("--log-level", help="Log level (e.g. DEBUG, INFO, WARNING)")
    parser.add_argument("--profile", help="Profile name to use")
    parser.add_argument("--transport", help="MCP transport (stdio, streamable-http, sse)")
    parser.add_argument("--no-profiles", action="store_true", help="Disable profile loading")
    parser.add_argument(
        "--config", "-c",
        dest="config",
        metavar="PATH",
        help=(
            "Config file (config.yaml) or workspace directory. "
            "A workspace directory is auto-scanned for config.yaml and a profiles/ subdirectory."
        ),
    )
    parser.add_argument(
        "--profiles-dir", "-D",
        dest="profiles_dir",
        metavar="DIR",
        help=(
            "Extra profiles directory prepended to the profile search path. "
            "Overrides the profiles/ auto-detection from --config."
        ),
    )

    sync_group = parser.add_mutually_exclusive_group()
    sync_group.add_argument(
        "--sync-enabled",
        dest="sync_enabled",
        action="store_true",
        default=None,
        help="Enable TaskWarrior sync (overrides config.yaml)",
    )
    sync_group.add_argument(
        "--no-sync",
        dest="sync_enabled",
        action="store_false",
        help="Disable TaskWarrior sync (overrides config.yaml)",
    )
    parser.add_argument(
        "--sync-mode",
        choices=["periodic", "manual"],
        default=None,
        help="Sync mode: periodic (timer) or manual (force_sync tool only)",
    )
    parser.add_argument(
        "--sync-interval",
        type=int,
        default=None,
        metavar="SECONDS",
        help="Periodic sync interval in seconds (default: 300)",
    )
    parser.add_argument(
        "--sync-local-dir",
        default=None,
        metavar="PATH",
        help="Local sync server directory. Enables local sync.",
    )
    parser.add_argument(
        "--sync-remote-origin",
        default=None,
        metavar="URL",
        help="Remote sync server URL. Enables remote sync.",
    )
    parser.add_argument(
        "--sync-remote-client-id",
        default=None,
        metavar="UUID",
        help="Client UUID for remote sync server.",
    )
    # Note: --sync-remote-secret is intentionally omitted — passing secrets on the
    # command line exposes them in process listings (ps aux) and shell history.
    # Set encryption_secret in config.yaml instead.
    return parser


def verbosity_to_log_level(verbosity: int) -> str | None:
    """Return a log level name for the given -v count, or None if unset."""
    clamped = min(verbosity, max(_VERBOSITY_LEVELS))
    return _VERBOSITY_LEVELS[clamped]


def parse_server_args() -> argparse.Namespace:
    """Parse server CLI arguments, ignoring unknown flags."""
    args, _ = _build_server_parser().parse_known_args()
    return args


def parse_profile_args() -> argparse.Namespace:
    """Quick parse for profile/transport/config flags only (used by profile resolution)."""
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--profile", dest="profile", default=None)
    parser.add_argument("--no-profiles", action="store_true", default=False)
    parser.add_argument(
        "--transport",
        dest="transport",
        default=None,
        help="MCP transport (stdio, streamable-http, sse)",
    )
    parser.add_argument("--config", "-c", dest="config", default=None)
    parser.add_argument("--profiles-dir", "-D", dest="profiles_dir", default=None)
    return parser.parse_known_args()[0]


def merge_sync_cli_overrides(sync_cfg: SyncConfig, args: argparse.Namespace) -> SyncConfig:
    """Merge CLI sync flags onto the parsed SyncConfig (CLI takes precedence over config.yaml).

    - --sync-local-dir injects/overrides ``local``.
    - --sync-remote-origin injects/overrides ``remote`` (client_id may also be set).
    - --no-sync clears backends (disables sync).

    Args:
        sync_cfg: Parsed SyncConfig model from TaskMajorConfig.
        args:     Parsed argparse.Namespace from parse_server_args().

    Returns:
        A new SyncConfig instance with CLI overrides applied.
    """
    data = deepcopy(sync_cfg.model_dump())

    if getattr(args, "sync_mode", None) is not None:
        data["mode"] = args.sync_mode
    if getattr(args, "sync_interval", None) is not None:
        data["interval_seconds"] = args.sync_interval

    if getattr(args, "sync_local_dir", None) is not None:
        data["local"] = {"server_dir": args.sync_local_dir}

    if getattr(args, "sync_remote_origin", None) is not None:
        remote = data.get("remote") or {}
        remote["origin"] = args.sync_remote_origin
        if getattr(args, "sync_remote_client_id", None) is not None:
            remote["client_id"] = args.sync_remote_client_id
        data["remote"] = remote

    if getattr(args, "sync_enabled", None) is False:
        data["local"] = None
        data["remote"] = None

    return SyncConfig.model_validate(data)
