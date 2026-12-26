import { execFileSync } from 'node:child_process';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const WEBSITE_DIR = path.resolve(__dirname, '..');
const REPO_ROOT = path.resolve(WEBSITE_DIR, '..');
const DOCS_SRC = path.join(REPO_ROOT, 'docs');
const DOCS_OUT = path.join(WEBSITE_DIR, 'src', 'docs');
const VIZ_SRC = path.join(DOCS_SRC, 'visualizations');
const VIZ_OUT = path.join(WEBSITE_DIR, 'src', 'public', 'visualizations');

const GITHUB_REPO = 'https://github.com/thaihai-swe/corebase-devflow';
const GITHUB_BRANCH = 'main';

async function walk(dir) {
  const entries = await fs.readdir(dir, { withFileTypes: true });
  const files = [];
  for (const entry of entries) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      files.push(...(await walk(full)));
    } else if (entry.isFile()) {
      files.push(full);
    }
  }
  return files;
}

function toPosix(p) {
  return p.split(path.sep).join('/');
}

/**
 * Rewrite markdown links from repo-relative paths to VitePress routes or GitHub URLs.
 */
function rewriteLinks(markdown, sourceAbsPath) {
  const sourceDir = path.dirname(sourceAbsPath);
  return markdown.replace(/(!?\[[^\]]*\])\(([^)\s]+)(\s+"[^"]*")?\)/g, (match, label, rawUrl, title = '') => {
    if (/^(https?:|mailto:|#)/.test(rawUrl)) {
      return match;
    }

    const [pathPart, hashPart] = rawUrl.split('#');
    const hash = hashPart ? `#${hashPart}` : '';
    const resolvedAbs = path.resolve(sourceDir, pathPart);
    const repoRel = toPosix(path.relative(REPO_ROOT, resolvedAbs));

    if (['website/src/public/examples/payment-retry.html', 'website/src/public/examples/workspace.html'].includes(repoRel)) {
      return `${label}(/examples/${path.basename(repoRel)}${hash}${title})`;
    }
    if (repoRel === 'shared/policies/skill-document-matrix.md') return `${label}(/docs/reference/skill-document-matrix${hash}${title})`;

    // Quickstart at repo root -> /docs/quickstart
    if (repoRel === 'QUICKSTART.md') {
      return `${label}(/docs/quickstart${hash}${title})`;
    }

    // Visualization PNGs -> optimized WebP in public/visualizations/
    if (repoRel.startsWith('docs/visualizations/') && repoRel.endsWith('.png')) {
      const webpRel = repoRel.slice('docs/visualizations/'.length).replace(/\.png$/i, '.webp');
      return `${label}(/visualizations/${webpRel}${title})`;
    }

    // Internal markdown files under docs/
    if (repoRel.startsWith('docs/') && repoRel.endsWith('.md')) {
      let docRoute = '/' + repoRel.replace(/\.md$/, '');
      if (docRoute.endsWith('/README')) {
        docRoute = docRoute.slice(0, -'README'.length);
      }
      return `${label}(${docRoute}${hash}${title})`;
    }

    // Everything else inside the repo (shared/, skills/, tools/, workspace-assets/, *.json) -> GitHub
    const isDir = rawUrl.endsWith('/');
    const ghKind = isDir ? 'tree' : 'blob';
    const cleanRel = repoRel.replace(/\/$/, '');
    return `${label}(${GITHUB_REPO}/${ghKind}/${GITHUB_BRANCH}/${cleanRel}${hash}${title})`;
  });
}

/**
 * Escape bare HTML-like placeholders outside fenced/inline code so Vue's template compiler does not choke.
 */
function sanitizeForVue(markdown) {
  const lines = markdown.split('\n');
  let inFence = false;
  return lines
    .map((line) => {
      if (/^\s*```/.test(line)) {
        inFence = !inFence;
        return line;
      }
      if (inFence) return line;
      // Split by inline code spans so we only touch prose
      const parts = line.split(/(`[^`]*`)/g);
      return parts
        .map((part, idx) => {
          if (idx % 2 === 1) return part; // inline code
          return part.replace(/<([a-zA-Z0-9_-]+(?:\s+[^>]*)?)>/g, (m, inner) => {
            // Allow standard safe HTML tags
            const tagName = inner.split(/\s+/)[0].toLowerCase();
            const allowed = new Set([
              'a', 'br', 'code', 'details', 'div', 'em', 'hr', 'img', 'kbd', 'li',
              'ol', 'p', 'pre', 'span', 'strong', 'sub', 'summary', 'sup', 'table',
              'tbody', 'td', 'th', 'thead', 'tr', 'ul',
            ]);
            if (allowed.has(tagName)) return m;
            return `&lt;${inner}&gt;`;
          });
        })
        .join('');
    })
    .join('\n');
}

