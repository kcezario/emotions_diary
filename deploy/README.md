# Deploy

Operational home for the local CI scripts and, later, the product deployment
stack (Compose + Caddy).

## Contents

| Path | Purpose |
| :--- | :--- |
| `scripts/ci-local.sh` | Canonical local quality gate (lint + unit tests) |
| `scripts/ci-e2e.sh` | Playwright Chromium smoke (invoked by `ci-local.sh --with-e2e`) |
| `scripts/hooks/` | Optional, light pre-commit checks (not the merge gate) |
| `scripts/install-git-hooks.sh` | Opt-in installer for the pre-commit hook |

## Not implemented yet

The product stack — Compose with **Caddy**, **PostgreSQL** and **Redis**,
secrets/mounts and the HTTPS edge — is not part of this folder yet:

```text
deploy/
  compose.yaml
  caddy/Caddyfile
  config/defaults.example.yaml
  scripts/          ← already present
```

## Commands

From the repository root:

```bash
# Obligatory merge gate (lint + unit tests) — no GitHub runner required
./deploy/scripts/ci-local.sh

# Complete quality path (gate + Playwright Chromium smoke)
./deploy/scripts/ci-local.sh --with-e2e

# Optional: install a light pre-commit hook (Ruff + ESLint + Prettier + typecheck)
./deploy/scripts/install-git-hooks.sh
```

GitHub Actions under `.github/workflows/` **mirror** these scripts. The local
gate is authoritative; remote runner success is not required.

See the root `README.md` for merge policy and local-vs-Actions differences.
