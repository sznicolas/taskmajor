# Architecture

TaskMajor is a MCP server bridging AI agents to TaskWarrior. It exposes tools and read-only resources, filtered by an active profile that defines the agent's allowed capabilities and behavioral instructions.

## Modules

- **`bootstrap/`** — server factory (`create_mcp()`), entry point. Orchestrates initialization order: telemetry → FastMCP → TaskWarrior → **proxy** → **SyncEngine** (optional) → profiles → TaskService → resources → tools → start. Sub-modules: `cli.py` (CLI argument parsing), `initializers.py` (resource creation: telemetry, proxy, sync engine).

  Key CLI flags: `--config`/`-c` (workspace dir or config file), `--profiles-dir`/`-D` (extra profile search dir), `--profile` (profile name), `--port`/`-p`, `--host`/`-H`, `--transport`.
- **`domains/`** — business logic: `tasks/` (TaskService, filters, storage), `profiles/` (loading, composition), `taskwarrior/` (config wrapper), `observability/`, `agent/`, `sync/` (SyncEngine, SyncHealth).
- **`mcp/`** — MCP layer: `tools/` (callable operations), `resources/` (read-only views), `prompts/`, `templates/`.
- **`profiles/`** — built-in profile definitions (base, minimal, standard, productivity, project-mgmt).
- **`utils/`** — cross-cutting utilities: `taskwarrior_proxy` (thread-safe proxy that confines the `TaskWarrior` instance and its PyO3 `Replica` to a single worker thread, routing all calls through a `queue.Queue`).

## Two-Phase Initialization

**Phase 1** (no TaskService required): resolve profile chain, validate, load instructions and prompts.  
**Phase 2** (requires TaskService): register resources via ResourceMapper, register tools against profile whitelist.

This separation makes profile loading independently testable.

## Key Classes

- `ProfileManager` — resolves inheritance chain, accumulates instructions/prompts/resources
- `TaskService` — all task business logic; used by tools and resource backends
- `ResourceMapper` — maps resource URIs declared in manifests to TaskService methods
- `SyncEngine` — periodic or manual TaskWarrior sync. Reads `SyncConfig` from `TaskMajorConfig.sync`. Only created when a sync backend is configured (local or remote). Calls `synchronize()` through the `TaskWarriorProxy` (thread-safe). Exposes `sync` and `sync_status` MCP tools.

## SyncEngine

`SyncEngine` (`domains/sync/sync_engine.py`) is independent of `TaskWarriorProxy` — it holds a reference to the proxy and routes all calls through the normal queue.

**Modes:**
- `periodic` — `threading.Timer` fires every `interval_seconds` (first sync after one full interval, not at startup).
- `manual` — no automatic timer; callers use `sync` tool explicitly.

**Lifecycle in `create_mcp()`:**
1. Extract `cfg.sync` (a `SyncConfig` Pydantic model, top-level in `config.yaml`)
2. If a sync backend is configured, create `SyncEngine(tw_proxy, cfg.sync)`
3. Call `engine.start()`
4. Register `atexit.register(engine.stop)` — triggers `on_exit` sync if configured
5. Pass engine to `register_tools()` → `register_sync_tools()` adds `sync` / `sync_status`

## Logging Architecture

TaskMajor uses Python's standard `logging` module. Two handlers are attached to the root logger by `configure_telemetry()` (called in `setup_telemetry()` during `create_mcp()`):

1. **`logging.StreamHandler(sys.stderr)`** — console output, always active.  
   **Must be `sys.stderr`, never `sys.stdout`.** In `stdio` MCP transport mode, `stdout` is the JSON-RPC protocol channel; any non-protocol byte written there corrupts the MCP stream and makes the server fail.

2. **`MCPLoggingHandler`** (`domains/observability/mcp_logging_handler.py`) — bridges Python log records to MCP `notifications/message` (via `Context.log()`), forwarding them to the connected client through the protocol. It is silently inactive outside an active tool/resource context to avoid infinite recursion and spurious errors. Records from `fastmcp.*` and `mcp.*` namespaces are filtered out.

`bootstrap/server.py::cli()` sets the root logger level **before** `configure_telemetry()` runs but must **not** call `logging.basicConfig()` — that would add a redundant handler causing double log output.

## See Also

- [Profiles](PROFILES.md) — profile system detail, inheritance chains, manifest structure
- [MCP Interface](MCP_INTERFACE.md) — tools and resources catalog, whitelisting
- [Dependencies](DEPENDENCIES.md) — pytaskwarrior boundary and adapter details
- [Agent Configuration](AGENT_CONFIGURATION.md) — server transport setup, CLI flags
- [Architectural Decisions](ADRs.md) — design rationale (profiles, tool whitelisting, thread safety)
