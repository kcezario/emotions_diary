# Emotions Diary — Backend

Python **3.13** modular Django monolith.

## Stack (this folder)

| Piece | Choice |
| :--- | :--- |
| Runtime | Python 3.13 |
| Package manager | [uv](https://docs.astral.sh/uv/) |
| Framework | Django **5.2 LTS** + Django REST Framework |
| Lint / format | **Ruff** (no Black) |

## Layout

| Path | Contents |
| :--- | :--- |
| `config/` | Settings (`base` / `local` / `test`), `urls`, `wsgi`, Celery entrypoint |
| `apps/*` | One Django app per bounded context |
| `common/` | Cross-cutting subpackages (`db`, `errors`, `http`, `security`, …) |

Bounded contexts: `identity`, `diaries`, `emotions`, `pipeline`, `ai_config`, `media`, `providers`, `history`, `analytics`, `exports`, `notifications`, `audit`.

## Setup

```bash
cd backend
uv sync
```

Default settings module for local work: `config.settings.local`.

## Local checks

```bash
cd backend
uv run python manage.py check
uv run ruff check .
uv run ruff format --check .
```

## Tests

Configured with **pytest** + **pytest-django** (`tool.pytest.ini_options` in
`pyproject.toml`). Settings module: `config.settings.test`.

```bash
cd backend
uv sync
uv run pytest
```

### Database strategy for tests

| Suite | Engine |
| :--- | :--- |
| Settings/import sanity | SQLite is acceptable |
| RLS, row locking, JSONB semantics, concurrent transactions | **Real PostgreSQL** — SQLite cannot reproduce these behaviours |

See also the note in `config/settings/test.py`.

## Notes

- Authentication is session + CSRF; no JWT.
- SQLite is a local convenience only, not the target database.
