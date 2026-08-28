#!/usr/bin/env bash
# Playwright Chromium smoke only (US009). Called by ci-local.sh --with-e2e
# and by the GitHub Actions e2e-smoke job.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
. "${SCRIPT_DIR}/lib/common.sh"
# shellcheck source=lib/quality.sh
. "${SCRIPT_DIR}/lib/quality.sh"

cd "${ROOT}"
activate_node
npm_sync "${ROOT}/frontend"
run_e2e_smoke
log "E2E smoke passed"
