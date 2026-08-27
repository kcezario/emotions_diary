# Emotions Diary — Backend

Python **3.13** modular Django monolith scaffold for Épico **E0** (foundation only).

## Stack (this folder)

| Piece | Choice |
| :--- | :--- |
| Runtime | Python 3.13 |
| Package manager | [uv](https://docs.astral.sh/uv/) |
| Framework | Django **5.2 LTS** + Django REST Framework |
| Lint / format | **Ruff** (no Black) |

## Layout vs future work

| Path | E0 (now) | Later |
| :--- | :--- | :--- |
| `config/` | Settings `base` / `local` / `test`, `urls`, `wsgi`, Celery **stub** | Real Celery, env-based secrets, PostgreSQL |
| `apps/*` | Installable **AppConfig** placeholders for Architecture §8 boundaries | Models, APIs, services, domain |
| `common/` | Empty subpackages (`db`, `errors`, `http`, …) | RLS helpers, shared HTTP/errors, etc. |
| Domain / RLS / pipeline / media | **Not** implemented | Product epics |

Boundary apps present as skeleton: `identity`, `diaries`, `emotions`, `pipeline`, `ai_config`, `media`, `providers`, `history`, `analytics`, `exports`, `notifications`, `audit`.

## Setup

```bash
cd backend
uv sync
```

Default settings module for local work: `config.settings.local` (SQLite for scaffold only).

## Checks (Executor baseline)

```bash
cd backend
uv run python manage.py check
uv run ruff check .
uv run ruff format --check .
```

Pytest + pytest-django are owned by **Backend Tester** (US005), not this scaffold step.

## Notes

- No Docker Compose of product services here (E1).
- No JWT — session + CSRF remains the auth direction (Stack / Architecture).
- Do not treat SQLite as the long-term DB strategy where RLS/locking matter.
