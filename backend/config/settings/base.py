"""Shared Django settings for the Emotions Diary backend."""

from __future__ import annotations

from pathlib import Path

from common.utils.env import get_env_int

BASE_DIR = Path(__file__).resolve().parent.parent.parent

AUTH_USER_MODEL = "identity.User"

# Development and test convenience only. Deployment loads the real value from
# a secret file; see config/settings/deployment.py.
SECRET_KEY = "django-insecure-change-me-before-any-real-deploy"

DEBUG = False

ALLOWED_HOSTS: list[str] = []

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "apps.identity",
    "apps.diaries",
    "apps.emotions",
    "apps.pipeline",
    "apps.ai_config",
    "apps.media",
    "apps.providers",
    "apps.history",
    "apps.analytics",
    "apps.exports",
    "apps.notifications",
    "apps.audit",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# SQLite is a local convenience only; row-level security and row locking
# require PostgreSQL.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True

STATIC_URL = "static/"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}

# Session. Numeric values are configuration, not scattered literals.
SESSION_COOKIE_AGE = get_env_int("session_cookie_age", 28800)
SESSION_SAVE_EVERY_REQUEST = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

LOGIN_THROTTLE_ORIGIN_PER_MINUTE = get_env_int("login_throttle_origin_per_minute", 5)
LOGIN_THROTTLE_USERNAME_PER_HOUR = get_env_int("login_throttle_username_per_hour", 20)

# Dependencies reported by the health check. Deployment declares the full set.
HEALTH_CHECK_COMPONENTS = ("database",)

HEALTH_CHECK_TIMEOUT_SECONDS = 2

# Message broker transport. Only deployment points this at a running Redis.
BROKER_URL: str | None = None

# Runtime-neutral provider endpoints. No client, contract or call exists yet.
TRANSCRIPTION_ENDPOINT: str | None = None

LLM_ENDPOINT: str | None = None

# Root of the private data the backend owns. Deployment makes it configurable
# so an encrypted mount can host it without rewriting configuration.
PRIVATE_DATA_ROOT = BASE_DIR / "var" / "private"
