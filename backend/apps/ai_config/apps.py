"""AppConfig placeholder for the ai_config boundary (no domain yet)."""

from __future__ import annotations

from django.apps import AppConfig


class AiConfigConfig(AppConfig):
    """Minimal installable app — models and services come in later epics."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.ai_config"
    label = "ai_config"
    verbose_name = "AI config"
