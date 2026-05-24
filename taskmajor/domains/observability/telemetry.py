"""OpenTelemetry helpers shared between TaskMajor components."""

from __future__ import annotations

import json
import logging
import sys
from collections.abc import Mapping

try:
    from opentelemetry import metrics, trace
    from opentelemetry.sdk._logs import LoggerProvider, LoggingHandler
    from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor

    try:
        from opentelemetry import logs as _otel_logs  # type: ignore[attr-defined]
    except ImportError:
        from opentelemetry import _logs as _otel_logs  # type: ignore[import]

    _OTEL_AVAILABLE = True
except ImportError:
    _OTEL_AVAILABLE = False

__all__ = ["configure_telemetry"]

_configured = False

log = logging.getLogger(__name__)


def _build_console_formatter(log_format: str) -> logging.Formatter:
    """Return a log formatter appropriate for the chosen format."""
    if log_format == "json":
        return _JsonFormatter()
    return logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")


class _JsonFormatter(logging.Formatter):
    """Minimal JSON log formatter using stdlib only."""

    def format(self, record: logging.LogRecord) -> str:
        data: dict[str, object] = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "name": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            data["exc_info"] = self.formatException(record.exc_info)
        if getattr(record, "trace_id", None):
            data["trace_id"] = record.trace_id  # type: ignore[attr-defined]
        if getattr(record, "span_id", None):
            data["span_id"] = record.span_id  # type: ignore[attr-defined]
        return json.dumps(data, default=str)


class _SpanContextFilter(logging.Filter):
    """Inject the current OTel trace_id and span_id into every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        if not _OTEL_AVAILABLE:
            record.trace_id = None  # type: ignore[attr-defined]
            record.span_id = None  # type: ignore[attr-defined]
            return True

        from opentelemetry import trace as _trace

        span = _trace.get_current_span()
        ctx = span.get_span_context()
        if ctx.is_valid:
            record.trace_id = format(ctx.trace_id, "032x")  # type: ignore[attr-defined]
            record.span_id = format(ctx.span_id, "016x")  # type: ignore[attr-defined]
        else:
            record.trace_id = None  # type: ignore[attr-defined]
            record.span_id = None  # type: ignore[attr-defined]
        return True


def configure_telemetry(
    service_name: str,
    *,
    log_level: int = logging.DEBUG,
    log_format: str = "text",
    otel_enabled: bool = True,
    traces_endpoint: str | None = None,
    metrics_endpoint: str | None = None,
    logs_endpoint: str | None = None,
    resource_attributes: Mapping[str, str] | None = None,
) -> None:
    """
    Configure logging and OpenTelemetry providers for traces, metrics, and logs.

    Args:
        service_name: The name reported as ``service.name``.
        log_level: Python logging level for the console handler.
        log_format: ``"text"`` for human-readable output, ``"json"`` for structured JSON.
        otel_enabled: When ``False``, OTLP exporters are skipped (console logging still works).
            When ``True`` but the ``telemetry`` extra is not installed, a warning is emitted
            and telemetry is silently disabled.
        traces_endpoint: OTLP endpoint used for traces export.
        metrics_endpoint: OTLP endpoint used for metrics export.
        logs_endpoint: OTLP endpoint used for log export.
        resource_attributes: Additional resource attributes attached to all signals.
    """
    global _configured
    if _configured:
        return

    # --- Console handler (always active, no OTel dependency) ---
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(_build_console_formatter(log_format))
    console_handler.addFilter(_SpanContextFilter())
    root_logger.addHandler(console_handler)

    if otel_enabled and not _OTEL_AVAILABLE:
        log.warning(
            "OpenTelemetry requested (otel_enabled=True) but the 'telemetry' extra is not "
            "installed. Tracing, metrics and log export are disabled. "
            "Install with: pip install taskmajor[telemetry]"
        )
        _configured = True
        return

    if not otel_enabled or not _OTEL_AVAILABLE:
        _configured = True
        return

    # --- OpenTelemetry providers (only reached when otel_enabled + _OTEL_AVAILABLE) ---
    resource = Resource.create(
        {
            "service.name": service_name,
            **(resource_attributes or {}),
        }
    )

    # Traces
    tracer_provider = TracerProvider(resource=resource)
    if traces_endpoint:
        tracer_provider.add_span_processor(
            BatchSpanProcessor(_build_span_exporter(traces_endpoint))
        )
    trace.set_tracer_provider(tracer_provider)

    # Metrics
    if metrics_endpoint:
        metric_reader = PeriodicExportingMetricReader(_build_metric_exporter(metrics_endpoint))
        meter_provider = MeterProvider(resource=resource, metric_readers=[metric_reader])
    else:
        meter_provider = MeterProvider(resource=resource)
    metrics.set_meter_provider(meter_provider)

    # Logs — bridge OTel LoggerProvider to Python logging
    logger_provider = LoggerProvider(resource=resource)
    if logs_endpoint:
        logger_provider.add_log_record_processor(
            BatchLogRecordProcessor(_build_log_exporter(logs_endpoint))
        )
    _otel_logs.set_logger_provider(logger_provider)
    otel_handler = LoggingHandler(level=logging.NOTSET, logger_provider=logger_provider)
    root_logger.addHandler(otel_handler)

    _configured = True


# --- Exporter factories (isolated for future OTLP/HTTP support) ---


def _build_span_exporter(endpoint: str):
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

    return OTLPSpanExporter(endpoint=endpoint)


def _build_metric_exporter(endpoint: str):
    from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter

    return OTLPMetricExporter(endpoint=endpoint)


def _build_log_exporter(endpoint: str):
    from opentelemetry.exporter.otlp.proto.grpc._log_exporter import OTLPLogExporter

    return OTLPLogExporter(endpoint=endpoint)
