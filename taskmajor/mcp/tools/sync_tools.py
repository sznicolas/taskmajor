"""Sync MCP tools — sync, force_sync, and sync_status.

Registered only when a SyncEngine is active (i.e., when a sync backend is configured).
"""

from __future__ import annotations

from typing import Any

from fastmcp import FastMCP

from taskmajor.domains.sync.sync_engine import SyncEngine
from taskmajor.mcp.errors import INTERNAL_ERROR, fail, ok


def register_sync_tools(
    mcp: FastMCP,
    sync_engine: SyncEngine,
    whitelist: set[str] | None = None,
) -> None:
    """Register sync-related MCP tools.

    Args:
        mcp:         FastMCP instance to register tools on.
        sync_engine: Running SyncEngine instance (must not be None).
        whitelist:   If provided, only tools whose names are in this set are
                     registered. Pass None to register all (used in tests).
    """

    def _allowed(name: str) -> bool:
        return whitelist is None or name in whitelist

    def _run_sync() -> dict[str, Any]:
        try:
            sync_engine.force_sync()
            return ok("Sync completed successfully.")
        except Exception as exc:
            return fail(str(exc), INTERNAL_ERROR)

    if _allowed("sync"):

        @mcp.tool
        def sync() -> dict[str, Any]:
            """
            [CRITICAL][MANUAL ONLY] Sync only after user confirmation; never auto-call.
            Prompt: sync_workflow.
            """
            return _run_sync()

    if _allowed("force_sync"):

        @mcp.tool
        def force_sync() -> dict[str, Any]:
            """
            [CRITICAL][MANUAL ONLY] Alias of sync; use only after user confirmation.
            Prompt: sync_workflow.
            """
            return _run_sync()

    if _allowed("sync_status"):

        @mcp.tool
        def sync_status() -> dict[str, Any]:
            """
            [ALWAYS] Check sync health and configuration before any manual sync.
            Prompt: sync_workflow.
            """
            return sync_engine.health
