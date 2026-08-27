import { expect, test } from '@playwright/test'

/**
 * E0 smoke: frontend root is reachable and placeholder title is visible.
 * No product journeys — scaffold only.
 */
test.describe('E0 frontend smoke', () => {
  test('root shows Emotions Diary placeholder', async ({ page }) => {
    await page.goto('/')

    await expect(page).toHaveTitle(/Emotions Diary/i)
    await expect(
      page.getByRole('heading', { level: 1, name: 'Emotions Diary' }),
    ).toBeVisible()
    await expect(page.getByText(/Frontend scaffold \(E0\)/i)).toBeVisible()
  })
})
