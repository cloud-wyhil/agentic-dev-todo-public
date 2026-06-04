from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app


def test_web_flow_add_done_delete(tmp_path: Path) -> None:
    """The web UI should support add, done, and delete end to end."""
    storage_path = tmp_path / "todos.json"
    app = create_app(storage_path=storage_path)
    client = TestClient(app)

    response = client.post("/todos", data={"text": "Buy milk"}, follow_redirects=True)
    assert response.status_code == 200
    assert "할 일 1개를 추가했습니다" in response.text
    assert "Buy milk" in response.text
    assert json.loads(storage_path.read_text(encoding="utf-8")) == [
        {"id": 1, "text": "Buy milk", "done": False}
    ]

    response = client.post("/todos/1/done", follow_redirects=True)
    assert response.status_code == 200
    assert "완료 처리했습니다" in response.text
    assert json.loads(storage_path.read_text(encoding="utf-8")) == [
        {"id": 1, "text": "Buy milk", "done": True}
    ]

    response = client.post("/todos/1/delete", follow_redirects=True)
    assert response.status_code == 200
    assert "삭제했습니다" in response.text
    assert json.loads(storage_path.read_text(encoding="utf-8")) == []


def test_web_rejects_empty_todo_text(tmp_path: Path) -> None:
    """The web UI should show an error when the todo text is empty."""
    app = create_app(storage_path=tmp_path / "todos.json")
    client = TestClient(app)

    response = client.post("/todos", data={"text": "   "}, follow_redirects=True)

    assert response.status_code == 200
    assert "할 일을 입력해주세요" in response.text
