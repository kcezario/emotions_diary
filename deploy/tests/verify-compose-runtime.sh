#!/usr/bin/env bash
# Runtime and lifecycle checks for the deployment composition.
# Never prints secret file contents. Restores deploy/.env and secret files.
#
# Usage:
#   ./deploy/tests/verify-compose-runtime.sh            # runtime on the current stack
#   ./deploy/tests/verify-compose-runtime.sh lifecycle  # from-zero, persist, address,
#                                                       # rotation, missing secret, degrade
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
# shellcheck source=compose-check-lib.sh
. "${SCRIPT_DIR}/compose-check-lib.sh"

cd "${ROOT}"
load_deploy_env

WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/compose-verify.XXXXXX")"
ENV_BACKUP="${WORKDIR}/env.backup"
cp "${ENV_FILE}" "${ENV_BACKUP}"

SECRET_KEY_BACKUP="${WORKDIR}/secret_key.backup"
cp "${EMOTIONS_DIARY_SECRETS_DIR}/secret_key" "${SECRET_KEY_BACKUP}"

RESTORE_SECRET_KEY=0
MOVED_SECRET_KEY=""

restore_all() {
  set +e
  if [ -n "${MOVED_SECRET_KEY}" ] && [ ! -f "${EMOTIONS_DIARY_SECRETS_DIR}/secret_key" ]; then
    mv "${MOVED_SECRET_KEY}" "${EMOTIONS_DIARY_SECRETS_DIR}/secret_key" 2>/dev/null
  fi
  if [ "${RESTORE_SECRET_KEY}" -eq 1 ] && [ -f "${SECRET_KEY_BACKUP}" ] && [ -f "${EMOTIONS_DIARY_SECRETS_DIR}/secret_key" ]; then
    chmod u+w "${EMOTIONS_DIARY_SECRETS_DIR}/secret_key" 2>/dev/null
    cat "${SECRET_KEY_BACKUP}" >"${EMOTIONS_DIARY_SECRETS_DIR}/secret_key"
    chmod 444 "${EMOTIONS_DIARY_SECRETS_DIR}/secret_key"
  fi
  cp "${ENV_BACKUP}" "${ENV_FILE}"
  unload_compose_env
  "${COMPOSE[@]}" start postgres redis >/dev/null 2>&1
  "${COMPOSE[@]}" up -d >/dev/null 2>&1
  set -e
}

trap restore_all EXIT

assert_no_secret_in_text() {
  local label="$1"
  local text="$2"
  local name value
  for name in secret_key db_password db_superuser_password; do
    value="$(tr -d '\n' < "${EMOTIONS_DIARY_SECRETS_DIR}/${name}")"
    if [ -n "${value}" ] && printf '%s' "${text}" | grep -F -q "${value}"; then
      fail "${label} leaked the value of ${name}"
    fi
  done
}

phase_runtime() {
  printf '\n==> published ports and LAN reachability of internal services\n'
  local published
  published="$(docker ps --filter "name=emotions-diary-caddy" --format '{{.Ports}}')"
  printf '%s\n' "${published}"
  printf '%s' "${published}" | grep -q '443' || fail "edge is not publishing 443"
  printf '%s' "${published}" | grep -q '80' || fail "edge is not publishing 80"

  for svc in backend postgres redis; do
    local ports
    ports="$(docker ps --filter "name=emotions-diary-${svc}" --format '{{.Ports}}')"
    printf '%s ports: %s\n' "${svc}" "${ports}"
    if printf '%s' "${ports}" | grep -qE '0\.0\.0\.0:|:::[0-9]+'; then
      fail "${svc} publishes a port on all interfaces"
    fi
  done
  pass "only the edge publishes host ports"

  python3 - "${EMOTIONS_DIARY_ACCESS_HOST}" <<'PY'
import socket, sys
host = sys.argv[1]
for port in (5432, 6379, 8000):
    s = socket.socket()
    s.settimeout(2)
    try:
        s.connect((host, port))
    except OSError:
        pass
    else:
        s.close()
        sys.exit(f"{host}:{port} accepted a connection (must not be on the LAN)")
    finally:
        s.close()
print("internal ports closed on the access address")
PY
  pass "PostgreSQL, Redis and backend do not accept connections on the access address"

  printf '\n==> backend reaches database and broker by service name\n'
  local hosts
  hosts="$("${COMPOSE[@]}" exec -T backend python - <<'PY'
from django.conf import settings
from urllib.parse import urlparse
print(settings.DATABASES["default"]["HOST"])
print(urlparse(settings.BROKER_URL).hostname)
PY
)"
  printf '%s\n' "${hosts}"
  echo "${hosts}" | head -n1 | grep -qx postgres || fail "database host is not the service name postgres"
  echo "${hosts}" | tail -n1 | grep -qx redis || fail "broker host is not the service name redis"
  "${COMPOSE[@]}" exec -T backend python - <<'PY'
