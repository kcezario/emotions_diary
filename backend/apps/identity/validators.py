"""Field validators for the identity app."""

from __future__ import annotations

import re

from django.core.exceptions import ValidationError

from apps.identity.constants import USERNAME_MAX_LENGTH, USERNAME_MIN_LENGTH

USERNAME_PATTERN = re.compile(r"^[a-z0-9_]+$")


def normalize_username(value: str) -> str:
    """Return a lower-case username stripped of surrounding whitespace."""
    return value.strip().lower()


def normalize_email(value: str) -> str:
    """Return a lower-case email stripped of surrounding whitespace."""
    return value.strip().lower()


def validate_username(value: str) -> None:
    """Reject usernames outside the canonical character set and length."""
    normalized = normalize_username(value)
    if len(normalized) < USERNAME_MIN_LENGTH or len(normalized) > USERNAME_MAX_LENGTH:
        raise ValidationError(
            f"Username must be between {USERNAME_MIN_LENGTH} and "
            f"{USERNAME_MAX_LENGTH} characters."
        )
    if not USERNAME_PATTERN.fullmatch(normalized):
        raise ValidationError(
            "Username may contain only lowercase letters, digits and underscores."
        )
