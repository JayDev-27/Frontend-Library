#!/usr/bin/env node
/** Index visual references from four maintained example galleries. Node 22+ and Chrome. */
import { readFile, writeFile } from 'node:fs/promises';
import { parseArgs } from 'node:util';
import { launchBrowser, pause } from './lib/browser.mjs';

const repoPath = new URL('../', import.meta.url);
const mapGallery = 'https://maplibre.org/maplibre-gl-js/docs/examples/';
const playCanvasGallery = 'https://playcanvas.vercel.app/';
const fiberCommit = 'd23a8b4b6415ba8df3516a37d379c076c5343e28';
const echartsCommit = '88ca004030e999073a15303e5fe32462b8fefae2';
const fiberIndex = `https://raw.githubusercontent.com/pmndrs/react-three-fiber/${fiberCommit}/docs/getting-started/examples.mdx`;
const echartsIndex = `https://raw.githubusercontent.com/apache/echarts-examples/${echartsCommit}/src/data/chart-list-data.js`;
// These entries failed to decode in the browser during the 2026-12-08 thumbnail audit.
const unavailableFiberPreviews = new Set([
  'starwars', 'building-dynamic-envmaps', 'ssr-test', 'basic-demo',
  'simple-physics-demo', 'simple-physics-demo-with-debug-bounds',
]);

const { values } = parseArgs({ options: { collected: { type: 'string' } } });
const collected = values.collected || new Date().toISOString().slice(0, 10);
if (!/^\d{4}-\d{2}-\d{2}$/.test(collected) || !Number.isFinite(Date.parse(collected))) {
  throw new Error('--collected must be a calendar date (YYYY-MM-DD)');
}

function record(platform, attribution, source, demo) {
  return { ...demo, platform, attribution, source, collected, kind: 'visual-demo', previewSource: 'publisher-thumbnail' };
}

function words(slug) {
  return slug.split('-').map((word) => word.length ? word[0].toUpperCase() + word.slice(1) : '').join(' ');
}

async function getText(url) {
  const response = await fetch(url, { signal: AbortSignal.timeout(30000) });
  if (!response.ok) throw new Error(`${response.status} from ${url}`);
  return response.text();
}

async function fiberDemos() {
  const markdown = await getText(fiberIndex);
  const result = [];
  for (const line of markdown.split('\n')) {
    const match = line.match(/\[!\[([^\]]+)\]\((https:\/\/pmndrs\.github\.io\/examples\/[^)]+\/thumbnail\.(?:webp|png))\)\]\((https:\/\/pmndrs\.github\.io\/examples\/[^)]+)\)/u);
    if (!match) continue;
    const [, label, preview, url] = match;
    if (unavailableFiberPreviews.has(new URL(url).pathname.split('/').filter(Boolean).at(-1))) continue;
    const name = words(label.replace(/ demo$/i, ''));
    const tags = [...line.matchAll(/<span>([^<]+)<\/span>/g)].map((entry) => entry[1]);
    result.push(record('React Three Fiber', 'pmndrs and the example authors', fiberIndex,
      { name, url, preview, category: 'Web 3D', tags }));
  }
  return result;
}

async function echartsDemos() {
  const index = await getText(echartsIndex);
  const rows = JSON.parse(index.split('export default ')[1].trim().replace(/;$/u, ''));
  const root = 'https://echarts.apache.org/examples/';
  return diversify(rows.filter(({ id, title, noExplore, redirect }) => /^[a-z0-9-]+$/.test(id) && title && !noExplore && !redirect)
    .map(({ id, title, category, tags }) => record('Apache ECharts', 'Apache ECharts contributors', echartsIndex,
      { name: title, url: `${root}en/editor.html?c=${id}`, preview: `${root}data/thumb/${id}.webp`,
        category: words(category[0] || 'data-visualization'), tags })));
}

