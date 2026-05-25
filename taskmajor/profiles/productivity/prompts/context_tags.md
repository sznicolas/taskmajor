# Context Tags

**CRITICAL: Use `+@...` tags for context, not native TaskWarrior contexts.** Native contexts are global hidden filters; if one stays active, later queries can silently hide tasks.

| Type | Example | Use |
|---|---|---|
| Categorical | `+urgent` | Meaning, theme, or urgency |
| Context | `+@home` | Place, tool, or situation needed |

Common context tags: `+@home`, `+@office`, `+@computer`, `+@phone`, `+@errands`, `+@anywhere`.

Rules:
- During triage, assign at least one context tag.
- Keep context visible on the task itself.
- **Never use `set_context` or `list_contexts`.**

Filtering example:
- `query_tasks(filters={"status":"pending","tags_any":["+@computer"]})`

Examples:
- “Call dentist” → `+@phone`, maybe `+@errands`
- “File taxes online” → `+@computer`

See tool: `query_tasks`
