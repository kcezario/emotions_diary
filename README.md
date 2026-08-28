# Emotions Diary

A private, multi-user web application for structured daily emotional journaling from natural-language reports (audio or text).

**Status:** early development. Application code and runnable releases are not available yet; this repository currently holds project foundations and will grow as implementation progresses.

## Licensing

This project is **source-available**, not OSI-approved open source.

It is licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE) ([SPDX: `PolyForm-Noncommercial-1.0.0`](https://spdx.org/licenses/PolyForm-Noncommercial-1.0.0.html)).

In short:

- Personal and other **non-commercial** use is allowed.
- You may study, modify, and redistribute the software under the same license for **non-commercial** purposes.
- **Commercial** use, sale, resale, paid products or paid services based on this project, and other commercial exploitation require a separate permission from the copyright holder.

Required Notice: Copyright Kauê Cezário Cunha

For commercial licensing inquiries, contact: kcezario.ep@gmail.com

## Contributing / Git workflow

Three lanes:

| Lane | Role |
| :--- | :--- |
| `feat/*` (and `fix/*`, `refactor/*`, …) | Short-lived work branches |
| `dev` | **Integration + homologation** — validate here before production |
| `main` | Stable / production line (including an internal production server) |

### Why `dev` exists

The app will run in production. Landing unfinished work straight on `main` can take the running service down. Changes go to `dev` first, are checked there, then promoted to `main`.

The intermediate branch is named **`dev`** (not `develop`) for simplicity; its role is integration and homologation.

### Merge rules

1. **`feat/*` → `dev`:** only via Pull Request (prefer squash merge for the feature branch).
2. **`dev` → `main`:** only via Pull Request, after validation on `dev`.
3. **No direct pushes** of day-to-day work to `main` or `dev`.
4. Work branch names: `feat/…`, `fix/…`, `refactor/…`, `test/…`, `docs/…`, `ci/…` as appropriate.

### Commits

Use **[Conventional Commits](https://www.conventionalcommits.org/)**. Accepted types:

`feat`, `fix`, `refactor`, `test`, `docs`, `build`, `ci`, `chore`, `perf`

Examples:

```text
feat(diaries): add logical day creation rule
docs(readme): document feat/dev/main workflow
ci: add local quality gate script
```

## Running the application

The deployment stack is a single-host Docker Compose composition: an HTTPS edge
(Caddy) in front of the Django application, PostgreSQL and Redis.

```bash
cp deploy/.env.example deploy/.env   # set the access address
./deploy/scripts/prepare-host.sh     # host directories and secret files
docker compose -f deploy/compose.yaml up -d --build
```

The application is then served at `https://<access address>`.

Read [`deploy/README.md`](deploy/README.md) before the first start. It covers
the host prerequisites without which the stack runs but stays unreachable from
the network, how to release a device for the internal certificate authority
(desktop, Android, iPhone), what to do when the host address changes, and the
predictable failures.

Two points worth knowing up front:

- Verifying access on `localhost` proves nothing. The stack is only reachable
  from the network once the host prerequisites are met, and the check that
  counts is a response obtained from a second device at the host address.
- Never remove the edge's data volume. The certificate authority root lives
  there, and losing it forces every device to install the certificate again.

## Quality gates / CI

The gate below needs no Docker.

Canonical **local** command (no GitHub runner required):

```bash
./deploy/scripts/ci-local.sh
```

That script is fail-fast and runs, in order: Ruff check + Ruff format check; ESLint + Prettier check; frontend typecheck; pytest; Vitest.

### Merge policy

| Path | What it is |
| :--- | :--- |
| `./deploy/scripts/ci-local.sh` | **Obligatory gate** before merge to `dev` / `main` (lint + unit tests) |
| `./deploy/scripts/ci-local.sh --with-e2e` | Complete quality path (gate + Playwright Chromium smoke) |

Running only lint + unit tests is the faster loop; prefer `--with-e2e` before merging.

E2E smoke details: [`tests/e2e/README.md`](tests/e2e/README.md). Frontend unit tests: `cd frontend && nvm use && npm run test`.

### Optional git hooks (not the gate)

Hooks are **optional**. They run a light pre-commit (Ruff, ESLint, Prettier check, typecheck) and must **not** replace `ci-local.sh`.

```bash
./deploy/scripts/install-git-hooks.sh   # opt-in
# uninstall: rm .git/hooks/pre-commit
```

Skipping installation does not block development.

### GitHub Actions = mirror (runner not required)

Workflows under [`.github/workflows/`](.github/workflows/) **mirror** the local scripts. The local gate is authoritative; a green remote Actions run is not required (the remote may be absent).

| Job | Mirrors |
| :--- | :--- |
| `lint-and-unit` | `./deploy/scripts/ci-local.sh` |
| `e2e-smoke` | `./deploy/scripts/ci-e2e.sh` (same smoke as `--with-e2e`) |

Triggers: `push` and `pull_request` on `main` and `dev`. Action versions are pinned to explicit tags (no `latest`).

### CI local vs GitHub Actions (known differences)

| Topic | CI local | GitHub Actions |
| :--- | :--- | :--- |
| Obligatory gate | `./deploy/scripts/ci-local.sh` | job `lint-and-unit` runs the same script |
| E2E | only with `--with-e2e` (or `ci-e2e.sh`) | job `e2e-smoke` always defined; runs `ci-e2e.sh` |
| Job order | `--with-e2e` is sequential (lint+unit, then smoke) | jobs run in parallel |
| Node | **nvm** + `frontend/.nvmrc` | `actions/setup-node` + the same `.nvmrc` |
| Python | local **uv** + 3.13 | `astral-sh/setup-uv` + Python 3.13 |
| Playwright browsers | `playwright install chromium` | `playwright install --with-deps chromium` (`CI=true`) |
| Host | developer machine | `ubuntu-latest` **when** a remote runner exists |
| Remote success | N/A — this **is** the gate | **not required** |

Product Compose (Caddy / PostgreSQL / Redis) is not implemented yet. See [`deploy/README.md`](deploy/README.md).
