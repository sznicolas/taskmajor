"""TaskWarrior initialization helpers."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from taskwarrior.dto.context_dto import ContextDTO
from taskwarrior.dto.uda_dto import UdaConfig

log = logging.getLogger(__name__)

__all__ = [
    "init_taskwarrior",
    "_ensure_paths",
    "_run_sync",
    "_configure_udas",
    "_configure_contexts",
]


def init_taskwarrior(config) -> None:
    """Initialize the TaskWarrior environment. Idempotent and blocking.

    Ensures required filesystem paths exist. TaskWarrior instantiation and
    sync are handled by the proxy and bootstrap layer respectively.
    """
    _ensure_paths(config)
    log.info("TaskWarrior initialization complete")


def _ensure_paths(config) -> None:
    """Create the taskrc file and data directory if they do not yet exist."""
    if config.taskrc:
        taskrc = Path(config.taskrc).expanduser()
        taskrc.parent.mkdir(parents=True, exist_ok=True)
        taskrc.touch(exist_ok=True)
        log.debug("taskrc path ready: %s", taskrc)

    if config.taskdata:
        data_dir = Path(config.taskdata).expanduser()
        data_dir.mkdir(parents=True, exist_ok=True)
        log.debug("task data dir ready: %s", data_dir)

    if getattr(config, "agent_errors_path", None):
        agent_errors = Path(config.agent_errors_path).expanduser()
        agent_errors.parent.mkdir(parents=True, exist_ok=True)
        log.debug("agent_errors path ready: %s", agent_errors)


def _configure_udas(svc: Any, udas=None) -> None:
    """Apply UDAs from provided presets data by building UdaConfig DTOs."""
    if not udas:
        return

    for uda in udas:
        try:
            uda_config = UdaConfig(**uda)
            svc.add_uda(uda_config)
        except (TypeError, ValueError):
            log.exception("Failed to configure UDA %s", uda.get("name"))


def _configure_contexts(svc: Any, contexts=None) -> None:
    """Apply context definitions from provided presets data."""
    if not contexts:
        return

    for ctx in contexts:
        try:
            context_dto = ContextDTO(**ctx)
            svc.define_context(context_dto)
        except (TypeError, ValueError):
            log.exception("Failed to define context %s", ctx.get("name"))


def _run_sync(svc: Any, cfg) -> None:
    """Run TaskWarrior sync and handle failures according to cfg.sync_fail_fatal."""
    try:
        ok, msg = svc.run_sync()
    except Exception as exc:  # pragma: no cover - defensive
        ok = False
        msg = str(exc)

    if ok:
        return

    if getattr(cfg, "sync_fail_fatal", False):
        raise RuntimeError(msg)

    log.warning("TaskWarrior sync failed: %s", msg)