async function syncMarkdown() {
  await fs.rm(DOCS_OUT, { recursive: true, force: true });
  await fs.mkdir(DOCS_OUT, { recursive: true });

  const advisor = execFileSync(process.env.PYTHON || 'python3', [path.join(__dirname, 'advisor.py')]);
  await fs.writeFile(path.join(DOCS_OUT, 'advisor.json'), advisor);

  await fs.mkdir(path.join(DOCS_OUT, 'reference'), { recursive: true });
  await fs.copyFile(path.join(REPO_ROOT, 'shared/policies/skill-document-matrix.md'),
    path.join(DOCS_OUT, 'reference/skill-document-matrix.md'));

  // 1. Stage QUICKSTART.md -> website/src/docs/quickstart.md
  const quickstartSrc = path.join(REPO_ROOT, 'QUICKSTART.md');
  const quickstartRaw = await fs.readFile(quickstartSrc, 'utf8');
  const quickstartOut = sanitizeForVue(rewriteLinks(quickstartRaw, quickstartSrc));
  await fs.writeFile(path.join(DOCS_OUT, 'quickstart.md'), quickstartOut, 'utf8');

  // 2. Stage docs/**/*.md
  const allDocFiles = await walk(DOCS_SRC);
  let mdCount = 1;
  for (const absPath of allDocFiles) {
    if (!absPath.endsWith('.md')) continue;
    const relFromDocs = path.relative(DOCS_SRC, absPath);
    const outRel =
      path.basename(relFromDocs) === 'README.md'
        ? path.join(path.dirname(relFromDocs), 'index.md')
        : relFromDocs;
    const outAbs = path.join(DOCS_OUT, outRel);
    await fs.mkdir(path.dirname(outAbs), { recursive: true });
    const raw = await fs.readFile(absPath, 'utf8');
    const processed = sanitizeForVue(rewriteLinks(raw, absPath));
    await fs.writeFile(outAbs, processed, 'utf8');
    mdCount += 1;
  }
  return mdCount;
}

async function optimizeVisualizations() {
  await fs.mkdir(VIZ_OUT, { recursive: true });
  const allFiles = await walk(VIZ_SRC);
  const pngs = allFiles.filter((f) => f.toLowerCase().endsWith('.png'));

  let totalRawBytes = 0;
  let totalWebpBytes = 0;
  let converted = 0;
  let skipped = 0;

  const expected = new Set();
  for (const srcPng of pngs) {
    const rel = path.relative(VIZ_SRC, srcPng);
    const destWebp = path.join(VIZ_OUT, rel.replace(/\.png$/i, '.webp'));
    expected.add(destWebp);
    await fs.mkdir(path.dirname(destWebp), { recursive: true });

    const srcStat = await fs.stat(srcPng);
    totalRawBytes += srcStat.size;

    let needsConvert = true;
    try {
      const destStat = await fs.stat(destWebp);
      if (destStat.mtimeMs >= srcStat.mtimeMs && destStat.size > 0) {
        needsConvert = false;
        totalWebpBytes += destStat.size;
        skipped += 1;
      }
    } catch {
      needsConvert = true;
    }

    if (needsConvert) {
      await sharp(srcPng)
        .resize({ width: 1600, withoutEnlargement: true })
        .webp({ quality: 84, effort: 4 })
        .toFile(destWebp);
      const destStat = await fs.stat(destWebp);
      totalWebpBytes += destStat.size;
      converted += 1;
    }
  }

  const index = await fs.readFile(path.join(VIZ_SRC, 'README.md'), 'utf8');
  const sections = [];
  const ids = new Set();
  for (const line of index.split(/\r?\n/)) {
    if (line.startsWith('### ')) {
      const id = line.slice(4).trim();
      const title = id.split('-').map(word => word[0].toUpperCase() + word.slice(1)).join(' ');
      sections.push({ id, title, items: [] });
    } else if (line.startsWith('- [')) {
      const entry = line.match(/^- \[(\d+ [^\]]+)\]\(([^)]+\.png)\) — (.+) \[Source\]\(/);
      if (!entry) throw new Error(`Invalid diagram entry: ${line}`);
      const [, title, png, description] = entry;
      const id = title.split(' ')[0];
      const section = sections.at(-1);
      const webp = png.slice(0, -4) + '.webp';
      if (ids.has(id) || !png.startsWith(`${section.id}/${id}-`) || !expected.delete(path.join(VIZ_OUT, webp))) {
        throw new Error(`Duplicate or mismatched gallery entry: ${png}`);
      }
      ids.add(id);
      section.items.push([title, description, `/visualizations/${webp}`]);
    }
  }
  if (expected.size || !ids.size) throw new Error(`Unlisted diagrams: ${[...expected].join(', ')}`);
  const listed = new Set(sections.flatMap(section => section.items.map(([, , url]) => path.join(VIZ_OUT, url.slice('/visualizations/'.length)))));
  for (const file of await walk(VIZ_OUT)) {
    if (file.endsWith('.webp') && !listed.has(file)) await fs.unlink(file);
  }
  await fs.writeFile(path.join(DOCS_OUT, 'gallery.json'), JSON.stringify({ count: listed.size, sections }));
  return { count: pngs.length, converted, skipped, totalRawBytes, totalWebpBytes };
}

async function main() {
  const mdCount = await syncMarkdown();
  const img = await optimizeVisualizations();
  const rawMB = (img.totalRawBytes / 1024 / 1024).toFixed(2);
  const webpMB = (img.totalWebpBytes / 1024 / 1024).toFixed(2);
  const pct = img.totalRawBytes > 0 ? ((1 - img.totalWebpBytes / img.totalRawBytes) * 100).toFixed(1) : '0.0';
  console.log(
    `[sync-docs] Staged ${mdCount} markdown docs. Diagrams: ${img.count} total (${img.converted} converted, ${img.skipped} cached) — ${rawMB} MB PNG -> ${webpMB} MB WebP (-${pct}%).`
  );
}

main().catch((err) => {
  console.error('[sync-docs] Failed:', err);
  process.exit(1);
});
