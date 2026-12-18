import assert from 'node:assert/strict';
import { chromium } from 'playwright-core';
import { serve } from 'vitepress';
import { readFile } from 'node:fs/promises';

const base = process.env.SITE_BASE || '/corebase-devflow/';
const source = await readFile('src/docs/guides/full-architecture.md', 'utf8');
const count = source.match(/^```mermaid/gm)?.length;
assert.ok(count, 'Expected Mermaid diagrams');
const { server } = await serve({ root: 'src', port: 0 });
let browser;
try {
  const url = `http://127.0.0.1:${server.address().port}${base}`;
  browser = await chromium.launch({ channel: 'chrome' });
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
  for (const width of [1440, 820, 390]) {
    await page.emulateMedia({ colorScheme: width === 820 ? 'dark' : 'light' });
    await page.setViewportSize({ width, height: 900 });
    await page.goto(url);
    await page.getByRole('button', { name: 'Claude Code', exact: true }).click();
    await page.waitForFunction(() => document.querySelector('#advisor pre')?.textContent.startsWith('/devflow-'));
    assert.equal(await page.locator('.cb-skill-item').count(), 16);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `Homepage overflow: ${width}`);
    await page.goto(url + 'docs/guides/full-architecture');
    const figures = page.locator('figure.flow-diagram');
    await figures.first().waitFor();
    assert.equal(await figures.count(), count);
    for (const f of await figures.all()) {
      await f.scrollIntoViewIfNeeded();
      await f.locator('button:visible, details[open]').first().waitFor({ timeout: 10000 });
      assert.equal(await f.locator('details[open]').count(), 0, errors.join('\n'));
      await f.locator('button img').evaluate(img => img.decode());
    }
    await figures.first().getByRole('button', { name: /Enlarge/ }).click();
    await page.getByRole('dialog').waitFor();
    await page.keyboard.press('Escape');
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `Guide overflow: ${width}`);
    console.log(`${width}px: ${count} diagrams, dialog, host selection and layout passed`);
  }
  assert.deepEqual(errors, []);
} finally {
  await browser?.close();
  server.close();
}
