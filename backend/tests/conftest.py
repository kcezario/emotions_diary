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
