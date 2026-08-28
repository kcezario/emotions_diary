"""Infrastructure health check.

The response is deliberately inert: it reports the process and the essential
dependencies declared in ``HEALTH_CHECK_COMPONENTS`` as a fixed vocabulary of
states, with no traceback, SQL, filesystem path, task name, provider address or
user content. It is safe to expose to an unauthenticated visitor and is not a
product API.
"""

from __future__ import annotations

import logging
import socket
from urllib.parse import urlsplit

from django.conf import settings
from django.db import connections
from django.http import HttpRequest, JsonResponse

logger = logging.getLogger(__name__)

STATUS_OK = "ok"
STATUS_DEGRADED = "degraded"
COMPONENT_OK = "ok"
COMPONENT_UNAVAILABLE = "unavailable"
COMPONENT_NOT_CONFIGURED = "not_configured"

_HTTP_SERVICE_UNAVAILABLE = 503


def _log_unavailable(component: str, exc: Exception) -> None:
    """Record a dependency failure by kind only, never by message."""
    logger.warning(
        "Health check dependency unavailable: component=%s error=%s",
        component,
        type(exc).__name__,
    )


def check_database() -> str:
    """Return the state of the default database connection."""
    try:
        connection = connections["default"]
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception as exc:
        _log_unavailable("database", exc)
        return COMPONENT_UNAVAILABLE
    return COMPONENT_OK


def check_broker() -> str:
    """Return the state of the message broker endpoint.

    Reachability is probed at the transport level only; the broker is not a
    source of truth and no command is issued against it.
    """
    broker_url = getattr(settings, "BROKER_URL", None)
    if not broker_url:
        return COMPONENT_NOT_CONFIGURED
    parts = urlsplit(broker_url)
    if not parts.hostname:
        return COMPONENT_NOT_CONFIGURED
    port = parts.port or 6379
    timeout = getattr(settings, "HEALTH_CHECK_TIMEOUT_SECONDS", 2)
    try:
        with socket.create_connection((parts.hostname, port), timeout=timeout):
            pass
    except OSError as exc:
        _log_unavailable("broker", exc)
        return COMPONENT_UNAVAILABLE
    return COMPONENT_OK


_CHECKS = {
    "database": check_database,
    "broker": check_broker,
}


def health(request: HttpRequest) -> JsonResponse:
    """Report process and dependency health as JSON."""
    components = getattr(settings, "HEALTH_CHECK_COMPONENTS", ("database",))
    checks = {name: _CHECKS[name]() for name in components if name in _CHECKS}
    healthy = COMPONENT_UNAVAILABLE not in checks.values()
    payload = {
        "status": STATUS_OK if healthy else STATUS_DEGRADED,
        "checks": checks,
    }
    status_code = 200 if healthy else _HTTP_SERVICE_UNAVAILABLE
    return JsonResponse(payload, status=status_code)
