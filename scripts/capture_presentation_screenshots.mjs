import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const playwrightPath = process.env.TRIPSYNC_PLAYWRIGHT_ENTRY;
if (!playwrightPath) throw new Error('Set TRIPSYNC_PLAYWRIGHT_ENTRY to the installed Playwright ESM entry.');
const { chromium } = await import(pathToFileURL(playwrightPath).href);

const out = path.resolve(process.argv[2] || 'docs/app_screenshots');
const password = process.env.TRIPSYNC_SCREENSHOT_PASSWORD;
if (!password) throw new Error('Set TRIPSYNC_SCREENSHOT_PASSWORD for the local demo account.');
await fs.mkdir(out, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1050 }, deviceScaleFactor: 1 });
page.setDefaultTimeout(15000);
const capture = async (name) => {
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(out, `${name}.png`), fullPage: true });
};

try {
  await page.goto('http://127.0.0.1:8000/', { waitUntil: 'networkidle' });
  await capture('01-landing');
  await page.getByRole('button', { name: 'Sign in' }).first().click();
  await page.getByLabel('Email address').fill('maya@tripsync.demo');
  await page.getByLabel('Password').fill(password);
  await page.getByRole('button', { name: 'Sign in', exact: true }).click();
  await page.locator('.sidebar').waitFor({ state: 'visible' });
  await capture('02-dashboard');

  const nav = async (id) => {
    await page.locator(`.sidebar [data-page="${id}"]`).click();
    await page.locator('.page').waitFor({ state: 'visible' });
    await page.waitForTimeout(400);
  };
  await nav('trips');
  await capture('03-trips');
  const tripOpen = page.getByRole('button', { name: /Open trip|View trip|Monsoon in Munnar/i }).first();
  if (await tripOpen.count()) await tripOpen.click();
  else await page.getByText('Monsoon in Munnar', { exact: true }).first().click();
  await page.getByRole('button', { name: 'Itinerary', exact: true }).click().catch(() => {});
  await capture('04-itinerary');
  await page.getByRole('button', { name: /Resolve a split/i }).click().catch(() => {});
  await capture('05-split-planner');
  await page.keyboard.press('Escape').catch(() => {});

  await nav('concierge');
  await capture('06-ai-planner');
  await page.getByRole('button', { name: /Private pool · Munnar/i }).click().catch(() => {});
  await page.locator('textarea#ai-message').fill('Find nature and tea places in Munnar for 4 people under ₹8,000 per person');
  await page.locator('form[data-form="concierge"] button[type="submit"]').click();
  await page.getByText(/Recommended places/i).waitFor({ state: 'visible' });
  await page.waitForTimeout(1800);
  await capture('07-ai-recommendations');

  await nav('discover');
  await capture('08-discover');
  await nav('stays');
  await capture('09-stays');
  await nav('documents');
  await capture('10-document-vault');
  await nav('offline');
  await capture('11-offline-vault');
  await nav('notifications');
  await capture('12-notifications');
  console.log(JSON.stringify({ output: out, files: await fs.readdir(out) }, null, 2));
} finally {
  await browser.close();
}
