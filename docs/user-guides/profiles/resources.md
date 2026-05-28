# Resources Reference

MCP resources are read-only data views that agents access via `read_mcp_resource(uri)`. Some resources are always available (static or templated); others are declared in profile manifests and can be overridden or extended per profile.

## Summary

| URI | Type | Description |
|-----|------|-------------|
| `taskmajor://now` | Static | Current date and time with timezone |
| `taskmajor://context/current` | Static | Currently active TaskWarrior context |
| `taskmajor://debug/errors` | Static | Agent error log (newest first) |
| `taskmajor://date/{expression}` | Templated | Resolve any TW date expression to ISO |
| `taskmajor://project/{project_name}/tasks` | Templated | Tasks filtered by project name |
| `taskmajor://queue/unsorted` | Profile | Pending tasks in the Inbox project |
| `taskmajor://agenda/today` | Profile | Tasks due today |
| `taskmajor://agenda/week` | Profile | Tasks due in the next 7 days |
| `taskmajor://status/overdue` | Profile | Tasks past their due date |
| `taskmajor://analytics/summary` | Profile | Task counts by status, project, priority |
| `taskmajor://config/schema` | Profile | Full API surface description |

**Types:**
- **Static** — always registered, cannot be redeclared in profiles
- **Templated** — URI contains a parameter (e.g. `{expression}`), resolved at read time
- **Profile** — declared in a profile manifest; can be overridden by child profiles

---

## Overriding Resources in a Profile Manifest

Profile-declared resources can be overridden or extended in child profiles.

### Full override (default)

Declaring a resource with the same URI in a child profile replaces the parent resource entirely:

```yaml
resources:
  - uri: "taskmajor://agenda/today"
    name: "Today (custom)"
    description: "My custom today view"
    backend:
      function: query_tasks
      params:
        filter: "status:pending due.before:eod project:Work"
        sort: ["priority", "due"]
        limit: 20
```

### Partial merge (`merge: true`)

Add `merge: true` to inherit the parent's `backend.params` and override only the keys you specify. Only `backend.params` are deep-merged; other fields (`name`, `description`, `backend.function`) are replaced if provided.

Merge rules:
- **Dicts**: recursive merge — child keys replace or extend parent keys
- **Lists**: full replacement — no concatenation
- **Scalars**: replaced by the child value

```yaml
resources:
  - uri: "taskmajor://agenda/today"
    merge: true
    backend:
      params:
        filter: "status:pending due.before:eod project:Work"
        # sort and limit are inherited from the parent
```

A runtime log message is emitted when an override occurs. Duplicate URIs within the same manifest raise a `ValueError` at load time.

---

## Resource Declaration Schema

Each resource entry in `manifest.yaml` supports these fields:

