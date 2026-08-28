#!/usr/bin/env bash
# Static checks of the deployment composition: compose schema, secrets not
# versioned, access address not a code literal, provider slot disabled,
# gitignore, documented host prerequisites. Does not start or stop the stack.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
# shellcheck source=compose-check-lib.sh
. "${SCRIPT_DIR}/compose-check-lib.sh"

cd "${ROOT}"

printf '\n==> compose config\n'
"${COMPOSE[@]}" config --quiet
pass "compose.yaml interpolates and validates"

printf '\n==> declared services, healthchecks, ports, volumes\n'
CFG="$("${COMPOSE[@]}" config)"
for svc in caddy backend postgres redis; do
  echo "${CFG}" | grep -qE "^  ${svc}:" || fail "service missing: ${svc}"
done
pass "services: caddy, backend, postgres, redis"

echo "${CFG}" | grep -q 'image: postgres:17' || fail "PostgreSQL is not 17.x"
pass "PostgreSQL image is 17.x"

for svc in caddy backend postgres redis; do
  echo "${CFG}" | grep -A80 "^  ${svc}:" | grep -q 'healthcheck:' \
    || fail "healthcheck missing on ${svc}"
done
pass "healthchecks declared on all four services"

echo "${CFG}" | grep -A40 '^  postgres:' | grep -q 'published:' \
  && fail "PostgreSQL publishes a port" || true
echo "${CFG}" | grep -A40 '^  redis:' | grep -q 'published:' \
  && fail "Redis publishes a port" || true
echo "${CFG}" | grep -A40 '^  backend:' | grep -q 'published:' \
  && fail "backend publishes a port" || true
pass "PostgreSQL, Redis and backend publish no ports"

echo "${CFG}" | grep -A40 '^  caddy:' | grep -q 'published:' \
  || fail "edge does not publish ports"
pass "only the edge publishes ports (compose config)"

echo "${CFG}" | grep -q 'caddy_data:' || fail "named volume caddy_data missing"
echo "${CFG}" | grep -q 'postgres_data:' || fail "volume postgres_data missing"
pass "caddy_data (named) and postgres_data (configurable bind) present"

echo "${CFG}" | grep -qiE 'gpus:|nvidia|device_requests' \
  && fail "Compose reserves a GPU" || true
pass "Compose does not require a GPU"

printf '\n==> optional containerised provider slot is absent by default\n'
SERVICES="$("${COMPOSE[@]}" config --services)"
echo "${SERVICES}" | grep -qx caddy
echo "${SERVICES}" | grep -qx backend
echo "${SERVICES}" | grep -qx postgres
echo "${SERVICES}" | grep -qx redis
COUNT="$(echo "${SERVICES}" | grep -c .)"
[ "${COUNT}" -eq 4 ] || fail "unexpected extra service in default composition: ${SERVICES}"
grep -q 'Optional slot for a containerised provider' "${ROOT}/deploy/compose.yaml" \
  || fail "compose.yaml does not document the optional provider slot"
pass "default services are the four; provider slot documented and disabled"

printf '\n==> Caddyfile uses internal CA and configured address\n'
CADDY="${ROOT}/deploy/caddy/Caddyfile"
grep -q 'issuer internal' "${CADDY}" || fail "Caddyfile is not tls internal"
grep -q '{$EMOTIONS_DIARY_ACCESS_HOST}' "${CADDY}" \
  || fail "Caddyfile does not take the access address from configuration"
grep -qE 'https://[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' "${CADDY}" \
  && fail "Caddyfile contains a literal address" || true
pass "Caddyfile: tls internal, access address from environment"

printf '\n==> access address is not a literal in production sources\n'
# TEST-NET in .env.example is a documented placeholder, not an installation address.
# Only tracked files: deploy/.env is local configuration, never versioned.
if git grep -nE '192\.168\.[0-9]+\.[0-9]+|10\.[0-9]+\.[0-9]+\.[0-9]+' \
  -- deploy backend/config \
  ':!deploy/.env.example' ':!*.example.yaml' \
  | grep -vE 'test_deployment|192\.0\.2\.|CHANGE_ME|127\.0\.0\.1' ; then
  fail "installation-looking address literal in production sources"
fi
pass "no LAN/installation address literal in deploy/ or deployment settings"

printf '\n==> secrets not versioned; gitignore covers local paths\n'
git check-ignore -q deploy/.env || fail "deploy/.env is not gitignored"
git check-ignore -q deploy/config/defaults.yaml \
  || fail "deploy/config/defaults.yaml is not gitignored"
git check-ignore -q deploy/secrets/secret_key \
  || fail "deploy/secrets/ is not gitignored"
pass ".gitignore covers deploy/.env, defaults.yaml and deploy/secrets/"

if git ls-files --error-unmatch deploy/.env >/dev/null 2>&1; then
  fail "deploy/.env is tracked"
fi
if git ls-files | grep -E '(^|/)\.env$|/secret_key$|/db_password$|/db_superuser_password$'; then
  fail "a secret or local env file is tracked"
fi
pass "no local env or secret file is tracked"

# Placeholders in examples must not look usable.
grep -q 'CHANGE_ME' "${ROOT}/deploy/.env.example" \
  || fail ".env.example has no unusable path placeholder"
grep -q '192.0.2.10' "${ROOT}/deploy/.env.example" \
  || fail ".env.example should use a documentation address, not a real host"
pass "example files use unusable placeholders"

load_deploy_env
SECRETS_ABS="$(cd "${EMOTIONS_DIARY_SECRETS_DIR}" && pwd)"
case "${SECRETS_ABS}" in
  "${ROOT}"/*) fail "secrets directory sits inside the repository: ${SECRETS_ABS}" ;;
esac
pass "secrets directory is outside the repository"

for name in secret_key db_password db_superuser_password; do
  h="$(secret_sha "${name}")"
  if git grep -F -q "${h}"; then
    fail "hash of ${name} appears in the tracked tree"
  fi
done
pass "hashes of live secret files do not appear in git"

printf '\n==> documented host prerequisites and device-release / address-change\n'
README="${ROOT}/deploy/README.md"
grep -q 'networkingMode=mirrored' "${README}" || fail "README missing WSL2 mirrored mode"
grep -q 'private' "${README}" || fail "README missing private-network prerequisite"
grep -q 'inbound' "${README}" || fail "README missing inbound firewall rule"
grep -q 'second device' "${README}" || fail "README missing second-device verification"
grep -q 'Certificate Trust' "${README}" || fail "README missing iOS Certificate Trust step"
grep -q 'EMOTIONS_DIARY_ACCESS_HOST' "${README}" || fail "README missing address-change source"
grep -q 'caddy_data' "${README}" || fail "README missing caddy volume warning"
grep -q 'host.docker.internal' "${README}" || fail "README missing container-to-host path"
pass "operational README covers host prerequisites, device release, address change, CA volume"

printf '\n==> local quality-gate scripts still present\n'
[ -x "${ROOT}/deploy/scripts/ci-local.sh" ] || fail "ci-local.sh missing"
[ -x "${ROOT}/deploy/scripts/ci-e2e.sh" ] || fail "ci-e2e.sh missing"
pass "ci-local.sh and ci-e2e.sh still present under deploy/scripts/"

printf '\nverify-compose-static: passed\n'
