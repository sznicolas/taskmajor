# TaskMajor — Tailored MCP Workflows for AI Agents

[![codecov](https://codecov.io/gh/sznicolas/taskmajor/branch/main/graph/badge.svg)](https://codecov.io/gh/sznicolas/taskmajor)
[![Coverage Status](https://img.shields.io/badge/coverage-90%25-brightgreen)](docs/TESTING.md#coverage)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/MCP-compatible-blueviolet)](#mcp-model-context-protocol)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](#license)

> **Your tasks. Your method. Your agents.**

TaskMajor connects your AI assistants to your task management—organized your way, hosted on your terms.


Ask your assistant:
```
"Add a task to review the API spec"
"What's on my plate for today?"
"Run my daily review"
"Show me the roadmap for Project X"
```

## Why TaskMajor?
TaskWarrior is powerful but CLI-only. TaskMajor gives AI agents native access to its engine, and the profile system lets you shape the interaction model to match your methodology rather than the other way around.
Behind this sits [**TaskWarrior**](https://taskwarrior.org)—a remarkably flexible, battle-tested task engine. It runs locally, stores plain text, and bends to almost any organizational style. TaskMajor builds on that foundation and adds its own layer of adaptability: the **profile system**. Each profile defines a unique contract of exposed tools, views, and behaviors—turning TaskMajor into anything from a simple to-do list to a full GTD system or a multi-agent coordination hub. Explore the [built-in profiles](docs/user-guides/profiles/reference/) or learn how to compose and extend them in the [profile documentation](docs/user-guides/profiles/profile-system.md).

Ready to transform your task management? Jump straight into the [Quick Start](#quick-start) to get running in minutes.

## 🚀 Quick Start

```bash
pip install taskmajor
taskmajor
```

The server starts at `http://localhost:8888`. Point your AI agent at it.

> **That's it.** TaskMajor bundles an embedded TaskWarrior engine (no external TaskWarrior binary required).

---

**Go further:**

- 📦 **[Installation options](docs/getting-started/index.md)** — uv, Docker, from source
- ⚙️ **[Configuration & CLI](docs/CLI_USAGE.md)** — workspace dir (`-c`), config file, all flags
- 🎭 **[Profiles](docs/user-guides/profiles/reference/)** — GTD, project management, or your own workflow

  ```bash
  taskmajor --profile standard      # default: task CRUD + agenda
  taskmajor --profile productivity  # GTD: reviews, energy levels, contexts
  taskmajor --profile project-mgmt  # sprints, blockers, effort tracking
  ```


## 📚 Documentation

Start with the **[Documentation Index](docs/INDEX.md)** for a complete navigation guide organized by audience and topic.

| Section | For |
|---------|-----|
| Agent configuration | Consult your agent's MCP documentation |
| **[Getting Started](docs/getting-started/index.md)** | Quick installation and setup |
| **[Quick Start](docs/getting-started/getting-started.md)** | 5-minute walkthrough |
| **[API Reference](docs/api-reference/index.md)** | Tools, resources, and data models |
| **[Profile System](docs/user-guides/profiles/profile-system.md)** | Creating custom workflows |
| **[Architecture](docs/developer/architecture.md)** | System design and module organization |
| **[Configuration](docs/getting-started/configuration.md)** | Environment variables and setup |
| **[Deployment](docs/deployment/build-from-source.md)** | Building and running TaskMajor |
| **[Contributing](docs/developer/contributing.md)** | Development guidelines & pull requests |
| **[System Internals](doc_agents/INDEX.md)** | For agents and system developers |

## Debugging
```
fastmcp dev inspector run_dev.py
```

## 🌐 Community

- **Issues & Features:** [GitHub Issues](https://github.com/sznicolas/taskmajor/issues)
- **Discussions:** [GitHub Discussions](https://github.com/sznicolas/taskmajor/discussions)

---

## 📄 License

MIT License — See [LICENSE](https://github.com/sznicolas/taskmajor/blob/main/LICENSE) for details.

---

## 🏗 Acknowledgments

Built with:

- **[FastMCP](https://github.com/jlowin/fastmcp)** — Modern MCP framework
- **[pytaskwarrior](https://github.com/sznicolas/pytaskwarrior)** — Python bindings for TaskWarrior / TaskChampion
- **[taskchampion3-py-dev](https://pypi.org/project/taskchampion3-py-dev/)** — Embedded TaskChampion engine (PyO3/Rust, no external binary needed)
- **[Pydantic](https://docs.pydantic.dev/)** — Data validation
- **[OpenTelemetry](https://opentelemetry.io/)** — Observability

---
