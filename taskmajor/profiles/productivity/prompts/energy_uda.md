# Energy UDA

**CRITICAL: Treat `energy` as a planning signal, not a judgment.** Allowed values are `low`, `medium`, and `high`.

When to mark it:
- During capture if the effort level is obvious.
- During organize or review if it will help selection.

How to use it:
- Low energy → tired, interrupted, or short windows.
- Medium energy → normal admin, writing, or follow-up work.
- High energy → focused thinking or demanding execution.

During daily review, look for tasks that match the user’s current energy. During weekly review, spread `high`-energy tasks across the week instead of stacking them together.

Examples:
- Writing tests → `high`
- Quick call → `low`
- Documentation → `medium`

Query pattern:
- If a client supports raw TaskWarrior filters, think in terms of `energy:low`.
- In TaskMajor MCP flows, query candidate tasks first, then choose ones whose `energy` field matches the user’s current level.

Example: in a low-energy afternoon, prefer a `low`-energy phone call over a `high`-energy debugging session.

See tool: `query_tasks`
