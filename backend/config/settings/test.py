"""Test settings baseline (pytest + pytest-django).

Critical future suites (RLS, row locking, JSONB semantics, concurrent
transactions) MUST use a real PostgreSQL instance — SQLite is not a permanent
test strategy for those behaviours (Architecture / Stack / Diretrizes).
E0 baseline may still inherit the scaffold SQLite DATABASES from base settings.
"""

from __future__ import annotations

from config.settings.base import *  # noqa: F403

DEBUG = False

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]
