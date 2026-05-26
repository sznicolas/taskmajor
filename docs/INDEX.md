# TaskMajor Documentation Index

Welcome to TaskMajor documentation. This page helps you find what you're looking for.

## Getting Started

Start here if you're new to TaskMajor:

1. **[Installation](getting-started/index.md)** — Get TaskMajor running (pip, uv, Docker, from source)
2. **[Quick Start](getting-started/getting-started.md)** — 5-minute walkthrough with examples
3. **[Configuration](getting-started/configuration.md)** — Workspace setup and config.yaml

## Key Topics

### 📋 Using TaskMajor

| Topic | Link | For |
|-------|------|-----|
| **Tools** | [Tools Reference](user-guides/profiles/tools.md) | Available task management operations |
| **Resources** | [Resources Reference](user-guides/profiles/resources.md) | Read-only data views (agenda, analytics) |
| **Prompts** | [Prompts Reference](user-guides/profiles/prompts.md) | Agent instruction prompts |
| **UDAs** | [UDAs Reference](user-guides/profiles/udas.md) | User-Defined Attributes |
| **CLI Options** | [CLI Reference](CLI_USAGE.md) | Command-line flags and workspace setup |

### 🎭 Customization & Profiles

| Topic | Link | For |
|-------|------|-----|
| **Profile System** | [Overview](user-guides/profiles/profile-system.md) | Creating custom workflows |
| **Profile Composition** | [Detailed Rules](user-guides/profiles/profile-composition.md) | Advanced composition, overrides, merging |
| **Built-in Profiles** | [Reference](user-guides/profiles/reference/) | Exploring standard, productivity, project-mgmt |

## Navigation by Audience

### I'm a User

Get started quickly:
1. [Install TaskMajor](getting-started/index.md)
2. [Quick Start Guide](getting-started/getting-started.md)
3. [Configure your workspace](getting-started/configuration.md)
4. Explore [Built-in Profiles](user-guides/profiles/reference/)

### I'm an AI Agent

Integrate with TaskMajor:
1. Check your agent's MCP documentation for connection instructions
2. Review [Tools Reference](user-guides/profiles/tools.md) and [Resources Reference](user-guides/profiles/resources.md)
3. Consult [System Documentation](../doc_agents/INDEX.md) for agent-level details

### I'm Creating a Custom Profile

Build your workflow:
1. [Profile System Overview](user-guides/profiles/profile-system.md)
2. [Profile Composition Rules](user-guides/profiles/profile-composition.md)
3. Explore [Built-in Profiles](user-guides/profiles/reference/)
4. [Tools Reference](user-guides/profiles/tools.md) and [Resources Reference](user-guides/profiles/resources.md)
5. [System Architecture](../doc_agents/ARCHITECTURE.md) (for advanced use)

## Quick Links

- **Main README** — [GitHub](../README.md)
- **Changelog** — [CHANGELOG.md](changelog.md)
- **System Documentation** — [doc_agents/INDEX.md](../doc_agents/INDEX.md)
- **GitHub Repository** — [sznicolas/taskmajor](https://github.com/sznicolas/taskmajor)

## Search Tips

Use these keywords to find what you need:
- **Configuration** → [Configuration Guide](getting-started/configuration.md), [CLI Reference](CLI_USAGE.md)
- **Profiles** → [Profile System](user-guides/profiles/profile-system.md), [Reference](user-guides/profiles/reference/)
- **Tools** → [Tools Reference](user-guides/profiles/tools.md)
- **Resources** → [Resources Reference](user-guides/profiles/resources.md)
- **UDAs** → [UDAs Reference](user-guides/profiles/udas.md)
- **Prompts** → [Prompts Reference](user-guides/profiles/prompts.md)

## Documentation Structure

```
docs/
├── INDEX.md (this file)
├── CLI_USAGE.md
├── getting-started/
│   ├── index.md (installation options)
│   ├── getting-started.md (quick start)
│   └── configuration.md
└── user-guides/
    └── profiles/
        ├── profile-system.md (overview)
        ├── profile-composition.md (advanced composition rules)
        ├── tools.md (MCP tools reference)
        ├── resources.md (MCP resources reference)
        ├── prompts.md (prompts reference)
        ├── udas.md (UDAs reference)
        └── reference/ (built-in profile details)
```

For system-level documentation used by agents and developers working with TaskMajor internals, see [doc_agents/INDEX.md](../doc_agents/INDEX.md).
