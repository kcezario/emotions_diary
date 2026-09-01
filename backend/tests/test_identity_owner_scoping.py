"""Tests for owner-scoping and cross-user isolation."""

from __future__ import annotations

import pytest

from apps.identity.constants import FunctionalRole


@pytest.mark.django_db
def test_user_reads_only_own_profile(authenticated_api_client, make_user) -> None:
    client, user = authenticated_api_client
    other = make_user(username="otheruser", email="other@example.com")

    own = client.get("/api/v1/me/")
    foreign = client.get(f"/api/v1/users/{other.pk}/preferences/")

    assert own.status_code == 200
    assert own.json()["id"] == user.pk
    assert foreign.status_code == 404


@pytest.mark.django_db
def test_admin_cannot_read_another_users_preferences(make_user, user_password) -> None:
    from rest_framework.test import APIClient

    admin = make_user(username="adminuser", functional_role=FunctionalRole.ADMIN)
    target = make_user(username="targetuser", email="target@example.com")
    client = APIClient()
    client.get("/api/v1/auth/csrf/")
    client.post(
        "/api/v1/auth/login/",
        {"username": admin.username, "password": user_password},
        format="json",
    )

    response = client.get(f"/api/v1/users/{target.pk}/preferences/")

    assert response.status_code == 404


@pytest.mark.django_db
def test_super_admin_can_read_cross_user_preferences(make_user, user_password) -> None:
    from rest_framework.test import APIClient

    super_admin = make_user(
        username="superuser",
        functional_role=FunctionalRole.SUPER_ADMIN,
    )
    target = make_user(username="scoped", email="scoped@example.com")
    client = APIClient()
    client.get("/api/v1/auth/csrf/")
    client.post(
        "/api/v1/auth/login/",
        {"username": super_admin.username, "password": user_password},
        format="json",
    )

    response = client.get(f"/api/v1/users/{target.pk}/preferences/")

    assert response.status_code == 200
    assert response.json()["language_code"] == target.preferences.language_code


@pytest.mark.django_db
def test_client_cannot_set_functional_role_via_preferences_patch(
    authenticated_api_client,
) -> None:
    client, user = authenticated_api_client

    response = client.patch(
        "/api/v1/me/preferences/",
        {"functional_role": FunctionalRole.SUPER_ADMIN},
        format="json",
    )

    assert response.status_code == 400
    user.refresh_from_db()
    assert user.functional_role == FunctionalRole.USER


@pytest.mark.django_db
def test_unauthenticated_preference_read_is_rejected(api_client, make_user) -> None:
    user = make_user(username="private")

    response = api_client.get(f"/api/v1/users/{user.pk}/preferences/")

    assert response.status_code == 403
