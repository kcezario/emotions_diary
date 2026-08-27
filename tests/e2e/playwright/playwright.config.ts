import { defineConfig, devices } from '@playwright/test'

/**
 * E0 smoke E2E — Chromium only (Frontend Tester / Diretrizes).
 *
 * Pré-requisito: Node do `frontend/.nvmrc` ativo (nvm use) antes de `npx playwright`.
 * O webServer faz build + preview do frontend na porta 4173.
 */
export default defineConfig({
  testDir: '.',
  testMatch: /.*\.spec\.ts/,
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: [['list']],
  use: {
    baseURL: 'http://127.0.0.1:4173',
    trace: 'on-first-retry',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  webServer: {
    command:
      'npm --prefix ../../../frontend run build && npm --prefix ../../../frontend run preview -- --host 127.0.0.1 --port 4173',
    url: 'http://127.0.0.1:4173',
    reuseExistingServer: !process.env.CI,
    timeout: 180_000,
  },
})
