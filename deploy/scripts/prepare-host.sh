#!/usr/bin/env bash
# Prepares the host directories and secret files the stack needs.
#
# Idempotent: existing files are left untouched. Secret values are generated
# locally, written outside the repository and never printed. No privilege
# escalation is required.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEPLOY_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${DEPLOY_DIR}/.env"

if [ ! -f "${ENV_FILE}" ]; then
  printf 'error: %s not found. Copy .env.example to .env and edit it first.\n' "${ENV_FILE}" >&2
  exit 1
fi

# shellcheck disable=SC1090
set -a
. "${ENV_FILE}"
set +a

: "${EMOTIONS_DIARY_SECRETS_DIR:?set EMOTIONS_DIARY_SECRETS_DIR in deploy/.env}"
: "${EMOTIONS_DIARY_POSTGRES_DATA_PATH:?set EMOTIONS_DIARY_POSTGRES_DATA_PATH in deploy/.env}"

# Secret files are readable by anyone who can reach them, because the services
# read them as their own users inside the containers. Access is restricted by
# the enclosing directory, which stays owner-only.
SECRET_FILE_MODE=444

generate_secret() {
  local path="$1"
  if [ -s "${path}" ]; then
    chmod "${SECRET_FILE_MODE}" "${path}"
    printf 'secret already present: %s (left untouched)\n' "$(basename "${path}")"
    return
  fi
  umask 077
  if command -v openssl >/dev/null 2>&1; then
    openssl rand -base64 48 | tr -d '\n=/+' >"${path}"
  else
    tr -dc 'A-Za-z0-9' </dev/urandom | head -c 50 >"${path}"
  fi
  chmod "${SECRET_FILE_MODE}" "${path}"
  printf 'secret generated: %s\n' "$(basename "${path}")"
}

printf 'Secrets directory: %s\n' "${EMOTIONS_DIARY_SECRETS_DIR}"
mkdir -p "${EMOTIONS_DIARY_SECRETS_DIR}"
chmod 700 "${EMOTIONS_DIARY_SECRETS_DIR}"

for name in secret_key db_password db_superuser_password; do
  generate_secret "${EMOTIONS_DIARY_SECRETS_DIR}/${name}"
done

printf '\nDatabase data directory: %s\n' "${EMOTIONS_DIARY_POSTGRES_DATA_PATH}"
mkdir -p "${EMOTIONS_DIARY_POSTGRES_DATA_PATH}"
# The directory may already belong to the database service, in which case this
# host cannot change its mode. The cluster itself lives in a subdirectory the
# service creates and restricts on its own.
chmod 700 "${EMOTIONS_DIARY_POSTGRES_DATA_PATH}" 2>/dev/null \
  || printf 'note: permissions left as they are (directory is owned by the database service)\n'

owner="$(stat -c '%u:%g' "${EMOTIONS_DIARY_POSTGRES_DATA_PATH}")"
configured="${EMOTIONS_DIARY_POSTGRES_USER_ID:-70:70}"

printf 'Data directory owner on this host: %s\n' "${owner}"
printf 'Configured EMOTIONS_DIARY_POSTGRES_USER_ID: %s\n' "${configured}"

if [ "${owner}" != "${configured}" ]; then
  cat <<EOF

Note: the two values differ. That is expected where the container runtime maps
ownership of shared directories. If the database then fails to start with a
permission error on its data directory, set in deploy/.env:

  EMOTIONS_DIARY_POSTGRES_USER_ID=${owner}
EOF
fi

cat <<EOF

Host prepared. Next:

  docker compose -f deploy/compose.yaml up -d --build

Rotating a secret: replace the file content and restart the affected service.
Changing the database password after first initialisation also requires an
ALTER ROLE in PostgreSQL; see deploy/README.md.
EOF
