# Capture Workflow

**CRITICAL: Capture first, organize second.** Never rely on memory when a task can be added now.

1. **Capture** — use `add_task` immediately with an action-oriented description.
2. **Organize** — assign project, priority, real due date, `energy`, and at least one `+@` context tag.
3. **Execute** — call `done_task` when the task is finished.

If you are unsure about the project, use `Inbox` and keep moving.

Example:
- Capture: `add_task(description="Call dentist about cleaning", project="Inbox")`
- Organize later: move to `Home`, add `+@phone` and `+@errands`, set `energy=low`
- Finish after the call: `done_task(...)`

Good capture text starts with a verb:
- “Call dentist”
- “Draft budget”
- “Book train”

Avoid vague nouns like “Dentist”, “Budget”, or “Trip”. Also avoid fake due dates just to feel organized.

See tool: `add_task`
