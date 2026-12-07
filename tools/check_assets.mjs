#!/usr/bin/env node
/**
 * Verifies that every image referenced by assets/data/project.json exists on disk
 * in three forms: the original PNG, the thumbnail WebP and the full-size WebP.
 *
 *   node tools/check_assets.mjs
 *
 * Exit code 0 = complete. Non-zero = missing files are listed.
 */
import { readFileSync, existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (p) => JSON.parse(readFileSync(path.join(ROOT, p), 'utf8'));

const data = read('assets/data/project.json');
let manifest = {};
try {
  manifest = read('assets/js/image-manifest.json');
} catch {
  console.log('! assets/js/image-manifest.json missing — run python3 tools/build_assets.py first');
}

/** [relative key under assets/img, human label] */
const expected = [];
const slug = (c) => c.slug || c.id;

data.characters.forEach((c) => {
  expected.push([`characters/portraits/${slug(c)}-portrait.png`, `${c.name} portrait`]);
  expected.push([`characters/full-body/${slug(c)}-full-body.png`, `${c.name} full body`]);
});
data.locations.forEach((l) => expected.push([l.file, `location: ${l.name}`]));
data.scenes.filter((s) => !s.pending).forEach((s) => expected.push([s.file, `scene: ${s.title}`]));
(data.backgrounds || []).forEach((b) => expected.push([b.file, `background: ${b.title}`]));
(data.keyframes || []).forEach((k) => expected.push([k.file, `keyframe: ${k.title}`]));
(data.styles || []).forEach((st) => expected.push([st.file || `styles/${st.id}.png`, `style: ${st.title}`]));
data.conceptArt
  .filter((i) => !i.pending)
  .forEach((i) => expected.push([i.file ? i.file : `concept-art/${i.id}.png`, `concept: ${i.title}`]));
(data.props || []).forEach((i) => expected.push([i.file, `prop: ${i.title}`]));
(data.supporting || []).forEach((i) => expected.push([i.file, `supporting: ${i.name}`]));
data.characters.filter((c) => c.turnaround).forEach((c) =>
  expected.push([c.turnaround.file, `turnaround: ${c.name}`])
);
data.characters.filter((c) => c.sheets).forEach((c) => {
  if (c.sheets.poses) expected.push([c.sheets.poses.file, `poses: ${c.name}`]);
  if (c.sheets.expressions) expected.push([c.sheets.expressions.file, `expressions: ${c.name}`]);
});
(data.vehicles || []).forEach((i) => expected.push([i.file, `vehicle: ${i.title}`]));
data.characters.filter((c) => c.expression).forEach((c) =>
  expected.push([c.expression.file, `expression: ${c.name}`])
);
data.characters.forEach((c) =>
  (c.extras || []).forEach((x) => expected.push([x.file, `extra: ${c.name} — ${x.title}`]))
);
(data.groupArt || []).forEach((x) => expected.push([x.file, `group art: ${x.title}`]));
if (data.poster) expected.push([data.poster.file, 'poster']);
data.behindTheScenes.forEach((i) => expected.push([i.file || `behind-the-scenes/${i.id}.png`, `process: ${i.title}`]));
data.reference.forEach((i) => expected.push([i.file || `reference/${i.id}.png`, `reference: ${i.title}`]));
expected.push(['cover/key-art-warsaw-dusk.png', 'key art']);

const problems = [];
let ok = 0;

for (const [key, label] of expected) {
  const base = key.replace(/\.(png|jpe?g)$/i, '');
  const files = {
    original: key.startsWith('media/') ? `assets/${key}` : `assets/img/${key}`,
    thumb: `assets/thumbs/${base}.webp`,
    thumb2x: `assets/thumbs/${base}@2x.webp`,
    webp: `assets/img-webp/${base}.webp`,
  };
  let allThere = true;
  for (const [kind, rel] of Object.entries(files)) {
    if (!existsSync(path.join(ROOT, rel))) {
      problems.push(`${label}: missing ${kind} → ${rel}`);
      allThere = false;
    }
  }
  if (!manifest[key]) {
    problems.push(`${label}: not in image-manifest.json`);
    allThere = false;
  }
  if (allThere) ok++;
  else console.log(`  ✗ ${label}`);
}

// No orphan derivatives: every file in the manifest must belong to a declared image
{
  const declared = new Set(expected.map(([k]) => k));
  for (const key of Object.keys(manifest)) {
    if (!declared.has(key)) problems.push(`image-manifest.json has an undeclared image: ${key}`);
  }
}

console.log(`\n${ok}/${expected.length} declared images complete`);
if (problems.length) {
  console.log('\nProblems:');
  for (const p of problems) console.log('  - ' + p);
  process.exit(1);
}
console.log('No missing files, no orphan derivatives.');
