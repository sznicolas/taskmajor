"""Tests for MCPLoggingHandler and telemetry stderr fix."""

from __future__ import annotations

import asyncio
import logging
import sys
from unittest.mock import AsyncMock, MagicMock, patch


# ---------------------------------------------------------------------------
# telemetry.py — console handler must use sys.stderr
# ---------------------------------------------------------------------------


class TestTelemetryConsoleHandler:
    def test_console_handler_uses_stderr_not_stdout(self):
        """configure_telemetry must attach a StreamHandler on sys.stderr."""
        import importlib

        # Reload module with _configured reset so configure_telemetry runs fresh.
        import taskmajor.domains.observability.telemetry as tel_module

        original = tel_module._configured
        tel_module._configured = False
        try:
            root = logging.getLogger()
            # Remove any pre-existing handlers to avoid double-counting.
            pre_handlers = list(root.handlers)
            for h in pre_handlers:
                root.removeHandler(h)

            tel_module.configure_telemetry(
                "test-service", log_level=logging.WARNING, otel_enabled=False
            )

            stream_handlers = [
                h
                for h in root.handlers
                if isinstance(h, logging.StreamHandler)
                and not isinstance(h, logging.FileHandler)
            ]
            assert stream_handlers, "No StreamHandler registered on root logger"
            for h in stream_handlers:
                assert h.stream is not sys.stdout, (
                    "A StreamHandler is writing to sys.stdout — this corrupts stdio transport!"
                )
        finally:
            # Restore state for other tests.
            tel_module._configured = original
            for h in list(root.handlers):
                root.removeHandler(h)
            for h in pre_handlers:
                root.addHandler(h)


# ---------------------------------------------------------------------------
# MCPLoggingHandler — core behaviour
# ---------------------------------------------------------------------------


class TestMCPLoggingHandlerNoContext:
    """Handler must be silent when no MCP context is active."""

    def test_emit_no_context_does_not_raise(self):
        from taskmajor.domains.observability.mcp_logging_handler import MCPLoggingHandler

        handler = MCPLoggingHandler()
        record = logging.LogRecord(
            name="test", level=logging.INFO, pathname="", lineno=0,
            msg="hello", args=(), exc_info=None,
        )
        # Should complete silently without any exception.
        handler.emit(record)

    def test_emit_no_context_does_not_schedule_task(self):
        """No asyncio task should be created when there is no active context."""
        from taskmajor.domains.observability.mcp_logging_handler import MCPLoggingHandler

        handler = MCPLoggingHandler()
        record = logging.LogRecord(
            name="myapp", level=logging.WARNING, pathname="", lineno=0,
            msg="warn", args=(), exc_info=None,
        )
        with patch("asyncio.get_running_loop") as mock_loop:
            # Simulate no running loop (common outside async context).
            mock_loop.side_effect = RuntimeError("no running loop")
            handler.emit(record)
            # Should not raise, task creation never reached.


class TestMCPLoggingHandlerWithContext:
    """Handler must forward records to ctx.log() when an MCP context exists."""

    def test_emit_with_context_schedules_log(self):
        from taskmajor.domains.observability.mcp_logging_handler import MCPLoggingHandler

        handler = MCPLoggingHandler()
        record = logging.LogRecord(
            name="myapp.service", level=logging.ERROR, pathname="", lineno=0,
            msg="something failed", args=(), exc_info=None,
        )

        mock_ctx = MagicMock()
        mock_ctx.log = AsyncMock()
        mock_loop = MagicMock()
        captured_tasks: list = []

        def _capture(coro):
            captured_tasks.append(coro)
            # Close the coroutine immediately to prevent "never awaited" ResourceWarning.
            if hasattr(coro, "close"):
                coro.close()

        mock_loop.create_task.side_effect = _capture

        with (
            patch(
                "fastmcp.server.context._current_context"
            ) as mock_cv,
            patch("asyncio.get_running_loop", return_value=mock_loop),
        ):
            mock_cv.get.return_value = mock_ctx
            handler.emit(record)

        assert len(captured_tasks) == 1, "Expected exactly one task scheduled"

    def test_emit_fastmcp_records_are_skipped(self):
        """Records from fastmcp/mcp internals must NOT be forwarded (infinite loop guard)."""
        from taskmajor.domains.observability.mcp_logging_handler import MCPLoggingHandler

        handler = MCPLoggingHandler()
        for logger_name in ("fastmcp.server", "mcp.session"):
            record = logging.LogRecord(
                name=logger_name, level=logging.DEBUG, pathname="", lineno=0,
                msg="internal", args=(), exc_info=None,
            )
            mock_loop = MagicMock()
            with patch("asyncio.get_running_loop", return_value=mock_loop):
                handler.emit(record)
            mock_loop.create_task.assert_not_called()


# ---------------------------------------------------------------------------
# _to_mcp_level — level mapping
# ---------------------------------------------------------------------------


class TestToMcpLevel:
    def test_level_mappings(self):
        from taskmajor.domains.observability.mcp_logging_handler import _to_mcp_level

        assert _to_mcp_level(logging.DEBUG) == "debug"
        assert _to_mcp_level(logging.INFO) == "info"
        assert _to_mcp_level(logging.WARNING) == "warning"
        assert _to_mcp_level(logging.ERROR) == "error"
        assert _to_mcp_level(logging.CRITICAL) == "critical"
        assert _to_mcp_level(5) == "debug"    # below DEBUG → debug
        assert _to_mcp_level(45) == "critical"  # between ERROR and CRITICAL → critical
