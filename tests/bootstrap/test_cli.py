"""Tests for bootstrap/cli.py — argument parsing and sync CLI overrides."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from taskmajor.bootstrap.cli import (
    _build_server_parser,
    merge_sync_cli_overrides,
    parse_profile_args,
    parse_server_args,
    verbosity_to_log_level,
)
from taskmajor.domains.taskwarrior.config import LocalSyncConfig, RemoteSyncConfig, SyncConfig


def _ns(**kwargs):
    import argparse

    defaults = {
        "sync_enabled": None,
        "sync_mode": None,
        "sync_interval": None,
        "sync_local_dir": None,
        "sync_remote_origin": None,
        "sync_remote_client_id": None,
    }
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


# ---------------------------------------------------------------------------
# _build_server_parser
# ---------------------------------------------------------------------------


class TestBuildServerParser:
    def test_parser_recognises_taskrc(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--taskrc", "/tmp/taskrc"])
        parser = _build_server_parser()
        args, _ = parser.parse_known_args()
        assert args.taskrc == "/tmp/taskrc"

    def test_parser_recognises_transport(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--transport", "stdio"])
        parser = _build_server_parser()
        args, _ = parser.parse_known_args()
        assert args.transport == "stdio"

    def test_no_sync_sets_sync_enabled_false(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--no-sync"])
        parser = _build_server_parser()
        args, _ = parser.parse_known_args()
        assert args.sync_enabled is False

    def test_sync_enabled_sets_sync_enabled_true(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--sync-enabled"])
        parser = _build_server_parser()
        args, _ = parser.parse_known_args()
        assert args.sync_enabled is True

    def test_sync_and_no_sync_are_mutually_exclusive(self, monkeypatch, capsys):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--sync-enabled", "--no-sync"])
        parser = _build_server_parser()
        with pytest.raises(SystemExit):
            parser.parse_known_args()

    def test_no_secret_flag_present(self):
        """--sync-remote-secret must NOT be offered (security: no secrets on CLI)."""
        parser = _build_server_parser()
        option_strings = [
            opt for action in parser._actions for opt in action.option_strings
        ]
        assert "--sync-remote-secret" not in option_strings

    def test_port_short_form(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--port", "9000"])
        args, _ = _build_server_parser().parse_known_args()
        assert args.server_port == 9000

    def test_port_long_legacy_form(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--server-port", "9001"])
        args, _ = _build_server_parser().parse_known_args()
        assert args.server_port == 9001

    def test_host_short_form(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "-H", "0.0.0.0"])
        args, _ = _build_server_parser().parse_known_args()
        assert args.server_host == "0.0.0.0"

    def test_host_long_alias(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--host", "0.0.0.0"])
        args, _ = _build_server_parser().parse_known_args()
        assert args.server_host == "0.0.0.0"

    def test_host_long_legacy_form(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--server-host", "127.0.0.1"])
        args, _ = _build_server_parser().parse_known_args()
        assert args.server_host == "127.0.0.1"

    def test_config_long_form(self, monkeypatch, tmp_path):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--config", str(tmp_path)])
        args, _ = _build_server_parser().parse_known_args()
        assert args.config == str(tmp_path)

    def test_config_short_form(self, monkeypatch, tmp_path):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "-c", str(tmp_path)])
        args, _ = _build_server_parser().parse_known_args()
        assert args.config == str(tmp_path)

    def test_profiles_dir_long_form(self, monkeypatch, tmp_path):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--profiles-dir", str(tmp_path)])
        args, _ = _build_server_parser().parse_known_args()
        assert args.profiles_dir == str(tmp_path)

    def test_profiles_dir_short_form(self, monkeypatch, tmp_path):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "-D", str(tmp_path)])
        args, _ = _build_server_parser().parse_known_args()
        assert args.profiles_dir == str(tmp_path)


# ---------------------------------------------------------------------------
# parse_server_args
# ---------------------------------------------------------------------------


class TestParseServerArgs:
    def test_defaults_when_no_args(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor"])
        args = parse_server_args()
        assert args.taskrc is None
        assert args.transport is None
        assert args.sync_enabled is None
        assert args.verbosity == 0

    def test_unknown_args_are_ignored(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--totally-unknown", "value"])
        args = parse_server_args()  # must not raise
        assert args.taskrc is None

    def test_single_v_flag(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "-v"])
        args = parse_server_args()
        assert args.verbosity == 1

    def test_double_v_flag(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "-vv"])
        args = parse_server_args()
        assert args.verbosity == 2

    def test_triple_v_flag(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "-vvv"])
        args = parse_server_args()
        assert args.verbosity == 3


# ---------------------------------------------------------------------------
# verbosity_to_log_level
# ---------------------------------------------------------------------------


class TestVerbosityToLogLevel:
    def test_zero_returns_none(self):
        assert verbosity_to_log_level(0) is None

    def test_one_returns_info(self):
        assert verbosity_to_log_level(1) == "INFO"

    def test_two_returns_debug(self):
        assert verbosity_to_log_level(2) == "DEBUG"

    def test_three_returns_notset(self):
        assert verbosity_to_log_level(3) == "NOTSET"

    def test_above_max_clamped(self):
        assert verbosity_to_log_level(99) == "NOTSET"


# ---------------------------------------------------------------------------
# parse_profile_args
# ---------------------------------------------------------------------------


class TestParseProfileArgs:
    def test_defaults_when_no_args(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor"])
        args = parse_profile_args()
        assert args.profile is None
        assert args.no_profiles is False
        assert args.transport is None
        assert args.config is None
        assert args.profiles_dir is None

    def test_profile_flag(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--profile", "productivity"])
        args = parse_profile_args()
        assert args.profile == "productivity"

    def test_no_profiles_flag(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--no-profiles"])
        args = parse_profile_args()
        assert args.no_profiles is True

    def test_transport_flag(self, monkeypatch):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--transport", "sse"])
        args = parse_profile_args()
        assert args.transport == "sse"

    def test_config_long_flag(self, monkeypatch, tmp_path):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--config", str(tmp_path)])
        args = parse_profile_args()
        assert args.config == str(tmp_path)

    def test_config_short_flag(self, monkeypatch, tmp_path):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "-c", str(tmp_path)])
        args = parse_profile_args()
        assert args.config == str(tmp_path)

    def test_profiles_dir_long_flag(self, monkeypatch, tmp_path):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "--profiles-dir", str(tmp_path)])
        args = parse_profile_args()
        assert args.profiles_dir == str(tmp_path)

    def test_profiles_dir_short_flag(self, monkeypatch, tmp_path):
        monkeypatch.setattr(sys, "argv", ["taskmajor", "-D", str(tmp_path)])
        args = parse_profile_args()
        assert args.profiles_dir == str(tmp_path)


# ---------------------------------------------------------------------------
# merge_sync_cli_overrides
# ---------------------------------------------------------------------------


class TestMergeSyncCliOverrides:
    def test_no_args_is_noop(self):
        cfg = SyncConfig.model_validate({"local": {"server_dir": "/tmp/sync"}})
        result = merge_sync_cli_overrides(cfg, _ns())
        assert result.local.server_dir == "/tmp/sync"

    def test_mode_override(self):
        cfg = SyncConfig()
        result = merge_sync_cli_overrides(cfg, _ns(sync_mode="periodic"))
        assert result.mode == "periodic"

    def test_interval_override(self):
        cfg = SyncConfig()
        result = merge_sync_cli_overrides(cfg, _ns(sync_interval=60))
        assert result.interval_seconds == 60

    def test_local_dir_sets_local_backend(self, tmp_path: Path):
        cfg = SyncConfig()
        result = merge_sync_cli_overrides(cfg, _ns(sync_local_dir=str(tmp_path)))
        assert isinstance(result.local, LocalSyncConfig)
        assert result.local.server_dir == str(tmp_path)
        assert result.is_configured is True

    def test_remote_origin_sets_remote_backend(self):
        cfg = SyncConfig()
        result = merge_sync_cli_overrides(cfg, _ns(sync_remote_origin="https://sync.example.com"))
        assert isinstance(result.remote, RemoteSyncConfig)
        assert result.remote.origin == "https://sync.example.com"
        assert result.is_configured is True

    def test_no_sync_clears_all_backends(self):
        cfg = SyncConfig.model_validate({"local": {"server_dir": "/tmp/sync"}})
        result = merge_sync_cli_overrides(cfg, _ns(sync_enabled=False))
        assert result.local is None
        assert result.remote is None
        assert result.is_configured is False

    def test_returns_new_instance_not_mutating_original(self):
        cfg = SyncConfig.model_validate({"local": {"server_dir": "/tmp/sync"}})
        result = merge_sync_cli_overrides(cfg, _ns(sync_mode="periodic"))
        assert result is not cfg


# ---------------------------------------------------------------------------
# Backward-compat: merge_sync_cli_overrides importable from core too
# ---------------------------------------------------------------------------


class TestBackwardCompatCoreImports:
    def test_merge_sync_cli_overrides_importable_from_core(self):
        from taskmajor.bootstrap.core import merge_sync_cli_overrides as fn

        assert callable(fn)

    def test_resolve_sync_config_alias_importable_from_core(self):
        from taskmajor.bootstrap.core import resolve_sync_config

        assert callable(resolve_sync_config)

    def test_parse_profile_args_importable_from_core(self):
        from taskmajor.bootstrap.core import parse_profile_args as fn

        assert callable(fn)
