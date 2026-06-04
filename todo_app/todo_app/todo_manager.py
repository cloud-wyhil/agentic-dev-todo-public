"""Business logic for managing todos."""

from __future__ import annotations

from typing import Any

try:
    from .storage import JsonStorage
except ImportError:  # pragma: no cover - fallback for direct script execution
    from storage import JsonStorage


class TodoManager:
    """Manage todo items and synchronize them with storage."""

    def __init__(self, storage: JsonStorage | None = None) -> None:
        """Create a manager backed by the given storage."""
        self.storage = storage or JsonStorage()
        self._todos: list[dict[str, Any]] = self.storage.load()
        self._normalize()

    def _normalize(self) -> None:
        """Ensure loaded todos have the expected shape and ordering."""
        normalized: list[dict[str, Any]] = []
        for item in self._todos:
            normalized.append(
                {
                    "id": int(item["id"]),
                    "text": str(item["text"]),
                    "done": bool(item.get("done", False)),
                }
            )
        self._todos = sorted(normalized, key=lambda item: item["id"])
        self._save()

    def _save(self) -> None:
        """Persist the current todo list."""
        self.storage.save(self._todos)

    def _find_index(self, todo_id: int) -> int:
        """Return the index for a todo id or raise ValueError."""
        for index, item in enumerate(self._todos):
            if item["id"] == todo_id:
                return index
        raise ValueError(f"Todo {todo_id} not found")

    def add(self, text: str) -> dict[str, Any]:
        """Add a new todo item and return it."""
        cleaned = text.strip()
        if not cleaned:
            raise ValueError("Todo text cannot be empty")

        next_id = self._todos[-1]["id"] + 1 if self._todos else 1
        todo = {"id": next_id, "text": cleaned, "done": False}
        self._todos.append(todo)
        self._save()
        return todo

    def list(self) -> list[dict[str, Any]]:
        """Return all todo items sorted by id."""
        return [item.copy() for item in self._todos]

    def done(self, todo_id: int) -> dict[str, Any]:
        """Mark a todo item as done and return it."""
        index = self._find_index(todo_id)
        self._todos[index]["done"] = True
        self._save()
        return self._todos[index].copy()

    def delete(self, todo_id: int) -> dict[str, Any]:
        """Delete a todo item and return it."""
        index = self._find_index(todo_id)
        removed = self._todos.pop(index)
        self._save()
        return removed
