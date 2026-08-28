#!/usr/bin/env bash
# Structural check of GitHub Actions workflows vs the local CI gate (US008, US009).
# Does not invoke a remote runner.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
WF="${ROOT}/.github/workflows/ci.yml"

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

pass() {
  printf 'OK: %s\n' "$*"
}

[ -f "${WF}" ] || fail "missing workflow file: ${WF#"${ROOT}/"}"
pass "workflow present (.github/workflows/ci.yml)"

# No opaque latest pins.
if grep -E 'uses:[[:space:]].*@latest' "${WF}"; then
  fail "action pin uses @latest (must be an explicit version)"
fi
pass "no uses: @latest"

# Every uses: must have an explicit tag with at least major.minor (e.g. @v7.0.0).
while IFS= read -r line; do
  case "${line}" in
    *uses:*)
      echo "${line}" | grep -Eq '@v[0-9]+\.[0-9]+' \
        || fail "action pin is not an explicit version (major.minor): ${line}"
      ;;
  esac
done < "${WF}"
pass "all uses: pins include major.minor"

grep -qE 'branches:[[:space:]]*\[main, dev\]' "${WF}" \
  || fail "triggers must include branches [main, dev]"
grep -qE '^[[:space:]]*push:' "${WF}" || fail "missing on.push trigger"
grep -qE '^[[:space:]]*pull_request:' "${WF}" || fail "missing on.pull_request trigger"
pass "triggers: push and pull_request on main/dev"

grep -qE '^[[:space:]]*lint-and-unit:' "${WF}" || fail "missing job lint-and-unit"
grep -qE '^[[:space:]]*e2e-smoke:' "${WF}" || fail "missing job e2e-smoke"
pass "jobs lint-and-unit and e2e-smoke present"

grep -q 'deploy/scripts/ci-local.sh' "${WF}" \
  || fail "lint-and-unit must invoke ./deploy/scripts/ci-local.sh"
grep -q 'deploy/scripts/ci-e2e.sh' "${WF}" \
  || fail "e2e-smoke must invoke ./deploy/scripts/ci-e2e.sh"
pass "jobs invoke the local scripts (ci-local.sh, ci-e2e.sh)"

# Documented parity in root README.
README="${ROOT}/README.md"
grep -q 'lint-and-unit' "${README}" || fail "README missing job lint-and-unit"
grep -q 'e2e-smoke' "${README}" || fail "README missing job e2e-smoke"
grep -q 'ci-local.sh' "${README}" || fail "README missing ci-local.sh"
grep -q 'mirror' "${README}" || fail "README missing Actions-as-mirror policy"
pass "README documents job↔script parity and mirror policy"

# E0 must not ship product Compose (E1).
if [ -f "${ROOT}/deploy/compose.yaml" ] || [ -f "${ROOT}/deploy/compose.yml" ]; then
  fail "product Compose present under deploy/ — that belongs to E1, not E0"
fi
pass "no product Compose under deploy/ (E1 out of scope)"

# Optional hooks are documented and are not the obligatory gate (US004).
# Use grep -F: README/scripts contain glob-like characters (* and backticks).
grep -Fq 'Optional git hooks (not the gate)' "${README}" \
  || fail "README missing optional-hooks section"
grep -Fq 'must **not** replace `ci-local.sh`' "${README}" \
  || fail "README must state hooks do not replace ci-local.sh"
grep -Fq '**Obligatory gate**' "${README}" \
  || fail "README must mark ci-local.sh as the obligatory gate"
grep -Fq 'Optional, light pre-commit checks (not the merge gate)' "${ROOT}/deploy/README.md" \
  || fail "deploy/README.md must describe hooks as optional / not the merge gate"
grep -Fq 'This hook is never the only quality gate' "${ROOT}/deploy/scripts/hooks/pre-commit.sh" \
  || fail "pre-commit.sh must state it is never the only quality gate"
grep -Fq 'The obligatory gate is always ./deploy/scripts/ci-local.sh' "${ROOT}/deploy/scripts/install-git-hooks.sh" \
  || fail "install-git-hooks.sh must point to ci-local.sh as the obligatory gate"
pass "hooks documented as optional; ci-local.sh remains the only obligatory gate"

printf '\nverify-workflows: all structural checks passed\n'
