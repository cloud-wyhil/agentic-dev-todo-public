# StudyNest Todo

FastAPI + Jinja2 + JSON 저장소 기반의 Todo 웹 애플리케이션입니다.

또한 기존의 CLI Todo 앱도 함께 유지되어, 같은 `todos.json` 저장 포맷을 공유합니다.

## 기능

- 웹 화면에서 할 일 추가/조회/완료/삭제
- JSON 파일(`todos.json`)로 데이터 영속 저장
- CLI로도 동일한 기능 사용 가능
- 헬스 체크 엔드포인트 제공

## 로컬 실행

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

브라우저에서 접속:

- `http://127.0.0.1:8000/`

## CLI 실행

```bash
python todo_app/main.py add "Buy milk"
python todo_app/main.py list
python todo_app/main.py done 1
python todo_app/main.py delete 1
```

## 테스트

```bash
pytest -q
```

## 주요 경로

- 웹 앱: `app/main.py`
- Jinja2 템플릿: `app/templates/index.html`
- CLI 로직: `todo_app/todo_manager.py`
- 저장소: `todo_app/storage.py`
- 테스트: `tests/`
