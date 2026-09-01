"""Tests for session authentication endpoints."""

from __future__ import annotations

import pytest
from django.conf import settings
from django.test import override_settings

from apps.identity.api.views import INVALID_CREDENTIALS_MESSAGE


@pytest.mark.django_db
def test_session_cookie_age_defaults_to_eight_hours() -> None:
    assert settings.SESSION_COOKIE_AGE == 28800
    assert settings.SESSION_SAVE_EVERY_REQUEST is True


@pytest.mark.django_db
def test_deployment_settings_enable_secure_session_cookies(
    write_secret,
    load_deployment_settings,
) -> None:
    write_secret("secret_key", "deployment-secret")
    write_secret("db_password", "deployment-db-password")
    deployment = load_deployment_settings({"access_host": "192.168.0.10"})

    assert deployment.SESSION_COOKIE_SECURE is True
    assert deployment.SESSION_COOKIE_HTTPONLY is True
    assert deployment.SESSION_COOKIE_SAMESITE == "Lax"
    assert deployment.CSRF_COOKIE_SECURE is True


@pytest.mark.django_db
@override_settings(SESSION_COOKIE_SECURE=True)
def test_login_sets_session_cookie(csrf_api_client, make_user, user_password) -> None:
    user = make_user(username="loginok")

    response = csrf_api_client.post(
        "/api/v1/auth/login/",
        {"username": user.username, "password": user_password},
        format="json",
    )

    assert response.status_code == 200
    assert "sessionid" in response.cookies
    assert response.cookies["sessionid"]["secure"] is True
    payload = response.json()
    assert payload["user"]["username"] == user.username
    assert payload["preferences"]["language_code"] == "pt-BR"
    assert "token" not in payload
    assert "password" not in payload


@pytest.mark.django_db
def test_login_failure_returns_generic_error(csrf_api_client, make_user) -> None:
    user = make_user(username="knownuser")

    wrong_password = csrf_api_client.post(
        "/api/v1/auth/login/",
        {"username": user.username, "password": "wrong-password"},
        format="json",
    )
    unknown_user = csrf_api_client.post(
        "/api/v1/auth/login/",
        {"username": "nobody", "password": "wrong-password"},
        format="json",
    )

    assert wrong_password.status_code == 400
    assert unknown_user.status_code == 400
    assert wrong_password.json() == {"detail": INVALID_CREDENTIALS_MESSAGE}
    assert unknown_user.json() == {"detail": INVALID_CREDENTIALS_MESSAGE}


@pytest.mark.django_db
def test_logout_invalidates_session(authenticated_api_client) -> None:
    client, user = authenticated_api_client

    assert client.get("/api/v1/auth/session/").status_code == 200

    logout = client.post("/api/v1/auth/logout/")
    assert logout.status_code == 204

    assert client.get("/api/v1/auth/session/").status_code == 403


@pytest.mark.django_db
def test_unauthenticated_session_request_is_rejected(api_client) -> None:
    response = api_client.get("/api/v1/auth/session/")

    assert response.status_code == 403


@pytest.mark.django_db
def test_preference_mutation_requires_csrf_token(make_user, user_password) -> None:
    from django.test import Client

    user = make_user(username="csrfuser")
    client = Client(enforce_csrf_checks=True)
    client.login(username=user.username, password=user_password)

    response = client.patch(
        "/api/v1/me/preferences/",
        data='{"language_code": "en"}',
        content_type="application/json",
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_logout_requires_csrf_token(authenticated_api_client) -> None:
    from rest_framework.test import APIClient

    client, _user = authenticated_api_client
    bare_client = APIClient(enforce_csrf_checks=True)
    bare_client.cookies.update(client.cookies)

    response = bare_client.post("/api/v1/auth/logout/")

    assert response.status_code == 403
