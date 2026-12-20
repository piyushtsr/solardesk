import { test, expect } from '@playwright/test'

test('agent overlay remains available and observes the app', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByText('Good morning')).toBeVisible()
  await page.getByRole('button', { name: 'Open AI assistant' }).click()
  await expect(page.getByText('SolarDesk AI')).toBeVisible()
  await expect(page.getByText('Connected', { exact: true })).toBeVisible({ timeout: 10000 })
  await page.getByLabel('Agent instruction').fill('Open the Customers page.')
  await page.getByRole('button', { name: 'Send instruction' }).click()
  await expect(page.getByText(/Perform|Open the Customers|Deterministic|Observing/i).first()).toBeVisible({ timeout: 10000 })
})
