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

For Docker setup and custom configurations, see the repository or Docker Hub directly.

## From Source

```bash
git clone https://github.com/sznicolas/taskmajor.git
cd taskmajor
uv sync
uv run taskmajor
```

## Next steps

- [Quick Start Guide](getting-started.md) — 5-minute walkthrough with examples
- [Configuration & CLI](../CLI_USAGE.md) — workspace dir, config file, all flags
- [Profiles](../user-guides/profiles/profile-system.md) — customize what your agent can do
- [Deployment Guide](../deployment/build-from-source.md) — building and running TaskMajor
- [API Reference](../api-reference/index.md) — full tools and resources reference
- Agent configuration — consult your agent's documentation
