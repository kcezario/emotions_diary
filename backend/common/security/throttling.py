"""Login rate limiting backed by the Django cache framework."""

from __future__ import annotations

import logging

from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)


class LoginRateLimitExceeded(Exception):
    """Raised when a login attempt exceeds a configured throttle."""


def _increment_counter(key: str, window_seconds: int) -> int:
    added = cache.add(key, 1, timeout=window_seconds)
    if added:
        return 1
    try:
        return cache.incr(key)
    except ValueError:
        cache.set(key, 1, timeout=window_seconds)
        return 1


def is_login_throttled(*, origin_ip: str, username: str) -> bool:
    """Return whether the origin or username is already over the limit."""
    origin_count = cache.get(f"login-throttle:origin:{origin_ip}", 0)
    username_count = cache.get(f"login-throttle:username:{username}", 0)
    return (
        origin_count >= settings.LOGIN_THROTTLE_ORIGIN_PER_MINUTE
        or username_count >= settings.LOGIN_THROTTLE_USERNAME_PER_HOUR
    )


def record_failed_login(*, origin_ip: str, username: str) -> None:
    """Count a failed login attempt against both throttle dimensions."""
    origin_count = _increment_counter(f"login-throttle:origin:{origin_ip}", 60)
    username_count = _increment_counter(f"login-throttle:username:{username}", 3600)
    limits_origin = settings.LOGIN_THROTTLE_ORIGIN_PER_MINUTE
    limits_username = settings.LOGIN_THROTTLE_USERNAME_PER_HOUR
    if origin_count > limits_origin:
        logger.warning(
            "Login throttled by origin",
            extra={"origin_ip": origin_ip, "count": origin_count},
        )
    if username_count > limits_username:
        logger.warning(
            "Login throttled by username",
            extra={"username": username, "count": username_count},
        )


def enforce_login_throttle(*, origin_ip: str, username: str) -> None:
    """Raise when the caller must reject the attempt with HTTP 429."""
    if is_login_throttled(origin_ip=origin_ip, username=username):
        raise LoginRateLimitExceeded
