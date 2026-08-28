"""Test settings (pytest + pytest-django).

Suites covering RLS, row locking, JSONB semantics or concurrent transactions
must run against a real PostgreSQL instance; SQLite cannot reproduce those
behaviours.
"""

from __future__ import annotations

from config.settings.base import *  # noqa: F403

DEBUG = False

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]
