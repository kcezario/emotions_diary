# Application image. Build context is the repository root.

FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.11.14 /uv /usr/local/bin/uv

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH=/opt/venv/bin:$PATH

WORKDIR /app

COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# The application server belongs to deployment, not to the application's own
# dependency set, so it is installed here rather than declared in the project.
RUN uv pip install --python /opt/venv gunicorn==23.0.0

COPY backend/ ./
COPY deploy/backend/entrypoint.sh /usr/local/bin/entrypoint.sh
COPY deploy/backend/healthcheck.py /usr/local/bin/healthcheck.py

RUN chmod +x /usr/local/bin/entrypoint.sh \
    && useradd --system --uid 10001 --home /nonexistent --shell /usr/sbin/nologin app \
    && mkdir -p /var/lib/emotions-diary/private \
    && chown -R app:app /var/lib/emotions-diary

USER app

EXPOSE 8000

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