from django.db import connection
connection.ensure_connection()
print("database_connection=ok")
PY
  pass "backend uses service names postgres and redis (not LAN addresses)"

  printf '\n==> certificate issued by Caddy internal CA\n'
  local cert_txt
  cert_txt="$(echo | openssl s_client -connect 127.0.0.1:443 \
    -servername "${EMOTIONS_DIARY_ACCESS_HOST}" 2>/dev/null \
    | openssl x509 -noout -issuer -subject -ext subjectAltName)"
  printf '%s\n' "${cert_txt}"
  printf '%s' "${cert_txt}" | grep -qi 'Caddy Local Authority' \
    || fail "issuer is not Caddy Local Authority"
  printf '%s' "${cert_txt}" | grep -F -q "${EMOTIONS_DIARY_ACCESS_HOST}" \
    || fail "certificate SAN/subject does not include the configured access address"
  printf '%s' "${cert_txt}" | grep -qiE "Let's Encrypt|ZeroSSL|Google Trust" \
    && fail "certificate looks like a public CA" || true
  pass "certificate: Caddy internal CA for the configured address (checked via loopback+SNI, not LAN proof)"

  printf '\n==> health via loopback (not LAN acceptance)\n'
  local body
  body="$(health_via_loopback)"
  printf '%s\n' "${body}"
  assert_no_secret_in_text "health payload" "${body}"
  printf '%s' "${body}" | grep -q '"status": "ok"' \
    || printf '%s' "${body}" | grep -q '"status":"ok"' \
    || fail "health payload is not ok"
  printf '%s' "${body}" | grep -qiE 'traceback|SELECT |/home/|/run/secrets' \
    && fail "health payload looks like it leaked internals" || true
  pass "health is ok through loopback with the configured Host; no secret in payload"

  printf '\n==> no Whisper/LLM runtime required\n'
  if pgrep -af -i 'whisper|ollama|vllm|llama\.cpp|lmstudio|faster-whisper' \
    | grep -vE "pgrep|verify-compose"; then
    printf 'note: a matching process exists on the host; the stack must still be healthy without depending on it\n'
  else
    pass "no Whisper/LLM-looking process on the host"
  fi
  "${COMPOSE[@]}" config --services | grep -qiE 'whisper|llm|ollama|vllm' \
    && fail "a provider service is enabled in Compose" || true
  pass "composition does not include a provider service"

  printf '\n==> restart counts (no restart loop)\n'
  restart_counts
  pass "restart counts are bounded"
}

phase_from_zero() {
  printf '\n==> start from a stopped stack (volumes kept)\n'
  "${COMPOSE[@]}" down
  "${COMPOSE[@]}" up -d --build
  wait_healthy 300
  restart_counts
  pass "from a stopped stack, all services became healthy without a restart loop"
}

phase_persist() {
  printf '\n==> persistence across down/up without removing volumes\n'
  docker compose -f "${ROOT}/deploy/compose.yaml" cp \
    caddy:/data/caddy/pki/authorities/local/root.crt "${WORKDIR}/root-before.crt"
  local fp_before
  fp_before="$(openssl x509 -in "${WORKDIR}/root-before.crt" -noout -fingerprint -sha256)"
  "${COMPOSE[@]}" exec -T postgres \
    psql -U postgres -d "${EMOTIONS_DIARY_DB_NAME:-emotions_diary}" \
    -c "CREATE TABLE IF NOT EXISTS compose_persist_marker (k text PRIMARY KEY); INSERT INTO compose_persist_marker VALUES ('persist') ON CONFLICT DO NOTHING;"

  "${COMPOSE[@]}" down
  "${COMPOSE[@]}" up -d
  wait_healthy 180

  docker compose -f "${ROOT}/deploy/compose.yaml" cp \
    caddy:/data/caddy/pki/authorities/local/root.crt "${WORKDIR}/root-after.crt"
  local fp_after
  fp_after="$(openssl x509 -in "${WORKDIR}/root-after.crt" -noout -fingerprint -sha256)"
  [ "${fp_before}" = "${fp_after}" ] || fail "CA root fingerprint changed after down/up (volume was not preserved)"
  local marker
  marker="$("${COMPOSE[@]}" exec -T postgres \
    psql -U postgres -d "${EMOTIONS_DIARY_DB_NAME:-emotions_diary}" -tAc \
    "SELECT k FROM compose_persist_marker WHERE k='persist'")"
  [ "${marker}" = "persist" ] || fail "PostgreSQL marker row missing after down/up"
  "${COMPOSE[@]}" exec -T postgres \
    psql -U postgres -d "${EMOTIONS_DIARY_DB_NAME:-emotions_diary}" \
    -c "DROP TABLE IF EXISTS compose_persist_marker;"
  pass "PostgreSQL data and Caddy CA root survived down/up without -v"
}

