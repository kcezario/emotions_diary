import { expect, test } from '@playwright/test'

test.describe('frontend smoke', () => {
  test('root is reachable and renders the app heading', async ({ page }) => {
    await page.goto('/')

    await expect(page).toHaveTitle(/Emotions Diary/i)
    await expect(
      page.getByRole('heading', { level: 1, name: 'Emotions Diary' }),
    ).toBeVisible()
    await expect(page.getByText(/under construction/i)).toBeVisible()
  })
})
