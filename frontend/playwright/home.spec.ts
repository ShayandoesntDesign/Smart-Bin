import { test, expect } from '@playwright/test';
test('public foundation renders simulation label and four compartments', async ({ page }) => { await page.goto('/'); await expect(page.getByText('SIMULATED')).toBeVisible(); await expect(page.getByLabel('Four bin compartments')).toBeVisible(); });
