"""Reusable owner-scoping helpers for private identity data."""

from __future__ import annotations

import logging

from django.db import models
from django.shortcuts import get_object_or_404

from apps.identity.constants import FunctionalRole
from apps.identity.models import User

logger = logging.getLogger(__name__)


def actor_may_access_user(actor: User, target_user_id: int) -> bool:
    """Return whether ``actor`` may access data owned by ``target_user_id``."""
    if actor.pk == target_user_id:
        return True
    return actor.functional_role == FunctionalRole.SUPER_ADMIN


def owned_user_queryset(actor: User) -> models.QuerySet[User]:
    """Return the user rows visible to ``actor``."""
    if actor.functional_role == FunctionalRole.SUPER_ADMIN:
        return User.objects.all()
    return User.objects.filter(pk=actor.pk)


def get_user_for_actor(actor: User, user_id: int) -> User:
    """Return a user row or raise Http404 for missing or unauthorized targets."""
    return get_object_or_404(owned_user_queryset(actor), pk=user_id)


def owned_one_to_one_queryset[M: models.Model](
    model: type[M],
    actor: User,
    *,
    user_field: str = "user",
) -> models.QuerySet[M]:
    """Return rows of a one-to-one child model visible to ``actor``."""
    if actor.functional_role == FunctionalRole.SUPER_ADMIN:
        return model.objects.all()
    return model.objects.filter(**{user_field: actor})


def get_owned_one_to_one_for_actor[M: models.Model](
    model: type[M],
    actor: User,
    *,
    user_field: str = "user",
    lookup: str = "user",
) -> M:
    """Return a child row scoped to ``actor`` or raise Http404."""
    queryset = owned_one_to_one_queryset(model, actor, user_field=user_field)
    if lookup == "user":
        return get_object_or_404(queryset, **{user_field: actor})
    return get_object_or_404(queryset, **{lookup: actor.pk})


def log_super_admin_cross_access(
    actor: User,
    target_user_id: int,
    resource: str,
) -> None:
    """Record explicit super-admin cross-user access without private content."""
    if actor.pk == target_user_id:
        return
    if actor.functional_role != FunctionalRole.SUPER_ADMIN:
        return
    logger.info(
        "Super admin cross-user access",
        extra={
            "actor_id": actor.pk,
            "target_user_id": target_user_id,
            "resource": resource,
        },
    )
