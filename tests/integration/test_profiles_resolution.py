"""Integration tests: profiles resolution from the installed package configuration.

These tests verify that TaskMajorConfig.load() correctly resolves the
profiles_dir when using the shipped config/config.yaml, which specifies
a package-relative path like "taskmajor/profiles".

This replicates the real failure scenario: after `pip install taskmajor`, the
packaged config.yaml is loaded and profiles_dir must resolve to an absolute path
inside the installed package, not a relative path from the container CWD.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from taskmajor.domains.taskwarrior.config import TaskMajorConfig

# Path to the shipped config.yaml bundled in the package
_PACKAGED_CONFIG = Path(__file__).parent.parent.parent / "taskmajor" / "config" / "config.yaml"


@pytest.mark.integration
def test_packaged_config_yaml_profiles_dir_is_absolute() -> None:
    """Loading the shipped config/config.yaml yields an absolute profiles_dir."""
    assert _PACKAGED_CONFIG.exists(), f"Packaged config.yaml not found at {_PACKAGED_CONFIG}"

    cfg = TaskMajorConfig.load(path=str(_PACKAGED_CONFIG))

    resolved = Path(cfg.profiles_dir)
    assert resolved.is_absolute(), (
        f"profiles_dir should be absolute after load(), got: {resolved!r}.\n"
        "This replicates the container bug where profiles_dir remained relative."
    )


@pytest.mark.integration
def test_packaged_config_yaml_profiles_dir_exists() -> None:
    """The resolved profiles_dir from the shipped config.yaml points to an existing directory."""
    cfg = TaskMajorConfig.load(path=str(_PACKAGED_CONFIG))

    resolved = Path(cfg.profiles_dir)
    assert resolved.is_dir(), (
        f"profiles_dir resolved to non-existing directory: {resolved!r}.\n"
        "Built-in profiles must be present after package install."
    )


@pytest.mark.integration
def test_productivity_profile_found_via_packaged_config() -> None:
    """The 'productivity' built-in profile is discoverable when using the shipped config.yaml."""
    cfg = TaskMajorConfig.load(path=str(_PACKAGED_CONFIG))

    productivity = Path(cfg.profiles_dir) / "productivity"
    assert productivity.is_dir(), (
        f"Profile 'productivity' not found at {productivity}.\n"
        f"profiles_dir resolved to: {cfg.profiles_dir}"
    )


@pytest.mark.integration
def test_relative_profiles_dir_in_yaml_resolves_inside_package(tmp_path: Path) -> None:
    """When any config.yaml specifies profiles_dir: 'taskmajor/profiles', it resolves to
    the installed package directory, not relative to the container CWD."""
    cfg_yaml = tmp_path / "config.yaml"
    cfg_yaml.write_text(yaml.safe_dump({"profiles_dir": "taskmajor/profiles"}), encoding="utf-8")

    cfg = TaskMajorConfig.load(path=str(cfg_yaml))
    resolved = Path(cfg.profiles_dir)

    assert resolved.is_absolute(), f"Expected absolute path, got: {resolved!r}"
    assert resolved.is_dir(), f"Expected existing profiles dir, got: {resolved!r}"
    assert (resolved / "productivity").is_dir(), (
        f"Profile 'productivity' not found at {resolved / 'productivity'}"
    )
    # Must not be relative to tmp_path (simulates container CWD)
    assert not str(resolved).startswith(str(tmp_path)), (
        f"profiles_dir was resolved relative to the YAML file's directory ({tmp_path}), "
        f"but should be resolved relative to the installed package.\nGot: {resolved}"
    )
