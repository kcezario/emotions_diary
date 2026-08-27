"""AppConfig placeholder for the exports boundary (no domain yet)."""

from __future__ import annotations

from django.apps import AppConfig


class ExportsConfig(AppConfig):
    """Minimal installable app — models and services come in later epics."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.exports"
    label = "exports"
    verbose_name = "Exports"
