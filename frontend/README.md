# Emotions Diary — Frontend

React + TypeScript + Vite SPA scaffold for Épico **E0** (foundation only).

## Stack (this folder)

| Piece         | Choice                                                                          |
| :------------ | :------------------------------------------------------------------------------ |
| Runtime       | Node.js **≥ 20** (lockfile via npm)                                             |
| UI            | React + TypeScript (**strict**) + Vite                                          |
| Components    | Material UI (MUI) — default theme only in E0                                    |
| Lint / format | **ESLint** + **typescript-eslint** + **Prettier** (no conflicting format rules) |

## Layout vs future work

| Path                            | E0 (now)                          | Later                                     |
| :------------------------------ | :-------------------------------- | :---------------------------------------- |
| `src/app/`                      | Shell placeholder + ThemeProvider | Router, Query, i18n providers             |
| `src/features/`                 | Empty boundary                    | auth, diary, review, history, …           |
| `src/api/`, `src/i18n/`, …      | Empty packages                    | HTTP client, dictionaries, audio helpers  |
| Product screens / domain routes | **Not** implemented               | Product epics                             |
| Contrato visual (CV-*)          | N/A for E0                        | Theme/shell when CV sections are Definido |

## Scripts

| Script                 | Purpose                                                        |
| :--------------------- | :------------------------------------------------------------- |
| `npm run dev`          | Vite dev server                                                |
| `npm run build`        | `tsc -b` + production bundle                                   |
| `npm run typecheck`    | TypeScript project references (`tsc -b`)                       |
| `npm run lint`         | ESLint                                                         |
| `npm run format:check` | Prettier check                                                 |
| `npm run format`       | Prettier write                                                 |
| `npm run test`         | Vitest (`--passWithNoTests` until Frontend Tester adds suites) |

## Setup

```bash
cd frontend
# Use Node ≥ 20 (nvm use 24 or equivalent)
npm install
```

## Checks (Executor baseline)

```bash
cd frontend
npm run lint
npm run format:check
npm run typecheck
npm run build
```

## Tests (Frontend Tester)

Vitest + React Testing Library and Playwright smoke live in later TaskList steps (not this scaffold’s acceptance).

## Notes

- No product UI or domain routes in E0.
- Do not invent visual tokens beyond MUI defaults until `.cursor/docs/contrato-visual/` sections are defined.
- Frontend is never a security boundary (Architecture / Stack).
