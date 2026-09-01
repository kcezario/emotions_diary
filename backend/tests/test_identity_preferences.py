"""Tests for preference provisioning and validation."""

from __future__ import annotations

import datetime

import pytest
from django.db import IntegrityError

from apps.identity.constants import LanguageCode
from apps.identity.models import UserHistoricalEditingPolicy, UserPreference
from apps.identity.services.provisioning import provision_user_related_records


@pytest.mark.django_db
def test_new_user_receives_default_preferences(make_user) -> None:
    user = make_user(username="prefuser")
    preferences = user.preferences

    assert preferences.language_code == LanguageCode.PT_BR
    assert preferences.timezone == "UTC"
    assert preferences.day_boundary_time == datetime.time(2, 0)
    assert preferences.preferred_round_limit == 3
    assert preferences.revision == 1


@pytest.mark.django_db
def test_new_user_receives_restrictive_historical_editing_policy(make_user) -> None:
    user = make_user(username="policyuser")
    policy = user.historical_editing_policy

    assert policy.is_historical_editing_allowed is False


@pytest.mark.django_db
def test_preferences_are_unique_per_user(make_user) -> None:
    user = make_user(username="uniqueuser")

    with pytest.raises(IntegrityError):
        UserPreference.objects.create(
            user=user,
            language_code=LanguageCode.EN,
        )


@pytest.mark.django_db
def test_provisioning_is_idempotent(make_user) -> None:
    user = make_user(username="idemuser")
    preferences = user.preferences
    preferences.language_code = LanguageCode.ES
    preferences.preferred_round_limit = 5
    preferences.save()

    reprovisioned, policy = provision_user_related_records(user)

    reprovisioned.refresh_from_db()
    assert reprovisioned.language_code == LanguageCode.ES
    assert reprovisioned.preferred_round_limit == 5
    assert UserPreference.objects.filter(user=user).count() == 1
    assert UserHistoricalEditingPolicy.objects.filter(user=user).count() == 1
    assert policy.is_historical_editing_allowed is False


@pytest.mark.django_db
def test_preference_patch_rejects_invalid_locale(
    authenticated_api_client,
) -> None:
    client, _user = authenticated_api_client

    response = client.patch(
        "/api/v1/me/preferences/",
        {"language_code": "fr-FR"},
        format="json",
    )

    assert response.status_code == 400
    assert "language_code" in response.json()


@pytest.mark.django_db
def test_preference_patch_accepts_supported_locale(
    authenticated_api_client,
) -> None:
    client, user = authenticated_api_client

    response = client.patch(
        "/api/v1/me/preferences/",
        {"language_code": LanguageCode.EN},
        format="json",
    )

    assert response.status_code == 200
    user.preferences.refresh_from_db()
    assert user.preferences.language_code == LanguageCode.EN
    assert user.preferences.revision == 2
