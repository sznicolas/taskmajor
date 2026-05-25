from __future__ import annotations

import asyncio
from unittest.mock import MagicMock

from fastmcp import FastMCP

from taskmajor.domains.profiles import ProfileManager
from taskmajor.domains.taskwarrior import TaskMajorConfig
from taskmajor.mcp.tools.date_tools import register_date_tools
from taskmajor.mcp.tools.diagnostic_tools import register_diagnostic_tools
from taskmajor.mcp.tools.sync_tools import register_sync_tools
from taskmajor.mcp.tools.task_tools import register_task_tools

TOOL_EXPECTATIONS = {
    "add_task": ("capture_workflow", "[ALWAYS]"),
    "get_task": ("capture_workflow", None),
    "query_tasks": ("organization_guide", None),
    "update_task": ("organization_guide", "[ALWAYS]"),
    "delete_task": ("capture_workflow", "[CRITICAL]"),
    "done_task": ("capture_workflow", None),
    "get_stats": ("review_workflow", None),
    "next_task": ("capture_workflow", None),
    "start_task": ("capture_workflow", None),
    "stop_task": ("capture_workflow", None),
    "resolve_date": ("date_syntax", "[ALWAYS]"),
    "validate_date": ("date_syntax", "[ALWAYS]"),
    "get_projects": ("organization_guide", "[ALWAYS]"),
    "get_tags": ("context_tags", "[ALWAYS]"),
    "report_error": ("error_reporting", "[ALWAYS]"),
    "sync": ("sync_workflow", "[CRITICAL]"),
    "sync_status": ("sync_workflow", "[ALWAYS]"),
    "get_udas": ("energy_uda", None),
}


def _tool_map() -> dict[str, object]:
    mcp = FastMCP("test")
    service = MagicMock()
    service.taskwarrior_client = MagicMock()
    sync_engine = MagicMock()
    sync_engine.health = {}

    register_task_tools(mcp, service)
    register_date_tools(mcp, service.taskwarrior_client)
    register_sync_tools(mcp, sync_engine)
    register_diagnostic_tools(mcp, MagicMock())

    return {tool.name: tool for tool in asyncio.run(mcp.list_tools())}


def test_descriptions_are_short_and_prompt_aware():
    tools = _tool_map()

    for name, (prompt_name, flag) in TOOL_EXPECTATIONS.items():
        description = tools[name].description.replace("\n", " ").strip()
        assert len(description) <= 150, f"{name} description too long: {len(description)}"
        assert prompt_name in description, f"{name} missing prompt reference"
        if flag:
            assert flag in description, f"{name} missing safety flag {flag}"


def test_builtin_profiles_expose_referenced_prompts():
    expected = {
        "base": {"capture_workflow"},
        "standard": {
            "capture_workflow",
            "organization_guide",
            "date_syntax",
            "context_tags",
            "review_workflow",
            "sync_workflow",
            "error_reporting",
            "energy_uda",
        },
        "productivity": {"daily_review", "weekly_review"},
    }

    for profile, prompts in expected.items():
        manager = ProfileManager(TaskMajorConfig(profile=profile))
        manager.load_all()
        loaded = set(manager.get_prompt_loader().list_prompts())
        assert prompts.issubset(loaded), f"{profile} missing prompts: {sorted(prompts - loaded)}"
