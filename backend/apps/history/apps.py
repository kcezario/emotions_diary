"""AppConfig placeholder for the history boundary (no domain yet)."""

from __future__ import annotations

from django.apps import AppConfig


class HistoryConfig(AppConfig):
    """Minimal installable app — models and services come in later epics."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.history"
    label = "history"
    verbose_name = "History"
