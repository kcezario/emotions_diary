"""Atomic provisioning of identity-related records."""

from __future__ import annotations

import datetime

from django.db import transaction

from apps.identity.constants import LanguageCode
from apps.identity.models import User, UserHistoricalEditingPolicy, UserPreference

DEFAULT_TIMEZONE = "UTC"
DEFAULT_DAY_BOUNDARY = datetime.time(2, 0)
DEFAULT_ROUND_LIMIT = 3


@transaction.atomic
def provision_user_related_records(
    user: User,
) -> tuple[UserPreference, UserHistoricalEditingPolicy]:
    """Create preference and policy rows for a new account.

    Idempotent: existing rows are left untouched.
    """
    preferences, _ = UserPreference.objects.get_or_create(
        user=user,
        defaults={
            "language_code": LanguageCode.PT_BR,
            "timezone": DEFAULT_TIMEZONE,
            "day_boundary_time": DEFAULT_DAY_BOUNDARY,
            "preferred_round_limit": DEFAULT_ROUND_LIMIT,
            "revision": 1,
        },
    )
    policy, _ = UserHistoricalEditingPolicy.objects.get_or_create(
        user=user,
        defaults={"is_historical_editing_allowed": False},
    )
    return preferences, policy
