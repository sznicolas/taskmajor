# Organization Guide

**CRITICAL: Only add a due date for a real deadline or true time commitment.** Do not date every task.

Projects use broad-to-specific names:
- `Work`, `Work.ProjectA`
- `Home`, `Health`, `Learning`, `Admin`, `Finance`

Priority meanings:
- `H` — must handle soon; delay has real cost
- `M` — normal importance
- `L` — low urgency or nice-to-have
- empty — no urgency signal needed

Inbox rules:
- Use `Inbox` as the default destination when a task is not organized yet.
- Later, use `update_task` to assign project, priority, due date, tags, and energy.

Examples:
- Submit expense report Friday → `project=Work`, `priority=H`, due on the real deadline
- Replace hallway bulb → `project=Home`, `priority=L`, no due date
- Read article on habit design → `project=Learning`, no due date, maybe `L`

Rule of thumb: project answers “where does this belong?”, priority answers “how soon does it matter?”, and due answers “what date is real?”

See tool: `update_task`
