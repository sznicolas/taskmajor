# CLI Reference

## Quick option summary

| Flag | Short | Description |
|---|---|---|
| `--config` | `-c` | Config file or workspace directory (see below) |
| `--profiles-dir` | `-D` | Extra profiles directory |
| `--profile` | | Profile name to activate |
| `--transport` | | `stdio`, `streamable-http`, or `sse` |
| `--port` | `-p` | Server port (alias for `--server-port`) |
| `--host` | `-H` | Server host (alias for `--server-host`) |
| `--taskrc` | | Path to TaskWarrior config file |
| `--taskdata` | | Path to TaskWarrior data directory |
| `--log-level` | | Log level (`DEBUG`, `INFO`, …) |
| `--no-profiles` | | Disable profile loading |
| `--no-sync` | | Disable TaskWarrior sync |

## Workspace directory (`-c`)

The simplest way to configure TaskMajor after `pip install` is a **workspace directory**:

```
~/.config/myproject/
  config.yaml          ← server settings, profile name, etc.
  profiles/
    myprofile/
      manifest.yaml    ← extends: [standard]
      instructions/
        010_context.md
```

Point TaskMajor at this directory with a single flag:

```bash
taskmajor -c ~/.config/myproject
```

What happens automatically:
- `config.yaml` is loaded if present
- `profiles/` subdirectory is added to the profile search path
- The profile named in `config.yaml` (`profile: myprofile`) is activated

You can still override any setting on the command line:

```bash
taskmajor -c ~/.config/myproject --profile myotherprofile -p 9000
```

### Minimal `config.yaml`

```yaml
profile: myprofile
transport: stdio           # or streamable-http
taskrc: ~/.taskrc          # reuse your existing TaskWarrior data
taskdata: ~/.task
```

### Minimal `profiles/myprofile/manifest.yaml`

```yaml
name: myprofile
version: 1.0.0
extends: [standard]        # inherits everything from the built-in standard profile
```

`standard` (and any other built-in) is resolved automatically — no need to copy anything.

## Profile search order

When resolving a profile name, TaskMajor searches in this order:

1. Absolute filesystem path (if the name looks like a path)
2. `--profiles-dir` / `config.yaml` `extra_profiles_dir` / workspace `profiles/`
3. `~/.config/taskmajor/profiles/<name>/`
4. Built-in package profiles (`base`, `minimal`, `standard`, `productivity`, `project-mgmt`)

## Testing examples

```bash
# Minimal run (no install)
python -m taskmajor.bootstrap.server --no-sync

# Install editable and test entrypoint
pip install -e .
taskmajor --help
taskmajor --no-sync

# Workspace workflow
taskmajor -c ~/.config/myproject

# Override port and transport
taskmajor -c ~/.config/myproject -p 9000 --transport streamable-http

# Temporary taskrc/taskdata for isolation
taskmajor --taskrc /tmp/tmptaskrc --taskdata /tmp/taskdata --no-sync

# Local sync
taskmajor --sync-local-dir ~/.task_mcp/sync_server
```

**Note:** Do not pass secrets on the command line (`--sync-remote-secret` is intentionally not supported).

---

## See Also

- [Installation Guide](getting-started/index.md) — Get started with pip, uv, or from source
- [Configuration](getting-started/configuration.md) — YAML configuration and environment setup
- [Profile System](user-guides/profiles/profile-system.md) — Customize behavior through profiles
- [Deployment Guide](deployment/build-from-source.md) — Building and running TaskMajor from source
- [API Reference](api-reference/index.md) — Full tools and resources reference
