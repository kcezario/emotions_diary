"""Tests for login rate limiting."""

from __future__ import annotations

import pytest
from django.test import override_settings

from apps.identity.api.views import INVALID_CREDENTIALS_MESSAGE


@pytest.mark.django_db
@override_settings(
    LOGIN_THROTTLE_ORIGIN_PER_MINUTE=3,
    LOGIN_THROTTLE_USERNAME_PER_HOUR=100,
)
def test_origin_throttle_returns_429_after_limit(csrf_api_client, make_user) -> None:
    user = make_user(username="throttle_origin")

    for _ in range(3):
        response = csrf_api_client.post(
            "/api/v1/auth/login/",
            {"username": user.username, "password": "wrong-password"},
            format="json",
            REMOTE_ADDR="203.0.113.10",
        )
        assert response.status_code == 400
        assert response.json() == {"detail": INVALID_CREDENTIALS_MESSAGE}

    blocked = csrf_api_client.post(
        "/api/v1/auth/login/",
        {"username": user.username, "password": "wrong-password"},
        format="json",
        REMOTE_ADDR="203.0.113.10",
    )

    assert blocked.status_code == 429
    assert blocked.json() == {
        "detail": "Too many login attempts. Try again later.",
    }


@pytest.mark.django_db
@override_settings(
    LOGIN_THROTTLE_ORIGIN_PER_MINUTE=100,
    LOGIN_THROTTLE_USERNAME_PER_HOUR=4,
)
def test_username_throttle_returns_429_after_limit(csrf_api_client, make_user) -> None:
    user = make_user(username="throttle_user")

    for index in range(4):
        response = csrf_api_client.post(
            "/api/v1/auth/login/",
            {"username": user.username, "password": "wrong-password"},
            format="json",
            REMOTE_ADDR=f"203.0.113.{index + 1}",
        )
        assert response.status_code == 400

    blocked = csrf_api_client.post(
        "/api/v1/auth/login/",
        {"username": user.username, "password": "wrong-password"},
        format="json",
        REMOTE_ADDR="203.0.113.99",
    )

    assert blocked.status_code == 429


@pytest.mark.django_db
@override_settings(
    LOGIN_THROTTLE_ORIGIN_PER_MINUTE=2,
    LOGIN_THROTTLE_USERNAME_PER_HOUR=2,
)
def test_successful_login_is_not_counted_against_username_throttle(
    csrf_api_client,
    make_user,
    user_password,
) -> None:
    user = make_user(username="goodlogin")

    response = csrf_api_client.post(
        "/api/v1/auth/login/",
        {"username": user.username, "password": user_password},
        format="json",
        REMOTE_ADDR="198.51.100.5",
    )

    assert response.status_code == 200
