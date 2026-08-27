# Evidências — Backend Tester — TL-E0 / US004 / US005

Data: 2026-08-27  
Branch: `feat/e0-fundacao-git-ci`  
Papel: Backend Tester  
Ambiente: WSL2 / Python 3.13.13 / Django 5.2.17

## 1. Configuração pytest + pytest-django (US005)

- Dev deps: `pytest`, `pytest-django` via `uv` (`dependency-groups.dev`)
- `pyproject.toml` → `[tool.pytest.ini_options]` com
  `DJANGO_SETTINGS_MODULE = "config.settings.test"`
- Suíte: `backend/tests/test_settings_smoke.py` (≥ 1 teste observável)

## 2. Documentação PostgreSQL (US005)

- Comentário em `config/settings/test.py`
- Seção **Tests / Database strategy** em `backend/README.md`
- Mensagem canônica: suítes críticas futuras (RLS, locking, JSONB, TX concorrente)
  usam **PostgreSQL real**; SQLite não é estratégia permanente.

## 3. Execução pytest (baseline verde)

```text
$ cd backend && uv run pytest -v
… 4 passed in 0.01s
PYTEST_EXIT=0
```

Casos:

- `test_django_settings_module_is_test`
- `test_debug_is_false_in_test_settings`
- `test_boundary_apps_are_installed`
- `test_common_package_is_importable`

## 4. Prova de efetividade do Ruff (US004)

Arquivo temporariamente alterado: `common/__init__.py` (import `os` não usado → F401).

```text
$ uv run ruff check common/__init__.py
F401 `os` imported but unused
RUFF_VIOLATION_EXIT=1
```

Após **reverter** o arquivo ao conteúdo original:

```text
$ uv run ruff check common/__init__.py
All checks passed!
RUFF_REVERT_EXIT=0
RESTORE_OK (diff vazio vs backup)
```

Reexecução pós-reversão:

```text
$ uv run ruff check . && uv run pytest -q
All checks passed!
4 passed
SUITE_EXIT=0
```

Nenhuma alteração permanente em código de produção do Executor.

## 5. QA humano

Não exigido para Backend neste Épico (TL-E0).

## 6. Conclusão

| Item | Status |
| :--- | :--- |
| pytest + pytest-django | OK |
| ≥ 1 teste unitário | OK (4) |
| Doc PostgreSQL real | OK |
| Suite verde | OK (exit 0) |
| Prova Ruff + revert | OK (exit 1 → 0) |
| Código de produção do Executor intacto | OK |
| Falha persistente no baseline | Nenhuma — Juiz **não** necessário |
