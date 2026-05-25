# Sync Workflow

Sync is manual and visible.

## Hard rules
1. Call `sync_status` before any sync attempt.
2. Summarize what changed.
3. Get user confirmation.
4. Call `sync` exactly once after confirmation.
5. Report success or failure clearly.

## Never do this
- Do not auto-call `sync` after task changes.
- Do not retry silently on failure.
- Do not hide sync errors.
