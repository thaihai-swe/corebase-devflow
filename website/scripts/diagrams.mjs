import { createHash } from 'node:crypto';
import { mkdir, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { chromium } from 'playwright-core';
import { createMarkdownRenderer } from 'vitepress';

const md = await createMarkdownRenderer('src', {}, '/');
const diagrams = new Map();
async function collect(dir) {
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const file = join(dir, entry.name);
    if (entry.isDirectory() && !['.vitepress', 'public'].includes(entry.name)) await collect(file);
    if (!entry.isFile() || !file.endsWith('.md')) continue;
    const text = await readFile(file, 'utf8');
    if (!text.includes('mermaid')) continue;
    for (const token of md.parse(text, { path: file })) {
      if (token.type !== 'fence' || token.info.trim() !== 'mermaid') continue;
      const id = createHash('sha256').update(token.content).digest('hex');
      diagrams.set(id, { source: token.content, file });
    }
  }
}
await collect('src');
const output = 'src/public/generated-flows';
await mkdir(output, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome' });
try {
  const page = await browser.newPage();
  await page.route('**/*', route => route.abort());
  await page.addScriptTag({ path: 'node_modules/mermaid/dist/mermaid.min.js' });
  await page.evaluate(() => mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', htmlLabels: false, theme: 'neutral' }));
  for (const [id, { source, file }] of diagrams) {
    const svg = await page.evaluate(async ({ id, source }) => {
      const { svg } = await mermaid.render(`flow-${id}`, source);
      const doc = new DOMParser().parseFromString(svg, 'image/svg+xml');
      if (doc.documentElement.localName !== 'svg' || doc.querySelector('script, iframe, object, embed, a, image')) {
        throw new Error('Invalid or interactive diagram');
      }
      for (const el of doc.querySelectorAll('*')) {
        for (const attr of el.attributes) {
          if (/^on/i.test(attr.name) || (attr.localName === 'href' && !attr.value.startsWith('#'))) {
            throw new Error('Unexpected active diagram attribute');
          }
        }
      }
      return svg;
    }, { id, source }).catch(error => { throw new Error(`${file}: ${error.message}`); });
    await writeFile(join(output, `${id}.svg`), svg);
  }
  for (const file of await readdir(output)) {
    if (/^[a-f0-9]{64}\.svg$/.test(file) && !diagrams.has(file.slice(0, -4))) await rm(join(output, file));
  }
  console.log(`Rendered ${diagrams.size} static diagrams`);
} finally {
  await browser.close();
}
