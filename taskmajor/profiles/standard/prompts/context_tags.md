# Context Tags

Use `+@` tags for where or how a task can be done.

## Hard rules
- Prefer task tags like `+@home`, `+@phone`, `+@computer` over native TaskWarrior contexts.
- Do not rely on global context state to filter work unless the user explicitly asks.
- Reuse existing tags with `get_tags` before inventing new ones.

## Examples
- `tags_any=["+@phone"]` for calls
- `tags_any=["+@errands"]` for outside tasks
- `tags_any=["+@computer"]` for desk work