| Field | Required | Description |
|-------|----------|-------------|
| `uri` | ✅ | Unique resource identifier (e.g. `taskmajor://my/view`) |
| `name` | ✅ | Human-readable label |
| `description` | — | Short description shown in MCP discovery |
| `backend.function` | ✅ | Backend function name (see [Backend Functions](#backend-functions)) |
| `backend.params` | — | Parameters forwarded to the backend function |
| `merge` | — | `true` to deep-merge `backend.params` with the parent resource |

---

## Static Resources

Static resources are always registered regardless of the active profile.

### `taskmajor://now`

Current date and time in the server timezone.

```json
{
  "date": "2026-05-26",
  "time": "19:14:53",
  "timestamp": "2026-05-26T19:14:53+02:00",
  "timezone": "Europe/Paris"
}
```

---

### `taskmajor://context/current`

Currently active TaskWarrior context and its filter definitions.

```json
{
  "name": "office",
  "read_filter": "project:work",
  "write_filter": "project:work",
  "is_active": true
}
```

Returns `{"is_active": false}` when no context is active.

---

### `taskmajor://debug/errors`

Error history reported by the agent via `report_error`, most recent first.

```json
{
  "errors": [
    {
      "timestamp": "2026-05-26T18:00:00Z",
      "tool_name": "add_task",
      "parameters": {"description": "..."},
      "error": "Invalid date format"
    }
  ]
}
```

---

## Templated Resources

Templated resources accept a URI parameter resolved at read time.

### `taskmajor://date/{expression}`

Resolve any TaskWarrior date expression to an ISO datetime string.

```
taskmajor://date/tomorrow
taskmajor://date/eow
taskmajor://date/today+3d
```

```json
{
  "expression": "tomorrow",
  "resolved": "2026-05-27T00:00:00+02:00",
  "date": "2026-05-27",
  "time": "00:00:00"
}
```

Supported expressions: simple dates (`today`, `tomorrow`, `friday`), end-of-period (`eom`, `eow`, `eoq`, `eoy`), relative (`today+2d`, `now+3h`), ISO durations (`P2W`, `P1M`, `PT4H`).

---

### `taskmajor://project/{project_name}/tasks`

All pending tasks for a given project.

```
taskmajor://project/Work/tasks
```

Response follows the canonical `{"tasks": [...], "total": N}` shape.

---

## Profile-Declared Resources

These resources are declared in the built-in profiles and can be overridden in custom profiles.

### `taskmajor://queue/unsorted`

Pending tasks in the Inbox project (configurable per profile). Use for capture review and triage.

```json
{
  "tasks": [
    {
      "uuid": "...",
      "description": "Call the plumber",
      "project": "Inbox",
      "priority": null,
      "tags": ["phone"],
      "due": null,
      "status": "pending",
      "depends": []
    }
  ],
  "total": 1
}
```

---

### `taskmajor://agenda/today`

Pending tasks due today.

---

### `taskmajor://agenda/week`

Pending tasks due in the next 7 days.

---

### `taskmajor://status/overdue`

Pending tasks already past their due date.

---

### `taskmajor://analytics/summary`

Task counts aggregated by status, project, and priority.

```json
{
  "total": 60,
  "by_status": {"pending": 12, "completed": 45, "deleted": 3},
  "by_project": {"Work": 8, "Personal": 4},
  "by_priority": {"H": 2, "M": 5, "L": 5},
  "overdue": 2
}
```

---

### `taskmajor://config/schema`

Full API surface description: projects, tags, priorities, contexts, supported filters, and resource URIs.

```json
{
  "projects": ["Inbox", "Work", "Perso"],
  "tags": ["+phone", "+errands", "+waiting"],
  "context_tags": ["+@home", "+@office"],
  "available_contexts": ["home", "office"],
  "active_context": "office",
  "priorities": ["H", "M", "L"],
  "views": ["review", "today", "week", "overdue"],
  "supported_filters": ["project", "priority", "status", "tags_any", "tags_all", "due_before", "due_after", "has_depends", "is_blocked", "text"],
  "supported_sorts": ["due", "-due", "priority", "-priority", "project", "urgency"],
  "tag_conventions": {
    "contexts": {"prefix": "+@"},
    "lists": {"prefix": "+"}
  },
  "resource_uris": {
    "review": "taskmajor://queue/unsorted",
    "today": "taskmajor://agenda/today",
    "week": "taskmajor://agenda/week",
    "overdue": "taskmajor://status/overdue",
    "stats": "taskmajor://analytics/summary",
    "metadata": "taskmajor://config/schema"
  },
  "api_version": "2.1"
}
```

---

## Backend Functions

Profile resources use these `TaskService` backend functions. The value of `backend.function` must be one of:

| Function | Description | Key params |
|----------|-------------|------------|
| `query_tasks` | Filter and paginate tasks | `filter`, `sort`, `limit` |
| `get_tasks_by_scope` | Group tasks by scope | `scope` (`project`/`priority`/`day`/`week`), `filters` |
| `get_stats` | Task statistics | `filters` |
| `next_task` | Highest-priority unblocked task | `filters` |
| `get_metadata` | Projects, tags, priorities, contexts | — |
| `add_task` | Create a task (fixed params) | `description`, `project`, … |
| `update_task` | Modify a task (fixed params) | `task_id`, `priority`, … |
| `get_projects` | All projects in use | — |
| `get_tags` | All tags in use | — |
| `get_udas` | All UDAs defined in `.taskrc` | — |

Parameters in `backend.params` are validated against the function's signature at profile load time. Unknown keys raise a `ValueError` with an actionable message. See [Profile Composition Rules](profile-composition.md#5-validation-of-backend-parameters-resourcemapper-rules) for details.

---

## See Also

- [Tools Reference](tools.md) — Callable operations
- [UDAs Reference](udas.md) — User-Defined Attributes
- [Profile System](profile-system.md) — Declaring resources in `manifest.yaml`
- [Profile Composition Rules](profile-composition.md) — Resource override and merge semantics
