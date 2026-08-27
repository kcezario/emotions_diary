"""AppConfig placeholder for the providers boundary (no domain yet)."""

from __future__ import annotations

from django.apps import AppConfig


class ProvidersConfig(AppConfig):
    """Minimal installable app — models and services come in later epics."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.providers"
    label = "providers"
    verbose_name = "Providers"
