# Sync Workflow

**CRITICAL: Never auto-sync, and never retry a failed sync silently.** Use this 5-step protocol every time.

1. Call `sync_status` to confirm sync is configured, note `last_sync`, and surface any prior error.
2. Review likely changes since `last_sync`: local edits to tasks you touched, plus any known remote activity. If exact push/pull diffs are unavailable, say so.
3. Summarize what will probably be pushed and pulled.
4. Ask explicitly: **“OK to sync?”**
5. Only after confirmation, call `sync` and report success or the exact error.

If `sync_status` shows repeated failures, stop and explain before doing anything else.

Example summary:
- “Last sync was yesterday at 18:40. I changed 3 Inbox items and completed 1 Work task locally. I cannot verify remote deltas from here. OK to sync?”

After sync:
- Success → report the result clearly.
- Failure → report the error and wait for direction.

See tool: `sync_status`
