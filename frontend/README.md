# Emotions Diary — Frontend

React + TypeScript + Vite single-page application.

## Stack (this folder)

| Piece           | Choice                                                                       |
| :-------------- | :--------------------------------------------------------------------------- |
| Runtime         | **Node.js 24** (Active LTS) via **nvm**, pinned in `.nvmrc`; `engines: >=20` |
| Package manager | npm (lockfile is versioned)                                                  |
| UI              | React + TypeScript (**strict**) + Vite                                       |
| Components      | Material UI (MUI)                                                            |
| Lint / format   | **ESLint** + **typescript-eslint** + **Prettier** (no conflicting rules)     |

## Node / nvm

`.nvmrc` is the source of truth for the Node version. Activate it before any
`npm` / `npx` command instead of relying on whatever Node is already on `PATH`.

```bash
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
cd frontend
nvm install
nvm use
node -v       # 24.x
npm install
```

## Layout

| Path                       | Contents                                 |
| :------------------------- | :--------------------------------------- |
| `src/app/`                 | App shell, providers, theme              |
| `src/features/`            | Feature modules (auth, diary, review, …) |
| `src/api/`                 | HTTP client and generated API types      |
| `src/components/`          | Shared presentational components         |
| `src/hooks/`, `src/utils/` | Shared hooks and utilities               |
| `src/i18n/`                | i18next dictionaries (pt-BR, en, es)     |
| `src/audio/`               | Web Media API helpers for audio capture  |
| `src/types/`               | Shared TypeScript types                  |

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

## Local checks

With nvm active (`nvm use`):

```bash
cd frontend
npm run lint
npm run format:check
npm run typecheck
npm run build
npm run test
```

End-to-end smoke tests live in [`../tests/e2e/`](../tests/e2e/README.md).

## Notes

- The frontend is never a security boundary; authorization is enforced by the backend.
- Theming stays on MUI defaults until design tokens are defined.
