"""
Task-related MCP tools.
"""

from __future__ import annotations

from typing import Any

from fastmcp import FastMCP
from taskwarrior import TaskInputDTO

from taskmajor.domains.tasks import TaskQueryFilters, TaskService
from taskmajor.mcp.errors import INTERNAL_ERROR, INVALID_INPUT, TASK_NOT_FOUND, fail, ok


def register_task_tools(
    mcp: FastMCP,
    task_service: TaskService,
    whitelist: set[str] | None = None,
) -> None:
    """Register task management MCP tools.

    Args:
        whitelist: If provided, only tools whose names appear in this set are registered.
                   Pass None to register all tools (used in tests).
    """

    def _allowed(name: str) -> bool:
        return whitelist is None or name in whitelist

    if _allowed("query_tasks"):

        @mcp.tool
        def query_tasks(
            filters: TaskQueryFilters | None = None,
            sort: list[str] | None = None,
            limit: int = 50,
            offset: int = 0,
        ) -> dict[str, Any]:
            """
            Search tasks by project, priority, status, due date, or tags; prefer +@ tags over native contexts.
            Prompts: organization_guide, context_tags.
            """
            try:
                return ok(task_service.query_tasks(filters=filters, sort=sort, limit=limit, offset=offset))
            except ValueError as e:
                return fail(str(e), INVALID_INPUT)
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("get_stats"):

        @mcp.tool
        def get_stats(filters: TaskQueryFilters | None = None) -> dict[str, Any]:
            """
            Summarize counts by status, project, and priority for dashboards or reviews.
            Prompt: review_workflow.
            """
            try:
                return ok(task_service.get_stats(filters=filters))
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("next_task"):

        @mcp.tool
        def next_task(filters: TaskQueryFilters | None = None) -> dict[str, Any]:
            """
            Pick the next actionable task from pending work; filter when needed.
            Prompt: capture_workflow.
            """
            try:
                return ok(task_service.next_task(filters=filters))
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("get_task"):

        @mcp.tool
        def get_task(task_id: str) -> dict[str, Any]:
            """
            Fetch one task with full details before edit, done, or delete.
            Prompt: capture_workflow.
            """
            try:
                task = task_service.taskwarrior_client.get_task(task_id)
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)
            if not task:
                return fail(f"Task {task_id} not found", TASK_NOT_FOUND)

            serialized = task_service.serialize_task(task)
            return ok(serialized)

    if _allowed("done_task"):

        @mcp.tool
        def done_task(task_id: str) -> dict[str, Any]:
            """
            Mark finished work done; use delete_task only for mistakes or duplicates.
            Prompt: capture_workflow.
            """
            try:
                if task_service.complete_task(task_id):
                    return ok(f"Task {task_id} marked as completed successfully.")
                return fail(f"Task {task_id} not found", TASK_NOT_FOUND)
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("add_task"):

        @mcp.tool
        def add_task(task_input: TaskInputDTO) -> dict[str, Any]:
            """
            [ALWAYS] Create via task_input; use Inbox if unsure and resolve dates first.
            Prompt: capture_workflow.
            """
            try:
                created_task = task_service.add_task(task_input)
                return ok(task_service.serialize_task(created_task))
            except ValueError as e:
                return fail(str(e), INVALID_INPUT)
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("update_task"):

        @mcp.tool
        def update_task(task_id: str, task_input: TaskInputDTO) -> dict[str, Any]:
            """
            [ALWAYS] Update via task_input; change at least one field and resolve dates first.
            Prompt: organization_guide.
            """
            try:
                updated_task = task_service.update_task(task_id, task_input)
                return ok(task_service.serialize_task(updated_task))
            except ValueError as e:
                return fail(str(e), INVALID_INPUT)
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("delete_task"):

        @mcp.tool
        def delete_task(task_id: str) -> dict[str, Any]:
            """
            [CRITICAL] Soft-delete only mistakes or duplicates, not completed work.
            Prompt: capture_workflow.
            """
            try:
                if task_service.delete_task(task_id):
                    return ok(f"Task {task_id} marked as deleted successfully.")
                return fail(f"Task {task_id} not found", TASK_NOT_FOUND)
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("start_task"):

        @mcp.tool
        def start_task(task_id: str) -> dict[str, Any]:
            """
            Start the one task you are actively doing; stop it when switching.
            Prompt: capture_workflow.
            """
            try:
                if task_service.start_task(task_id):
                    return ok(f"Task {task_id} started successfully.")
                return fail(f"Task {task_id} not found", TASK_NOT_FOUND)
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("stop_task"):

        @mcp.tool
        def stop_task(task_id: str) -> dict[str, Any]:
            """
            Stop the active task when pausing or switching work.
            Prompt: capture_workflow.
            """
            try:
                if task_service.stop_task(task_id):
                    return ok(f"Task {task_id} stopped successfully.")
                return fail(f"Task {task_id} not found", TASK_NOT_FOUND)
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("get_projects"):

        @mcp.tool
        def get_projects() -> dict[str, Any]:
            """
            [ALWAYS] List projects before inventing a new name.
            Prompt: organization_guide.
            """
            try:
                return ok(task_service.get_projects())
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("get_tags"):

        @mcp.tool
        def get_tags() -> dict[str, Any]:
            """
            [ALWAYS] List tags before inventing one; +@ tags are contexts.
            Prompt: context_tags.
            """
            try:
                return ok(task_service.get_tags())
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)

    if _allowed("get_udas"):

        @mcp.tool
        def get_udas() -> dict[str, Any]:
            """
            List UDAs before setting custom fields; check whether energy exists.
            Prompt: energy_uda.
            """
            try:
                return ok(task_service.get_udas())
            except Exception as e:
                return fail(str(e), INTERNAL_ERROR)
