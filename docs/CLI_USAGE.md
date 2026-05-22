Testing the `taskmajor` CLI

Prerequisites: activate the project's virtualenv or install the package in editable mode.

1) Run without installing (fast iteration)

  python -m taskmajor.bootstrap.server --no-sync

2) Install in editable mode and test the entrypoint

  python -m pip install -e .
  taskmajor --help
  taskmajor --no-sync

3) Verify creation of a local sync directory

  taskmajor --sync-local-dir ~/.task_mcp/sync_server --no-sync
  ls -ld ~/.task_mcp/sync_server

4) Use a temporary taskrc/taskdata

  taskmajor --taskrc /tmp/tmptaskrc --taskdata /tmp/taskdata --no-sync

Notes:
- Do not pass secrets on the command line (--sync-remote-secret is not supported).
- To call the MCP tools (sync, sync_status), start the server then use the appropriate transport (stdio/http).
