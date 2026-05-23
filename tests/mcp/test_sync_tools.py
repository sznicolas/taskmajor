"""Tests for sync_tools MCP registration."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from taskmajor.mcp.tools.sync_tools import register_sync_tools


def make_mcp():
    """Return a MagicMock that accepts @mcp.tool decorator calls."""
    mcp = MagicMock()
    mcp.tool = lambda fn: fn  # @mcp.tool → identity decorator
    return mcp


def make_engine(health=None):
    engine = MagicMock()
    engine.health = health or {
        "mode": "manual",
        "running": True,
        "interval_seconds": None,
        "last_sync": None,
        "consecutive_failures": 0,
        "last_error": None,
        "sync_configured": True,
    }
    return engine


# ---------------------------------------------------------------------------
# Registration gating
# ---------------------------------------------------------------------------


def test_all_tools_registered_with_no_whitelist():
    """Without whitelist all three tools are registered."""
    registered = []
    mcp = MagicMock()
    mcp.tool = lambda fn: registered.append(fn.__name__) or fn
    engine = make_engine()

    register_sync_tools(mcp, engine, whitelist=None)

    assert set(registered) == {"sync", "force_sync", "sync_status"}


def test_whitelist_limits_registration():
    registered = []
    mcp = MagicMock()
    mcp.tool = lambda fn: registered.append(fn.__name__) or fn
    engine = make_engine()

    register_sync_tools(mcp, engine, whitelist={"sync"})

    assert registered == ["sync"]


def test_empty_whitelist_registers_nothing():
    registered = []
    mcp = MagicMock()
    mcp.tool = lambda fn: registered.append(fn.__name__) or fn
    engine = make_engine()

    register_sync_tools(mcp, engine, whitelist=set())

    assert registered == []


# ---------------------------------------------------------------------------
# sync / force_sync tool behaviour
# ---------------------------------------------------------------------------


def test_sync_calls_force_sync_on_engine():
    mcp = make_mcp()
    engine = make_engine()

    register_sync_tools(mcp, engine, whitelist=None)

    # Manually trigger the closure by calling the inner function via the module
    # We need to retrieve the registered function; use a capture approach.
    captured = {}
    cap_mcp = MagicMock()
    cap_mcp.tool = lambda fn: captured.__setitem__(fn.__name__, fn) or fn
    register_sync_tools(cap_mcp, engine, whitelist=None)

    result = captured["sync"]()

    engine.force_sync.assert_called_once()
    assert result["success"] is True


def test_sync_returns_error_on_exception():
    captured = {}
    mcp = MagicMock()
    mcp.tool = lambda fn: captured.__setitem__(fn.__name__, fn) or fn
    engine = make_engine()
    engine.force_sync.side_effect = RuntimeError("network failure")

    register_sync_tools(mcp, engine, whitelist=None)

    result = captured["sync"]()

    assert result["success"] is False
    assert "network failure" in result["error"]


def test_force_sync_shares_run_sync_logic():
    """force_sync and sync should behave identically."""
    captured = {}
    mcp = MagicMock()
    mcp.tool = lambda fn: captured.__setitem__(fn.__name__, fn) or fn
    engine = make_engine()

    register_sync_tools(mcp, engine, whitelist=None)

    r_sync = captured["sync"]()
    r_force = captured["force_sync"]()

    assert r_sync["success"] is True
    assert r_force["success"] is True
    assert engine.force_sync.call_count == 2


# ---------------------------------------------------------------------------
# sync_status tool behaviour
# ---------------------------------------------------------------------------


def test_sync_status_returns_engine_health():
    captured = {}
    mcp = MagicMock()
    mcp.tool = lambda fn: captured.__setitem__(fn.__name__, fn) or fn
    health = {"mode": "periodic", "running": True, "sync_configured": True}
    engine = make_engine(health=health)

    register_sync_tools(mcp, engine, whitelist=None)

    result = captured["sync_status"]()

    assert result is health
