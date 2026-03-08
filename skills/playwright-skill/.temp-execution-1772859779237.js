const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ storageState: '/tmp/google-session.json' });
  const page = await context.newPage();
  await page.goto('https://mail.google.com/mail/u/0/#inbox', { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(8000);
  const rows = await page.locator('tr').evaluateAll((els) =>
    els.slice(0, 20).map((el) => (el.innerText || '').trim()).filter(Boolean),
  );
  const hit = rows.find((r) => /17track|verification code|code/i.test(r));
  console.log(hit || 'NO_17TRACK_MESSAGE');
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