phase_address() {
  printf '\n==> changing the access address in deploy/.env propagates\n'
  local original="${EMOTIONS_DIARY_ACCESS_HOST}"
  local probe="192.0.2.99"
  sed -i "s/^EMOTIONS_DIARY_ACCESS_HOST=.*/EMOTIONS_DIARY_ACCESS_HOST=${probe}/" "${ENV_FILE}"
  unload_compose_env
  "${COMPOSE[@]}" up -d --build
  wait_healthy 180

  local hosts origins secure
  hosts="$("${COMPOSE[@]}" exec -T backend python - <<'PY'
from django.conf import settings
print(",".join(settings.ALLOWED_HOSTS))
print(",".join(settings.CSRF_TRUSTED_ORIGINS))
print(str(settings.SESSION_COOKIE_SECURE).lower())
print(str(settings.CSRF_COOKIE_SECURE).lower())
PY
)"
  printf '%s\n' "${hosts}"
  echo "${hosts}" | sed -n '1p' | grep -qx "${probe}" \
    || fail "ALLOWED_HOSTS did not follow the configured address"
  echo "${hosts}" | sed -n '2p' | grep -q "${probe}" \
    || fail "CSRF_TRUSTED_ORIGINS did not follow the configured address"
  echo "${hosts}" | sed -n '3p' | grep -qx true \
    || fail "SESSION_COOKIE_SECURE is not true"
  echo "${hosts}" | sed -n '4p' | grep -qx true \
    || fail "CSRF_COOKIE_SECURE is not true"

  local cert_txt
  cert_txt="$(echo | openssl s_client -connect 127.0.0.1:443 \
    -servername "${probe}" 2>/dev/null \
    | openssl x509 -noout -issuer -ext subjectAltName)"
  printf '%s\n' "${cert_txt}"
  printf '%s' "${cert_txt}" | grep -F -q "${probe}" \
    || fail "edge certificate did not follow the configured address"
  printf '%s' "${cert_txt}" | grep -qi 'Caddy Local Authority' \
    || fail "issuer is not Caddy Local Authority after address change"

  cp "${ENV_BACKUP}" "${ENV_FILE}"
  unload_compose_env
  "${COMPOSE[@]}" up -d --build
  wait_healthy 180
  load_deploy_env
  [ "${EMOTIONS_DIARY_ACCESS_HOST}" = "${original}" ] \
    || fail "failed to restore original access address"
  pass "access address from deploy/.env feeds Caddy SAN, ALLOWED_HOSTS, CSRF and Secure cookies"
}

phase_rotation() {
  printf '\n==> rotating secret_key and restarting backend\n'
  local before after tmp
  before="$(secret_sha secret_key)"
  RESTORE_SECRET_KEY=1
  tmp="${WORKDIR}/secret_key.new"
  umask 077
  if command -v openssl >/dev/null 2>&1; then
    openssl rand -base64 48 | tr -d '\n=/+' >"${tmp}"
  else
    tr -dc 'A-Za-z0-9' </dev/urandom | head -c 50 >"${tmp}"
  fi
  chmod 444 "${tmp}"
  chmod u+w "${EMOTIONS_DIARY_SECRETS_DIR}/secret_key"
  cat "${tmp}" >"${EMOTIONS_DIARY_SECRETS_DIR}/secret_key"
  chmod 444 "${EMOTIONS_DIARY_SECRETS_DIR}/secret_key"
  rm -f "${tmp}"
  after="$(secret_sha secret_key)"
  [ "${before}" != "${after}" ] || fail "secret_key file hash did not change"
  "${COMPOSE[@]}" restart backend
  wait_healthy 180
  local body
  body="$(health_via_loopback)"
  assert_no_secret_in_text "health after rotation" "${body}"
  printf '%s' "${body}" | grep -q '"status"' || fail "backend did not serve health after rotation"
  cp "${SECRET_KEY_BACKUP}" "${WORKDIR}/secret_key.restore"
  chmod u+w "${EMOTIONS_DIARY_SECRETS_DIR}/secret_key"
  cat "${WORKDIR}/secret_key.restore" >"${EMOTIONS_DIARY_SECRETS_DIR}/secret_key"
  chmod 444 "${EMOTIONS_DIARY_SECRETS_DIR}/secret_key"
  RESTORE_SECRET_KEY=0
  "${COMPOSE[@]}" restart backend
  wait_healthy 180
  pass "new secret_key is in effect after restart; original restored"
}

