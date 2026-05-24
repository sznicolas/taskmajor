"""
TaskMajor Server - A FastMCP server for task management using pytaskwarrior
"""

from __future__ import annotations

import asyncio
import logging

from taskmajor.domains.taskwarrior import config as _task_config

from .core import main


def cli() -> None:
    """Synchronous entrypoint for the ``taskmajor`` console script."""
    # Set early log level so configure_telemetry() inherits it;
    # do NOT add a handler here — telemetry.py adds the stderr handler.
    logging.getLogger().setLevel(logging.INFO)
    asyncio.run(main())


if __name__ == "__main__":
    cli()
