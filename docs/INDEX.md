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
| **API Reference** | [Full Reference](api-reference/index.md) | Understanding tools and resources |
| **Tools** | [Tool Catalog](api-reference/tools.md) | Available task management operations |
| **Resources** | [Resource Catalog](api-reference/resources.md) | Read-only data views (agenda, analytics) |
| **CLI Options** | [CLI Reference](CLI_USAGE.md) | Command-line flags and workspace setup |

### 🎭 Customization & Profiles

| Topic | Link | For |
|-------|------|-----|
| **Profile System** | [Overview](user-guides/profiles/profile-system.md) | Creating custom workflows |
| **Profile Composition** | [Detailed Rules](developer/profile-composition.md) | Advanced profile composition |
| **Built-in Profiles** | [Reference](user-guides/profiles/reference/) | Exploring standard, productivity, project-mgmt |

### 🚀 Deployment

| Topic | Link | For |
|-------|------|-----|
| **Build from Source** | [Instructions](deployment/build-from-source.md) | Linux, macOS, or custom systems |

### 👨‍💻 For Developers

| Topic | Link | For |
|-------|------|-----|
| **Architecture** | [Design Overview](developer/architecture.md) | Understanding the codebase |
| **Testing** | [Test Guide](developer/testing.md) | Writing and running tests |
| **Contributing** | [Guidelines](developer/contributing.md) | Contributing to TaskMajor |
| **Observability** | [Setup Guide](developer/observability.md) | OpenTelemetry tracing and monitoring |
| **MCP Components** | [Reference](developer/mcp-components.md) | Auto-generated tool/resource reference |
| **Packaging** | [Guide](developer/packaging.md) | Python packaging and distribution |
| **CI/CD** | [Infrastructure](developer/ci-cd-infrastructure.md) | Automated testing and deployment |
| **Branch Protection** | [Policy](developer/branch-protection.md) | Git branch rules |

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
2. Review [API Reference](api-reference/index.md) for available tools and resources
3. Consult [System Documentation](../doc_agents/INDEX.md) for agent-level details

### I'm Deploying TaskMajor

Set up production:
1. [Installation Options](getting-started/index.md)
2. [Build from Source](deployment/build-from-source.md)
3. [Configure your instance](getting-started/configuration.md)
4. Review [Observability](developer/observability.md) for monitoring

### I'm Contributing to TaskMajor

Get involved:
1. [Architecture Overview](developer/architecture.md)
2. [Testing Guide](developer/testing.md)
3. [Contributing Guidelines](developer/contributing.md)
4. System docs: [doc_agents/INDEX.md](../doc_agents/INDEX.md)

### I'm Creating a Custom Profile

Build your workflow:
1. [Profile System Overview](user-guides/profiles/profile-system.md)
2. [Profile Composition Rules](developer/profile-composition.md)
3. Explore [Built-in Profiles](user-guides/profiles/reference/)
4. [API Reference](api-reference/index.md) for available tools and resources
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
- **Deployment** → [Build from Source](deployment/build-from-source.md)
- **Tools** → [API Reference - Tools](api-reference/tools.md)
- **Resources** → [API Reference - Resources](api-reference/resources.md)
- **Development** → [Architecture](developer/architecture.md), [Testing](developer/testing.md)
- **Troubleshooting** → See specific deployment/setup guide above

## Documentation Structure

```
docs/
├── INDEX.md (this file)
├── CLI_USAGE.md
├── getting-started/
│   ├── index.md (installation options)
│   ├── getting-started.md (quick start)
│   └── configuration.md
├── user-guides/
│   └── profiles/
│       ├── profile-system.md (overview)
│       ├── profile-composition.md (advanced)
│       └── reference/ (built-in profile details)
├── api-reference/
│   ├── index.md (overview)
│   ├── tools.md (detailed tool catalog)
│   └── resources.md (detailed resource catalog)
├── developer/
│   ├── architecture.md
│   ├── testing.md
│   ├── contributing.md
│   ├── profile-composition.md
│   ├── mcp-components.md
│   ├── observability.md
│   ├── packaging.md
│   ├── ci-cd-infrastructure.md
│   └── branch-protection.md
└── deployment/
    └── build-from-source.md
```

For system-level documentation used by agents and developers working with TaskMajor internals, see [doc_agents/INDEX.md](../doc_agents/INDEX.md).
