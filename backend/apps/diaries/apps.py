"""AppConfig placeholder for the diaries boundary (no domain yet)."""

from __future__ import annotations

from django.apps import AppConfig


class DiariesConfig(AppConfig):
    """Minimal installable app — models and services come in later epics."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.diaries"
    label = "diaries"
    verbose_name = "Diaries"
