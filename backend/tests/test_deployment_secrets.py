"""Tests for secret loading in the deployment configuration.

A missing or empty mandatory secret must abort start-up explicitly, never fall
back to an insecure default, and never carry a secret value in the failure.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import pytest

from common.errors import ConfigurationError
from common.security.secrets import read_secret, secret_file_env_name
from common.utils.env import env_name
from config.settings.base import SECRET_KEY as DEVELOPMENT_SECRET_KEY

SECRET_KEY_VALUE = "s3cr3t-key-value-that-must-never-be-echoed"
DB_PASSWORD_VALUE = "db-password-value-that-must-never-be-echoed"
BASE_CONFIG = {"access_host": "192.168.0.10"}


@pytest.fixture
def deployment(
    write_secret: Callable[[str, str], Path],
    load_deployment_settings: Callable[..., ModuleType],
) -> ModuleType:
    write_secret("secret_key", SECRET_KEY_VALUE)
    write_secret("db_password", DB_PASSWORD_VALUE)
    return load_deployment_settings(BASE_CONFIG)


def test_secrets_are_loaded_from_mounted_files(deployment: ModuleType) -> None:
    assert deployment.SECRET_KEY == SECRET_KEY_VALUE
    assert deployment.DATABASES["default"]["PASSWORD"] == DB_PASSWORD_VALUE


def test_deployment_does_not_reuse_the_development_secret_key(
    deployment: ModuleType,
) -> None:
    assert deployment.SECRET_KEY != DEVELOPMENT_SECRET_KEY
    assert "insecure" not in deployment.SECRET_KEY


@pytest.mark.parametrize("missing", ["secret_key", "db_password"])
def test_missing_mandatory_secret_aborts_start_up(
    missing: str,
    write_secret: Callable[[str, str], Path],
    load_deployment_settings: Callable[..., ModuleType],
) -> None:
    present = {
        "secret_key": SECRET_KEY_VALUE,
        "db_password": DB_PASSWORD_VALUE,
    }
    del present[missing]
    for name, value in present.items():
        write_secret(name, value)

    with pytest.raises(ConfigurationError) as failure:
        load_deployment_settings(BASE_CONFIG)

    message = str(failure.value)
    assert missing in message
    assert SECRET_KEY_VALUE not in message
    assert DB_PASSWORD_VALUE not in message


def test_empty_secret_file_is_rejected_instead_of_defaulting(
    write_secret: Callable[[str, str], Path],
    load_deployment_settings: Callable[..., ModuleType],
) -> None:
    write_secret("secret_key", "   \n")
    write_secret("db_password", DB_PASSWORD_VALUE)

    with pytest.raises(ConfigurationError) as failure:
        load_deployment_settings(BASE_CONFIG)

    assert "secret_key" in str(failure.value)
    assert DB_PASSWORD_VALUE not in str(failure.value)


def test_secret_value_in_the_environment_is_not_accepted(
    monkeypatch: pytest.MonkeyPatch,
    secrets_dir: Path,
) -> None:
    monkeypatch.setenv(env_name("secrets_dir"), str(secrets_dir))
    monkeypatch.setenv(env_name("secret_key"), SECRET_KEY_VALUE)

    with pytest.raises(ConfigurationError) as failure:
        read_secret("secret_key")

    assert SECRET_KEY_VALUE not in str(failure.value)


def test_secret_path_override_is_honoured(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    override = tmp_path / "elsewhere" / "secret_key"
    override.parent.mkdir()
    override.write_text(SECRET_KEY_VALUE, encoding="utf-8")
    monkeypatch.setenv(secret_file_env_name("secret_key"), str(override))

    assert read_secret("secret_key") == SECRET_KEY_VALUE


def test_missing_secret_failure_names_where_it_was_looked_for(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv(env_name("secrets_dir"), str(tmp_path / "absent"))

    with pytest.raises(ConfigurationError) as failure:
        read_secret("secret_key")

    message = str(failure.value)
    assert "secret_key" in message
    assert secret_file_env_name("secret_key") in message


def test_deployment_sources_declare_no_secret_literal(
    production_sources: list[Path],
) -> None:
    assignments = re.compile(
        r"^\s*(SECRET_KEY|\"PASSWORD\"|PASSWORD)\s*[:=]\s*[\"'](?!\s*$)",
        re.MULTILINE,
    )
    deployment_source = (
        Path(__file__).resolve().parent.parent / "config" / "settings" / "deployment.py"
    ).read_text(encoding="utf-8")

    assert assignments.search(deployment_source) is None
    assert 'read_secret("secret_key")' in deployment_source
    assert 'read_secret("db_password")' in deployment_source
    assert production_sources
