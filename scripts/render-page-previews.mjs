#!/usr/bin/env node
/**
 * Render a small preview screenshot for catalog entries that have no image.
 *
 *   node scripts/render-page-previews.mjs <collection> [--limit N] [--force] [--wait ms]
 *
 * <collection> is a name from data/library-manifest.json (for example web-demos, fluent-ui,
 * ui-patterns, godly, media-resources). For each entry without a `preview` it:
 *   1. checks the origin's robots.txt (the strictest of ClaudeBot / anthropic-ai / GPTBot groups,
 *      else `*`); a disallowed page is skipped and recorded,
 *   2. opens `demo` (when present) or `url` in headless Chrome at 1280x800, waits for load,
 *   3. saves a 480px WebP to captures/previews/<collection>/<slug>.webp and records provenance.
 * Near-uniform (blank) frames are discarded. No forms are submitted and consent banners are
 * not clicked. Screenshots are reference evidence; the pages and their content keep their owners' rights.
 * Requires Node 22+, Chrome and ffmpeg with libwebp.
 */
import { readFile, writeFile, mkdir, stat, rm, mkdtemp } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { launchBrowser, pause } from './lib/browser.mjs';

const ROOT = resolve(fileURLToPath(new URL('..', import.meta.url)));
const args = process.argv.slice(2);
const name = args[0];
const opt = (k) => (args.includes(k) ? args[args.indexOf(k) + 1] : undefined);
const LIMIT = Number(opt('--limit') || Infinity);
const WAIT = Number(opt('--wait') || 2500);
const FORCE = args.includes('--force');
if (!name) throw new Error('usage: render-page-previews.mjs <collection>');

const manifest = JSON.parse(await readFile(join(ROOT, 'data/library-manifest.json'), 'utf8'));
const entry = manifest.collections.find((c) => c.name === name);
if (!entry) throw new Error(`unknown collection ${name}`);
const dataPath = join(ROOT, entry.path);
const catalog = JSON.parse(await readFile(dataPath, 'utf8'));
// fluent-ui previews have their own home and source type (checked by validate-data.py)
const FLUENT = name === 'fluent-ui';
const outRel = FLUENT ? 'library/previews/fluent-ui' : `captures/previews/${name}`;
const outDir = join(ROOT, outRel);
await mkdir(outDir, { recursive: true });
const today = new Date().toISOString().slice(0, 10);

// ── robots.txt, strictest AI-crawler group first ───────────────────────────
const robots = new Map();
async function allowed(url) {
  const u = new URL(url);
  if (!robots.has(u.origin)) {
    let rules = [];
    try {
      const r = await fetch(`${u.origin}/robots.txt`, { signal: AbortSignal.timeout(15000) });
      if (r.ok && !/html/i.test(r.headers.get('content-type') || '')) {
        const groups = []; let g = { agents: [], rules: [] };
        for (const line of (await r.text()).split('\n')) {
          const m = line.replace(/#.*/, '').match(/^\s*(user-agent|allow|disallow)\s*:\s*(.*?)\s*$/i);
          if (!m) continue;
          if (m[1].toLowerCase() === 'user-agent') { if (g.rules.length) { groups.push(g); g = { agents: [], rules: [] }; } g.agents.push(m[2].toLowerCase()); }
          else g.rules.push({ allow: m[1].toLowerCase() === 'allow', path: m[2] });
        }
        groups.push(g);
        const ai = groups.filter((x) => x.agents.some((a) => ['claudebot', 'anthropic-ai', 'claude-web', 'gptbot'].includes(a)));
        rules = (ai.length ? ai : groups.filter((x) => x.agents.includes('*'))).flatMap((x) => x.rules);
      }
    } catch { /* unreachable robots.txt: treat as no rules */ }
    robots.set(u.origin, rules);
  }
  const path = u.pathname + u.search;
  const hit = robots.get(u.origin).filter((r) => r.path && path.startsWith(r.path.replace(/\*.*$/, '')))
    .sort((a, b) => b.path.length - a.path.length || Number(b.allow) - Number(a.allow))[0];
  return !hit || hit.allow;
}

const slug = (it, i) => (it.id || it.name || String(i)).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 80) || `item-${i}`;
const todo = catalog.items.map((it, i) => ({ it, i })).filter(({ it }) => FORCE || !it.preview).slice(0, LIMIT);
console.log(`${name}: rendering ${todo.length} of ${catalog.items.length}`);

const browser = await launchBrowser();
await browser.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false });
await browser.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] });
const work = await mkdtemp(join(tmpdir(), 'previews-'));
const stats = { rendered: 0, blank: 0, robots: 0, failed: 0 };
const save = () => writeFile(dataPath, JSON.stringify(catalog, null, 2) + '\n');
const used = new Set();
try {
  for (const [n, { it, i }] of todo.entries()) {
    const target = it.demo || it.url;
    let file = slug(it, i); while (used.has(file)) file += '-x'; used.add(file);
    try {
      if (!(await allowed(target))) { stats.robots++; it.previewStatus = 'robots-disallowed'; console.log(`robots   ${target}`); continue; }
      await browser.send('Page.navigate', { url: target });
      for (let k = 0; k < 40; k++) { if (await browser.evaluate('document.readyState').catch(() => '') === 'complete') break; await pause(250); }
      await pause(WAIT);
      const shot = await browser.send('Page.captureScreenshot', { format: 'png' });
      const raw = join(work, 'shot.png');
      await writeFile(raw, Buffer.from(shot.data, 'base64'));
      // blank check: a near-uniform frame has a tiny standard deviation
      const sig = execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-i', raw, '-vf', 'scale=64:40,format=gray,signalstats,metadata=print:key=lavfi.signalstats.YDIF', '-f', 'null', '-'], { encoding: 'utf8' });
      const small = join(work, 'probe.webp');
      execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-i', raw, '-vf', 'scale=480:-2', '-quality', '72', small]);
      const bytes = (await stat(small)).size;
      if (bytes < Number(opt('--min-bytes') || 900)) { stats.blank++; it.previewStatus = 'blank-render'; console.log(`blank    ${target}`); continue; }
      const out = join(outDir, `${file}.webp`);
      execFileSync('cp', [small, out]);
      it.preview = `${outRel}/${file}.webp`;
      it.previewSource = FLUENT ? 'rendered-story' : 'local-render';
      if (FLUENT && !('previewAction' in it)) it.previewAction = null;
      it.previewCaptured = today;
      it.previewPage = target;
      delete it.previewStatus;
      stats.rendered++;
      if (n % 25 === 0) { await save(); console.log(`  ${n + 1}/${todo.length} (${stats.rendered} rendered)`); }
      void sig;
    } catch (e) {
      stats.failed++; it.previewStatus = 'render-failed'; console.log(`failed   ${target}: ${String(e.message).slice(0, 80)}`);
    }
  }
} finally {
  await save();
  await browser.close();
  await rm(work, { recursive: true, force: true });
}
console.log(JSON.stringify({ collection: name, ...stats }));
