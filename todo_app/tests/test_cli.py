"""Integration tests for the Todo CLI application."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLI_ENTRYPOINT = PROJECT_ROOT / "todo_app" / "main.py"


def run_cli(*args: str, storage: Path) -> subprocess.CompletedProcess[str]:
    """Run the Todo CLI as a subprocess and return the completed process."""
    command = [sys.executable, str(CLI_ENTRYPOINT), "--storage", str(storage), *args]
    return subprocess.run(command, capture_output=True, text=True)


def test_cli_roundtrip_add_list_done_delete(tmp_path: Path) -> None:
    """The CLI should support add, list, done, and delete end to end."""
    storage = tmp_path / "todos.json"

    result = run_cli("add", "Buy milk", storage=storage)
    assert result.returncode == 0
    assert result.stdout.strip() == "Added todo 1: Buy milk"

    result = run_cli("list", storage=storage)
    assert result.returncode == 0
    assert result.stdout.strip() == "1. [ ] Buy milk"

    result = run_cli("done", "1", storage=storage)
    assert result.returncode == 0
    assert result.stdout.strip() == "Marked todo 1 as done: Buy milk"

    result = run_cli("list", storage=storage)
    assert result.returncode == 0
    assert result.stdout.strip() == "1. [x] Buy milk"

    result = run_cli("delete", "1", storage=storage)
    assert result.returncode == 0
    assert result.stdout.strip() == "Deleted todo 1: Buy milk"

    result = run_cli("list", storage=storage)
    assert result.returncode == 0
    assert result.stdout.strip() == "No todos found."


def test_cli_rejects_empty_todo_text(tmp_path: Path) -> None:
    """The CLI should reject empty todo text with a parser error."""
    storage = tmp_path / "todos.json"

    result = run_cli("add", "   ", storage=storage)

    assert result.returncode == 2
    assert "Todo text cannot be empty" in result.stderr


def test_cli_rejects_missing_todo_id(tmp_path: Path) -> None:
    """The CLI should report when a todo id does not exist."""
    storage = tmp_path / "todos.json"

    result = run_cli("done", "99", storage=storage)

    assert result.returncode == 2
    assert "Todo 99 not found" in result.stderr
