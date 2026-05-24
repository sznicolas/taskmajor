## Synchronisation

Sync is **manual**: no automatic synchronization occurs during a session.

### When to sync

- After a meaningful batch of changes (several tasks created, updated, or completed), not after every individual operation.
- When the user explicitly asks to push or pull changes.
- Before ending a session if changes were made and a sync backend is configured.

### Workflow

1. Use `sync_status` to check whether sync is configured and when the last sync occurred.
2. Summarize the changes made during the session to the user.
3. Ask for confirmation before triggering sync.
4. Call `sync` only after confirmation.
5. Report success or failure clearly. On failure, do not retry silently — inform the user with the error message.

### What not to do

- Do not call `sync` automatically after every task operation.
- Do not sync without informing the user what will be pushed.
- Do not ignore sync errors.
