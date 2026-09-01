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
| `config/` | Settings (`base` / `local` / `test` / `deployment`), `urls`, `wsgi`, Celery entrypoint |
| `apps/*` | One Django app per bounded context |
| `common/` | Cross-cutting subpackages (`db`, `errors`, `http`, `security`, …) |

Bounded contexts: `identity`, `diaries`, `emotions`, `pipeline`, `ai_config`, `media`, `providers`, `history`, `analytics`, `exports`, `notifications`, `audit`.

## Identity and session (E2)

- Custom user model: `AUTH_USER_MODEL = identity.User` (login by **username**, not email).
- Session authentication: cookie `HttpOnly`/`Secure` (deployment) + CSRF on mutations.
- Defaults: 8 h inactivity (`EMOTIONS_DIARY_SESSION_COOKIE_AGE`), throttling
  `5/min` per origin and `20/h` per username (`EMOTIONS_DIARY_LOGIN_THROTTLE_*`).
- API under `/api/v1/`: `auth/login`, `auth/logout`, `auth/session`, `auth/csrf`, `me/`,
  `me/preferences/`.
- First `super_admin`: see `docs/SUPER_ADMIN_BOOTSTRAP.md`.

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

## Deployment configuration

`config.settings.deployment` is the settings module used by the composed
environment. It targets PostgreSQL, declares Redis as the broker, and derives
every host-dependent value from configuration. Development and test settings
are untouched by it.

```bash
cd backend
EMOTIONS_DIARY_ACCESS_HOST=<host-address> \
EMOTIONS_DIARY_SECRETS_DIR=<path-to-secret-files> \
uv run python manage.py check --settings=config.settings.deployment
```

### Secrets

Secrets are read from **files mounted outside the repository**. The environment
only points at the file; it never carries the value. Each secret is looked up at
`${EMOTIONS_DIARY_SECRETS_DIR}/<name>` (default `/run/secrets`), or at the path
given by the matching `_FILE` override.

| Secret | Default path | Path override |
| :--- | :--- | :--- |
| Django signing key | `/run/secrets/secret_key` | `EMOTIONS_DIARY_SECRET_KEY_FILE` |
| PostgreSQL password | `/run/secrets/db_password` | `EMOTIONS_DIARY_DB_PASSWORD_FILE` |

A missing or empty secret aborts startup with an error naming the secret and the
path it was expected at. There is no insecure default, and no error, log line or
response carries a secret value.

### Configuration variables

All non-secret configuration is read from the environment under the
`EMOTIONS_DIARY_` prefix.

| Variable | Required | Default | Purpose |
| :--- | :--- | :--- | :--- |
| `ACCESS_HOST` | yes | — | Address the environment is reached at |
| `ACCESS_PORT` | no | `443` | Port of the HTTPS edge |
| `SECRETS_DIR` | no | `/run/secrets` | Directory holding secret files |
| `DB_NAME` / `DB_USER` / `DB_HOST` / `DB_PORT` | no | `emotions_diary` / `emotions_diary` / `postgres` / `5432` | PostgreSQL connection |
| `DB_CONN_MAX_AGE` | no | `60` | Connection reuse, in seconds |
| `BROKER_URL` | no | `redis://redis:6379/0` | Broker transport |
| `TRANSCRIPTION_ENDPOINT` | no | unset | Transcription provider endpoint |
| `LLM_ENDPOINT` | no | unset | LLM provider endpoint |
| `PRIVATE_DATA_ROOT` | no | `/var/lib/emotions-diary/private` | Root of private data owned by the backend |

`ACCESS_HOST` is the single source for `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`
and the `Secure` cookies — changing it there changes all of them, and no address
is written as a literal in code.

`PRIVATE_DATA_ROOT` is configurable so the directory can later be moved onto an
encrypted mount without touching the configuration.

### Provider endpoints

`TRANSCRIPTION_ENDPOINT` and `LLM_ENDPOINT` are runtime-neutral configuration
slots. The providers may run on the host, outside the composed environment, and
are not required for the backend to start or to be healthy. No HTTP client,
contract or call exists yet.

## Health check

`GET /health/` reports infrastructure health. It is not a product API: it takes
no authentication and is inert for an anonymous visitor.

```json
{"status": "ok", "checks": {"database": "ok", "broker": "ok"}}
```

- `200` when every declared dependency answers, `503` when any is `unavailable`.
- Dependencies checked come from `HEALTH_CHECK_COMPONENTS`: `database` in
  development and test, `database` and `broker` in deployment.
- The response is a fixed vocabulary of states. It never carries a traceback,
  SQL, filesystem path, task name, provider address or user content; failures
  are logged by error kind only.

## Notes

- Authentication is session + CSRF; no JWT.
- SQLite is a local convenience only, not the target database.
