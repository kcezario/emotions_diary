# E2E — Playwright (E0)

Smoke tests for the Emotions Diary monorepo. Primary browser: **Chromium**.

## Layout

| Path | Purpose |
| :--- | :--- |
| `tests/e2e/playwright/` | Playwright package (config + specs) |
| `tests/e2e/playwright/smoke.spec.ts` | E0 root/placeholder smoke |
| `frontend/` | App under test (Vite preview via webServer) |

## Prerequisites

1. **Node 24** via nvm (canonical: `frontend/.nvmrc`):

```bash
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
cd frontend
nvm install
nvm use
node -v   # 24.x
npm install
```

2. Keep the same Node active when installing/running Playwright (do not rely on the IDE’s default `PATH` Node).

## Install Playwright + Chromium

From the repository root (with nvm already active):

```bash
cd tests/e2e/playwright
npm install
npx playwright install chromium
# or: npm run install:browsers
```

## Run smoke (Chromium)

```bash
# nvm still active (Node 24.x)
cd tests/e2e/playwright
npx playwright test --project=chromium
# or: npm run test:smoke
```

The config starts `frontend` via `npm run build` + `npm run preview` on `http://127.0.0.1:4173` (unless a server is already reused locally).

Expected: exit **0**; heading **Emotions Diary** and scaffold text visible.

## Notes

- E0 covers scaffold smoke only — no product journeys (diary, audio, review).
- CI local with E2E (`deploy/scripts` `--with-e2e`) is owned by **Infra** in later TL-E0 steps; this package is the suite those scripts call.
- Artifacts (`test-results/`, `playwright-report/`) are gitignored.
