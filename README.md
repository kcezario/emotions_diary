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

Canonical rule: Diretrizes Técnicas §6.1 and backlog E0 (US001–US002).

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

1. **`feat/*` → `dev`:** merge (prefer squash merge for the feature branch).
2. **`dev` → `main`:** only via Merge Request / Pull Request, after validation on `dev`.
3. **No direct pushes** of day-to-day work to `main` or `dev`.
4. Work branch names: `feat/…`, `fix/…`, `refactor/…`, `test/…`, `docs/…`, `ci/…` as appropriate.

### Commits

Use **[Conventional Commits](https://www.conventionalcommits.org/)**. Accepted types (Diretrizes Técnicas §6.2):

`feat`, `fix`, `refactor`, `test`, `docs`, `build`, `ci`, `chore`, `perf`

Examples:

```text
feat(diaries): add logical day creation rule
docs(readme): document feat/dev/main workflow
ci: add local quality gate script
```

### Remote and branch protection

Creating/configuring the GitHub (or other) **remote**, and **branch protection** on `main` / `dev`, are owned by the **human Architect**, supported by the Conselheiro. They are **not** acceptance criteria for Backend/Frontend/Infra Executors in E0.

## Frontend tests / E2E smoke (E0)

- Unitários: `cd frontend && nvm use && npm run test` (Vitest).
- Smoke Playwright (Chromium): comandos exatos em [`tests/e2e/README.md`](tests/e2e/README.md).
- Checklist QA (Frontend) humano: [`tests/e2e/QA-FRONTEND-CHECKLIST-E0.md`](tests/e2e/QA-FRONTEND-CHECKLIST-E0.md).
