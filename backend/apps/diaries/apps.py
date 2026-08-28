"""Django app configuration for the diaries bounded context."""

from __future__ import annotations

from django.apps import AppConfig


class DiariesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.diaries"
    label = "diaries"
    verbose_name = "Diaries"
