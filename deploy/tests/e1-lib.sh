# Shared helpers for E1 composition checks. Source after setting ROOT.
# shellcheck shell=bash
# Never prints secret file contents.

COMPOSE=(docker compose -f "${ROOT}/deploy/compose.yaml")
ENV_FILE="${ROOT}/deploy/.env"

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

pass() {
  printf 'OK: %s\n' "$*"
}

load_deploy_env() {
  [ -f "${ENV_FILE}" ] || fail "deploy/.env is missing (copy deploy/.env.example and edit)"
  set -a
  # shellcheck disable=SC1090
  . "${ENV_FILE}"
  set +a
  : "${EMOTIONS_DIARY_ACCESS_HOST:?set EMOTIONS_DIARY_ACCESS_HOST in deploy/.env}"
  : "${EMOTIONS_DIARY_SECRETS_DIR:?set EMOTIONS_DIARY_SECRETS_DIR in deploy/.env}"
}

# Compose interpolates from the process environment first. Unset so deploy/.env
# is the source after a file edit (address change).
unload_compose_env() {
  unset \
    EMOTIONS_DIARY_ACCESS_HOST \
    EMOTIONS_DIARY_ACCESS_PORT \
    EMOTIONS_DIARY_SECRETS_DIR \
    EMOTIONS_DIARY_POSTGRES_DATA_PATH \
    EMOTIONS_DIARY_POSTGRES_USER_ID \
    EMOTIONS_DIARY_DB_NAME \
    EMOTIONS_DIARY_DB_USER \
    EMOTIONS_DIARY_BROKER_URL \
    EMOTIONS_DIARY_TRANSCRIPTION_ENDPOINT \
    EMOTIONS_DIARY_LLM_ENDPOINT
}

secret_sha() {
  local name="$1"
  local path="${EMOTIONS_DIARY_SECRETS_DIR}/${name}"
  [ -s "${path}" ] || fail "secret file missing or empty: ${name}"
  sha256sum "${path}" | awk '{print $1}'
}

wait_healthy() {
  local timeout="${1:-180}"
  local elapsed=0
  local healthy
  while [ "${elapsed}" -lt "${timeout}" ]; do
    healthy="$("${COMPOSE[@]}" ps --format '{{.Health}}' 2>/dev/null | grep -c '^healthy$' || true)"
    if [ "${healthy}" -eq 4 ]; then
      pass "all four services healthy (${elapsed}s)"
      return 0
    fi
    sleep 5
    elapsed=$((elapsed + 5))
  done
  "${COMPOSE[@]}" ps
  fail "services did not become healthy within ${timeout}s (healthy=${healthy:-0})"
}

restart_counts() {
  local svc id count
  for svc in caddy backend postgres redis; do
    id="$("${COMPOSE[@]}" ps -q "${svc}")"
    [ -n "${id}" ] || fail "container missing for ${svc}"
    count="$(docker inspect --format '{{.RestartCount}}' "${id}")"
    printf '%s_restarts=%s\n' "${svc}" "${count}"
    [ "${count}" -le 2 ] || fail "${svc} restart count ${count} looks like a restart loop"
  done
}

health_via_loopback() {
  local url="https://${EMOTIONS_DIARY_ACCESS_HOST}/health/"
  curl -sk --max-time 10 \
    --resolve "${EMOTIONS_DIARY_ACCESS_HOST}:443:127.0.0.1" \
    "${url}"
}