phase_missing_secret() {
  printf '\n==> start without a required secret file fails explicitly\n'
  local empty tmpenv err code logs
  empty="$(mktemp -d "${WORKDIR}/empty-secrets.XXXXXX")"
  tmpenv="${WORKDIR}/env.missing-secrets"
  sed "s|^EMOTIONS_DIARY_SECRETS_DIR=.*|EMOTIONS_DIARY_SECRETS_DIR=${empty}|" \
    "${ENV_FILE}" >"${tmpenv}"
  unload_compose_env
  set +e
  err="$("${COMPOSE[@]}" --env-file "${tmpenv}" up -d --force-recreate --no-deps backend 2>&1)"
  code=$?
  set -e
  load_deploy_env
  printf '%s\n' "${err}" | sed '/^$/d' | head -n 40
  assert_no_secret_in_text "compose error" "${err}"
  sleep 5
  logs="$("${COMPOSE[@]}" logs --tail 80 backend 2>&1 || true)"
  assert_no_secret_in_text "backend logs" "${logs}"
  printf '%s\n' "${logs}" | tail -n 30
  if printf '%s' "${err}${logs}" | grep -qiE 'does not exist|missing required secret|secret_key|Is a directory|No such file'; then
    pass "start without secret files fails; the error names the secret, not its value"
  else
    unload_compose_env
    "${COMPOSE[@]}" up -d --force-recreate --no-deps backend >/dev/null 2>&1 || true
    fail "stack did not fail explicitly when secret files were absent"
  fi
  unload_compose_env
  "${COMPOSE[@]}" up -d --force-recreate --no-deps backend
  wait_healthy 180
}

phase_degrade() {
  printf '\n==> PostgreSQL stopped: backend reports degraded, no private content\n'
  "${COMPOSE[@]}" stop postgres
  sleep 8
  local body
  body="$(health_via_loopback || true)"
  printf '%s\n' "${body}"
  assert_no_secret_in_text "degraded health (postgres)" "${body}"
  printf '%s' "${body}" | grep -qiE 'traceback|SELECT |psycopg|/var/lib/postgresql' \
    && fail "degraded health leaked internals with PostgreSQL down" || true
  if printf '%s' "${body}" | grep -q '"status": "ok"'; then
    fail "health still ok with PostgreSQL stopped"
  fi
  local bstatus
  bstatus="$("${COMPOSE[@]}" ps backend --format '{{.Health}}')"
  printf 'backend health=%s\n' "${bstatus}"
  pass "PostgreSQL down is visible as not-ok / unhealthy without private content"

  "${COMPOSE[@]}" start postgres
  wait_healthy 180

  printf '\n==> Redis stopped: backend reports degraded, then restore\n'
  "${COMPOSE[@]}" stop redis
  sleep 8
  body="$(health_via_loopback || true)"
  printf '%s\n' "${body}"
  assert_no_secret_in_text "degraded health (redis)" "${body}"
  if printf '%s' "${body}" | grep -q '"status": "ok"'; then
    fail "health still ok with Redis stopped"
  fi
  pass "Redis down is visible as not-ok without private content"
  "${COMPOSE[@]}" start redis
  wait_healthy 180
  pass "baseline restored after dependency degradation"
}

case "${1:-runtime}" in
  runtime)
    wait_healthy 60
    phase_runtime
    ;;
  lifecycle)
    phase_from_zero
    wait_healthy 60
    phase_runtime
    phase_persist
    phase_address
    phase_rotation
    phase_missing_secret
    phase_degrade
    ;;
  from-zero) phase_from_zero ;;
  persist) phase_persist ;;
  address) phase_address ;;
  rotation) phase_rotation ;;
  missing-secret) phase_missing_secret ;;
  degrade) phase_degrade ;;
  *)
    printf 'usage: %s [runtime|lifecycle|from-zero|persist|address|rotation|missing-secret|degrade]\n' "$0" >&2
    exit 2
    ;;
esac

printf '\nverify-compose-runtime (%s): passed\n' "${1:-runtime}"
