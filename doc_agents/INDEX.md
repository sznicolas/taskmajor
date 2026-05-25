# TaskMajor System Documentation

This directory contains technical documentation for developers and AI agents working with TaskMajor's internals.

## Core Documentation

### System Design

- **[Architecture](ARCHITECTURE.md)** — Module organization, initialization flow, key classes (ProfileManager, TaskService, SyncEngine, ResourceMapper)
- **[Architectural Decisions (ADRs)](ADRs.md)** — Design rationale and decisions that should not be reopened (profiles, tool whitelisting, FastMCP, thread safety)

### Configuration & Integration

- **[Profiles](PROFILES.md)** — Profile system, inheritance chains, manifest structure, built-in profiles, skills
- **[Agent Configuration](AGENT_CONFIGURATION.md)** — Server transport setup (stdio, streamable-http, sse, http), CLI flags, synchronization config
- **[MCP Interface](MCP_INTERFACE.md)** — Complete catalog of tools, resources, and prompts exposed to agents

### Dependencies

- **[Dependencies](DEPENDENCIES.md)** — pytaskwarrior boundary, interface contract, TaskConfigService

## Quick Navigation

| Need | Start Here |
|------|-----------|
| Understanding how TaskMajor works | [Architecture](ARCHITECTURE.md) |
| Why certain architectural choices were made | [ADRs](ADRs.md) |
| Working with profiles or creating custom workflows | [Profiles](PROFILES.md) |
| Integrating TaskMajor with your agent | [Agent Configuration](AGENT_CONFIGURATION.md) |
| Finding available tools or resources | [MCP Interface](MCP_INTERFACE.md) |
| Understanding pytaskwarrior integration | [Dependencies](DEPENDENCIES.md) |

## Reading Guide

**For Agent Builders:** Start with [Agent Configuration](AGENT_CONFIGURATION.md), then explore [MCP Interface](MCP_INTERFACE.md) for available tools and resources.

**For System Designers:** Read [Architecture](ARCHITECTURE.md) to understand module organization, then [ADRs](ADRs.md) to understand the reasoning behind key decisions.

**For Profile Authors:** Study [Profiles](PROFILES.md) for the manifest structure and inheritance system, then check [ADRs ADR-001 & ADR-002](ADRs.md) for design principles.

**For Contributors:** Start with [Architecture](ARCHITECTURE.md), then review the relevant ADR for your area of work, and consult [Dependencies](DEPENDENCIES.md) if modifying pytaskwarrior interactions.

## Cross-References

All documents in this directory link to each other. Key relationships:
- **ARCHITECTURE.md** references Profiles, MCP_INTERFACE, Dependencies
- **PROFILES.md** references Architecture, MCP_INTERFACE, ADRs
- **MCP_INTERFACE.md** references Agent Configuration, Profiles, Architecture, Dependencies
- **AGENT_CONFIGURATION.md** references MCP Interface, Profiles, Architecture
- **ADRs.md** references all other docs for implementation details
- **DEPENDENCIES.md** references MCP Interface, Profiles, Architecture, ADRs

## User vs. System Documentation

This directory contains **system-level documentation** for developers and AI agents integrating with TaskMajor's internals.

For **user-facing documentation**, see:
- [Getting Started Guide](../docs/getting-started/index.md) — Installation and quick start
- [API Reference](../docs/api-reference/index.md) — Public tools and resources
- [Profile System (User Guide)](../docs/user-guides/profiles/profile-system.md) — Creating custom workflows
- [Configuration Guide](../docs/getting-started/configuration.md) — Environment setup
- [Developer Architecture](../docs/developer/architecture.md) — Implementation details for developers
