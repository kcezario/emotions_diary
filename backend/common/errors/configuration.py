"""Configuration errors raised while the process is starting up."""

from __future__ import annotations


class ConfigurationError(Exception):
    """A required configuration or secret is missing or unusable.

    Messages must identify what is missing and where it was looked for, and
    must never carry the value of a secret.
    """
