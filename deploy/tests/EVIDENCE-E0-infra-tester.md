# Evidências — Infra Tester — TL-E0 / US004 / US007 / US008 / US009

Data: 2026-08-28  
Branch: `feat/e0-fundacao-git-ci`  
Papel: Infra Tester  
Ambiente: WSL2 / Node **v24.20.0** (nvm via `ci-local.sh`) / Python 3.13.13 (uv) / Playwright Chromium

Script estrutural versionado: `deploy/tests/verify-workflows.sh` (não invoca runner remoto).

## 1. Gate CI local — baseline verde (US007)

```text
$ ./deploy/scripts/ci-local.sh
… Ruff check passed
… Ruff format --check: 45 files already formatted
… ESLint / Prettier check / typecheck
… pytest: 4 passed
… Vitest: 2 passed
==> CI local gate passed (lint + unit). E2E skipped — use --with-e2e for the complete E0 path.
CI_LOCAL_EXIT=0
```

## 2. Efetividade do gate — lint quebrado e restaurado (US007)

Artefato temporário: `backend/_infra_tester_ruff_probe_temp.py` (`import os` → F401).  
Nenhuma alteração permanente em código de produção.

```text
$ ./deploy/scripts/ci-local.sh
==> Ruff check (backend)
F401 `os` imported but unused
  --> _infra_tester_ruff_probe_temp.py:1:8
LINT_BREAK_EXIT=1
```

Após **remover** o arquivo de prova:

```text
$ git status --short   # probe ausente
$ ./deploy/scripts/ci-local.sh
==> CI local gate passed (lint + unit).
LINT_RESTORE_EXIT=0
```

## 3. Caminho CI local com E2E (US009)

Baseline verde:

```text
$ ./deploy/scripts/ci-local.sh --with-e2e
… lint + unit (iguais ao gate)
✓ [chromium] › smoke.spec.ts › E0 frontend smoke › root shows Emotions Diary placeholder
==> CI local complete path passed (lint + unit + E2E)
CI_E2E_EXIT=0
```

Smoke quebrado deliberadamente (asserção `INFRA_TESTER_SMOKE_BREAK` em `tests/e2e/playwright/smoke.spec.ts`) e restaurado a partir de backup. Diff vazio após restore.

```text
$ ./deploy/scripts/ci-local.sh --with-e2e
… lint + unit passaram (fail-fast só no E2E)
✘ [chromium] › smoke.spec.ts › root shows Emotions Diary placeholder
Error: expect(locator).toBeVisible() failed
Locator: getByRole('heading', { name: 'INFRA_TESTER_SMOKE_BREAK', level: 1 })
SMOKE_BREAK_EXIT=1
```

Após restaurar o spec:

```text
$ git diff -- tests/e2e/playwright/smoke.spec.ts   # vazio
$ ./deploy/scripts/ci-local.sh --with-e2e
✓ [chromium] › smoke.spec.ts › root shows Emotions Diary placeholder
SMOKE_RESTORE_EXIT=0
```

## 4. Workflows Actions — estrutura e paridade documentada (US008, US009)

Runner remoto **não** executado (não é aceite de E0).

```text
$ ./deploy/tests/verify-workflows.sh
OK: workflow present (.github/workflows/ci.yml)
OK: no uses: @latest
OK: all uses: pins include major.minor
OK: triggers: push and pull_request on main/dev
OK: jobs lint-and-unit and e2e-smoke present
OK: jobs invoke the local scripts (ci-local.sh, ci-e2e.sh)
OK: README documents job↔script parity and mirror policy
OK: no product Compose under deploy/ (E1 out of scope)
OK: hooks documented as optional; ci-local.sh remains the only obligatory gate
verify-workflows: all structural checks passed
VERIFY_WORKFLOWS_EXIT=0
```

Pins observados em `.github/workflows/ci.yml`:

| Action | Pin |
| :--- | :--- |
| `actions/checkout` | `@v7.0.1` |
| `astral-sh/setup-uv` | `@v10.0.1` |
| `actions/setup-node` | `@v7.0.0` |

Paridade conferida (README raiz + workflow):

| Job Actions | Script local |
| :--- | :--- |
| `lint-and-unit` | `./deploy/scripts/ci-local.sh` |
| `e2e-smoke` | `./deploy/scripts/ci-e2e.sh` (mesmo smoke de `--with-e2e`) |

## 5. Hooks opcionais — não são o único gate (US004)

Conferido no README raiz (`Optional git hooks (not the gate)`), `deploy/README.md`, `deploy/scripts/hooks/pre-commit.sh` e `deploy/scripts/install-git-hooks.sh`.

- Hooks descritos como **optional** / opt-in (Diretrizes A.3).
- Texto explícito de que **não** substituem `ci-local.sh`.
- Gate obrigatório permanece `./deploy/scripts/ci-local.sh`.
- Hook **não** instalado neste ambiente (`OPTIONAL_HOOK_INSTALLED=no`) — válido, pois a instalação é opt-in.

## 6. QA humano

Não exigido para Infra neste Épico (TL-E0).

## 7. Conclusão

| Item | Status |
| :--- | :--- |
| CI local lint+unitários baseline | OK (exit 0) |
| Prova de falha lint + restore | OK (exit 1 → 0) |
| CI local `--with-e2e` baseline | OK (exit 0) |
| Prova de falha smoke + restore | OK (exit 1 → 0) |
| Workflows: jobs, triggers, pins, paridade | OK (exit 0; sem runner remoto) |
| Hooks opcionais e não únicos | OK |
| Compose de produto (E1) ausente | OK |
| Código de produção do Executor intacto | OK |
| Falha persistente no baseline | Nenhuma — Juiz **não** necessário |
