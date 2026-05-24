import importlib
import shutil
from pathlib import Path

import yaml

from taskmajor.domains.taskwarrior.config import TaskMajorConfig


def _project_root() -> Path:
    # Import the module object explicitly to avoid package attribute collisions
    mod = importlib.import_module("taskmajor.domains.taskwarrior.config")
    return Path(mod.__file__).parent.parent.parent.resolve()


def test_extra_profiles_dir_relative_resolves_and_exists(tmp_path):
    project_root = _project_root()
    target = project_root / "profiles_extra"
    try:
        target.mkdir(parents=True, exist_ok=True)
        cfg_yaml = {"extra_profiles_dir": "taskmajor/profiles_extra"}
        p = tmp_path / "config.yaml"
        p.write_text(yaml.safe_dump(cfg_yaml), encoding="utf-8")

        cfg = TaskMajorConfig.load(path=str(p))
        assert Path(cfg.extra_profiles_dir).is_absolute()
        assert Path(cfg.extra_profiles_dir) == target.resolve()
        assert Path(cfg.extra_profiles_dir).is_dir()
    finally:
        # cleanup
        if target.exists():
            shutil.rmtree(target)


def test_taskdata_relative_resolves_and_exists(tmp_path):
    project_root = _project_root()
    target = project_root / "taskdata_test"
    try:
        target.mkdir(parents=True, exist_ok=True)
        cfg_yaml = {"taskdata": "taskmajor/taskdata_test"}
        p = tmp_path / "config.yaml"
        p.write_text(yaml.safe_dump(cfg_yaml), encoding="utf-8")

        cfg = TaskMajorConfig.load(path=str(p))
        assert Path(cfg.taskdata).is_absolute()
        assert Path(cfg.taskdata) == target.resolve()
        assert Path(cfg.taskdata).is_dir()
    finally:
        if target.exists():
            shutil.rmtree(target)
