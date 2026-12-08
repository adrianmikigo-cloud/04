/**
 * FLOW page — end-to-end smoke test (jsdom).
 *   node tests/flow.mjs [baseUrl]
 *
 * Three layers are checked:
 *   1. the server-rendered catalogue (works with JavaScript off),
 *   2. the enhanced player booting from the inlined catalogue (no fetch),
 *   3. the fallback when the catalogue and the network are both unavailable.
 *
 * Exit code 0 = all checks passed.
 */
import { JSDOM } from 'jsdom';

const BASE = (process.argv[2] || 'http://127.0.0.1:4321/flow/').replace(/\/?$/, '/');

let pass = 0; const fails = [];
const check = (name, cond, detail = '') => {
  if (cond) pass++;
  else fails.push(name + (detail ? ' — ' + detail : ''));
};

const html = await (await fetch(BASE)).text();
const flowJs = await (await fetch(BASE + 'flow.js')).text();
const catalogue = await (await fetch(BASE + 'flow.json')).json();

function prepare(dom, { offline = false } = {}) {
  const { window } = dom;
  window.matchMedia = window.matchMedia || (() => ({ matches: false, addEventListener() {}, removeEventListener() {} }));
  window.HTMLMediaElement.prototype.play = function () { return Promise.resolve(); };
  window.HTMLMediaElement.prototype.pause = function () {};
  window.HTMLMediaElement.prototype.load = function () {};
  if (offline) window.fetch = () => Promise.reject(new Error('offline'));
  return window;
}
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

/* 1 ── static markup: the catalogue exists before any script runs */
const noJs = new JSDOM(html, { url: BASE });
const staticCards = noJs.window.document.querySelectorAll('#stage .fcard');
check('static grid renders every film', staticCards.length === catalogue.items.length,
  `${staticCards.length} of ${catalogue.items.length}`);
check('static cards are real links', [...staticCards].every(a => /^\.\.\/.+\.mp4$/.test(a.getAttribute('href') || '')),
  [...staticCards].map(a => a.getAttribute('href')).filter(h => !/^\.\.\/.+\.mp4$/.test(h || '')).slice(0, 3).join(', '));
check('static cards carry data-open ids', [...staticCards].every(a => !!a.dataset.open));
check('noscript notice present', !!noJs.window.document.querySelector('noscript .flow-notice'));
check('FLOW CLIPS category rendered statically',
  /FLOW CLIPS/.test(noJs.window.document.querySelector('#stage').innerHTML));
check('no unpublished silent cut in the catalogue',
  !catalogue.items.some(i => /_silent\.mp4$/.test(i.path)),
  catalogue.items.filter(i => /_silent\.mp4$/.test(i.path)).map(i => i.path).join(', '));

/* every referenced file must be reachable on the site */
const missing = [];
for (const item of catalogue.items) {
  for (const rel of [item.path, item.big || item.thumb || item.poster]) {
    const res = await fetch(new URL('../' + rel, BASE), { method: 'HEAD' });
    if (!res.ok) missing.push(`${rel} (${res.status})`);
  }
}
check('every clip and poster is reachable', missing.length === 0, missing.slice(0, 4).join(', '));

/* 2 ── enhanced boot from the inlined catalogue, network deliberately dead */
const enhanced = new JSDOM(html, { url: BASE, runScripts: 'outside-only', pretendToBeVisual: true });
const win = prepare(enhanced, { offline: true });
win.eval(flowJs);
await sleep(250);
const doc = win.document;
const chips = [...doc.querySelectorAll('#chipRow .chip')].map(c => c.textContent.trim());
check('player boots without a network round-trip', doc.documentElement.dataset.flowBooted === '1');
check('enhanced grid renders every film', doc.querySelectorAll('#stage .fcard').length === catalogue.items.length);
check('category chips include FLOW CLIPS', chips.some(c => c.startsWith('FLOW CLIPS')));
check('FLOW CLIPS chip counts the flow/ clips',
  chips.some(c => c.startsWith('FLOW CLIPS') && c.endsWith(String(catalogue.items.filter(i => i.category === 'FLOW CLIPS').length))));
check('hero video points at a repo-root asset', /^\.\.\/.+\.mp4$/.test(doc.getElementById('heroVideo').getAttribute('src') || ''));
check('count pill matches the catalogue', doc.getElementById('catCount').textContent.startsWith(String(catalogue.items.length)));
check('no boot notice when the catalogue is inlined', !doc.getElementById('flowNotice'));

/* 3 ── fallback: catalogue block removed *and* the network down */
const fallbackHtml = html.replace(/<script type="application\/json" id="flowData">[\s\S]*?<\/script>/, '');
const fallback = new JSDOM(fallbackHtml, { url: BASE, runScripts: 'outside-only', pretendToBeVisual: true });
const win2 = prepare(fallback, { offline: true });
win2.eval(flowJs);
await sleep(250);
const doc2 = win2.document;
check('static grid survives a failed boot', doc2.querySelectorAll('#stage .fcard').length === catalogue.items.length);
check('failed boot explains itself', !!doc2.getElementById('flowNotice'));

console.log(`\nflow e2e: ${pass} passed, ${fails.length} failed`);
if (fails.length) { console.log('FAILURES:\n - ' + fails.join('\n - ')); process.exit(1); }
process.exit(0);
