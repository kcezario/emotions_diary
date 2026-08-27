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

This repository uses a three-lane local flow (product backlog E0 / US001–US002):

| Lane | Role |
| :--- | :--- |
| `feat/*` | Short-lived work branches (one coherent change) |
| `dev` | Integration branch for finished features |
| `main` | Stable / releasable line |

### Merge rules

1. **`feat/*` → `dev`:** merge (prefer squash merge for the feature branch).
2. **`dev` → `main`:** only via Merge Request / Pull Request — never a casual direct push of unfinished work.
3. **No direct pushes** to `main` or `dev` as the normal way of landing work. Land through the flow above.
4. Branch names for work: `feat/…`, `fix/…`, `refactor/…`, `test/…`, `docs/…`, `ci/…` as appropriate.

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

Creating/configuring the GitHub (or other) **remote**, and **branch protection** rules on `main` / `dev`, are owned by the **human Architect**, supported by the Conselheiro. They are **not** acceptance criteria for Backend/Frontend/Infra Executors in E0.

> **Note (known tension):** Diretrizes Técnicas §6.1 recommend trunk-based development and discourage a permanent `develop`-like branch unless there is a concrete operational need. The product backlog for E0 explicitly requires a local `dev` branch. Execution of E0 follows the backlog/`dev` flow; resolving the tension with §6.1 is an Architect decision (TaskList gate), not something Executors invent mid-flight.
