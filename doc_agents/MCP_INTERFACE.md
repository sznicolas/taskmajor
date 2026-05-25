# MCP Interface

## Server & transport

See [Agent Configuration](AGENT_CONFIGURATION.md) for server transport configuration, CLI flags, and examples (stdio vs network transports and their behaviors).

Only tools declared in the active profile's `tools` whitelist are registered. Tools not in the whitelist are not exposed to the agent. See [Architectural Decisions - ADR-002](ADRs.md#adr-002-tool-whitelisting-per-profile) for the design rationale and [Profiles](PROFILES.md) for manifest syntax.

Source: `taskmajor/mcp/tools/`

## Tools

### Task Management
| Tool | Key parameters | Purpose |
|---|---|---|
| `query_tasks` | `filters`, `sort`, `limit`, `offset` | Search tasks; prefer `+@` tags over native contexts (`organization_guide`, `context_tags`) |
| `get_task` | `task_id` | Inspect one task before editing, completing, or deleting (`capture_workflow`) |
| `add_task` | `task_input: TaskInputDTO` | Create via `task_input`; use Inbox if unsure (`capture_workflow`) |
| `update_task` | `task_id`, `task_input: TaskInputDTO` | Change at least one field; resolve dates first (`organization_guide`) |
| `done_task` | `task_id` | Complete finished work; do not delete completed tasks (`capture_workflow`) |
| `delete_task` | `task_id` | Soft-delete only mistakes or duplicates (`capture_workflow`) |
| `start_task` / `stop_task` | `task_id` | Track the single active task (`capture_workflow`) |
| `next_task` | `filters` | Recommend the next actionable task (`capture_workflow`) |
| `get_stats` | `filters` | Review/dashboard counts by status, project, priority (`review_workflow`) |

**TaskQueryFilters:** `project`, `projects`, `priority`, `status`, `tags_any`, `tags_all`, `due_before`, `due_after`, `text`, `has_depends`, `is_blocked`  
**Sort options:** `due`, `-due`, `priority`, `-priority`, `project`, `urgency`, `description`, `status`, `entry`

### Date Tools
| Tool | Purpose |
|---|---|
| `resolve_date` | Safety gate: always resolve dates before add/update (`date_syntax`) |
| `validate_date` | Safety gate: validate user-supplied dates before add/update (`date_syntax`) |

### Context Tools
| Tool | Purpose |
|---|---|
| `list_contexts` | List all contexts, indicate active |
| `set_context` | Activate a context filter |
| `unset_context` | Deactivate current context |

### Configuration Tools
| Tool | Purpose |
|---|---|
| `get_config` | Full TaskWarrior config (timezone, UDAs) |
| `set_timezone` | Set timezone (IANA name) |
| `add_uda` / `delete_uda` | Manage User Defined Attributes |
| `define_context` / `delete_context` | Manage context definitions |

### Metadata & Diagnostic
| Tool | Purpose |
|---|---|
| `get_projects` / `get_tags` / `get_udas` | Discover existing metadata before inventing new values (`organization_guide`, `context_tags`, `energy_uda`) |
| `get_metadata` | API capabilities, resource URIs, filter/sort options |
| `report_error` | Log unexpected tool failures with exact args and raw error text (`error_reporting`) |

### Sync (optional — only registered when a sync backend is configured)
| Tool | Purpose |
|---|---|
| `sync` | Manual-only sync after user confirmation (`sync_workflow`) |
| `sync_status` | Check sync health/config before any manual sync (`sync_workflow`) |

---

## Resources (Read-Only)

Resources are declared in profile manifests and registered dynamically. URIs below assume standard or higher profile.

| URI | Returns |
|---|---|
| `taskmajor://now` | Current datetime, timezone, shortcut expressions |
| `taskmajor://context/current` | Active context and all defined contexts |
| `taskmajor://agenda/today` | Pending tasks due today |
| `taskmajor://agenda/week` | Pending tasks due within 7 days |
| `taskmajor://status/overdue` | Overdue pending tasks |
| `taskmajor://queue/unsorted` | Tasks in Inbox project |
| `taskmajor://roadmap/project\|priority\|day\|week` | Tasks grouped by scope |
| `taskmajor://analytics/summary` | Stats across all statuses |
| `taskmajor://metadata/projects\|tags\|udas\|config` | Metadata views |
| `taskmajor://debug/errors` | Agent error log |

Productivity profile adds: `taskmajor://dashboard/overview`, `taskmajor://review/daily`, `taskmajor://review/weekly`  
Project-mgmt profile adds: `taskmajor://roadmap/sprint`, `taskmajor://analytics/effort`, `taskmajor://queue/blockers`

---

## See Also

- [Profiles](PROFILES.md) — how to declare and whitelist tools/resources in manifest.yaml
- [Architecture](ARCHITECTURE.md) — tool/resource registration flow, ProfileManager, ResourceMapper
- [Agent Configuration](AGENT_CONFIGURATION.md) — server transport setup and CLI integration
- [Dependencies](DEPENDENCIES.md) — pytaskwarrior integration, tool implementation details
