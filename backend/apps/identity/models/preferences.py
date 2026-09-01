"""User preference and related policy models."""

from __future__ import annotations

import datetime

from django.db import models

from apps.identity.constants import LanguageCode
from apps.identity.models.user import User


class UserPreference(models.Model):
    """Per-user product preferences provisioned at account creation."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="preferences",
    )
    language_code = models.CharField(
        max_length=8,
        choices=LanguageCode.choices,
        default=LanguageCode.PT_BR,
    )
    timezone = models.CharField(
        max_length=63,
        default="UTC",
        help_text="IANA timezone name used for logical-day calculations.",
    )
    day_boundary_time = models.TimeField(
        default=datetime.time(2, 0),
        help_text="Local time when the logical diary day rolls over.",
    )
    preferred_round_limit = models.PositiveSmallIntegerField(default=3)
    revision = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(preferred_round_limit__gte=1),
                name="identity_preference_positive_round_limit",
            ),
        ]

    def __str__(self) -> str:
        return f"preferences:{self.user_id}"


class UserHistoricalEditingPolicy(models.Model):
    """Administrative grant for retrospective diary editing."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="historical_editing_policy",
    )
    is_historical_editing_allowed = models.BooleanField(
        default=False,
        help_text="Starts restrictive; only an administrator may enable later.",
    )

    def __str__(self) -> str:
        return f"historical_editing_policy:{self.user_id}"
