"""AppConfig placeholder for the pipeline boundary (no domain yet)."""

from __future__ import annotations

from django.apps import AppConfig


class PipelineConfig(AppConfig):
    """Minimal installable app — models and services come in later epics."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.pipeline"
    label = "pipeline"
    verbose_name = "Pipeline"
