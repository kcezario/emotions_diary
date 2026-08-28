# Lint / unit / e2e steps. Source after lib/common.sh.
# shellcheck shell=bash

run_backend_lint() {
  log "Ruff check (backend)"
  (cd "${ROOT}/backend" && uv run ruff check .)
  log "Ruff format --check (backend)"
  (cd "${ROOT}/backend" && uv run ruff format --check .)
}

run_frontend_lint() {
  log "ESLint (frontend)"
  (cd "${ROOT}/frontend" && npm run lint)
  log "Prettier check (frontend)"
  (cd "${ROOT}/frontend" && npm run format:check)
  log "Typecheck (frontend)"
  (cd "${ROOT}/frontend" && npm run typecheck)
}

run_backend_tests() {
  log "pytest (backend)"
  (cd "${ROOT}/backend" && uv run pytest)
}

run_frontend_tests() {
  log "Vitest (frontend)"
  (cd "${ROOT}/frontend" && npm run test)
}

run_e2e_smoke() {
  local e2e_dir="${ROOT}/tests/e2e/playwright"
  npm_sync "${e2e_dir}"
  log "Playwright install Chromium"
  if [ "${CI:-}" = "true" ]; then
    (cd "${e2e_dir}" && npx playwright install --with-deps chromium)
  else
    (cd "${e2e_dir}" && npx playwright install chromium)
  fi
  log "Playwright smoke (Chromium)"
  (cd "${e2e_dir}" && npx playwright test --project=chromium)
}

run_lint() {
  uv_sync
  run_backend_lint
  npm_sync "${ROOT}/frontend"
  run_frontend_lint
}

run_unit() {
  run_backend_tests
  run_frontend_tests
}
