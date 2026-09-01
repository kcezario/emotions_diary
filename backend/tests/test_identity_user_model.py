"""Tests for the custom User model."""

from __future__ import annotations

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from apps.identity.constants import FunctionalRole
from apps.identity.models import User
from apps.identity.validators import (
    normalize_email,
    normalize_username,
    validate_username,
)


@pytest.mark.django_db
def test_default_functional_role_is_user(make_user) -> None:
    user = make_user(username="alice")

    assert user.functional_role == FunctionalRole.USER
    assert user.is_superuser is False
    assert user.is_staff is False


@pytest.mark.django_db
def test_super_admin_flags_are_set_on_save(make_user) -> None:
    user = make_user(username="root", functional_role=FunctionalRole.SUPER_ADMIN)

    assert user.functional_role == FunctionalRole.SUPER_ADMIN
    assert user.is_staff is True
    assert user.is_superuser is True


@pytest.mark.django_db
def test_admin_role_is_not_superuser(make_user) -> None:
    user = make_user(username="ops", functional_role=FunctionalRole.ADMIN)

    assert user.functional_role == FunctionalRole.ADMIN
    assert user.is_superuser is False


@pytest.mark.django_db
def test_invalid_functional_role_is_rejected_by_database(make_user) -> None:
    user = make_user(username="badrole")
    user.functional_role = "invalid"

    with pytest.raises(IntegrityError):
        user.save()


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Alice_User", "alice_user"),
        ("  BOB  ", "bob"),
    ],
)
def test_username_is_normalized_to_lowercase(raw: str, expected: str) -> None:
    assert normalize_username(raw) == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("User@Example.COM", "user@example.com"),
        ("  Mixed@Case.ORG  ", "mixed@case.org"),
    ],
)
def test_email_is_normalized_to_lowercase(raw: str, expected: str) -> None:
    assert normalize_email(raw) == expected


@pytest.mark.django_db
def test_user_save_persists_normalized_username_and_email(make_user) -> None:
    user = make_user(username="Mixed_User", email="Owner@Example.COM")

    user.refresh_from_db()
    assert user.username == "mixed_user"
    assert user.email == "owner@example.com"


@pytest.mark.parametrize(
    "username",
    ["ab", "a" * 33, "bad-hyphen", "space user"],
)
def test_invalid_username_is_rejected(username: str) -> None:
    with pytest.raises(ValidationError):
        validate_username(username)


@pytest.mark.django_db
def test_password_is_stored_as_hash_not_plaintext(make_user, user_password) -> None:
    user = make_user(username="hashed")

    assert user.password != user_password
    assert user.check_password(user_password)
    assert "$" in user.password


@pytest.mark.django_db
def test_username_field_is_username_not_email() -> None:
    assert User.USERNAME_FIELD == "username"
    assert "email" in User.REQUIRED_FIELDS
