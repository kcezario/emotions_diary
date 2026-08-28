# Shared helpers for deploy/scripts (sourced, not executed).
# shellcheck shell=bash

_LIB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${_LIB_DIR}/../../.." && pwd)"

log() {
  printf '\n==> %s\n' "$*"
}

die() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

require_cmd() {
  command -v "$1" >/dev/null 2>&1 || die "required command not found: $1"
}

# Node 24.x from frontend/.nvmrc (Diretrizes §7.8).
# Local: nvm. GitHub Actions: actions/setup-node already on PATH.
activate_node() {
  local expected
  expected="$(tr -d '[:space:]' < "${ROOT}/frontend/.nvmrc")"
  [ -n "${expected}" ] || die "frontend/.nvmrc is empty"

  export NVM_DIR="${NVM_DIR:-${HOME}/.nvm}"
  if [ -s "${NVM_DIR}/nvm.sh" ]; then
    # shellcheck disable=SC1091
    . "${NVM_DIR}/nvm.sh"
    nvm install "${expected}"
    nvm use "${expected}"
  elif command -v node >/dev/null 2>&1; then
    local major
    major="$(node -v | sed -E 's/^v([0-9]+).*/\1/')"
    if [ "${major}" != "${expected}" ] && [ "${major}" != "${expected%%.*}" ]; then
      die "Node $(node -v) on PATH does not match frontend/.nvmrc (${expected}). Install nvm (Diretrizes §7.8) or use a runner with Node ${expected}.x."
    fi
    printf 'Using Node %s from PATH (matches frontend/.nvmrc=%s)\n' "$(node -v)" "${expected}"
  else
    die "nvm not found and no Node on PATH. Install nvm (Diretrizes §7.8) or provide Node ${expected}.x."
  fi

  require_cmd node
  require_cmd npm
  printf 'node %s | npm %s\n' "$(node -v)" "$(npm -v)"
}

npm_sync() {
  local dir="$1"
  [ -f "${dir}/package-lock.json" ] || die "missing lockfile: ${dir}/package-lock.json"
  if [ "${CI:-}" = "true" ] || [ ! -d "${dir}/node_modules" ]; then
    log "npm ci (${dir#"${ROOT}/"})"
    (cd "${dir}" && npm ci)
  else
    printf 'npm: reusing existing node_modules in %s (set CI=true to force npm ci)\n' "${dir#"${ROOT}/"}"
  fi
}

uv_sync() {
  require_cmd uv
  log "uv sync (backend)"
  (cd "${ROOT}/backend" && uv sync)
}
