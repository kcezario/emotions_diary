"""Shared fixtures and helpers for the backend test suite."""

from __future__ import annotations

import importlib.util
import itertools
import os
from collections.abc import Callable, Mapping
from pathlib import Path
from types import ModuleType

import pytest

from common.utils.env import ENV_PREFIX, env_name

BACKEND_DIR = Path(__file__).resolve().parent.parent
DEPLOYMENT_SETTINGS_PATH = BACKEND_DIR / "config" / "settings" / "deployment.py"

_load_counter = itertools.count()


def _load_module(path: Path, name: str) -> ModuleType:
    """Execute a settings module in isolation, without caching it."""
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:  # pragma: no cover - defensive
        raise RuntimeError(f"Cannot load module from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def secrets_dir(tmp_path: Path) -> Path:
    """Return a directory standing in for the mounted secrets volume."""
    directory = tmp_path / "secrets"
    directory.mkdir()
    return directory


@pytest.fixture
def write_secret(secrets_dir: Path) -> Callable[[str, str], Path]:
    """Return a helper that writes a secret file into the secrets directory."""

    def _write(name: str, value: str) -> Path:
        path = secrets_dir / name
        path.write_text(value, encoding="utf-8")
        return path

    return _write


@pytest.fixture
def load_deployment_settings(
    monkeypatch: pytest.MonkeyPatch,
    secrets_dir: Path,
) -> Callable[..., ModuleType]:
    """Return a helper that loads the deployment settings under given inputs.

    The environment is populated from ``config`` only, so every call starts from
    a clean slate and no test leaks configuration into another.
    """

    def _load(config: Mapping[str, str] | None = None) -> ModuleType:
        for variable in list(os.environ):
            if variable.startswith(ENV_PREFIX):
                monkeypatch.delenv(variable, raising=False)
        monkeypatch.setenv(env_name("secrets_dir"), str(secrets_dir))
        for key, value in (config or {}).items():
            monkeypatch.setenv(env_name(key), value)
        name = f"deployment_settings_under_test_{next(_load_counter)}"
        return _load_module(DEPLOYMENT_SETTINGS_PATH, name)

    return _load


def _python_sources(*relative_dirs: str) -> list[Path]:
    """Return the backend Python sources under the given directories."""
    files: list[Path] = []
    for relative in relative_dirs:
        root = BACKEND_DIR / relative
        files.extend(
            path
            for path in root.rglob("*.py")
            if "__pycache__" not in path.parts and ".venv" not in path.parts
        )
    return files


@pytest.fixture
def python_sources() -> Callable[..., list[Path]]:
    """Return a helper listing production Python sources of the backend."""
    return _python_sources


@pytest.fixture
def production_sources() -> list[Path]:
    """Return every production Python source file of the backend."""
    return _python_sources("config", "common", "apps")


@pytest.fixture
def user_password() -> str:
    return "test-password-123"


@pytest.fixture
def make_user(db, user_password):
    """Return a factory that creates users with provisioned preferences."""

    from apps.identity.constants import FunctionalRole
    from apps.identity.models import User

    def _make_user(
        *,
        username: str = "testuser",
        email: str | None = None,
        password: str | None = None,
        functional_role: str = FunctionalRole.USER,
        **extra_fields,
    ) -> User:
        resolved_email = email or f"{username}@example.com"
        creator = (
            User.objects.create_superuser
            if functional_role == FunctionalRole.SUPER_ADMIN
            else User.objects.create_user
        )
        if functional_role == FunctionalRole.ADMIN:
            extra_fields.setdefault("is_staff", True)
        return creator(
            username=username,
            email=resolved_email,
            password=password or user_password,
            functional_role=functional_role,
            **extra_fields,
        )

    return _make_user


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient

    return APIClient()


@pytest.fixture
def django_client():
    from django.test import Client

    return Client(enforce_csrf_checks=True)


@pytest.fixture
def csrf_api_client(api_client):
    """API client with a CSRF cookie primed for unsafe requests."""

    api_client.get("/api/v1/auth/csrf/")
    return api_client


@pytest.fixture
def authenticated_api_client(csrf_api_client, make_user, user_password):
    """Return an API client logged in as the default test user."""

    user = make_user()
    response = csrf_api_client.post(
        "/api/v1/auth/login/",
        {"username": user.username, "password": user_password},
        format="json",
    )
    assert response.status_code == 200
    return csrf_api_client, user


@pytest.fixture(autouse=True)
def _clear_login_throttle_cache():
    """Keep login throttle counters from leaking between tests."""
    from django.core.cache import cache

    cache.clear()
    yield
    cache.clear()
