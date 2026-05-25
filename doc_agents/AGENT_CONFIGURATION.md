# Agent configuration — Server & transport

This document explains how to configure the TaskMajor server transport (MCP transport) and the related CLI flags and configuration file values that affect how agents connect.

## Where configuration lives
- Project config file: `taskmajor/config/config.yaml` (preferred for persistent defaults)
- Runtime overrides: CLI flags passed to the server entrypoint (highest precedence)
- Program defaults: `TaskMajorConfig` model defaults in `taskmajor/domains/taskwarrior/config.py`

## Key settings
- `server_transport` (config.yaml): transport backend used by FastMCP. Default: `streamable-http`.
- CLI flag `--transport <name>`: overrides `server_transport` at process start.
- `--server-port` and `--server-host`: used for network transports only (HTTP/SSE/streamable-http).

Example config snippet (taskmajor/config/config.yaml):

```yaml
# taskmajor/config/config.yaml
server_host: 0.0.0.0
server_port: 8888
server_transport: streamable-http  # options: stdio, streamable-http, sse, http
```

## CLI precedence and examples
Priority order: CLI flags > config.yaml value > TaskMajorConfig defaults.

- Start server with default transport from config:

```bash
uv run -m taskmajor.bootstrap.server
```

- Start server with explicit streamable HTTP transport on port 8888:

```bash
uv run -m taskmajor.bootstrap.server --transport streamable-http --server-port 8888
```

- Start server using stdio transport (for tightly-coupled local agent processes):

```bash
uv run -m taskmajor.bootstrap.server --transport stdio
```

Important: the `stdio` transport is not a network transport — it connects the MCP to the agent over stdin/stdout. When using `stdio`, `--server-port` and `--server-host` are ignored. Internally TaskMajor calls FastMCP.run_async without `port`/`host` for `stdio`.

## Transport behaviors (short)
- stdio: local, process-bound; no host/port; suitable for agents launched as subprocesses that speak MCP over stdin/stdout.
- streamable-http / http / sse: network transports; accept `--server-port` and `--server-host`.

## Agent integration notes
- Make sure the agent supports the chosen transport. Many editor integrations use `streamable-http` or `http`.
- For `stdio`, start the agent as a subprocess and configure it to use stdin/stdout as MCP transport.

## Troubleshooting
- If `uv run -m taskmajor.bootstrap.server --transport stdio` raises an error about unexpected `port` kwarg, ensure your server version includes the stdio-transport fix that omits `port`/`host` when calling FastMCP.run_async.
- Use `--log-level DEBUG` to get detailed startup logs including `Using MCP transport: <transport>`.

---

## Synchronization Configuration

Synchronization is **opt-in**: it is enabled only when a `local` or `remote` backend is explicitly configured in `config.yaml` or via CLI flags. If neither is present, sync is disabled — no backend is injected automatically.

### Configuration Example

```yaml
tw_conf:
  taskrc: "~/.taskrc_mcp"
  taskdata: "~/.task_mcp"
  
  sync:
    mode: "manual"            # manual (default) | periodic
    interval_seconds: 300     # only used when mode: periodic
    on_exit: true             # force sync on shutdown
    
    # Local backend
    local:
      server_dir: "~/.task_mcp/sync_server"
    
    # Remote backend (optional)
    # remote:
    #   origin: "https://sync.example.com"
    #   client_id: "your-uuid"
    #   encryption_secret: "your-secret"
```

### CLI Overrides

- `--sync-mode {periodic,manual}`: Override sync mode.
- `--sync-interval SECONDS`: Override interval.
- `--sync-local-dir PATH`: Force local backend with custom path.
- `--sync-remote-origin URL`: Force remote backend.
- `--no-sync`: Disable sync entirely (clears local and remote).

### Behavior

- **Default mode**: `manual` — no automatic sync during a session. Sync only fires on explicit `sync` tool call or at exit (`on_exit: true`).
- **Opt-in**: sync is disabled unless a `local` or `remote` backend is explicitly configured in `config.yaml` or via CLI flags.
- **`--no-sync`**: Clears any configured backend, ensuring no sync occurs regardless of config.
- **Guard**: If sync is configured but invalid (e.g., remote without origin), validation fails at startup.

### Sync tools in profiles

`sync` and `sync_status` tools are declared in the `standard` profile (and any profile that extends it). They are only registered when a `SyncEngine` is active (i.e., a backend is configured). If no backend is configured the tools are silently absent — no error.

## See Also

- [MCP Interface](MCP_INTERFACE.md) — full tool and resource catalog, including sync tools
- [Profiles](PROFILES.md) — profile-level tool whitelisting and manifest structure
- [Architecture](ARCHITECTURE.md) — initialization flow, SyncEngine lifecycle
- [Dependencies](DEPENDENCIES.md) — pytaskwarrior integration and configuration
