"""Environment lookups for non-secret deployment configuration.

Secret values are never read through this module; see ``common.security.secrets``.
"""

from __future__ import annotations

import os

from common.errors import ConfigurationError

ENV_PREFIX = "EMOTIONS_DIARY_"

_TRUE_VALUES = frozenset({"1", "true", "yes", "on"})
_FALSE_VALUES = frozenset({"0", "false", "no", "off"})


def env_name(name: str) -> str:
    """Return the full environment variable name for a configuration key."""
    return f"{ENV_PREFIX}{name.upper()}"


def get_env(name: str, default: str | None = None) -> str | None:
    """Return a configuration value, or ``default`` when unset or blank."""
    value = os.environ.get(env_name(name), "").strip()
    return value or default


def require_env(name: str) -> str:
    """Return a mandatory configuration value.

    Raises:
        ConfigurationError: when the variable is unset or blank.
    """
    value = get_env(name)
    if value is None:
        variable = env_name(name)
        raise ConfigurationError(
            f"Missing required configuration '{variable}'. "
            "Set it in the deployment configuration before starting the service."
        )
    return value


def get_env_int(name: str, default: int) -> int:
    """Return an integer configuration value."""
    raw = get_env(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigurationError(
            f"Configuration '{env_name(name)}' must be an integer."
        ) from exc


def get_env_bool(name: str, default: bool) -> bool:
    """Return a boolean configuration value."""
    raw = get_env(name)
    if raw is None:
        return default
    lowered = raw.lower()
    if lowered in _TRUE_VALUES:
        return True
    if lowered in _FALSE_VALUES:
        return False
    raise ConfigurationError(
        f"Configuration '{env_name(name)}' must be a boolean "
        "(one of: 1/0, true/false, yes/no, on/off)."
    )
