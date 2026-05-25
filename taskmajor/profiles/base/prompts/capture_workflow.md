# Capture Workflow

Use this workflow for task lifecycle decisions.

## Capture
1. Call `add_task` as soon as the user describes work.
2. Always send fields inside `task_input`.
3. If project is unclear, use `project: "Inbox"`.
4. If a date is needed, call `resolve_date` first.

## Inspect
- Call `get_task` before changing, completing, or deleting a task when details are unclear.
- Check current tags, annotations, dependencies, and UDAs before editing.

## Execute
- Use `next_task` to pick one actionable item when the user wants a recommendation.
- Use `start_task` only for the single task being worked now.
- Use `stop_task` when pausing or switching work.

## Finish vs delete
- Use `done_task` for completed work.
- Use `delete_task` only for mistaken captures, duplicates, or abandoned noise.
- Never delete a task just because it was completed.
