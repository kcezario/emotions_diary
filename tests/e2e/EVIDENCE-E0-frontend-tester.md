# Evidências — Frontend Tester — TL-E0 / US004 / US005 / US006

Data: 2026-08-27  
Branch: `feat/e0-fundacao-git-ci`  
Papel: Frontend Tester  
Ambiente: WSL2 / Node **v24.20.0** (nvm, `frontend/.nvmrc`) / npm 11.19.0

## 1. Vitest + React Testing Library (US005)

- Dev deps: `@testing-library/react`, `@testing-library/jest-dom`, `@testing-library/user-event`, `jsdom` (Vitest já no scaffold)
- Config: `frontend/vitest.config.ts` (separada de `vite.config.ts` para não acoplar `tsc -b` ao Vite aninhado do Vitest)
- Setup: `frontend/src/test/setup.ts` (jest-dom + cleanup)
- Suíte: `frontend/src/app/App.test.tsx` (≥ 1 render do App shell)
- Script: `npm run test` → `vitest run` (removido `--passWithNoTests`)

```text
$ cd frontend && nvm use && npm run test
✓ src/app/App.test.tsx (2 tests)
Test Files  1 passed (1)
Tests  2 passed (2)
VITEST_EXIT=0
```

## 2. Playwright Chromium smoke (US006)

- Árvore: `tests/e2e/playwright/` (`package.json`, `playwright.config.ts`, `smoke.spec.ts`)
- Alvo: projeto **chromium** only
- webServer: `npm run build` + `npm run preview` do frontend em `127.0.0.1:4173`
- Docs: `tests/e2e/README.md` (+ ponteiros no README raiz e `frontend/README.md`)

```text
$ cd tests/e2e/playwright && npm install && npx playwright install chromium
PW_INSTALL_EXIT=0

$ npx playwright test --project=chromium
✓ [chromium] › smoke.spec.ts › root shows Emotions Diary placeholder
1 passed
PW_TEST_EXIT=0
```

## 3. Prova de efetividade ESLint / Prettier (US004)

Arquivos temporários sob `frontend/src/app/` (removidos após a prova):

| Prova | Artefato | Exit |
| :--- | :--- | ---: |
| ESLint (`no-unused-vars`) | `_eslint_probe_temp.ts` | **1** |
| Prettier (`format:check`) | `_prettier_probe_temp.tsx` | **1** |
| ESLint após remoção | — | **0** |
| Prettier após remoção | — | **0** |

Nenhuma alteração permanente em código de produção do Executor.

## 4. QA humano

Checklist: `tests/e2e/QA-FRONTEND-CHECKLIST-E0.md`  
Itens: (1) `npm run dev` sobe; (2) placeholder visível — sem critérios visuais de produto.

## 5. Conclusão

| Item | Status |
| :--- | :--- |
| Vitest + RTL + ≥ 1 teste App shell | OK |
| Playwright Chromium + ≥ 1 smoke | OK |
| Docs de execução E2E | OK |
| Suites verdes (Vitest + Playwright) | OK (exit 0) |
| Prova ESLint/Prettier + revert | OK (exit 1 → 0) |
| Checklist QA (Frontend) | OK |
| Código de produção do Executor intacto | OK |
| Falha persistente no baseline | Nenhuma — Juiz **não** necessário |
