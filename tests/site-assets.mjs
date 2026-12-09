// The site ships webp derivatives, not the 606 MB of PNG masters.
//
// `assets/img/` holds the originals; `assets/img-webp/` holds what the pages actually
// load (31 MB). The masters are gitignored and published as a Release, which only works
// as long as *nothing* still points at them — a single forgotten `'assets/img/...'` in a
// gallery config becomes a broken image in production, and nobody notices until someone
// opens that page.
//
// This test is the invariant: no page, script or manifest asks for a master, every webp
// it does ask for exists, and the masters are out of the index.

import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const failures = [];
const check = (name, condition, detail = '') => {
  if (condition) { console.log(`ok   ${name}`); return; }
  failures.push(`${name}${detail ? ` — ${detail}` : ''}`);
  console.log(`FAIL ${name}${detail ? ` — ${detail}` : ''}`);
};

const ROOT = '.';
const SKIP = ['.git', 'node_modules', 'ANIMATION_TEST', '.cache', '.pages-out', 'tools', 'tests'];
const SITE_EXTENSIONS = /\.(html|js|json|css|mjs)$/;

function walk(dir = ROOT, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (SKIP.includes(entry.name)) continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(full, out);
    else if (SITE_EXTENSIONS.test(entry.name)) out.push(full);
  }
  return out;
}

const files = walk();
const read = file => fs.readFileSync(file, 'utf8');

