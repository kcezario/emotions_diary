"""Tests for the configured access address as the single source of truth.

``ALLOWED_HOSTS``, CSRF trust and the ``Secure`` cookies must all follow the
configured address, and no address may be written as a literal in code.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import pytest

from common.errors import ConfigurationError
from common.utils.env import env_name

SECRET_VALUES = {
    "secret_key": "secret-key-for-address-tests",
    "db_password": "db-password-for-address-tests",
}

IPV4_LITERAL = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")

# Loopback belongs to local development settings and is never the access
# address of a deployment, which must always come from configuration.
LOOPBACK_LITERALS = frozenset({"127.0.0.1", "0.0.0.0"})


@pytest.fixture
def load_with_address(
    write_secret: Callable[[str, str], Path],
    load_deployment_settings: Callable[..., ModuleType],
) -> Callable[..., ModuleType]:
    for name, value in SECRET_VALUES.items():
        write_secret(name, value)

    def _load(host: str, port: str | None = None) -> ModuleType:
        config = {"access_host": host}
        if port is not None:
            config["access_port"] = port
        return load_deployment_settings(config)

    return _load


def test_allowed_hosts_and_csrf_follow_the_configured_address(
    load_with_address: Callable[..., ModuleType],
) -> None:
    deployment = load_with_address("192.168.0.10")

    assert deployment.ALLOWED_HOSTS == ["192.168.0.10"]
    assert deployment.CSRF_TRUSTED_ORIGINS == ["https://192.168.0.10"]


def test_changing_the_address_moves_hosts_csrf_and_origin_together(
    load_with_address: Callable[..., ModuleType],
) -> None:
    first = load_with_address("192.168.0.10")
    second = load_with_address("10.1.2.3")

    assert first.ALLOWED_HOSTS != second.ALLOWED_HOSTS
    assert second.ALLOWED_HOSTS == ["10.1.2.3"]
    assert second.CSRF_TRUSTED_ORIGINS == ["https://10.1.2.3"]
    assert second.ACCESS_ORIGIN == "https://10.1.2.3"


def test_non_default_port_is_carried_into_the_trusted_origin(
    load_with_address: Callable[..., ModuleType],
) -> None:
    deployment = load_with_address("192.168.0.10", port="8443")

    assert deployment.ACCESS_ORIGIN == "https://192.168.0.10:8443"
    assert deployment.CSRF_TRUSTED_ORIGINS == ["https://192.168.0.10:8443"]
    assert deployment.ALLOWED_HOSTS == ["192.168.0.10"]


def test_cookies_are_secure_httponly_and_same_site(
    load_with_address: Callable[..., ModuleType],
) -> None:
    deployment = load_with_address("192.168.0.10")

    assert deployment.SESSION_COOKIE_SECURE is True
    assert deployment.SESSION_COOKIE_HTTPONLY is True
    assert deployment.SESSION_COOKIE_SAMESITE == "Lax"
    assert deployment.CSRF_COOKIE_SECURE is True
    assert deployment.CSRF_COOKIE_HTTPONLY is True
    assert deployment.CSRF_COOKIE_SAMESITE == "Lax"


def test_deployment_never_serves_debug(
    load_with_address: Callable[..., ModuleType],
) -> None:
    assert load_with_address("192.168.0.10").DEBUG is False


def test_missing_access_address_aborts_start_up(
    write_secret: Callable[[str, str], Path],
    load_deployment_settings: Callable[..., ModuleType],
) -> None:
    for name, value in SECRET_VALUES.items():
        write_secret(name, value)

    with pytest.raises(ConfigurationError) as failure:
        load_deployment_settings({})

    assert env_name("access_host") in str(failure.value)


def test_no_routable_address_is_written_as_a_literal_in_sources(
    production_sources: list[Path],
) -> None:
    offenders: dict[str, list[str]] = {}
    for path in production_sources:
        found = [
            literal
            for literal in IPV4_LITERAL.findall(path.read_text(encoding="utf-8"))
            if literal not in LOOPBACK_LITERALS
        ]
        if found:
            offenders[path.name] = found

    assert offenders == {}


def test_deployment_settings_hold_no_address_literal_at_all() -> None:
    source = (
        Path(__file__).resolve().parent.parent / "config" / "settings" / "deployment.py"
    ).read_text(encoding="utf-8")

    assert IPV4_LITERAL.search(source) is None
    # Every origin is interpolated from the configured address.
    assert re.search(r"https://(?!\{)", source) is None


def test_deployment_targets_postgresql_and_declares_a_broker(
    load_with_address: Callable[..., ModuleType],
) -> None:
    deployment = load_with_address("192.168.0.10")

    assert deployment.DATABASES["default"]["ENGINE"] == (
        "django.db.backends.postgresql"
    )
    assert deployment.BROKER_URL


def test_private_data_root_is_configurable(
    write_secret: Callable[[str, str], Path],
    load_deployment_settings: Callable[..., ModuleType],
) -> None:
    for name, value in SECRET_VALUES.items():
        write_secret(name, value)

    deployment = load_deployment_settings(
        {"access_host": "192.168.0.10", "private_data_root": "/mnt/encrypted/private"}
    )

    assert str(deployment.PRIVATE_DATA_ROOT) == "/mnt/encrypted/private"
