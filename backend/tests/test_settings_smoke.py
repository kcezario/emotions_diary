"""Smoke tests for the Django settings and application registry."""

from __future__ import annotations

from django.conf import settings

import common


def test_django_settings_module_is_test() -> None:
    assert settings.SETTINGS_MODULE == "config.settings.test"


def test_debug_is_false_in_test_settings() -> None:
    assert settings.DEBUG is False


def test_boundary_apps_are_installed() -> None:
    expected = {
        "apps.identity",
        "apps.diaries",
        "apps.emotions",
        "apps.pipeline",
        "apps.ai_config",
        "apps.media",
        "apps.providers",
        "apps.history",
        "apps.analytics",
        "apps.exports",
        "apps.notifications",
        "apps.audit",
    }
    assert expected.issubset(set(settings.INSTALLED_APPS))


def test_common_package_is_importable() -> None:
    assert common.__doc__ is not None
