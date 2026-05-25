"""
Date-related MCP tools: resolve and validate TaskWarrior date expressions.
"""

from __future__ import annotations

from typing import Any

from fastmcp import FastMCP
from taskwarrior import TaskWarrior

from taskmajor.mcp.errors import INTERNAL_ERROR, INVALID_INPUT, fail, ok

# Expressions that are valid but task_calc returns a normalized duration
# rather than an absolute ISO datetime.
_ISO_DURATION_PREFIX = ("P", "PT")

# Known broken minute-stacking patterns
_BROKEN_MINUTE_PATTERN = (
    "+h",  # catches today+9h30m style
)


def _is_iso_duration(expr: str) -> bool:
    return any(expr.lstrip().upper().startswith(p) for p in _ISO_DURATION_PREFIX)


def _has_broken_minutes(expr: str) -> bool:
    """Detect today+9h30m style which is broken in TaskWarrior."""
    import re

    return bool(re.search(r"\+\d+h\d+m", expr))


def register_date_tools(
    mcp: FastMCP,
    taskwarrior_client: TaskWarrior,
    whitelist: set[str] | None = None,
) -> None:
    """Register date utility tools.

    Args:
        whitelist: If provided, only tools whose names appear in this set are registered.
                   Pass None to register all tools (used in tests).
    """

    def _allowed(name: str) -> bool:
        return whitelist is None or name in whitelist

    if _allowed("resolve_date"):

        @mcp.tool
        def resolve_date(expression: str) -> dict[str, Any]:
            """
            [ALWAYS] Resolve any add/update date before saving; catches risky syntax.
            Prompt: date_syntax.
            """
            warning = None

            if _has_broken_minutes(expression):
                warning = (
                    f"'{expression}' uses broken minute syntax (+Xh YYm). "
                    "Use total minutes instead: e.g. 'today+570min' or 'today+9.5h'."
                )

            if _is_iso_duration(expression):
                warning = (
                    f"'{expression}' is an ISO duration — task_calc normalizes it "
                    "but does not resolve it to an absolute date. "
                    "It is valid as a due/scheduled/wait field value."
                )
                try:
                    normalized = taskwarrior_client.task_calc(expression)
                except Exception as e:
                    return fail(str(e), INVALID_INPUT)
                return ok({"expression": expression, "resolved": normalized, "warning": warning})

            try:
                resolved = taskwarrior_client.task_calc(expression)
            except Exception as e:
                return fail(str(e), INVALID_INPUT)

            date_part, _, time_part = resolved.partition("T")
            result_data: dict = {
                "expression": expression,
                "resolved": resolved,
                "date": date_part,
                "time": time_part or None,
            }
            if warning:
                result_data["warning"] = warning
            return ok(result_data)

    if _allowed("validate_date"):

        @mcp.tool
        def validate_date(expression: str) -> dict[str, Any]:
            """
            [ALWAYS] Validate user-supplied dates before add/update.
            Prompt: date_syntax.
            """
            warning = None

            if _has_broken_minutes(expression):
                warning = (
                    f"'{expression}' matches the broken '+Xh YYm' pattern. "
                    "TaskWarrior may accept it but produce wrong results. "
                    "Use 'today+570min' or 'today+9.5h' for 9h30."
                )

            try:
                valid = taskwarrior_client.date_validator(expression)
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)
            result_data: dict = {"expression": expression, "valid": valid}
            if warning:
                result_data["warning"] = warning
            return ok(result_data)
