#!/usr/bin/env bash
# Opt-in installer for the light pre-commit hook (US004 / Diretrizes A.3).
# Optional: skipping this script does not block development.
# The obligatory gate is always ./deploy/scripts/ci-local.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
HOOKS_DIR="${ROOT}/.git/hooks"

if [ ! -d "${HOOKS_DIR}" ]; then
  printf 'error: %s is not a git repository (.git/hooks missing)\n' "${ROOT}" >&2
  exit 1
fi

cat >"${HOOKS_DIR}/pre-commit" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
exec "${ROOT}/deploy/scripts/hooks/pre-commit.sh"
EOF
chmod +x "${HOOKS_DIR}/pre-commit"

cat <<EOF
Installed optional git hook: .git/hooks/pre-commit
  → ${ROOT}/deploy/scripts/hooks/pre-commit.sh

This hook is OPTIONAL (Diretrizes A.3). It runs Ruff + ESLint + Prettier check +
typecheck only. It is NOT the merge gate.

Obligatory gate:  ./deploy/scripts/ci-local.sh
Complete E0 path: ./deploy/scripts/ci-local.sh --with-e2e

Uninstall: rm .git/hooks/pre-commit
EOF
