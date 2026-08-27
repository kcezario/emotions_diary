"""AppConfig placeholder for the emotions boundary (no domain yet)."""

from __future__ import annotations

from django.apps import AppConfig


class EmotionsConfig(AppConfig):
    """Minimal installable app — models and services come in later epics."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.emotions"
    label = "emotions"
    verbose_name = "Emotions"
