# Emotions Diary — Frontend

React + TypeScript + Vite SPA scaffold for Épico **E0** (foundation only).

## Stack (this folder)

| Piece           | Choice                                                                              |
| :-------------- | :---------------------------------------------------------------------------------- |
| Runtime         | **Node.js 24** (Active LTS) via **nvm** — pin em `.nvmrc`; mínimo `engines`: `>=20` |
| Package manager | npm (lockfile versionado)                                                           |
| UI              | React + TypeScript (**strict**) + Vite                                              |
| Components      | Material UI (MUI) — default theme only in E0                                        |
| Lint / format   | **ESLint** + **typescript-eslint** + **Prettier** (no conflicting format rules)     |

## Node / nvm (obrigatório)

Canônico: Diretrizes Técnicas **§7.8** e este `.nvmrc`.

```bash
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
cd frontend
nvm install   # instala a linha do .nvmrc se faltar
nvm use
node -v       # 24.x
npm install
```

Agentes (Frontend Executor / Frontend Tester) **devem** carregar o nvm e rodar `nvm use` antes de qualquer `npm`/`npx`. Não confiar no Node que já estiver no `PATH` da IDE.

## Layout vs future work

| Path                            | E0 (now)                          | Later                                     |
| :------------------------------ | :-------------------------------- | :---------------------------------------- |
| `src/app/`                      | Shell placeholder + ThemeProvider | Router, Query, i18n providers             |
| `src/features/`                 | Empty boundary                    | auth, diary, review, history, …           |
| `src/api/`, `src/i18n/`, …      | Empty packages                    | HTTP client, dictionaries, audio helpers  |
| Product screens / domain routes | **Not** implemented               | Product epics                             |
| Contrato visual (CV-*)          | N/A for E0                        | Theme/shell when CV sections are Definido |

## Scripts

| Script                 | Purpose                                                    |
| :--------------------- | :--------------------------------------------------------- |
| `npm run dev`          | Vite dev server                                            |
| `npm run build`        | `tsc -b` + production bundle                               |
| `npm run typecheck`    | TypeScript project references (`tsc -b`)                   |
| `npm run lint`         | ESLint                                                     |
| `npm run format:check` | Prettier check                                             |
| `npm run format`       | Prettier write                                             |
| `npm run test`         | Vitest + Testing Library (`src/**/*.{test,spec}.{ts,tsx}`) |

## Checks (Executor baseline)

Com nvm ativo (`nvm use`):

```bash
cd frontend
npm run lint
npm run format:check
npm run typecheck
npm run build
```

## Tests (Frontend Tester)

Com nvm ativo (`nvm use`):

```bash
cd frontend
npm run test
```

- Unit/component: Vitest + React Testing Library (ex.: `src/app/App.test.tsx`).
- E2E smoke Chromium: ver `tests/e2e/README.md` (pacote em `tests/e2e/playwright/`).
- Checklist QA humano: `tests/e2e/QA-FRONTEND-CHECKLIST-E0.md`.

## Notes

- No product UI or domain routes in E0.
- Do not invent visual tokens beyond MUI defaults until `.cursor/docs/contrato-visual/` sections are defined.
- Frontend is never a security boundary (Architecture / Stack).
