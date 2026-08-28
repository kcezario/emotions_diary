"""Django app configuration for the emotions bounded context."""

from __future__ import annotations

from django.apps import AppConfig


class EmotionsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.emotions"
    label = "emotions"
    verbose_name = "Emotions"
