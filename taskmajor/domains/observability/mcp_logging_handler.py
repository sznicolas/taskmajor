"""Python logging → MCP protocol bridge.

Forwards Python log records to the connected MCP client via
``Context.log()`` (MCP ``notifications/message``).  When no MCP context
is active (e.g. outside a tool/resource handler) the record is silently
dropped — the stderr handler configured by ``configure_telemetry`` still
captures it.

Typical use::

    import logging
    from taskmajor.domains.observability.mcp_logging_handler import MCPLoggingHandler

    logging.getLogger().addHandler(MCPLoggingHandler())
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mcp.types import LoggingLevel

# Mapping from Python log levels to MCP LoggingLevel literals.
_LEVEL_MAP: dict[int, LoggingLevel] = {
    logging.DEBUG: "debug",
    logging.INFO: "info",
    logging.WARNING: "warning",
    logging.ERROR: "error",
    logging.CRITICAL: "critical",
}

_DEFAULT_MCP_LEVEL: LoggingLevel = "info"


def _to_mcp_level(levelno: int) -> LoggingLevel:
    """Map a Python logging level integer to its closest MCP LoggingLevel."""
    if levelno <= logging.DEBUG:
        return "debug"
    if levelno <= logging.INFO:
        return "info"
    if levelno <= logging.WARNING:
        return "warning"
    if levelno <= logging.ERROR:
        return "error"
    return "critical"


class MCPLoggingHandler(logging.Handler):
    """Route Python log records to the active MCP client via the protocol.

    Each record becomes a ``notifications/message`` sent through the current
    FastMCP session.  Records are silently dropped when no MCP context is
    active — the stderr console handler still receives them.
    """

    def emit(self, record: logging.LogRecord) -> None:
        # Avoid infinite recursion: fastmcp internals also use logging.
        if record.name.startswith("fastmcp") or record.name.startswith("mcp"):
            return

        try:
            from fastmcp.server.context import _current_context

            ctx = _current_context.get(None)
        except Exception:
            return

        if ctx is None:
            return

        message = self.format(record)
        level = _to_mcp_level(record.levelno)
        logger_name = record.name

        import asyncio

        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            return

        # Fire-and-forget: we don't want log emission to block tool execution.
        loop.create_task(ctx.log(message=message, level=level, logger_name=logger_name))
