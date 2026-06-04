from fastapi.testclient import TestClient

from app.main import create_app


def test_root_renders_todo_page(tmp_path):
    app = create_app(storage_path=tmp_path / "todos.json")
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Todo" in response.text
    assert "할 일" in response.text
