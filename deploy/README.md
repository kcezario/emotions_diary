# Deploy — E0 skeleton

This directory is the **operational** home for local CI scripts and, later, product
deploy (Compose + Caddy). It is **not** the E1 product environment.

## What E0 includes

| Path | Purpose |
| :--- | :--- |
| `scripts/ci-local.sh` | Canonical local quality gate (lint + unit tests) |
| `scripts/ci-e2e.sh` | Playwright Chromium smoke (invoked by `ci-local.sh --with-e2e`) |
| `scripts/hooks/` | Optional, light pre-commit checks (not the merge gate) |
| `scripts/install-git-hooks.sh` | Opt-in installer for the pre-commit hook |

## What E0 does **not** include (E1 / US010+)

Product Compose with **Caddy**, **PostgreSQL**, **Redis**, secrets/mounts, and HTTPS
edge is **Épico E1** (`US010+`). Do not treat this folder as a runnable product stack
in E0.

Future layout (Arquitetura §8), **not** implemented here:

```text
deploy/
  compose.yaml
  caddy/Caddyfile
  config/defaults.example.yaml
  scripts/          ← E0 scripts live here already
```

## Commands

From the repository root:

```bash
# Obligatory merge gate (lint + unit tests) — no GitHub runner required
./deploy/scripts/ci-local.sh

# Complete E0 quality path (gate + Playwright Chromium smoke)
./deploy/scripts/ci-local.sh --with-e2e

# Optional: install a light pre-commit hook (Ruff + ESLint + Prettier + typecheck)
./deploy/scripts/install-git-hooks.sh
```

GitHub Actions under `.github/workflows/` **mirror** these scripts. Remote runner
success is **not** an E0 acceptance criterion.

See the root `README.md` for merge policy and local-vs-Actions differences.
