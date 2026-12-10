#!/usr/bin/env node
/**
 * S-44 — regresja wizualna: zrzuty kluczowych stron vs porównywane drzewo.
 *
 * Audyt 2026-12-10 (P4/S-44): zmiany CSS/layoutu przechodziły bez śladu —
 * testy sprawdzają DOM i asercje, nie piksele. Ten skil pstryka zrzuty
 * w prawdziwym Chromium (@sparticuz/chromium z npm + puppeteer-core) i
 * porównuje dwa drzewa kodu pixelmatchem.
 *
 * Design (świadomy):
 *  • Porównywanie **PR ↔ main w jednym runie CI** zamiast commitowanych
 *    baseline'ów: identyczne środowisko runu = zero driftu fontów/renderu
 *    i zero utrzymania plików PNG w repo.
 *  • **JavaScript wyłączony** przy zrzutach: determinizm (slidery, pixi,
 *    timery nie zmieniają klatki). Stany po JS pilnują cinematic-axe/e2e.
 *  • Zewnętrzne requesty (fonts, kafelki) odcinane — też dla determinizmu.
 *
 * Użycie:
 *
 *   node tools/visual_baseline.mjs capture <dir> [--root <tree>]
 *       zapisuje zrzuty stron z drzewa <tree> (domyślnie katalog bieżący)
 *   node tools/visual_baseline.mjs compare <dirMain> <dirHead> [--diff <dir>]
 *       pixelmatch: >0,1% różniących się pikseli na stronie = błąd (kod 1)
 *
 * W CI (tests.yml, job visual):
 *   git worktree add ../main-wt origin/main
 *   node tools/visual_baseline.mjs capture /tmp/visual-main --root ../main-wt
 *   node tools/visual_baseline.mjs capture /tmp/visual-head  --root .
 *   node tools/visual_baseline.mjs compare /tmp/visual-main /tmp/visual-head
 *
 * Zależności (tests/setup-deps.sh): puppeteer-core, @sparticuz/chromium,
 * pixelmatch, pngjs. Chromium startuje z `LD_LIBRARY_PATH=/tmp/al2023/lib`
 * (libki NSS/NSPR z al2023.tar.br w pakiecie — bootstrap w `ensureChromium`).
 *
 * Zarejestrowany jako S-44 w WORKFLOW_REGISTRY.md §C.
 */

import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import zlib from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
const ROOT_DEFAULT = process.cwd();
const VIEWPORT = { width: 1440, height: 900 };
// Strony reprezentatywne: hub, katalogi, mapa, biblioteki, gra.
const PAGES = [
  'index.html',
  'catalog.html',
  'video.html',
  'wallpaper.html',
  'glos.html',
  'plansze.html',
  'library/index.html',
  'flow/index.html',
  'warsaw-map/index.html',
  'cinematic/index.html',
];
const DIFF_RATIO_LIMIT = 0.001; // 0,1% pikseli na stronę
const slug = page => page.replace(/[\\/]/g, '__');

// ── bootstrap chromium ─────────────────────────────────────────────────────
async function ensureChromium() {
  let chromium, puppeteer;
  try {
    chromium = (await import('@sparticuz/chromium')).default;
    puppeteer = (await import('puppeteer-core')).default;
  } catch {
    console.error('FAIL brak zależności — uruchom: ./tests/setup-deps.sh');
    process.exit(1);
  }
  const libMarker = '/tmp/al2023/lib/libnss3.so';
  if (!fs.existsSync(libMarker)) {
    // package.json jest za "exports" (ERR_PACKAGE_PATH_NOT_EXPORTED) —
    // szukamy bin/al2023.tar.br idąc w górę od głównej ścieżki pakietu.
    let pkgDir = path.dirname(require.resolve('@sparticuz/chromium'));
    while (!fs.existsSync(path.join(pkgDir, 'bin', 'al2023.tar.br'))) {
      const up = path.dirname(pkgDir);
      if (up === pkgDir) {
        console.error('FAIL: brak bin/al2023.tar.br w @sparticuz/chromium');
        process.exit(1);
      }
      pkgDir = up;
    }
    const tarBr = path.join(pkgDir, 'bin', 'al2023.tar.br');
    fs.mkdirSync('/tmp/al2023', { recursive: true });
    fs.writeFileSync('/tmp/al2023.tar', zlib.brotliDecompressSync(fs.readFileSync(tarBr)));
    execFileSync('tar', ['-xf', '/tmp/al2023.tar', '-C', '/tmp/al2023']);
  }
  const executablePath = await chromium.executablePath(); // rozpakowuje chromium.br
  return { chromium, puppeteer, executablePath };
}

// ── serwer statyczny ───────────────────────────────────────────────────────
const MIME = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript',
  '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png',
  '.webp': 'image/webp', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.svg': 'image/svg+xml',
  '.mp4': 'video/mp4', '.webm': 'video/webm', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2',
};

function serve(root) {
  const server = http.createServer((req, res) => {
    let rel = decodeURIComponent(req.url.split('?')[0].split('#')[0]);
    if (rel.endsWith('/')) rel += 'index.html';
    const file = path.join(root, path.normalize(rel).replace(/^([.][.][/\\])+/, ''));
    if (!file.startsWith(path.resolve(root)) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
      res.writeHead(404).end('not found');
      return;
    }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
  });
  return new Promise(resolve =>
    server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port })));
}

