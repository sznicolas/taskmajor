"""Tests for UndoStack."""

from taskmajor.domains.tasks.undo_stack import UndoStack


def test_push_returns_sequential_numbers():
    stack = UndoStack()
    n1 = stack.push("uuid-1", "Task A", "done")
    n2 = stack.push("uuid-2", "Task B", "deleted")
    assert n1 == 1
    assert n2 == 2


def test_get_by_number_returns_correct_entry():
    stack = UndoStack()
    stack.push("uuid-1", "Task A", "done")
    stack.push("uuid-2", "Task B", "deleted")
    entry = stack.get_by_number(1)
    assert entry is not None
    assert entry.uuid == "uuid-1"
    assert entry.description == "Task A"
    assert entry.action == "done"


def test_get_by_number_returns_none_for_missing():
    stack = UndoStack()
    stack.push("uuid-1", "Task A", "done")
    assert stack.get_by_number(99) is None


def test_get_recent_returns_reversed_list():
    stack = UndoStack()
    stack.push("uuid-1", "Task A", "done")
    stack.push("uuid-2", "Task B", "deleted")
    recent = stack.get_recent()
    assert len(recent) == 2
    assert recent[0]["n"] == 2
    assert recent[1]["n"] == 1


def test_get_recent_includes_all_fields():
    stack = UndoStack()
    stack.push("uuid-x", "My Task", "done")
    recent = stack.get_recent()
    assert recent[0] == {"n": 1, "uuid": "uuid-x", "description": "My Task", "action": "done"}


def test_max_size_evicts_oldest():
    stack = UndoStack(max_size=3)
    for i in range(5):
        stack.push(f"uuid-{i}", f"Task {i}", "done")
    recent = stack.get_recent()
    assert len(recent) == 3
    numbers = [r["n"] for r in recent]
    assert 1 not in numbers
    assert 2 not in numbers
    assert 5 in numbers


def test_clear_removes_all_entries():
    stack = UndoStack()
    stack.push("uuid-1", "Task A", "done")
    stack.push("uuid-2", "Task B", "deleted")
    stack.clear()
    assert stack.get_recent() == []
    assert stack.get_by_number(1) is None


def test_counter_continues_after_clear():
    stack = UndoStack()
    stack.push("uuid-1", "Task A", "done")
    stack.clear()
    n = stack.push("uuid-2", "Task B", "done")
    assert n == 2
