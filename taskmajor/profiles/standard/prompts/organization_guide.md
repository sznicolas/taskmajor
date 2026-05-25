# Organization Guide

Use this prompt when triaging or updating tasks.

## Projects
- Reuse existing project names with `get_projects` before inventing a new one.
- Prefer short, stable names such as `Work`, `Work.ProjectA`, `Home`, `Health`, `Admin`.

## Priority
- `H`: urgent, blocking, or deadline-driven.
- `M`: important normal work.
- `L`: optional or low-pressure work.
- Leave priority empty when urgency is unclear.

## Dates
- Only set `due` when a real deadline exists.
- Always call `resolve_date` before `add_task` or `update_task`.
- Use `validate_date` for user-provided expressions.

## Updates
- Use `update_task` only when at least one field changes.
- Common triage fields: `project`, `priority`, `due`, `tags`, `description`.
