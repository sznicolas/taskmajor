from pathlib import Path

import yaml

from taskmajor.domains.taskwarrior.config import TaskMajorConfig


def test_profiles_dir_relative_resolves_to_project_root(tmp_path):
    """If config.yaml specifies a package-relative path like 'taskmajor/profiles',
    TaskMajorConfig.load(path=...) should resolve it to an absolute path under the package project_root."""
    cfg_yaml = {"profiles_dir": "taskmajor/profiles"}
    p = tmp_path / "config.yaml"
    p.write_text(yaml.safe_dump(cfg_yaml), encoding="utf-8")

    cfg = TaskMajorConfig.load(path=str(p))

    assert Path(cfg.profiles_dir).is_absolute()
    assert Path(cfg.profiles_dir).name == "profiles"
    assert Path(cfg.profiles_dir).is_dir()
