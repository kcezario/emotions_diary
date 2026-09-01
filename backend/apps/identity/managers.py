"""User manager for the custom identity model."""

from __future__ import annotations

from typing import Any

from django.contrib.auth.models import BaseUserManager

from apps.identity.constants import FunctionalRole
from apps.identity.validators import normalize_email, normalize_username


class UserManager(BaseUserManager):
    """Create users with normalized username and email."""

    use_in_migrations = True

    def _create_user(
        self,
        username: str,
        email: str,
        password: str | None,
        **extra_fields: Any,
    ) -> Any:
        if not username:
            raise ValueError("Username is required.")
        if not email:
            raise ValueError("Email is required.")
        username = normalize_username(username)
        email = normalize_email(self.normalize_email(email))
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.full_clean()
        user.save(using=self._db)
        return user

    def create_user(
        self,
        username: str,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ) -> Any:
        extra_fields.setdefault("functional_role", FunctionalRole.USER)
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(username, email, password, **extra_fields)

    def create_superuser(
        self,
        username: str,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ) -> Any:
        extra_fields.setdefault("functional_role", FunctionalRole.SUPER_ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self._create_user(username, email, password, **extra_fields)
