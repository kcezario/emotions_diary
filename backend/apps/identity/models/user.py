"""Custom user model for the identity boundary."""

from __future__ import annotations

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models

from apps.identity.constants import FunctionalRole
from apps.identity.managers import UserManager
from apps.identity.validators import (
    normalize_email,
    normalize_username,
    validate_username,
)


class User(AbstractBaseUser, PermissionsMixin):
    """Application user. Login uses ``username``; email is contact metadata only."""

    username = models.CharField(max_length=32, unique=True)
    email = models.EmailField(unique=True)
    whatsapp = models.CharField(max_length=32, blank=True, default="")
    functional_role = models.CharField(
        max_length=16,
        choices=FunctionalRole.choices,
        default=FunctionalRole.USER,
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    functional_role__in=[
                        FunctionalRole.USER,
                        FunctionalRole.ADMIN,
                        FunctionalRole.SUPER_ADMIN,
                    ]
                ),
                name="identity_user_valid_functional_role",
            ),
        ]

    def __str__(self) -> str:
        return self.username

    def clean(self) -> None:
        super().clean()
        if self.username:
            validate_username(self.username)
            self.username = normalize_username(self.username)
        if self.email:
            self.email = normalize_email(self.email)

    def save(self, *args, **kwargs) -> None:
        if self.username:
            self.username = normalize_username(self.username)
        if self.email:
            self.email = normalize_email(self.email)
        if self.functional_role == FunctionalRole.USER:
            self.is_superuser = False
        elif self.functional_role == FunctionalRole.SUPER_ADMIN:
            self.is_staff = True
            self.is_superuser = True
        elif self.functional_role == FunctionalRole.ADMIN:
            self.is_superuser = False
        super().save(*args, **kwargs)

    @property
    def is_super_admin(self) -> bool:
        return self.functional_role == FunctionalRole.SUPER_ADMIN

    @property
    def is_application_admin(self) -> bool:
        return self.functional_role in {
            FunctionalRole.ADMIN,
            FunctionalRole.SUPER_ADMIN,
        }
