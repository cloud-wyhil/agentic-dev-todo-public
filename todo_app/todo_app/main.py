"""Command-line interface for the Todo application."""

from __future__ import annotations

import argparse
from pathlib import Path

try:
    from .storage import JsonStorage
    from .todo_manager import TodoManager
except ImportError:  # pragma: no cover - fallback for direct script execution
    from storage import JsonStorage
    from todo_manager import TodoManager


def build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    parser = argparse.ArgumentParser(description="Simple Todo CLI")
    parser.add_argument(
        "--storage",
        default="todos.json",
        help="Path to the JSON file used for persistence (default: todos.json)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a todo item")
    add_parser.add_argument("text", help="Todo text")

    subparsers.add_parser("list", help="List todo items")

    done_parser = subparsers.add_parser("done", help="Mark a todo item as done")
    done_parser.add_argument("number", type=int, help="Todo number")

    delete_parser = subparsers.add_parser("delete", help="Delete a todo item")
    delete_parser.add_argument("number", type=int, help="Todo number")

    return parser


def format_todos(todos: list[dict[str, object]]) -> str:
    """Format todo items for display."""
    if not todos:
        return "No todos found."

    lines: list[str] = []
    for item in todos:
        status = "[x]" if item["done"] else "[ ]"
        lines.append(f'{item["id"]}. {status} {item["text"]}')
    return "\n".join(lines)


def main() -> int:
    """Run the todo CLI and return an exit code."""
    parser = build_parser()
    args = parser.parse_args()

    storage = JsonStorage(Path(args.storage))
    manager = TodoManager(storage)

    try:
        if args.command == "add":
            todo = manager.add(args.text)
            print(f'Added todo {todo["id"]}: {todo["text"]}')
        elif args.command == "list":
            print(format_todos(manager.list()))
        elif args.command == "done":
            todo = manager.done(args.number)
            print(f'Marked todo {todo["id"]} as done: {todo["text"]}')
        elif args.command == "delete":
            todo = manager.delete(args.number)
            print(f'Deleted todo {todo["id"]}: {todo["text"]}')
        else:
            parser.error("Unknown command")
    except ValueError as exc:
        parser.error(str(exc))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
