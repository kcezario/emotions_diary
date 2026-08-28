#!/bin/sh
# Applies database migrations, then starts the application server.
# Migrations run on every start and are idempotent, which keeps a fresh host
# and an existing installation on the same reproducible path.
set -eu

echo "Applying database migrations"
python manage.py migrate --noinput

echo "Starting application server"
exec gunicorn config.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers "${GUNICORN_WORKERS:-3}" \
  --timeout "${GUNICORN_TIMEOUT:-60}" \
  --access-logfile - \
  --error-logfile -
