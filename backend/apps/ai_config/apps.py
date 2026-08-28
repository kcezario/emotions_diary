"""Django app configuration for the ai_config bounded context."""

from __future__ import annotations

from django.apps import AppConfig


class AiConfigConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.ai_config"
    label = "ai_config"
    verbose_name = "AI config"