// ── capture ────────────────────────────────────────────────────────────────
async function capture(dir, root) {
  fs.mkdirSync(dir, { recursive: true });
  const { chromium, puppeteer, executablePath } = await ensureChromium();
  const { server, port } = await serve(root);
  const browser = await puppeteer.launch({
    executablePath,
    headless: 'shell',
    args: [...chromium.args, '--no-sandbox', '--disable-gpu'],
    env: { ...process.env, LD_LIBRARY_PATH: '/tmp/al2023/lib' },
  });
  try {
    const page = await browser.newPage();
    await page.setViewport(VIEWPORT);
    await page.setJavaScriptEnabled(false);          // determinizm: bez sliderów/pixi/timerów
    await page.setRequestInterception(true);
    page.on('request', req => {
      const u = req.url();
      if (u.startsWith(`http://127.0.0.1:${port}`)) req.continue().catch(() => {});
      else req.abort().catch(() => {});              // fonts, kafelki — poza runem
    });
    for (const p of PAGES) {
      const url = `http://127.0.0.1:${port}/${p}`;
      await page.goto(url, { waitUntil: 'networkidle2', timeout: 30000 })
        .catch(e => console.log(`  ! ${p}: ${e.message.split('\n')[0]}`));
      await new Promise(r => setTimeout(r, 400));
      const out = path.join(dir, slug(p) + '.png');
      await page.screenshot({ path: out, animations: 'disabled' });
      console.log(`  ✓ ${p}`);
    }
  } finally {
    await browser.close().catch(() => {});
    server.close();
  }
  console.log(`capture: ${PAGES.length} stron → ${dir}`);
}

// ── compare ────────────────────────────────────────────────────────────────
async function compare(dirA, dirB, diffDir) {
  let pixelmatch, PNG;
  try {
    pixelmatch = (await import('pixelmatch')).default;
    ({ PNG } = await import('pngjs'));
  } catch {
    console.error('FAIL brak pixelmatch/pngjs — uruchom: ./tests/setup-deps.sh');
    process.exit(1);
  }
  fs.mkdirSync(diffDir, { recursive: true });

  const files = fs.readdirSync(dirA).filter(f => f.endsWith('.png')).sort();
  const other = new Set(fs.readdirSync(dirB).filter(f => f.endsWith('.png')));
  let failed = 0;
  let scanned = 0;

  for (const file of files) {
    if (!other.has(file)) {
      console.log(`  ✗ ${file}: brak zrzutu po jednej stronie`);
      failed++;
      continue;
    }
    other.delete(file);
    const a = PNG.sync.read(fs.readFileSync(path.join(dirA, file)));
    const b = PNG.sync.read(fs.readFileSync(path.join(dirB, file)));
    if (a.width !== b.width || a.height !== b.height) {
      console.log(`  ✗ ${file}: różne wymiary ${a.width}×${a.height} vs ${b.width}×${b.height}`);
      failed++;
      continue;
    }
    const diff = new PNG({ width: a.width, height: a.height });
    const count = pixelmatch(a.data, b.data, diff.data, a.width, a.height, { threshold: 0.1 });
    const ratio = count / (a.width * a.height);
    scanned++;
    if (ratio > DIFF_RATIO_LIMIT) {
      failed++;
      fs.writeFileSync(path.join(diffDir, file), PNG.sync.write(diff));
      console.log(`  ✗ ${file}: ${(ratio * 100).toFixed(3)}% pikseli różnych (limit ${(DIFF_RATIO_LIMIT * 100).toFixed(2)}%) → ${path.join(diffDir, file)}`);
    } else {
      console.log(`  ✓ ${file}: ${(ratio * 100).toFixed(4)}%`);
    }
  }
  for (const file of other) {
    console.log(`  ✗ ${file}: zrzut tylko po jednej stronie`);
    failed++;
  }

  if (failed) {
    console.log(`\n${failed} stron z wizualną różnicą ponad próg — diffy w ${diffDir}/`);
    console.log('To celowy sygnał: przejrzyj diffy albo podnieść próg świadomie.');
    return 1;
  }
  console.log(`\nOK: ${scanned} stron bez wizualnej regresji (limit ${(DIFF_RATIO_LIMIT * 100).toFixed(2)}%)`);
  return 0;
}

// ── cli ────────────────────────────────────────────────────────────────────
const [cmd, ...rest] = process.argv.slice(2);
const flag = (name, fallback) => {
  const i = rest.indexOf(name);
  return i >= 0 ? rest[i + 1] : fallback;
};

if (cmd === 'capture') {
  const dir = rest[0];
  if (!dir) { console.error('usage: visual_baseline.mjs capture <dir> [--root <tree>]'); process.exit(2); }
  capture(path.resolve(dir), path.resolve(flag('--root', ROOT_DEFAULT)))
    .then(() => process.exit(0))
    .catch(e => { console.error('FAIL', e); process.exit(1); });
} else if (cmd === 'compare') {
  const [a, b] = rest;
  if (!a || !b) { console.error('usage: visual_baseline.mjs compare <dirA> <dirB> [--diff <dir>]'); process.exit(2); }
  compare(path.resolve(a), path.resolve(b), path.resolve(flag('--diff', 'visual-diff')))
    .then(code => process.exit(code))
    .catch(e => { console.error('FAIL', e); process.exit(1); });
} else {
  console.error('usage: visual_baseline.mjs capture <dir> [--root <tree>] | compare <dirA> <dirB> [--diff <dir>]');
  process.exit(2);
}