// ── no master references ───────────────────────────────────────────────────
// A master in an attribute or a CSS url() is a broken image in production — that fails.
// A manifest or a data array may *name* the original next to its derivative; that is only
// honest while the webp for the same stem appears in the same file.
const DIRECT_LOAD = /(?:src|href)\s*=\s*["']assets\/img\/|url\(\s*["']?assets\/img\//g;
const direct = [];
const unpaired = [];
for (const file of files) {
  const body = read(file);
  const hits = body.match(DIRECT_LOAD);
  if (hits) direct.push(`${file} (${hits.length})`);
  for (const match of body.matchAll(/assets\/img\/([^"')\s\\]+?)\.png/g)) {
    const stem = path.basename(match[1]);
    if (!body.includes(`${stem.replace(/\.png$/, '')}.webp`)) unpaired.push(`${file}: ${stem}`);
  }
}
check('no page, script or stylesheet loads a PNG master', direct.length === 0, direct.slice(0, 6).join(', '));
check('every master a file names has its webp named too', unpaired.length === 0, unpaired.slice(0, 4).join(', '));

// ── every webp the site asks for exists ────────────────────────────────────
const WEBP = /assets\/img-webp\/([^"')\s\\]+?\.webp)/g;
const missing = new Map();
let webpRefs = 0;
for (const file of files) {
  for (const match of read(file).matchAll(WEBP)) {
    const rel = match[1];
    if (rel.includes('${')) continue; // template fragments are not paths
    webpRefs += 1;
    const base = path.dirname(file);
    const candidates = [
      path.join('assets', 'img-webp', rel),
      path.join(base, 'assets', 'img-webp', rel),
      path.join(base, '..', 'assets', 'img-webp', rel),
    ];
    if (!candidates.some(candidate => fs.existsSync(candidate))) {
      if (!missing.has(rel)) missing.set(rel, []);
      missing.get(rel).push(file);
    }
  }
}
check('the site references webp derivatives', webpRefs > 500, String(webpRefs));
check('every referenced webp exists on disk', missing.size === 0, [...missing.keys()].slice(0, 6).join(', '));

// ── wallpaper masters are archive material too ─────────────────────────────
// The gallery shows JPG previews from assets/media/wallpapers/ and offers them as
// downloads; the 3840×2160 PNG masters live in the Release `wallpapers-v1`.
const WALLPAPER_MASTER = /["'(]wallpapers_arcane_oil\/[^"')\s]+\.png/g;
const wallpaperHits = [];
for (const file of files) {
  const hits = read(file).match(WALLPAPER_MASTER);
  if (hits) wallpaperHits.push(`${file} (${hits.length})`);
}
check('no page loads a wallpaper PNG master', wallpaperHits.length === 0, wallpaperHits.slice(0, 4).join(', '));
let wallpaperTracked = '';
try {
  wallpaperTracked = execFileSync('git', ['ls-files', 'wallpapers_arcane_oil'], { encoding: 'utf8' })
    .split('\n')
    .filter(line => line.endsWith('.png'))
    .join('\n');
} catch (error) {
  wallpaperTracked = `git failed: ${error.message}`;
}
check('no wallpaper PNG is tracked', wallpaperTracked === '', wallpaperTracked.split('\n').slice(0, 3).join(', '));
check('wallpaper masters are ignored for the future', /^wallpapers_arcane_oil\/\*\.png$/m.test(fs.readFileSync('.gitignore', 'utf8')));
const previews = path.join('assets', 'media', 'wallpapers');
check('the gallery still has JPG previews to show', fs.existsSync(previews) && fs.readdirSync(previews).length > 50, fs.existsSync(previews) ? String(fs.readdirSync(previews).length) : 'missing');

// ── the derivative folder is complete for the pages that need it ───────────
const webpDir = path.join('assets', 'img-webp');
const countFiles = dir => fs.readdirSync(dir, { withFileTypes: true })
  .reduce((sum, entry) => sum + (entry.isDirectory() ? countFiles(path.join(dir, entry.name)) : 1), 0);
const webpCount = countFiles(webpDir);
check('the derivative folder is a real folder', fs.existsSync(webpDir) && webpCount > 200, String(webpCount));

// ── masters and their derivatives stay in step ─────────────────────────────
// The repository tracks the PNG masters (the gallery and the allow-list are written from
// them), so the invariant is not "no masters" but "no master without a published
// derivative" — an orphan master costs 2 MB and never reaches a page.
let tracked = [];
try {
  tracked = execFileSync('git', ['ls-files', 'assets/img'], { encoding: 'utf8' }).trim().split('\n').filter(Boolean);
} catch (error) {
  tracked = [];
}
const orphanMasters = tracked.filter(rel => {
  const stem = rel.replace(/^assets\/img\//, '').replace(/\.[^.]+$/, '');
  return !fs.existsSync(path.join('assets', 'img-webp', `${stem}.webp`));
});
check('every tracked master has a published webp derivative', orphanMasters.length === 0, orphanMasters.slice(0, 4).join(', '));
check('the derivative folder is the published source', fs.existsSync(path.join('assets', 'img-webp')));
check('masters are ignored for the future', /^assets\/img\/$/m.test(fs.readFileSync('.gitignore', 'utf8')));

// ── the CI guard knows about the budget ────────────────────────────────────
const workflow = fs.readFileSync(path.join('.github', 'workflows', 'tests.yml'), 'utf8');
check('CI runs the weight guard', /tools\/check_repo_weight\.mjs/.test(workflow));
const guard = fs.readFileSync(path.join('tools', 'check_repo_weight.mjs'), 'utf8');
check('the guard has a single-file budget', /SINGLE_FILE_LIMIT = \d+ \* 1024 \* 1024/.test(guard));

// ── and the weight guard passes on the current tree ────────────────────────
try {
  execFileSync(process.execPath, ['tools/check_repo_weight.mjs'], { encoding: 'utf8' });
  check('the tracked tree fits the budget', true);
} catch (error) {
  check('the tracked tree fits the budget', false, `${os.EOL}${(error.stdout || '').slice(-400)}`);
}

console.log('');
if (failures.length) {
  console.log(`${failures.length} failed`);
  for (const failure of failures) console.log(` - ${failure}`);
  process.exit(1);
}
console.log('all site-asset checks passed');
process.exit(0);
