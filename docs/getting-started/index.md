# Installation

## pip — simplest

```bash
pip install taskmajor
taskmajor
```

No external TaskWarrior binary needed — TaskMajor bundles the TaskChampion engine.

Optional extras:
```bash
pip install taskmajor[telemetry]   # OpenTelemetry / OTLP traces and metrics
```

## uv

```bash
pip install uv
uv tool install taskmajor
taskmajor
```

Or in a project:
```bash
uv add taskmajor
uv run taskmajor
```

## Docker

```bash
docker pull ghcr.io/sznicolas/taskmajor:latest
docker run -d -p 8888:8888 ghcr.io/sznicolas/taskmajor:latest
```

Mount a workspace to persist data and custom profiles:
```bash
docker run -d \
  -p 8888:8888 \
  -v ~/.config/myproject:/workspace \
  ghcr.io/sznicolas/taskmajor:latest \
  taskmajor -c /workspace
```

Or build from source:
```bash
docker build -t taskmajor .
docker run -d -v $PWD/taskdata:/data -p 8888:8888 taskmajor
```

## From source

```bash
git clone https://github.com/sznicolas/taskmajor.git
cd taskmajor
uv sync
uv run taskmajor
```

## Next steps

- [Configuration & CLI](../CLI_USAGE.md) — workspace dir, config file, all flags
- [Profiles](../user-guides/profiles/profile-system.md) — customize what your agent can do
- [Agent Configuration](../developer/agent-integrations.md) — connect Claude, Copilot, Cursor, …
