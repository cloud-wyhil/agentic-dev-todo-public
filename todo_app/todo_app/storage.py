"""Persistence helpers for the Todo CLI application."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JsonStorage:
    """Read and write todo data to a JSON file."""

    def __init__(self, path: str | Path = "todos.json") -> None:
        """Initialize storage with a filesystem path."""
        self.path = Path(path)

    def load(self) -> list[dict[str, Any]]:
        """Load todo items from disk.

        Returns an empty list when the file does not exist.
        """
        if not self.path.exists():
            return []

        if self.path.stat().st_size == 0:
            return []

        with self.path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("todos.json must contain a JSON list")

        return data

    def save(self, todos: list[dict[str, Any]]) -> None:
        """Write todo items to disk in JSON format."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as file:
            json.dump(todos, file, ensure_ascii=False, indent=2)
            file.write("\n")
