"""Deployment settings for the single-host composed environment.

Every value that changes between installations comes from configuration:
secrets from files mounted outside the repository, everything else from the
environment. The access address is the single source that feeds
``ALLOWED_HOSTS``, CSRF trust and the ``Secure`` cookies, so it is never
written as a literal here.
"""

from __future__ import annotations

from pathlib import Path

from common.security.secrets import read_secret
from common.utils.env import get_env, get_env_int, require_env
from config.settings.base import *  # noqa: F403

DEBUG = False

SECRET_KEY = read_secret("secret_key")

# Access address (DHCP-assigned host address or local name). Changing it here
# is the only edit needed on the application side.
ACCESS_HOST = require_env("access_host")
ACCESS_PORT = get_env_int("access_port", 443)
ACCESS_ORIGIN = (
    f"https://{ACCESS_HOST}"
    if ACCESS_PORT == 443
    else f"https://{ACCESS_HOST}:{ACCESS_PORT}"
)

ALLOWED_HOSTS = [ACCESS_HOST]

CSRF_TRUSTED_ORIGINS = [ACCESS_ORIGIN]

# TLS is terminated at the edge, which forwards the original scheme.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Lax"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": get_env("db_name", "emotions_diary"),
        "USER": get_env("db_user", "emotions_diary"),
        "PASSWORD": read_secret("db_password"),
        "HOST": get_env("db_host", "postgres"),
        "PORT": get_env("db_port", "5432"),
        "CONN_MAX_AGE": get_env_int("db_conn_max_age", 60),
    }
}

# Redis carries queued work only; it is never a source of truth.
BROKER_URL = get_env("broker_url", "redis://redis:6379/0")

HEALTH_CHECK_COMPONENTS = ("database", "broker")

# Provider endpoints may point at services running on the host, outside the
# composed environment. Configuration only — no client, contract or call.
TRANSCRIPTION_ENDPOINT = get_env("transcription_endpoint")

LLM_ENDPOINT = get_env("llm_endpoint")

PRIVATE_DATA_ROOT = Path(
    get_env("private_data_root", "/var/lib/emotions-diary/private")
)
