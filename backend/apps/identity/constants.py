"""Identity domain constants."""

from __future__ import annotations

from django.db import models


class FunctionalRole(models.TextChoices):
    """Application-level roles. Distinct from PostgreSQL database roles."""

    USER = "user", "User"
    ADMIN = "admin", "Admin"
    SUPER_ADMIN = "super_admin", "Super Admin"


class LanguageCode(models.TextChoices):
    """Supported UI locales."""

    PT_BR = "pt-BR", "Portuguese (Brazil)"
    EN = "en", "English"
    ES = "es", "Spanish"


USERNAME_MIN_LENGTH = 3
USERNAME_MAX_LENGTH = 32
