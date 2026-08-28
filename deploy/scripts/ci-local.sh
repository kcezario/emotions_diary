#!/usr/bin/env bash
# Canonical local CI gate. Optional E2E path via --with-e2e.
# Fail-fast: any step exiting non-zero fails the process.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
. "${SCRIPT_DIR}/lib/common.sh"
# shellcheck source=lib/quality.sh
. "${SCRIPT_DIR}/lib/quality.sh"

usage() {
  cat <<EOF
Usage: $(basename "$0") [--with-e2e]

Canonical local quality gate for Emotions Diary. No GitHub runner required.

  (no flags)     lint + unit tests (obligatory merge gate)
  --with-e2e     same, then Playwright Chromium smoke (complete path)
  -h, --help     show this help

Examples (from repository root):

  ./deploy/scripts/ci-local.sh
  ./deploy/scripts/ci-local.sh --with-e2e
EOF
}

WITH_E2E=0
for arg in "$@"; do
  case "${arg}" in
    --with-e2e) WITH_E2E=1 ;;
    -h | --help)
      usage
      exit 0
      ;;
    *)
      usage >&2
      die "unknown argument: ${arg}"
      ;;
  esac
done

cd "${ROOT}"
activate_node

log "CI local: lint + unit tests (fail-fast)"
run_lint
run_unit

if [ "${WITH_E2E}" -eq 1 ]; then
  log "CI local: E2E smoke (--with-e2e)"
  run_e2e_smoke
  log "CI local complete path passed (lint + unit + E2E)"
else
  log "CI local gate passed (lint + unit). E2E skipped — use --with-e2e for the complete path."
fi
