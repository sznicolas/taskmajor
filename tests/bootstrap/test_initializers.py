"""Tests for bootstrap/initializers.py — telemetry, proxy, sync engine creation."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from taskmajor.bootstrap.initializers import (
    create_sync_engine,
    create_taskwarrior_proxy,
    setup_telemetry,
)
from taskmajor.domains.taskwarrior.config import SyncConfig, TaskMajorConfig
from taskmajor.utils.taskwarrior_proxy import TaskWarriorProxy


# ---------------------------------------------------------------------------
# setup_telemetry
# ---------------------------------------------------------------------------


class TestSetupTelemetry:
    def test_calls_configure_telemetry(self):
        cfg = TaskMajorConfig()
        mcp = MagicMock()

        with (
            patch("taskmajor.bootstrap.initializers.configure_telemetry") as mock_tel,
            patch("taskmajor.bootstrap.initializers.HTTPXClientInstrumentor"),
            patch("taskmajor.bootstrap.initializers.patch_mcp_instrumentation"),
        ):
            setup_telemetry(cfg, mcp)

        mock_tel.assert_called_once()

    def test_instruments_mcp(self):
        cfg = TaskMajorConfig()
        mcp = MagicMock()

        with (
            patch("taskmajor.bootstrap.initializers.configure_telemetry"),
            patch("taskmajor.bootstrap.initializers.HTTPXClientInstrumentor"),
            patch("taskmajor.bootstrap.initializers.patch_mcp_instrumentation") as mock_patch,
        ):
            setup_telemetry(cfg, mcp)

        mock_patch.assert_called_once_with(mcp)

    def test_uses_server_name_as_service_name_fallback(self):
        cfg = TaskMajorConfig()
        cfg.otel_service_name = None
        cfg.server_name = "MyServer"
        mcp = MagicMock()

        with (
            patch("taskmajor.bootstrap.initializers.configure_telemetry") as mock_tel,
            patch("taskmajor.bootstrap.initializers.HTTPXClientInstrumentor"),
            patch("taskmajor.bootstrap.initializers.patch_mcp_instrumentation"),
        ):
            setup_telemetry(cfg, mcp)

        assert mock_tel.call_args.kwargs["service_name"] == "MyServer"

    def test_otel_service_name_overrides_server_name(self):
        cfg = TaskMajorConfig()
        cfg.otel_service_name = "custom-service"
        cfg.server_name = "DefaultName"
        mcp = MagicMock()

        with (
            patch("taskmajor.bootstrap.initializers.configure_telemetry") as mock_tel,
            patch("taskmajor.bootstrap.initializers.HTTPXClientInstrumentor"),
            patch("taskmajor.bootstrap.initializers.patch_mcp_instrumentation"),
        ):
            setup_telemetry(cfg, mcp)

        assert mock_tel.call_args.kwargs["service_name"] == "custom-service"


# ---------------------------------------------------------------------------
# create_taskwarrior_proxy
# ---------------------------------------------------------------------------


class TestCreateTaskwarriorProxy:
    def test_returns_proxy_instance(self):
        cfg = TaskMajorConfig()
        proxy = create_taskwarrior_proxy(cfg)
        assert isinstance(proxy, TaskWarriorProxy)

    def test_proxy_factory_uses_cfg_taskrc_and_taskdata(self):
        cfg = TaskMajorConfig()
        cfg.taskrc = "/tmp/test_taskrc"
        cfg.taskdata = "/tmp/test_taskdata"

        proxy = create_taskwarrior_proxy(cfg)

        # The factory is a closure — verify it captures the correct values
        # by inspecting the closure cells without calling it (avoids TaskWarrior init)
        factory = proxy._factory
        closure_vals = {c.cell_contents for c in factory.__closure__}
        assert "/tmp/test_taskrc" in closure_vals
        assert "/tmp/test_taskdata" in closure_vals


# ---------------------------------------------------------------------------
# create_sync_engine
# ---------------------------------------------------------------------------


class TestCreateSyncEngine:
    def _make_proxy(self):
        return MagicMock()

    def test_returns_none_when_not_configured(self):
        proxy = self._make_proxy()
        sync_cfg = SyncConfig()  # no backend → not configured
        assert not sync_cfg.is_configured

        engine = create_sync_engine(proxy, sync_cfg)

        assert engine is None

    def test_returns_engine_when_local_configured(self):
        from taskmajor.domains.sync.sync_engine import SyncEngine

        proxy = self._make_proxy()
        sync_cfg = SyncConfig.model_validate({"local": {"server_dir": "/tmp/sync"}})

        with patch.object(SyncEngine, "start"):
            engine = create_sync_engine(proxy, sync_cfg)

        assert engine is not None
        assert isinstance(engine, SyncEngine)

    def test_engine_is_started(self):
        from taskmajor.domains.sync.sync_engine import SyncEngine

        proxy = self._make_proxy()
        sync_cfg = SyncConfig.model_validate({"local": {"server_dir": "/tmp/sync"}})

        with patch.object(SyncEngine, "start") as mock_start:
            create_sync_engine(proxy, sync_cfg)

        mock_start.assert_called_once()

    def test_engine_not_started_when_not_configured(self):
        from taskmajor.domains.sync.sync_engine import SyncEngine

        proxy = self._make_proxy()
        sync_cfg = SyncConfig()

        with patch.object(SyncEngine, "start") as mock_start:
            create_sync_engine(proxy, sync_cfg)

        mock_start.assert_not_called()
