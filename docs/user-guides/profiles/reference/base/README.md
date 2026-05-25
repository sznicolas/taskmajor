<!-- AUTO-GENERATED - Do not edit manually -->

> **AUTO-GENERATED - Do not edit manually**

Regenerate: `python tools/generate_profile_docs.py`

---

[← Back to profile overview](../../profile-system.md)

# Profile: base

## Chain:

### base (1.0.0)
Minimal task CRUD foundation. Provides essential tools, a pending-tasks resource, and shared date/text rules. Extend via `extends: base` for richer workflows.


**Instructions sources:** (see Instructions section)

## Tools
| Tool | Declared in (chain) |
|---|---|
| add_task | base |
| get_task | base |
| query_tasks | base |
| update_task | base |
| delete_task | base |
| done_task | base |

## Prompts
| name | source_profile |
|---|---|
| capture_workflow | base |

## UDAs
- None

## Resources:
| URI | backend.function | params | name | source |
|---|---|---|---|---|
| taskmajor://tasks/pending | query_tasks | {"filter": "status:pending", "sort": ["urgency"]} | Pending Tasks | base |

---

## Instructions

# Base Profile

Provide the foundation. Capture quickly, triage consistently, and surface next actions.

---

# Workflow

Capture → `add_task`; action-oriented descriptions.
Triage → `update_task`; change one field.
Execute → `done_task`.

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
