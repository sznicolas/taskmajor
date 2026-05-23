"""CLI argument parsing for the TaskMajor server.

All argparse concerns live here so that bootstrap/core.py focuses purely on
server construction and orchestration.
"""

from __future__ import annotations

import argparse
from copy import deepcopy

from taskmajor.domains.taskwarrior.config import SyncConfig


def _build_server_parser() -> argparse.ArgumentParser:
    """Build the full argument parser for the TaskMajor server."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--taskrc", help="TaskWarrior config file path")
    parser.add_argument("--taskdata", help="TaskWarrior data directory path")
    parser.add_argument("--server-port", type=int, help="Server port number")
    parser.add_argument("--server-host", help="Server host address")
    parser.add_argument("--log-level", help="Log level")
    parser.add_argument("--profile", help="Profile name to use")
    parser.add_argument("--transport", help="MCP transport (stdio, streamable-http, sse)")
    parser.add_argument("--no-profiles", action="store_true", help="Disable profile loading")

    sync_group = parser.add_mutually_exclusive_group()
    sync_group.add_argument(
        "--sync-enabled",
        dest="sync_enabled",
        action="store_true",
        default=None,
        help="Enable TaskWarrior sync (overrides config.yaml)",
    )
    sync_group.add_argument(
        "--no-sync",
        dest="sync_enabled",
        action="store_false",
        help="Disable TaskWarrior sync (overrides config.yaml)",
    )
    parser.add_argument(
        "--sync-mode",
        choices=["periodic", "manual"],
        default=None,
        help="Sync mode: periodic (timer) or manual (force_sync tool only)",
    )
    parser.add_argument(
        "--sync-interval",
        type=int,
        default=None,
        metavar="SECONDS",
        help="Periodic sync interval in seconds (default: 300)",
    )
    parser.add_argument(
        "--sync-local-dir",
        default=None,
        metavar="PATH",
        help="Local sync server directory. Enables local sync.",
    )
    parser.add_argument(
        "--sync-remote-origin",
        default=None,
        metavar="URL",
        help="Remote sync server URL. Enables remote sync.",
    )
    parser.add_argument(
        "--sync-remote-client-id",
        default=None,
        metavar="UUID",
        help="Client UUID for remote sync server.",
    )
    # Note: --sync-remote-secret is intentionally omitted — passing secrets on the
    # command line exposes them in process listings (ps aux) and shell history.
    # Set encryption_secret in config.yaml instead.
    return parser


def parse_server_args() -> argparse.Namespace:
    """Parse server CLI arguments, ignoring unknown flags."""
    args, _ = _build_server_parser().parse_known_args()
    return args


def parse_profile_args() -> argparse.Namespace:
    """Quick parse for profile/transport flags only (used by profile resolution)."""
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--profile", dest="profile", default=None)
    parser.add_argument("--no-profiles", action="store_true", default=False)
    parser.add_argument(
        "--transport",
        dest="transport",
        default=None,
        help="MCP transport (stdio, streamable-http, sse)",
    )
    return parser.parse_known_args()[0]


def merge_sync_cli_overrides(sync_cfg: SyncConfig, args: argparse.Namespace) -> SyncConfig:
    """Merge CLI sync flags onto the parsed SyncConfig (CLI takes precedence over config.yaml).

    - --sync-local-dir injects/overrides ``local``.
    - --sync-remote-origin injects/overrides ``remote`` (client_id may also be set).
    - --no-sync clears backends (disables sync).

    Args:
        sync_cfg: Parsed SyncConfig model from TaskMajorConfig.
        args:     Parsed argparse.Namespace from parse_server_args().

    Returns:
        A new SyncConfig instance with CLI overrides applied.
    """
    data = deepcopy(sync_cfg.model_dump())

    if getattr(args, "sync_mode", None) is not None:
        data["mode"] = args.sync_mode
    if getattr(args, "sync_interval", None) is not None:
        data["interval_seconds"] = args.sync_interval

    if getattr(args, "sync_local_dir", None) is not None:
        data["local"] = {"server_dir": args.sync_local_dir}

    if getattr(args, "sync_remote_origin", None) is not None:
        remote = data.get("remote") or {}
        remote["origin"] = args.sync_remote_origin
        if getattr(args, "sync_remote_client_id", None) is not None:
            remote["client_id"] = args.sync_remote_client_id
        data["remote"] = remote

    if getattr(args, "sync_enabled", None) is False:
        data["local"] = None
        data["remote"] = None

    return SyncConfig.model_validate(data)
