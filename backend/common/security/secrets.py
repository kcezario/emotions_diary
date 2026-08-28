"""Secret loading from files mounted outside the repository.

Secrets are never read from a literal in code and never from the value of an
environment variable: the environment only points to the file that holds the
value. A missing or empty secret fails immediately instead of falling back to
an insecure default, and no error raised here contains the secret value.
"""

from __future__ import annotations

import os
from pathlib import Path

from common.errors import ConfigurationError
from common.utils.env import ENV_PREFIX, get_env

DEFAULT_SECRETS_DIR = Path("/run/secrets")


def secrets_dir() -> Path:
    """Return the directory holding mounted secret files."""
    configured = get_env("secrets_dir")
    return Path(configured) if configured else DEFAULT_SECRETS_DIR


def secret_file_env_name(name: str) -> str:
    """Return the environment variable that overrides a secret file path."""
    return f"{ENV_PREFIX}{name.upper()}_FILE"


def secret_path(name: str) -> Path:
    """Return the path a secret is expected at, honouring the path override."""
    override = os.environ.get(secret_file_env_name(name), "").strip()
    return Path(override) if override else secrets_dir() / name


def read_secret(name: str) -> str:
    """Return the value of a mandatory secret.

    Raises:
        ConfigurationError: when the file is absent, unreadable or empty.
    """
    path = secret_path(name)
    try:
        value = path.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise ConfigurationError(
            f"Missing required secret '{name}'. Expected a readable file at "
            f"'{path}', or a path override in "
            f"'{secret_file_env_name(name)}'."
        ) from exc
    if not value:
        raise ConfigurationError(f"Required secret '{name}' is empty at '{path}'.")
    return value


def read_optional_secret(name: str) -> str | None:
    """Return the value of a secret, or ``None`` when it is not provided."""
    path = secret_path(name)
    try:
        value = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return value or None
