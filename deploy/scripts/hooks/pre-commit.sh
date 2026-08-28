#!/usr/bin/env bash
# Optional light pre-commit (Diretrizes A.3 / US004).
# Covers: Ruff, ESLint, Prettier check, typecheck.
# Does NOT run pytest/Vitest/Playwright — those belong to ci-local.sh.
# This hook is never the only quality gate.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../lib/common.sh
. "${SCRIPT_DIR}/../lib/common.sh"
# shellcheck source=../lib/quality.sh
. "${SCRIPT_DIR}/../lib/quality.sh"

cd "${ROOT}"
activate_node
log "optional pre-commit (lint only — not the merge gate)"
run_lint
log "optional pre-commit passed. Merge gate remains: ./deploy/scripts/ci-local.sh"
