"""AppConfig placeholder for the identity boundary (no domain yet)."""

from __future__ import annotations

from django.apps import AppConfig


class IdentityConfig(AppConfig):
    """Minimal installable app — models and services come in later epics."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.identity"
    label = "identity"
    verbose_name = "Identity"
