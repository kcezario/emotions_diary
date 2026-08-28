"""Tests for the infrastructure health check endpoint.

The endpoint must report a fixed vocabulary of states and stay inert: no
traceback, SQL, filesystem path, task name, provider address or user content
may reach an unauthenticated visitor.
"""

from __future__ import annotations

import logging
import socket
from typing import Any

import pytest
from django.test import Client
from django.urls import reverse

from common.http import health as health_module

DISCLOSURE_MARKERS = (
    "Traceback",
    "traceback",
    "SELECT",
    "select 1",
    "sqlite",
    "postgresql",
    "psycopg",
    "/run/secrets",
    "/var/lib",
    "redis://",
    'File "',
    ".py",
    "celery",
    "task",
)

ALLOWED_COMPONENT_STATES = {"ok", "unavailable", "not_configured"}


class _RaisingCursor:
    """Cursor whose execution fails with a message that must never leak."""

    LEAKY_MESSAGE = (
        'connection to server at "10.0.0.5", port 5432 failed: '
        'password authentication failed for user "emotions_diary" '
        "(SELECT 1 at /run/secrets/db_password)"
    )

    def __enter__(self) -> _RaisingCursor:
        return self

    def __exit__(self, *exc_info: object) -> None:
        return None

    def execute(self, *args: object, **kwargs: object) -> None:
        raise RuntimeError(self.LEAKY_MESSAGE)


class _FailingConnection:
    def cursor(self) -> _RaisingCursor:
        return _RaisingCursor()


class _FailingConnections:
    def __getitem__(self, alias: str) -> _FailingConnection:
        return _FailingConnection()


@pytest.fixture
def unreachable_broker_url() -> str:
    """Return a broker URL bound to a closed local port."""
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    return f"redis://127.0.0.1:{port}/0"


def _payload(client: Client) -> dict[str, Any]:
    response = client.get(reverse("health"))
    return response.json()


@pytest.mark.django_db
def test_health_reports_ok_when_dependencies_answer(client: Client) -> None:
    response = client.get(reverse("health"))

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "checks": {"database": "ok"}}


@pytest.mark.django_db
def test_health_payload_exposes_only_status_and_checks(client: Client) -> None:
    payload = _payload(client)

    assert set(payload) == {"status", "checks"}
    assert payload["status"] in {"ok", "degraded"}
    assert set(payload["checks"]) <= {"database", "broker"}
    assert set(payload["checks"].values()) <= ALLOWED_COMPONENT_STATES


@pytest.mark.django_db
def test_health_is_reachable_without_authentication(client: Client) -> None:
    response = client.get(reverse("health"))

    assert response.status_code == 200
    assert "Set-Cookie" not in response or "sessionid" not in response.cookies


def test_health_reports_degraded_without_leaking_the_failure(
    client: Client,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    monkeypatch.setattr(health_module, "connections", _FailingConnections())

    with caplog.at_level(logging.WARNING):
        response = client.get(reverse("health"))

    body = response.content.decode()

    assert response.status_code == 503
    assert response.json() == {
        "status": "degraded",
        "checks": {"database": "unavailable"},
    }
    assert _RaisingCursor.LEAKY_MESSAGE not in body
    assert "10.0.0.5" not in body
    assert "emotions_diary" not in body
    for marker in DISCLOSURE_MARKERS:
        assert marker not in body

    logged = " ".join(record.getMessage() for record in caplog.records)
    assert "RuntimeError" in logged
    assert _RaisingCursor.LEAKY_MESSAGE not in logged
    assert "10.0.0.5" not in logged


@pytest.mark.django_db
def test_health_reports_unreachable_broker_without_exposing_its_address(
    client: Client,
    settings: Any,
    unreachable_broker_url: str,
) -> None:
    settings.HEALTH_CHECK_COMPONENTS = ("database", "broker")
    settings.BROKER_URL = unreachable_broker_url
    settings.HEALTH_CHECK_TIMEOUT_SECONDS = 1

    response = client.get(reverse("health"))
    body = response.content.decode()

    assert response.status_code == 503
    assert response.json()["checks"]["broker"] == "unavailable"
    assert unreachable_broker_url not in body
    assert "127.0.0.1" not in body


@pytest.mark.django_db
def test_health_reports_broker_not_configured_when_no_url_is_set(
    client: Client,
    settings: Any,
) -> None:
    settings.HEALTH_CHECK_COMPONENTS = ("database", "broker")
    settings.BROKER_URL = None

    assert _payload(client)["checks"]["broker"] == "not_configured"
