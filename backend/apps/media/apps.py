"""AppConfig placeholder for the media boundary (no domain yet)."""

from __future__ import annotations

from django.apps import AppConfig


class MediaConfig(AppConfig):
    """Minimal installable app — models and services come in later epics."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.media"
    label = "media"
    verbose_name = "Media"