async function readGallery(browser, url, element, reader) {
  await browser.send('Page.navigate', { url });
  const origin = new URL(url).origin;
  for (let i = 0; i < 120; i++) {
    try {
      const ready = await browser.evaluate(`location.origin === ${JSON.stringify(origin)} &&
        document.querySelectorAll(${JSON.stringify(element)}).length >= 100`);
      if (ready) return browser.evaluate(`(${reader})()`);
    } catch (err) {
      if (!/context|navigation/i.test(err.message)) throw err;
    }
    await pause(125);
  }
  throw new Error(`Example cards did not render at ${url}`);
}

async function browserDemos() {
  const browser = await launchBrowser();
  try {
    await browser.send('Emulation.setDeviceMetricsOverride', {
      width: 1440, height: 900, deviceScaleFactor: 1, mobile: false,
    });
    // Discovery reads markup only. The library viewer checks the selected URLs separately.
    await browser.send('Network.setBlockedURLs', { urls: ['*.webp', '*.jpg', '*.png'] });
    const mapRows = await readGallery(browser, mapGallery, 'a.example-card', () =>
      [...document.querySelectorAll('a.example-card')].map((a) => ({
        name: a.querySelector('h3')?.textContent.trim(), url: a.href,
        preview: a.querySelector('img')?.src, category: 'Interactive maps',
      })));
    const playRows = await readGallery(browser, playCanvasGallery, '.nav-item', () =>
      [...document.querySelectorAll('a[href^="#/"]')].filter((a) => a.querySelector('.nav-item')).map((a) => ({
        name: a.querySelector('.nav-item-text')?.textContent.trim(), url: a.href,
        preview: a.querySelector('img.large-thumbnail')?.src,
        category: new URL(a.href).hash.split('/')[1],
      })));
    return [
      mapRows.map((demo) => record('MapLibre GL JS', 'MapLibre contributors', mapGallery, demo)),
      diversify(playRows.filter(({ category }) => category !== 'test' && category !== 'debug').map((demo) =>
        record('PlayCanvas', 'PlayCanvas and example contributors', playCanvasGallery,
          { ...demo, category: words(demo.category) }))),
    ];
  } finally {
    await browser.close();
  }
}

function interleave(groups) {
  const result = [];
  const length = Math.max(0, ...groups.map((group) => group.length));
  for (let i = 0; i < length; i++) {
    for (const group of groups) {
      if (i < group.length) result.push(group[i]);
    }
  }
  return result;
}

function diversify(rows) {
  const categories = new Map();
  for (const row of rows) {
    if (!categories.has(row.category)) categories.set(row.category, []);
    categories.get(row.category).push(row);
  }
  return interleave([...categories.values()]);
}

async function existingUrls() {
  const manifest = JSON.parse(await readFile(new URL('data/library-manifest.json', repoPath), 'utf8'));
  const urls = new Set();
  for (const collection of manifest.collections) {
    if (collection.name === 'visual-demos') continue;
    const data = JSON.parse(await readFile(new URL(collection.path, repoPath), 'utf8'));
    for (const item of data.items) urls.add(canonical(item.url));
  }
  return urls;
}

function canonical(url) {
  return url.replace(/\/$/, '');
}

function https(url) {
  return typeof url === 'string' && url.startsWith('https://');
}

const [fiber, echarts, [maps, play], urls] = await Promise.all([
  fiberDemos(), echartsDemos(), browserDemos(), existingUrls(),
]);
const previews = new Set();
const groups = [[fiber, 142], [play, 140], [maps, 130], [echarts, 110]].map(([candidates, quota]) => {
  const group = [];
  for (const row of candidates) {
    if (!row.name || !https(row.url) || !https(row.preview)) continue;
    if (urls.has(canonical(row.url)) || previews.has(row.preview)) continue;
    urls.add(canonical(row.url));
    previews.add(row.preview);
    group.push(row);
    if (group.length === quota) break;
  }
  if (group.length !== quota) {
    throw new Error(`Only ${group.length} of ${quota} previews available for ${candidates[0]?.platform}`);
  }
  return group;
});

const items = interleave(groups);
const catalog = { collected, count: items.length, items };
await writeFile(new URL('data/visual-demos.json', repoPath), JSON.stringify(catalog, null, 2) + '\n');
for (const group of groups) console.log(`${group[0].platform}: ${group.length}`);
console.log(`${items.length} visual demos with unique thumbnail URLs`);
