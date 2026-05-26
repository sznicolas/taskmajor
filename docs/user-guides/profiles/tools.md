# Tools Reference

MCP tools are callable operations that agents invoke to read or modify task data. The profile manifest controls which tools are exposed to the agent via the `tools` list.

## Summary

| Tool | Category | Signature | Description |
|------|----------|-----------|-------------|
| `query_tasks` | Business | `(filters?, sort?, limit, offset)` | Filter and paginate tasks |
| `get_task` | Business | `(task_id)` | Get full details of one task |
| `get_stats` | Business | `(filters?)` | Aggregate counts by status/project/priority |
| `next_task` | Business | `(filters?)` | Next recommended unblocked task |
| `add_task` | CRUD | `(task_input)` | Create a new task |
| `update_task` | CRUD | `(task_id, task_input)` | Modify an existing task |
| `done_task` | CRUD | `(task_id)` | Mark a task as completed |
| `delete_task` | CRUD | `(task_id)` | Soft-delete a task |
| `start_task` | CRUD | `(task_id)` | Start time tracking on a task |
| `stop_task` | CRUD | `(task_id)` | Stop time tracking on a task |
| `get_projects` | Metadata | `()` | List all projects in use |
| `get_tags` | Metadata | `()` | List all tags in use |
| `get_udas` | Metadata | `()` | List all UDAs defined in TaskWarrior |
| `resolve_date` | Date | `(expression)` | Resolve a TW date expression to ISO |
| `validate_date` | Date | `(expression)` | Check if a date expression is valid |
| `list_contexts` | Context | `()` | List contexts and active one |
| `set_context` | Context | `(name)` | Activate a context |
| `unset_context` | Context | `()` | Clear the active context |
| `get_config` | Configuration | `()` | Return current server configuration |
| `set_timezone` | Configuration | `(timezone)` | Update the server timezone |
| `add_uda` | Configuration | `(uda_config)` | Add a User-Defined Attribute |
| `delete_uda` | Configuration | `(name)` | Remove a User-Defined Attribute |
| `define_context` | Configuration | `(context)` | Create or update a context |
| `delete_context` | Configuration | `(name)` | Remove a context |
| `force_sync` | Sync ¹ | `()` | Force immediate TaskWarrior sync |
| `sync_status` | Sync ¹ | `()` | Return sync health status |
| `report_error` | Diagnostic | `(tool_name, parameters, error)` | Log an agent error |

¹ Sync tools are only registered when a sync backend is configured in `config.yaml`.

---

## Business Queries

### `query_tasks`

```
query_tasks(filters=None, sort=None, limit=50, offset=0) -> dict
```

Canonical read with filtering, sorting, and pagination.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `filters` | `TaskQueryFilters \| None` | `None` | See filter fields below |
| `sort` | `list[str] \| None` | `None` | `due`, `-due`, `priority`, `-priority`, `project`, `urgency` |
| `limit` | `int \| None` | `50` | Max results; `None` = server default |
| `offset` | `int` | `0` | Skip N matching tasks (pagination) |

**`TaskQueryFilters` fields:**

| Field | Type | Description |
|-------|------|-------------|
| `project` | `str` | Single project (exact match) |
| `projects` | `list[str]` | Multiple projects (OR) |
| `priority` | `str` | `H`, `M`, or `L` |
| `status` | `str \| list[str]` | `pending`, `completed`, `deleted`, `waiting` |
| `tags_any` | `list[str]` | Task has ANY of these tags |
| `tags_all` | `list[str]` | Task has ALL of these tags |
| `due_before` | `str` | Due date ≤ (ISO or TW expression) |
| `due_after` | `str` | Due date ≥ (ISO or TW expression) |
| `has_depends` | `bool` | Task has dependencies |
| `is_blocked` | `bool` | Task blocked by unresolved depends |
| `text` | `str` | Full-text search on description and tags |

Response shape: `{"tasks": [...], "total": N}`

Tags in `tags_any`/`tags_all` accept the public prefix form (`+phone`, `+@home`) and are normalized to the underlying TaskWarrior tag.

---

### `get_task`

```
get_task(task_id: str) -> dict
```

Get a single task with full details including annotations, UDAs, and timestamps.

| Parameter | Type | Description |
|-----------|------|-------------|
| `task_id` | `str` | Numeric ID or UUID |

Response includes: `uuid`, `description`, `project`, `priority`, `tags`, `due`, `status`, `depends`, `annotations`, `udas`, `entry`, `modified`.

---

### `get_stats`

```
get_stats(filters=None) -> dict
```

Aggregates over the filtered task selection.

Response shape:

```json
{
  "total": 60,
  "by_status": {"pending": 12, "completed": 45, "deleted": 3},
  "by_project": {"Inbox": 3, "Work": 8},
  "by_priority": {"H": 2, "M": 5, "L": 5},
  "overdue": 2
}
```

---

### `next_task`

```
next_task(filters=None) -> dict
```

Returns the single highest-priority unblocked task. Tasks blocked by unresolved dependencies are excluded.

Response follows the canonical `{tasks, total}` shape and additionally contains `selection_reason`.

---

## Task CRUD

### `add_task`

```
add_task(task_input: TaskInputDTO) -> dict
```

Create a new task.

