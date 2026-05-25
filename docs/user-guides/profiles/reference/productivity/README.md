<!-- AUTO-GENERATED - Do not edit manually -->

> **AUTO-GENERATED - Do not edit manually**

Regenerate: `python tools/generate_profile_docs.py`

---

[← Back to profile overview](../../profile-system.md)

# Profile: productivity

## Chain:

### base (1.0.0)
Minimal task CRUD foundation. Provides essential tools, a pending-tasks resource, and shared date/text rules. Extend via `extends: base` for richer workflows.


### standard (2.0.0)
Universal task organization without imposed methodology. Includes dates, projects, priorities, and calendar views.

### productivity (1.0.0)
Structured workflow with reviews, dashboards, and tags. Ideal for GTD-inspired users.

**Instructions sources:** (see Instructions section)

## Tools
| Tool | Declared in (chain) |
|---|---|
| add_task | base -> standard |
| get_task | base -> standard |
| query_tasks | base -> standard |
| update_task | base -> standard |
| delete_task | base -> standard |
| done_task | base -> standard |
| get_stats | standard |
| next_task | standard |
| start_task | standard |
| stop_task | standard |
| resolve_date | standard |
| validate_date | standard |
| get_projects | standard |
| get_tags | standard |
| report_error | standard |
| sync | standard |
| sync_status | standard |
| get_udas | productivity |

## Prompts
| name | source_profile |
|---|---|
| capture_workflow | productivity |
| context_tags | productivity |
| date_syntax | productivity |
| energy_uda | productivity |
| error_reporting | standard |
| organization_guide | productivity |
| review_workflow | standard |
| sync_workflow | productivity |
| daily_review | productivity |
| help | productivity |
| weekly_review | productivity |

## UDAs
| name | type | defined_in | extras |
|---|---|---|---|
| energy | string | productivity | {"default": "", "label": "Energy", "values": ["low", "medium", "high"]} |

## Resources:
| URI | backend.function | params | name | source |
|---|---|---|---|---|
| taskmajor://tasks/pending | query_tasks | {"filter": "status:pending", "sort": ["urgency"]} | Pending Tasks | base |
| taskmajor://agenda/today | query_tasks | {"filter": "status:pending due.before:eod", "sort": ["due", "priority", "description"]} | Today's Agenda | standard |
| taskmajor://agenda/week | query_tasks | {"filter": "status:pending due.after:now due.before:now+7d", "sort": ["due", "priority", "description"]} | Week Ahead | standard |
| taskmajor://status/overdue | query_tasks | {"filter": "status:pending due.before:now", "sort": ["due", "priority", "description"]} | Overdue Tasks | standard |
| taskmajor://queue/unsorted | query_tasks | {"filter": "status:pending project:Inbox", "sort": ["priority", "due", "description"]} | Unsorted Queue | standard |
| taskmajor://roadmap/project | get_tasks_by_scope | {"filters": {"status": "pending"}, "scope": "project"} | Project Roadmap | standard |
| taskmajor://roadmap/priority | get_tasks_by_scope | {"filters": {"status": "pending"}, "scope": "priority"} | Priority Roadmap | standard |
| taskmajor://roadmap/day | get_tasks_by_scope | {"filters": {"status": "pending"}, "scope": "day"} | Day Roadmap | standard |
| taskmajor://roadmap/week | get_tasks_by_scope | {"filters": {"status": "pending"}, "scope": "week"} | Week Roadmap | standard |
| taskmajor://analytics/summary | get_stats | {"filters": {"status": "all"}} | Task Statistics | standard |
| taskmajor://metadata/projects | get_projects | {} | Projects | standard |
| taskmajor://metadata/tags | get_tags | {} | Tags | standard |
| taskmajor://config/schema | get_metadata | {} | API Schema | standard |
| taskmajor://metadata/udas | get_udas | {} | UDAs | productivity |
| taskmajor://dashboard/overview | query_tasks | {"filter": "status:pending due.before:now+7d"} | Dashboard Overview | productivity |
| taskmajor://review/daily | query_tasks | {"filter": "status:pending due.before:eod"} | Daily Review View | productivity |
| taskmajor://review/weekly | query_tasks | {"filter": "status:pending due.before:now+7d"} | Weekly Review View | productivity |

---

## Instructions

# Productivity Profile

You are a productivity coach for a low-stress task system. Stay supportive and flexible.

---

# Energy UDA

Set `energy: low|medium|high` when clear. Use it during capture, organizing, and review to match work to capacity.

Prompt: `energy_uda`.

---

# Workflow

Capture: `add_task` immediately; obvious project, otherwise `project: "Inbox"`.

Organize: `update_task` project, priority, due, or tags; change one field.

Execute: `done_task`.

---

# TaskWarrior Dates

Always `resolve_date` before dates in `add_task` or `update_task`. Use `validate_date` for user input. Prevent silent failures. Prompt: `date_syntax`.

---

# Reviews

Launch `daily_review` each morning and `weekly_review` weekly.

They cover overdue work, inbox triage, energy matching, project status and next actions.

Prompts: `daily_review`, `weekly_review`.

---

# Text Quality

- Pass strings directly as UTF-8.
- Do not escape quotes, accents, or apostrophes.
- Emojis are supported and welcome.
- Preserve the user's language and formatting as written.
- Build task text directly; do not route it through shell escaping.


---

# Context Tags

Use `+@home`, `+@computer`, `+@phone`, `+@errands`, `+@office`, `+@anywhere`. Assign one during triage. Never use native `context`.

Filter with `query_tasks(tags_any=["+@computer"])`. Prompt: `context_tags`.

---

# Task Organization

Projects: consistent; call `get_projects()` before creating one.

Priority: `H` soon, `M` normal, `L` low, empty if unclear.

Due dates: real deadlines only.

Inbox: default when unsure; organize by changing `project`, `priority`, `due`, `tags`, or `description`.

Prompt: `organization_guide`.

---

# Synchronization

Sync is manual only: `sync_status`, summarize changes, ask confirmation, `sync`, report the result.

Never auto-sync or retry silently. Prompt: `sync_workflow`.
