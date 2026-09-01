"""Identity signals."""

from __future__ import annotations

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.identity.models import User
from apps.identity.services import provision_user_related_records


@receiver(post_save, sender=User)
def provision_identity_records_on_user_create(
    sender: type[User],
    instance: User,
    created: bool,
    **kwargs: object,
) -> None:
    if created:
        provision_user_related_records(instance)