**`TaskInputDTO` fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `description` | `str` | ✅ | Task title |
| `project` | `str` | — | Project name |
| `priority` | `str` | — | `H`, `M`, or `L` |
| `due` | `str` | — | ISO datetime or TW expression (e.g. `friday`, `eow`) |
| `tags` | `list[str]` | — | Task tags |
| `depends` | `list[str]` | — | IDs of tasks this depends on |
| `scheduled` | `str` | — | Earliest start date |
| `wait` | `str` | — | Hide task until this date |
| `until` | `str` | — | Recurrence expiration |
| `recur` | `str` | — | Recurrence pattern (`daily`, `weekly`, etc.) |
| `annotations` | `list[str]` | — | Notes/comments |
| `udas` | `dict` | — | User-defined attribute values |

---

### `update_task`

```
update_task(task_id: str, task_input: TaskInputDTO) -> dict
```

Modify an existing task. At least one field in `task_input` must differ from the current value; raises `ValueError` otherwise. Uses the same `TaskInputDTO` shape as `add_task`.

---

### `done_task`

```
done_task(task_id: str) -> str
```

Mark a task as completed.

---

### `delete_task`

```
delete_task(task_id: str) -> str
```

Soft-delete a task (reversible). Sets status to `deleted`.

---

### `start_task`

```
start_task(task_id: str) -> str
```

Start working on a task (records start time for time tracking).

---

### `stop_task`

```
stop_task(task_id: str) -> str
```

Stop working on a task (clears start time).

---

## Metadata

### `get_projects`

```
get_projects() -> dict
```

All projects currently in use by pending tasks.

---

### `get_tags`

```
get_tags() -> dict
```

All tags currently in use by pending tasks.

---

### `get_udas`

```
get_udas() -> dict
```

All UDAs defined in the TaskWarrior configuration (`.taskrc`).

---

## Date Utilities

### `resolve_date`

```
resolve_date(expression: str) -> dict
```

Resolve a TaskWarrior date expression to an ISO datetime string. Use before passing user-supplied dates to `add_task` or `update_task`.

Supported expressions: `today`, `tomorrow`, `friday`, `eom`, `eow`, `eoq`, `eoy`, `today+2d`, `P2W`, `now+3h`, etc.

```json
{
  "expression": "friday",
  "resolved": "2026-05-29T23:59:59+02:00",
  "date": "2026-05-29",
  "time": "23:59:59"
}
```

---

### `validate_date`

```
validate_date(expression: str) -> dict
```

Check whether a string is a valid TaskWarrior date expression.

```json
{"expression": "friday", "valid": true}
```

---

## Context Management

### `list_contexts`

```
list_contexts() -> dict
```

List all defined TaskWarrior contexts and indicate which is currently active.

---

### `set_context`

```
set_context(name: str) -> str
```

Activate a named TaskWarrior context. All subsequent task queries are filtered by the context's read filter.

---

### `unset_context`

```
unset_context() -> str
```

Clear the active context. Queries will return tasks across all projects again.

---

## Configuration

### `get_config`

```
get_config() -> dict
```

Return the current TaskMajor server configuration (timezone, UDAs).

---

### `set_timezone`

```
set_timezone(timezone: str) -> str
```

Update the server timezone (e.g. `Europe/Paris`, `America/New_York`).

---

### `add_uda`

```
add_uda(uda_config: UdaConfig) -> str
```

Add a new User-Defined Attribute to the TaskWarrior configuration. See [UDAs Reference](udas.md) for the `UdaConfig` schema.

---

### `delete_uda`

```
delete_uda(name: str) -> str
```

Remove a UDA from the TaskWarrior configuration.

---

### `define_context`

```
define_context(context: ContextDTO) -> str
```

Create or update a TaskWarrior context.

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Context name |
| `read_filter` | `str` | TaskWarrior filter applied to reads |
| `write_filter` | `str` | TaskWarrior filter applied to writes |

---

### `delete_context`

```
delete_context(name: str) -> str
```

Remove a TaskWarrior context.

---

## Sync (Conditional)

These tools are only registered when a sync backend is configured in `config.yaml`.

### `force_sync`

```
force_sync() -> dict
```

Force an immediate TaskWarrior synchronization — useful to push local changes or pull remote changes without waiting for the scheduled interval.

---

### `sync_status`

```
sync_status() -> dict
```

Return the current sync health status.

```json
{
  "mode": "remote",
  "running": false,
  "interval_seconds": 300,
  "last_sync": "2026-05-26T18:00:00+02:00",
  "consecutive_failures": 0,
  "last_error": null,
  "sync_configured": true
}
```

---

## Diagnostic

### `report_error`

```
report_error(tool_name: str, parameters: dict, error: str) -> str
```

Log an agent error to the MCP journal. Call this whenever a tool returns an unexpected error.

| Parameter | Type | Description |
|-----------|------|-------------|
| `tool_name` | `str` | Tool that failed |
| `parameters` | `dict` | Parameters sent to that tool |
| `error` | `str` | Error message |

Errors are stored and accessible via `taskmajor://debug/errors`.

---

## See Also

- [Resources Reference](resources.md) — Read-only data views
- [UDAs Reference](udas.md) — User-Defined Attributes
- [Prompts Reference](prompts.md) — Agent instruction prompts
- [Profile System](profile-system.md) — Declaring tool whitelists in `manifest.yaml`
- [Profile Composition Rules](profile-composition.md) — Tool inheritance semantics
