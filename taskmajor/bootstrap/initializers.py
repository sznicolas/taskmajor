"""Isolated initialization steps for the TaskMajor server.

Each function creates exactly one resource and has no side-effects beyond that
resource. Callers (create_mcp) are responsible for atexit registration and
orchestration ordering.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

try:
    from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

    _HTTPX_INSTRUMENTATION_AVAILABLE = True
except ImportError:
    _HTTPX_INSTRUMENTATION_AVAILABLE = False

from taskwarrior import TaskWarrior

from taskmajor.domains.observability import configure_telemetry, patch_mcp_instrumentation
from taskmajor.domains.observability.mcp_logging_handler import MCPLoggingHandler
from taskmajor.domains.taskwarrior.config import SyncConfig
from taskmajor.utils.taskwarrior_proxy import TaskWarriorProxy

if TYPE_CHECKING:
    from fastmcp import FastMCP

    from taskmajor.domains.sync.sync_engine import SyncEngine
    from taskmajor.domains.taskwarrior import TaskMajorConfig

log = logging.getLogger(__name__)


def setup_telemetry(cfg: TaskMajorConfig, mcp: FastMCP) -> None:
    """Configure OpenTelemetry and instrument the MCP instance."""
    configure_telemetry(
        service_name=cfg.otel_service_name or cfg.server_name,
        log_level=getattr(logging, cfg.log_level.upper()),
        log_format=cfg.log_format,
        otel_enabled=cfg.otel_enabled,
        traces_endpoint=cfg.otel_traces_endpoint or cfg.otel_exporter_endpoint,
        metrics_endpoint=cfg.otel_metrics_endpoint or cfg.otel_exporter_endpoint,
        logs_endpoint=cfg.otel_logs_endpoint or cfg.otel_exporter_endpoint,
        resource_attributes={"fastmcp.server.name": cfg.server_name},
    )
    if _HTTPX_INSTRUMENTATION_AVAILABLE:
        HTTPXClientInstrumentor().instrument()
    patch_mcp_instrumentation(mcp)

    # Forward Python log records to the MCP client via protocol notifications.
    # The handler is a no-op outside an active tool/resource context.
    logging.getLogger().addHandler(MCPLoggingHandler())

    if cfg.taskdata:
        log.info(
            "Using TaskWarrior configuration: taskrc=%s, taskdata=%s", cfg.taskrc, cfg.taskdata
        )
    else:
        log.info("Using TaskWarrior configuration: taskrc=%s, taskdata=<isolated>", cfg.taskrc)
    log.info("TaskMajor config file: %s", getattr(cfg, "config_file", "<none>"))


def create_taskwarrior_proxy(cfg: TaskMajorConfig) -> TaskWarriorProxy:
    """Create and return a thread-safe TaskWarriorProxy for the given config."""
    taskrc = cfg.taskrc
    taskdata = cfg.taskdata
    return TaskWarriorProxy(
        factory=lambda: TaskWarrior(taskrc_file=taskrc, data_location=taskdata)
    )


def create_sync_engine(tw_proxy: TaskWarriorProxy, sync_cfg: SyncConfig) -> SyncEngine | None:
    """Create and start a SyncEngine if sync is configured, otherwise return None."""
    if not sync_cfg.is_configured:
        log.info("[SyncEngine] Not starting: no sync backend configured (local/remote absent)")
        return None

    from taskmajor.domains.sync.sync_engine import SyncEngine

    engine = SyncEngine(tw_proxy, sync_cfg)
    engine.start()
    log.info(
        "[SyncEngine] Initialized (mode=%s, interval=%ds, on_exit=%s)",
        sync_cfg.mode,
        sync_cfg.interval_seconds,
        sync_cfg.on_exit,
    )
    return engine
