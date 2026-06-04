"""FastAPI application for the Todo web UI."""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import urlencode

from fastapi import Depends, FastAPI, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.api.v1.router import router as v1_router
from app.core.config import settings
from app.core.exceptions import generic_exception_handler
from app.core.logging import configure_logging
from app.schemas.common import MessageResponse

TODO_APP_SRC = Path(__file__).resolve().parent.parent / "todo_app" / "todo_app"
if str(TODO_APP_SRC) not in sys.path:
    sys.path.insert(0, str(TODO_APP_SRC))

from storage import JsonStorage
from todo_manager import TodoManager

configure_logging()

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"

def create_app(storage_path: str | Path | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        description="Todo application with HTML UI and JSON persistence",
    )
    templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
    resolved_storage_path = Path(storage_path or settings.todo_storage_path)

    def get_manager() -> TodoManager:
        """Create a fresh TodoManager for each request."""
        return TodoManager(JsonStorage(resolved_storage_path))

    def redirect_to_index(
        *, message: str | None = None, error: str | None = None
    ) -> RedirectResponse:
        """Redirect back to the index page with optional flash-style messages."""
        query: dict[str, str] = {}
        if message:
            query["message"] = message
        if error:
            query["error"] = error
        suffix = f"?{urlencode(query)}" if query else ""
        return RedirectResponse(url=f"/{suffix}", status_code=303)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(v1_router, prefix="/api/v1")
    app.add_exception_handler(Exception, generic_exception_handler)

    @app.get("/", response_class=HTMLResponse)
    async def index(
        request: Request,
        message: str | None = None,
        error: str | None = None,
        manager: TodoManager = Depends(get_manager),
    ):
        """Render the todo list screen."""
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "todos": manager.list(),
                "message": message,
                "error": error,
                "app_name": settings.app_name,
            },
        )

    @app.post("/todos")
    async def add_todo(
        text: str = Form(...),
        manager: TodoManager = Depends(get_manager),
    ):
        """Add a new todo item and redirect back to the list."""
        try:
            todo = manager.add(text)
        except ValueError as exc:
            return redirect_to_index(error="할 일을 입력해주세요")

        return redirect_to_index(message=f"할 일 {todo['id']}개를 추가했습니다")

    @app.post("/todos/{todo_id}/done")
    async def mark_todo_done(
        todo_id: int,
        manager: TodoManager = Depends(get_manager),
    ):
        """Mark a todo item as completed."""
        try:
            manager.done(todo_id)
        except ValueError:
            return redirect_to_index(error=f"할 일 {todo_id}번을 찾을 수 없습니다")

        return redirect_to_index(message=f"할 일 {todo_id}번을 완료 처리했습니다")

    @app.post("/todos/{todo_id}/delete")
    async def delete_todo(
        todo_id: int,
        manager: TodoManager = Depends(get_manager),
    ):
        """Delete a todo item."""
        try:
            manager.delete(todo_id)
        except ValueError:
            return redirect_to_index(error=f"할 일 {todo_id}번을 찾을 수 없습니다")

        return redirect_to_index(message=f"할 일 {todo_id}번을 삭제했습니다")

    @app.get("/health", response_model=MessageResponse)
    async def health() -> dict[str, str]:
        """Return a basic health response."""
        return {"message": "ok"}

    return app


app = create_app()
