"""Tests for the Todo CLI application."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "todo_app"))

from todo_manager import TodoManager
from storage import JsonStorage


def test_add_list_done_and_delete(tmp_path: Path) -> None:
    """Todo items should be addable, listable, completable, and deletable."""
    storage_path = tmp_path / "todos.json"
    storage = JsonStorage(storage_path)
    manager = TodoManager(storage)

    added = manager.add("Buy milk")
    assert added["id"] == 1
    assert added["text"] == "Buy milk"
    assert added["done"] is False

    items = manager.list()
    assert items == [{"id": 1, "text": "Buy milk", "done": False}]

    completed = manager.done(1)
    assert completed["done"] is True

    deleted = manager.delete(1)
    assert deleted["id"] == 1
    assert manager.list() == []


def test_storage_handles_empty_json_file(tmp_path: Path) -> None:
    """An empty storage file should be treated like an empty todo list."""
    storage_path = tmp_path / "todos.json"
    storage_path.write_text("", encoding="utf-8")

    manager = TodoManager(JsonStorage(storage_path))

    assert manager.list() == []


def test_persists_todos_to_json_file(tmp_path: Path) -> None:
    """Todo items should be saved and restored from a JSON file."""
    storage_path = tmp_path / "todos.json"
    manager = TodoManager(JsonStorage(storage_path))

    manager.add("Read a book")

    raw = json.loads(storage_path.read_text(encoding="utf-8"))
    assert raw == [{"id": 1, "text": "Read a book", "done": False}]

    reloaded = TodoManager(JsonStorage(storage_path))
    assert reloaded.list() == [{"id": 1, "text": "Read a book", "done": False}]
