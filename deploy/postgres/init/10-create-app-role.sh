#!/bin/sh
# Creates the application role and its database on first initialisation.
#
# The application never connects as the database superuser. This role owns the
# application database, is not a superuser and does not bypass row-level
# security, so the policies added later apply to it.
#
# Runs once, from the official image's initialisation directory.
set -eu

: "${APP_DB_NAME:?APP_DB_NAME is required}"
: "${APP_DB_USER:?APP_DB_USER is required}"
: "${APP_DB_PASSWORD_FILE:?APP_DB_PASSWORD_FILE is required}"

if [ ! -s "${APP_DB_PASSWORD_FILE}" ]; then
  echo "Missing or empty application database password file at ${APP_DB_PASSWORD_FILE}" >&2
  exit 1
fi

# The password is read by psql straight from the mounted file into a quoted
# variable, so the value never appears in a shell argument or in SQL text.
psql --username "${POSTGRES_USER}" --dbname postgres --set ON_ERROR_STOP=on <<SQL
\set app_password \`cat ${APP_DB_PASSWORD_FILE}\`

CREATE ROLE "${APP_DB_USER}"
  LOGIN
  NOSUPERUSER
  NOCREATEDB
  NOCREATEROLE
  NOBYPASSRLS;

ALTER ROLE "${APP_DB_USER}" PASSWORD :'app_password';

CREATE DATABASE "${APP_DB_NAME}" OWNER "${APP_DB_USER}";

REVOKE ALL ON DATABASE "${APP_DB_NAME}" FROM PUBLIC;
GRANT CONNECT, TEMPORARY ON DATABASE "${APP_DB_NAME}" TO "${APP_DB_USER}";
SQL

echo "Application role and database created"
