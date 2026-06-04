# Todo CLI 원격 테스트 환경 및 테스트 케이스

> 다운로드 가능한 문서로 사용할 수 있도록 작성한 원격 테스트용 안내서입니다.

## 목적

이 문서는 Todo CLI 앱을 *원격 서버(Ubuntu 24.04)* 에 배포한 뒤, SSH를 통해 실행/검증할 수 있도록 하는 환경 구성 절차와 테스트 케이스를 정리합니다.

## 대상 원격 서버

- 호스트: `158.247.252.97`
- OS: `Ubuntu 24.04`
- SSH 포트: `22`
- 사용자명: `linuxuser`
- 권한: `sudo 가능`

> 보안상 비밀번호는 문서에 직접 기록하지 않고, 로컬/CI의 시크릿 관리 방식으로 주입하는 것을 권장합니다.

---

## 1. 원격 테스트 환경 구성

### 1-1. 접속 확인

```bash
ssh linuxuser@158.247.252.97
```

비밀번호를 묻는 경우 입력합니다.

### 1-2. 필수 패키지 설치

원격 서버에서 아래 패키지를 설치합니다.

```bash
sudo apt-get update -y
sudo apt-get install -y python3-venv python3-pip tar
```

### 1-3. 프로젝트 디렉터리 준비

```bash
mkdir -p ~/todo_app
```

### 1-4. 로컬 프로젝트 업로드

로컬에서 프로젝트를 tar로 묶어서 원격 서버로 전달합니다.

```bash
tar --exclude='*/__pycache__' -C /path/to/local/todo_app -czf - tests todo_app | \
ssh linuxuser@158.247.252.97 'mkdir -p ~/todo_app && tar -xzf - -C ~/todo_app'
```

### 1-5. 가상환경 생성 및 테스트 도구 설치

```bash
cd ~/todo_app
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install pytest
```

### 1-6. 원격 테스트 실행

```bash
cd ~/todo_app
. .venv/bin/activate
python -m pytest -q
```

---

## 2. 원격 실행용 CLI 검증 방법

아래 명령은 실제 원격 서버에서 앱이 제대로 동작하는지 확인하는 smoke test입니다.

```bash
cd ~/todo_app
. .venv/bin/activate
storage=/tmp/todos-remote.json
rm -f "$storage"
python todo_app/main.py --storage "$storage" add "Server check"
python todo_app/main.py --storage "$storage" list
python todo_app/main.py --storage "$storage" done 1
python todo_app/main.py --storage "$storage" delete 1
rm -f "$storage"
```

---

## 3. 테스트 케이스 목록

### 3-1. 단위 테스트

#### TC-01: 할 일 추가/조회/완료/삭제

- 목적: 핵심 CRUD 기능이 정상 동작하는지 확인
- 입력:
  - `add("Buy milk")`
  - `list()`
  - `done(1)`
  - `delete(1)`
- 기대 결과:
  - 추가된 항목의 `id=1`, `done=False`
  - 목록 조회 시 1개 항목 출력
  - 완료 처리 후 `done=True`
  - 삭제 후 목록이 비어 있음

#### TC-02: JSON 파일 영속 저장

- 목적: 저장소가 파일에 데이터를 유지하는지 확인
- 입력:
  - `add("Read a book")`
  - 저장 파일 재로딩
- 기대 결과:
  - `todos.json` 내부에 JSON 배열 저장
  - 재시작 후에도 동일 데이터 로드 가능

#### TC-03: 빈 JSON 파일 처리

- 목적: 빈 파일이 있어도 앱이 죽지 않는지 확인
- 입력:
  - 내용이 없는 `todos.json`
  - `TodoManager(JsonStorage(path))`
- 기대 결과:
  - 예외 없이 빈 목록 반환

### 3-2. CLI 통합 테스트

#### TC-04: CLI end-to-end 흐름

- 목적: 실제 명령행 실행이 정상 동작하는지 확인
- 실행 순서:
  1. `add Buy milk`
  2. `list`
  3. `done 1`
  4. `list`
  5. `delete 1`
  6. `list`
- 기대 결과:
  - 각 단계에서 올바른 메시지 출력
  - 상태 변화가 JSON 파일에 반영됨

#### TC-05: 빈 할 일 입력 거부

- 목적: 잘못된 입력이 적절한 오류로 처리되는지 확인
- 실행:
  - `add "   "`
- 기대 결과:
  - 종료 코드 2
  - 오류 메시지에 `Todo text cannot be empty`

#### TC-06: 존재하지 않는 번호 처리

- 목적: 없는 ID에 대해 적절한 오류가 나는지 확인
- 실행:
  - `done 99`
- 기대 결과:
  - 종료 코드 2
  - 오류 메시지에 `Todo 99 not found`

### 3-3. 원격 서버 검증 테스트

#### TC-07: 원격 서버에서 pytest 실행

- 목적: 배포된 코드가 원격 환경에서 테스트 가능한지 확인
- 실행:
  - `python -m pytest -q`
- 기대 결과:
  - 모든 테스트 통과

#### TC-08: 원격 서버에서 CLI smoke test 실행

- 목적: 원격 서버에서 실제 앱 실행이 가능한지 확인
- 실행:
  - `python todo_app/main.py --storage /tmp/todos-remote.json add "Server check"`
  - `list`
  - `done 1`
  - `delete 1`
- 기대 결과:
  - 각 명령이 정상 출력
  - 임시 JSON 파일이 정상 갱신

---

## 4. 권장 디렉터리 구조

```text
todo_app/
├── main.py
├── storage.py
├── todo_manager.py
├── remote_test_environment.md
└── tests/
    ├── test_todo.py
    └── test_cli.py
```

---

## 5. 원격 테스트 자동화 예시

원격 서버에서 한 번에 테스트를 돌리는 쉘 예시입니다.

```bash
#!/usr/bin/env bash
set -euo pipefail

REMOTE_USER="linuxuser"
REMOTE_HOST="158.247.252.97"
REMOTE_DIR="~/todo_app"

ssh "$REMOTE_USER@$REMOTE_HOST" <<'EOF'
set -euo pipefail
cd ~/todo_app
. .venv/bin/activate
python -m pytest -q
storage=/tmp/todo-remote-smoke.json
rm -f "$storage"
python todo_app/main.py --storage "$storage" add "Server check"
python todo_app/main.py --storage "$storage" list
python todo_app/main.py --storage "$storage" done 1
python todo_app/main.py --storage "$storage" delete 1
rm -f "$storage"
EOF
```

---

## 6. 검증 기준

원격 테스트 환경이 정상이라고 판단하는 기준은 다음과 같습니다.

- SSH로 원격 서버 접속 가능
- Python 3.12 이상 사용 가능
- `pytest` 설치 후 테스트 실행 가능
- `python -m pytest -q`가 성공
- CLI `add/list/done/delete`가 원격에서 정상 실행
- 빈 JSON 파일 처리 시 예외 없음

---

## 7. 참고

- 비밀번호는 문서에 직접 적지 말고, CI 시크릿이나 로컬 비밀 저장소를 사용하세요.
- 원격 서버에 배포할 때는 필요 시 `scp`, `rsync`, 또는 `tar | ssh` 방식을 사용하면 됩니다.
- 장기적으로는 SSH 키 기반 인증으로 전환하는 것을 권장합니다.
