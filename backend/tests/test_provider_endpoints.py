"""Tests for the transcription and LLM endpoint configuration slots.

The endpoints are configuration only: no HTTP client, no AI contract and no
call may exist in the backend at this stage.
"""

from __future__ import annotations

import re
import tomllib
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
PYPROJECT = BACKEND_DIR / "pyproject.toml"

SECRET_VALUES = {
    "secret_key": "secret-key-for-provider-tests",
    "db_password": "db-password-for-provider-tests",
}

HTTP_CLIENT_PACKAGES = ("httpx", "requests", "aiohttp", "urllib3", "openai")
CONTRACT_PACKAGES = ("pydantic",)

CLIENT_CALL = re.compile(
    r"\b(requests|httpx|aiohttp)\.(get|post|put|patch|delete|request|Client|"
    r"AsyncClient|Session)\b"
)
CLIENT_IMPORT = re.compile(
    r"^\s*(?:from\s+(httpx|requests|aiohttp|openai|pydantic)\b|"
    r"import\s+(httpx|requests|aiohttp|openai|pydantic)\b)",
    re.MULTILINE,
)


@pytest.fixture
def deployment(
    write_secret: Callable[[str, str], Path],
    load_deployment_settings: Callable[..., ModuleType],
) -> Callable[..., ModuleType]:
    for name, value in SECRET_VALUES.items():
        write_secret(name, value)

    def _load(**config: str) -> ModuleType:
        return load_deployment_settings({"access_host": "192.168.0.10", **config})

    return _load


def test_provider_endpoints_come_from_configuration(
    deployment: Callable[..., ModuleType],
) -> None:
    settings = deployment(
        transcription_endpoint="http://host.internal:9000/transcribe",
        llm_endpoint="http://host.internal:11434/v1",
    )

    assert settings.TRANSCRIPTION_ENDPOINT == "http://host.internal:9000/transcribe"
    assert settings.LLM_ENDPOINT == "http://host.internal:11434/v1"


def test_provider_endpoints_are_unset_when_not_configured(
    deployment: Callable[..., ModuleType],
) -> None:
    settings = deployment()

    assert settings.TRANSCRIPTION_ENDPOINT is None
    assert settings.LLM_ENDPOINT is None


def test_provider_endpoints_are_not_hardcoded_in_sources(
    production_sources: list[Path],
) -> None:
    for path in production_sources:
        content = path.read_text(encoding="utf-8")
        assert "11434" not in content
        assert "/transcribe" not in content
        assert "whisper" not in content.lower()


def test_backend_declares_no_provider_http_client_dependency() -> None:
    manifest = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    declared = " ".join(manifest["project"]["dependencies"]).lower()

    for package in HTTP_CLIENT_PACKAGES + CONTRACT_PACKAGES:
        assert package not in declared


def test_no_provider_client_or_ai_contract_exists_in_sources(
    production_sources: list[Path],
) -> None:
    for path in production_sources:
        content = path.read_text(encoding="utf-8")
        assert CLIENT_IMPORT.search(content) is None, path
        assert CLIENT_CALL.search(content) is None, path


def test_provider_boundary_apps_remain_without_implementation() -> None:
    providers = BACKEND_DIR / "apps" / "providers"
    modules = {
        path.name for path in providers.rglob("*.py") if "__pycache__" not in path.parts
    }

    assert modules <= {"__init__.py", "apps.py"}
