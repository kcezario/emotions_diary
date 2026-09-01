"""Create the first super_admin account for a deployment."""

from __future__ import annotations

from argparse import ArgumentParser
from getpass import getpass

from django.core.management.base import BaseCommand, CommandError

from apps.identity.models import User


class Command(BaseCommand):
    help = "Create the first super_admin account for a new deployment."

    def add_arguments(self, parser: ArgumentParser) -> None:
        parser.add_argument("--username", required=True)
        parser.add_argument("--email", required=True)
        parser.add_argument(
            "--no-input",
            action="store_true",
            help="Read the password from the environment variable BOOTSTRAP_PASSWORD.",
        )

    def handle(self, *args, **options) -> None:
        if User.objects.filter(functional_role="super_admin").exists():
            raise CommandError("A super_admin account already exists.")

        username = options["username"]
        email = options["email"]
        if options["no_input"]:
            import os

            password = os.environ.get("BOOTSTRAP_PASSWORD")
            if not password:
                raise CommandError("BOOTSTRAP_PASSWORD is not set.")
        else:
            password = getpass("Password: ")
            confirmation = getpass("Password (again): ")
            if password != confirmation:
                raise CommandError("Passwords do not match.")

        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
        )
        self.stdout.write(
            self.style.SUCCESS(f"Created super_admin account '{user.username}'.")
        )
