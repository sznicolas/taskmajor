"""Regression tests for project metadata consistency.

Ensures that requires-python in pyproject.toml, the README badge, and the CI
matrix stay aligned. These tests catch the class of bug where the minimum Python
version is declared in one place and silently contradicted in another.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).parent.parent


def _read(path: str) -> str:
    return (PROJECT_ROOT / path).read_text(encoding="utf-8")


def _requires_python_min() -> tuple[int, int]:
    """Parse the minimum Python version from pyproject.toml requires-python."""
    content = _read("pyproject.toml")
    match = re.search(r'requires-python\s*=\s*">=(\d+)\.(\d+)', content)
    assert match, "Could not find requires-python in pyproject.toml"
    return int(match.group(1)), int(match.group(2))


# ---------------------------------------------------------------------------
# README
# ---------------------------------------------------------------------------


class TestReadmeVersionConsistency:
    def test_badge_matches_pyproject_minimum(self):
        major, minor = _requires_python_min()
        expected = f"{major}.{minor}"
        readme = _read("README.md")
        assert expected in readme, (
            f"README must reference Python {expected}+ to match pyproject.toml requires-python. "
            f"Found no mention of '{expected}' in README.md."
        )

    def test_no_higher_version_claimed_in_badge(self):
        """Ensure README badge does not claim a higher minimum than pyproject."""
        major, minor = _requires_python_min()
        readme = _read("README.md")
        # Look for badge patterns like "3.12+" that would be higher than minimum
        badge_matches = re.findall(r"python-(\d+)\.(\d+)[^-]*-blue", readme)
        for bmaj, bmin in badge_matches:
            assert (int(bmaj), int(bmin)) <= (major + 1, 99), "Unexpected badge format"
            assert (int(bmaj), int(bmin)) >= (major, minor), (
                f"README badge claims Python {bmaj}.{bmin}+ which is higher than "
                f"pyproject.toml minimum {major}.{minor}"
            )


# ---------------------------------------------------------------------------
# CI matrix
# ---------------------------------------------------------------------------


class TestCIMatrixConsistency:
    def test_ci_matrix_does_not_test_below_minimum(self):
        major, minor = _requires_python_min()
        ci = _read(".github/workflows/ci.yml")
        tested = re.findall(r'"(\d+)\.(\d+)"', ci)
        below = [
            f"{v[0]}.{v[1]}"
            for v in tested
            if (int(v[0]), int(v[1])) < (major, minor)
        ]
        assert not below, (
            f"CI matrix tests Python version(s) {below} which are below "
            f"the requires-python minimum {major}.{minor} in pyproject.toml."
        )

    def test_ci_matrix_includes_minimum_version(self):
        major, minor = _requires_python_min()
        ci = _read(".github/workflows/ci.yml")
        tested = [(int(v[0]), int(v[1])) for v in re.findall(r'"(\d+)\.(\d+)"', ci)]
        assert (major, minor) in tested, (
            f"CI matrix should test the minimum supported Python {major}.{minor} "
            f"declared in pyproject.toml."
        )


# ---------------------------------------------------------------------------
# Runtime
# ---------------------------------------------------------------------------


class TestRuntimeVersionCompatibility:
    def test_current_python_meets_minimum(self):
        major, minor = _requires_python_min()
        current = sys.version_info[:2]
        assert current >= (major, minor), (
            f"Current Python {current[0]}.{current[1]} is below "
            f"the project minimum {major}.{minor}."
        )
