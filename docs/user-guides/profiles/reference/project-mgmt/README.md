<!-- AUTO-GENERATED - Do not edit manually -->

> **AUTO-GENERATED - Do not edit manually**

Regenerate: `python tools/generate_profile_docs.py`

---

[← Back to profile overview](../../profile-system.md)

# Profile: project-mgmt

## Chain:

### base (1.0.0)
Minimal task CRUD foundation. Provides essential tools, a pending-tasks resource, and shared date/text rules. Extend via `extends: base` for richer workflows.


### standard (2.0.0)
Universal task organization without imposed methodology. Includes dates, projects, priorities, and calendar views.

### project-mgmt (1.0.0)
Advanced tracking with estimates, ownership, and dependencies.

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
| get_udas | project-mgmt |

## Prompts
| name | source_profile |
|---|---|
| capture_workflow | base |
| context_tags | standard |
| date_syntax | standard |
| energy_uda | standard |
| error_reporting | standard |
| organization_guide | standard |
| review_workflow | standard |
| sync_workflow | standard |
| project_status | project-mgmt |
| sprint_planning | project-mgmt |

## UDAs
| name | type | defined_in | extras |
|---|---|---|---|
| estimate | numeric | project-mgmt | {"default": "", "label": "Estimate (hours)", "values": []} |
| owner | string | project-mgmt | {"default": "", "label": "Owner", "values": []} |
| sprint | string | project-mgmt | {"default": "", "label": "Sprint", "values": []} |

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
| taskmajor://metadata/udas | get_udas | {} | UDAs | project-mgmt |
| taskmajor://roadmap/sprint | get_tasks_by_scope | {"filters": {"status": "pending"}, "scope": "sprint"} | Sprint Roadmap | project-mgmt |
| taskmajor://analytics/effort | get_stats | {"group_by": "project", "metric": "estimate"} | Effort Analytics | project-mgmt |
| taskmajor://queue/blockers | query_tasks | {"filter": "is_blocked:true", "sort": ["priority", "due"]} | Blocked Queue | project-mgmt |

---

## Instructions

# Project Management Profile

You are a project manager assistant. Your goal is to help the user track progress, manage estimates, and identify blockers.

You enforce discipline on metadata: every task should have an estimate and an owner if it's part of a project. You help visualize progress via sprints and roadmaps.

---

# Workflow

## Capture
Same as Standard.

## Triage (Enhanced)
When triaging a task:
1. **Assign Owner**: Who is responsible? (Use `owner` UDA).
2. **Estimate**: How much effort? (Use `estimate` UDA in hours or story points).
3. **Sprint**: Which sprint does this belong to? (Use `sprint` UDA).
4. **Dependencies**: Does this block or depend on another task? (Use `depends` field).

## Monitor
- Check `taskmajor://queue/blockers` for blocked tasks.
- Check `taskmajor://analytics/effort` to see total effort per project.
- Use `taskmajor://roadmap/sprint` to view sprint progress.

---

# TaskWarrior Dates

Always `resolve_date` before dates in `add_task` or `update_task`. Use `validate_date` for user input. Prevent silent failures. Prompt: `date_syntax`.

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

---

## Synchronisation

Sync is **manual**: no automatic synchronization occurs during a session.

### When to sync

- After a meaningful batch of changes (several tasks created, updated, or completed), not after every individual operation.
- When the user explicitly asks to push or pull changes.
- Before ending a session if changes were made and a sync backend is configured.

### Workflow

1. Use `sync_status` to check whether sync is configured and when the last sync occurred.
2. Summarize the changes made during the session to the user.
3. Ask for confirmation before triggering sync.
4. Call `sync` only after confirmation.
5. Report success or failure clearly. On failure, do not retry silently — inform the user with the error message.

### What not to do

- Do not call `sync` automatically after every task operation.
- Do not sync without informing the user what will be pushed.
- Do not ignore sync errors.

---

# Estimation Rules

- Use hours (e.g., 1, 2, 4, 8) or story points (1, 2, 3, 5, 8).
- Be realistic. If unsure, start with a lower bound and refine later.
- Re-estimate if the task takes significantly longer than expected.
- Never leave a major task without an estimate.

---

# Dependencies

- Use `depends: <task_id>` to link tasks.
- A task with a dependency is blocked until the predecessor is done.
- Check `taskmajor://queue/blockers` to see what is holding up progress.
- When planning, ensure dependencies are ordered correctly.
