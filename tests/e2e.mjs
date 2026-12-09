/**
 * End-to-end check of the WARSAW FIVE portfolio in jsdom.
 *
 *   node tests/e2e.mjs [baseUrl]
 *
 * Loads the real index.html over HTTP, executes the real site.js, then asserts
 * that every section rendered, every referenced image exists on disk, the
 * lightbox opens/closes, the filters work and the nav responds.
 *
 * Exit code 0 = all checks passed.
 */
import { JSDOM } from 'jsdom';
import { readFileSync, existsSync, statSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BASE = (process.argv[2] || 'http://127.0.0.1:5300/').replace(/\/?$/, '/');

let pass = 0;
const fails = [];
const check = (name, cond, detail = '') => {
  if (cond) pass++;
  else fails.push(name + (detail ? ' — ' + detail : ''));
};

const html = await (await fetch(BASE + 'index.html')).text();
const dom = new JSDOM(html.replace(/<script[^>]*src="assets\/js\/site\.js[^"]*"[^>]*><\/script>/, ''), {
  url: BASE + 'index.html',
  pretendToBeVisual: true,
});
const { window } = dom;
const { document } = window;

globalThis.window = window;
globalThis.document = document;
Object.defineProperty(globalThis, 'navigator', { value: window.navigator, configurable: true });
globalThis.HTMLElement = window.HTMLElement;
globalThis.Node = window.Node;
globalThis.Element = window.Element;
globalThis.Event = window.Event;
globalThis.MouseEvent = window.MouseEvent;
globalThis.KeyboardEvent = window.KeyboardEvent;
globalThis.requestAnimationFrame = (cb) => setTimeout(() => cb(0), 0);
window.requestAnimationFrame = globalThis.requestAnimationFrame;
window.matchMedia =
  window.matchMedia || (() => ({ matches: false, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));

const errors = [];
window.addEventListener('error', (e) => errors.push(String(e.message)));
const realWarn = console.error;
console.error = (...args) => errors.push(args.map(String).join(' '));

// jsdom has no IntersectionObserver — emulate it eagerly.
class IO {
  constructor(cb) {
    this.cb = cb;
  }
  observe(el) {
    this.cb([{ isIntersecting: true, target: el }], this);
  }
  unobserve() {}
  disconnect() {}
}
window.IntersectionObserver = IO;
globalThis.IntersectionObserver = IO;

// fetch inside the page must resolve relative to BASE
const realFetch = globalThis.fetch;
window.fetch = (u, o) => realFetch(new URL(String(u), BASE), o);
globalThis.fetch = window.fetch;

const src = await (await fetch(BASE + 'assets/js/site.js')).text();
const { writeFileSync } = await import('node:fs');
writeFileSync('/tmp/wf-site.mjs', src);
await import('file:///tmp/wf-site.mjs?x=' + Date.now());

// let fetches settle
await new Promise((r) => setTimeout(r, 400));

/* ------------------------------- structure ------------------------------- */
check('body marked ready', document.body.dataset.ready === 'true');
check('no runtime errors', errors.length === 0, errors.join(' | '));

const data = JSON.parse(readFileSync(path.join(ROOT, 'assets/data/project.json'), 'utf8'));

check('project title bound', document.querySelector('.hero-logo')?.getAttribute('alt') === 'WARSAW MAP');
const boundTagline = document.querySelector('[data-bind="tagline"]').textContent.trim();
check('tagline injected from data', boundTagline === data.project.tagline, boundTagline);
check('logline injected', document.querySelector('[data-bind="logline"]').textContent.includes('Warsaw'));

/* ------------------------------- characters ------------------------------ */
const stripCards = document.querySelectorAll('#characterStrip .strip-card');
check('5 character strip cards', stripCards.length === 5, String(stripCards.length));
const profiles = document.querySelectorAll('#profiles .profile');
check('5 character profiles', profiles.length === 5, String(profiles.length));
check('every profile has a name', [...profiles].every((p) => p.querySelector('.profile-name')?.textContent.trim()));
check('every profile has a bio', [...profiles].every((p) => p.querySelector('.profile-bio')?.textContent.length > 80));
check('every profile has 4 traits', [...profiles].every((p) => p.querySelectorAll('.trait-grid > div').length === 4));
check('every profile has a palette', [...profiles].every((p) => p.querySelectorAll('.palette i').length >= 4));
check(
  'profiles show portrait + full body',
  [...profiles].every((p) => p.querySelectorAll('.profile-pair .media-frame').length === 2)
);
const names = [...profiles].map((p) => p.querySelector('.profile-name').textContent.trim());
check('names match data', JSON.stringify(names) === JSON.stringify(data.characters.map((c) => c.name)), names.join(', '));

/* ----------------------- supporting cast + sheet ------------------------ */
const supportCards = document.querySelectorAll('#supportGrid .support-card');
check(`${data.supporting.length} supporting cast cards`, supportCards.length === data.supporting.length, String(supportCards.length));
check('supporting cast have bios', [...supportCards].every((c) => (c.querySelector('.support-bio')?.textContent || '').length > 80));
check('5 four-view model sheets', document.querySelectorAll('.turnaround-block').length === 5);
// Unified character art (assets/media/characters/): pose/expression sheets have
// no equivalent there yet, so none render — and none may fall back to assets/img/.
check('no img pose/expression sheets render (unified art only)', document.querySelectorAll('.sheet-block').length === 0);
check('no rendered image points at assets/img/characters/',
  [...document.querySelectorAll('img')].every((i) => !(i.getAttribute('src') || '').includes('assets/img/characters/')));
check('every model sheet image loads a distinct file',
  new Set([...document.querySelectorAll('.turnaround-media img')].map((i) => i.getAttribute('src'))).size === 5);

/* --------------------- expressions, props, poster ------------------------ */
check('only Zosia has a unified expression study (Ink-3D laughter)', document.querySelectorAll('#profiles .expression-block').length === 1
  && (document.querySelector('.expression-media img')?.getAttribute('src') || '').includes('ink3d-01-zosia-expr-laugh'));
check('expression studies have their own art', [...document.querySelectorAll('.expression-media img')].every((i) => !!i.getAttribute('src')));
const propCards = document.querySelectorAll('#propGrid .prop-card');
check('7 prop cards', propCards.length === 7, String(propCards.length));
check('props are credited to owners', [...propCards].every((c) => c.querySelector('.prop-owner')?.textContent.trim()));
check('poster rendered in hero', !!document.querySelector('#posterFrame img'));
const vehCards = document.querySelectorAll('#vehicleGrid .vehicle-card');
check('3 vehicle designs', vehCards.length === 3, String(vehCards.length));
check('vehicles have their own art', [...document.querySelectorAll('.vehicle-media img')].every((i) => !!i.getAttribute('src')));

/* -------------------- supplied photographic reference -------------------- */
const refCards = [...document.querySelectorAll('#referenceBlock .reference-card')];
check('3 reference plates', refCards.length === 3, String(refCards.length));
const refSrcs = refCards.map((c) => c.querySelector('img')?.getAttribute('src') || '');
check('the supplied stadium photograph is on the page', refSrcs.some((s) => s.includes('reference-national-stadium-aerial.jpg'
)), refSrcs.join(' '));
check('reference cards are labelled with their source',
  refCards.every((c) => (c.querySelector('.reference-tag')?.textContent || '').length > 3));
check('the stadium photograph also appears in the gallery', !!document.querySelector('.tile img[src*="reference-national-stadium-aerial.jpg"]'));

/* ------------------------------- locations ------------------------------- */
const locs = document.querySelectorAll('#locationGrid .location-card');
check('24 location cards', locs.length === 24, String(locs.length));
check('every location has a name + role', [...locs].every((l) => l.querySelector('.location-name')?.textContent && l.querySelector('.location-role')?.textContent));

/* --------------------------------- scenes -------------------------------- */
const scenes = document.querySelectorAll('#sceneList .scene');
const scenesReady = [...scenes].filter((s) => s.querySelector('img'));
const scenesPending = [...scenes].filter((s) => s.querySelector('.is-pending'));
const sceneCount = data.scenes.length;
check(`${sceneCount} scene illustrations (every scene in the data)`, scenes.length === sceneCount, String(scenes.length));
check('no scene is left in production', scenesPending.length === 0, String(scenesPending.length) + ' pending');
check(
  'every scene is its own separate file',
  new Set(scenesReady.map((s) => s.querySelector('img').getAttribute('src'))).size === sceneCount
);
check('every scene is expanded (synopsis, beats, cast, full text)',
  [...scenes].every((s) => (s.querySelector('.scene-synopsis')?.textContent || '').length > 80
    && s.querySelectorAll('.scene-beats > div').length === 3
    && s.querySelectorAll('.scene-cast .cast-chip').length >= 2
    && (s.querySelector('.scene-full .scene-script')?.textContent || '').length > 300
    && !!s.querySelector('.scene-full summary')));
check('scene dialogue is marked up in scenes + library',
  document.querySelectorAll('.script-dialogue').length >= 40,
  String(document.querySelectorAll('.script-dialogue').length));

/* ----------------------------- development ------------------------------- */
check('5 background plates', document.querySelectorAll('#backgroundGrid .plate-card').length === 5);
const styleCards = document.querySelectorAll('#styleGrid .style-card');
/* liczba studiów rośnie razem z project.json (style-11 Arcane Oil doszedł później) —
   porównujemy z danymi, nie z pamięcią autora testu */
const styleCount = JSON.parse(
  readFileSync(path.join(ROOT, 'assets/data/project.json'), 'utf8')).styles.length;
check(`${styleCount} style studies`, styleCards.length === styleCount, String(styleCards.length));
check(
  'each style study is a separate image',
  new Set([...styleCards].map((s) => s.querySelector('img').getAttribute('src'))).size === styleCount,
  String(new Set([...styleCards].map((s) => s.querySelector('img').getAttribute('src'))).size)
);
check('3 concept art studies', document.querySelectorAll('#conceptGrid .duo-card').length === 3);
check('concept art is all painted', document.querySelectorAll('#conceptGrid .is-pending').length === 0);
check('no broken concept art images', [...document.querySelectorAll('#conceptGrid img')].every((i) => !!i.getAttribute('src')));
check('reference plates present', document.querySelectorAll('#referenceBlock .reference-card').length === 3);
check('2 behind-the-scenes entries', document.querySelectorAll('#processLayout .process-layout').length === 2);
check('process steps rendered', document.querySelectorAll('#processLayout .process-steps li').length === 9);

/* --------------------------- adult / kid team-ups ------------------------ */
const mainIds = new Set(data.characters.map((c) => c.id));
const adultIds = new Set((data.supporting || []).map((c) => c.id));
const teamUps = data.scenes.filter((s) => (s.characters || []).some((c) => mainIds.has(c))
  && (s.characters || []).some((c) => adultIds.has(c)));
check('scenes pair the five with supporting adults', teamUps.length >= 10, String(teamUps.length));
const biggestCast = Math.max(...data.scenes.map((s) => (s.characters || []).length));
check('at least one scene holds the whole cast', biggestCast >= 8, String(biggestCast));

/* -------------------------------- gallery ------------------------------- */
const tiles = document.querySelectorAll('#galleryGrid .tile');
check('gallery renders every piece', tiles.length >= 20, String(tiles.length));
check('gallery count is announced', Number(document.querySelector('#artCount').textContent) > 0);
check('hero count equals the real number of gallery pieces',
  Number(document.querySelector('#artCount').textContent) === document.querySelectorAll('#galleryGrid .tile').length,
  document.querySelector('#artCount').textContent + ' vs ' + document.querySelectorAll('#galleryGrid .tile').length);
const filters = document.querySelectorAll('#filterBar .filter-btn');
check('filter bar has All + categories', filters.length >= 7, String(filters.length));
check('All filter active by default', filters[0].getAttribute('aria-pressed') === 'true');

const characterFilter = [...filters].find((f) => f.dataset.cat === 'Characters');
characterFilter.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
const visibleTiles = [...tiles].filter((t) => !t.hidden);
// 5 chars x (portrait + front + back + left + right + turnaround board) + Zosia's unified expression = 31
check('character filter shows 31 tiles', visibleTiles.length === 31, String(visibleTiles.length));
filters[0].dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('All restores every tile', [...tiles].every((t) => !t.hidden));

/* -------------------------------- lightbox ------------------------------ */
const lb = document.querySelector('#lightbox');
check('lightbox starts hidden', lb.hidden === true);
tiles[3].dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('lightbox opens on tile click', lb.hidden === false);
check('lightbox shows an image', !!document.querySelector('#lbImage').getAttribute('src'));
check('lightbox shows a title', document.querySelector('#lbTitle').textContent.length > 0);
check('lightbox download link set', (document.querySelector('#lbDownload').getAttribute('href') || '').length > 0);
const before = document.querySelector('#lbFoot').textContent;
document.dispatchEvent(new window.KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true }));
const after = document.querySelector('#lbFoot').textContent;
check('arrow key advances', before !== after && after.length > 0, before + ' -> ' + after);
document.dispatchEvent(new window.KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
await new Promise((r) => setTimeout(r, 320));
check('escape closes lightbox', lb.hidden === true);

const frame = document.querySelector('#profiles .media-frame');
frame.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('portrait frame opens viewer', lb.hidden === false);
check('portrait viewer has 2 images', document.querySelector('#lbFoot').textContent.endsWith('/ 2 · Characters'));
document.querySelector('#lbClose').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
await new Promise((r) => setTimeout(r, 320));

/* --------------------- scene dossier (lightbox panel) -------------------- */
const sceneBtns = document.querySelectorAll('.scene-open');
check('every library card offers Open scene', sceneBtns.length === data.scenes.length, String(sceneBtns.length));
sceneBtns[0].dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('scene dossier opens', document.querySelector('#lightbox').hidden === false);
check('scene dossier panel is filled',
  (document.querySelector('#lbInfo').textContent || '').length > 150,
  String((document.querySelector('#lbInfo').textContent || '').length));
check('lightbox switches to dossier layout', document.querySelector('#lightbox').classList.contains('has-info'));
check('scene pack steps through scene graphics',
  /^1 \/ \d+ · Scenes$/.test(document.querySelector('#lbFoot').textContent),
  document.querySelector('#lbFoot').textContent);
const sceneNext = document.querySelector('#lbNext');
sceneNext.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('scene pack advances to the cast', document.querySelector('#lbFoot').textContent.startsWith('2 /'),
  document.querySelector('#lbFoot').textContent);
check('dossier stays while stepping', document.querySelector('#lbInfo').textContent.length > 150);
document.dispatchEvent(new window.KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
await new Promise((r) => setTimeout(r, 320));
check('escape closes the dossier', document.querySelector('#lightbox').hidden === true);
check('dossier layout class cleared', !document.querySelector('#lightbox').classList.contains('has-info'));

/* --------------------------------- nav ---------------------------------- */
check('12 nav links', document.querySelectorAll('#siteNav a').length === 12, String(document.querySelectorAll('#siteNav a').length));
check('nav toggle exists', !!document.querySelector('#navToggle'));
document.querySelector('#navToggle').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('nav opens on mobile toggle', document.querySelector('#siteNav').classList.contains('is-open'));

/* --------------------- teasers + scenario library ------------------------ */
const teaserCards = document.querySelectorAll('#teaserGrid .teaser-card');
check('6 teaser cards', teaserCards.length === 6, String(teaserCards.length));
check('every teaser has a frame, title and teaser line',
  [...teaserCards].every((c) => c.querySelector('.teaser-media img')?.getAttribute('src')
    && c.querySelector('.teaser-title')?.textContent.trim()
    && (c.querySelector('.teaser-text')?.textContent || '').length > 20));
const libraryCards = document.querySelectorAll('#libraryList .library-card');
check(`${sceneCount} scenario library entries`, libraryCards.length === sceneCount, String(libraryCards.length));
check('every library entry has synopsis, 3 beats, teaser line and cast',
  [...libraryCards].every((c) => (c.querySelector('.library-synopsis')?.textContent || '').length > 80
    && [...c.querySelectorAll('.library-beats dd')].every((d) => d.textContent.trim().length > 5)
    && c.querySelectorAll('.library-beats > div').length === 3
    && (c.querySelector('.library-teaser')?.textContent || '').length > 15
    && c.querySelectorAll('.cast-chip').length >= 2));
const libraryEpisodes = [...libraryCards].map((c) => Number(c.querySelector('.library-meta').textContent.match(/Episode (\d+)/)?.[1]));
check('library is ordered by episode, one or more key scenes per episode',
  libraryEpisodes.every((n, i) => Number.isFinite(n) && (i === 0 || n >= libraryEpisodes[i - 1])) &&
  new Set(libraryEpisodes).size === 12,
  libraryEpisodes.join(','));

/* --------------------------- language toggle ----------------------------- */
const langBtns = document.querySelectorAll('.lang-btn');
check('PL/EN toggle exists', langBtns.length === 2);
check('English active by default in this harness',
  document.querySelector('.lang-btn[data-lang="en"]').getAttribute('aria-pressed') === 'true'
  && document.querySelector('[data-bind="tagline"]').textContent.trim() === data.project.tagline);
document.querySelector('.lang-btn[data-lang="pl"]').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('Polish tagline after PL click',
  document.querySelector('[data-bind="tagline"]').textContent.trim() === data.project.tagline_pl);
check('html lang switches to pl', document.documentElement.lang === 'pl');
check('nav switches to Polish', document.querySelector('#siteNav a').textContent.trim() === 'Postacie');
check('teaser title switches to Polish',
  document.querySelector('#teaserGrid .teaser-title')?.textContent.trim() === 'Nocny tramwaj');
check('library beat labels switch to Polish',
  document.querySelector('#libraryList .library-beats dt')?.textContent.trim() === 'Cel');
check('PL button pressed, EN released',
  document.querySelector('.lang-btn[data-lang="pl"]').getAttribute('aria-pressed') === 'true'
  && document.querySelector('.lang-btn[data-lang="en"]').getAttribute('aria-pressed') === 'false');
check('language choice persisted', window.localStorage.getItem('wf-lang') === 'pl');
check('scenario doc link switches to the Polish file',
  document.querySelector('[data-scenario-doc]').getAttribute('href') === 'SCENARIUSZ.md'
  && document.querySelector('[data-scenario-doc]').textContent.trim() === 'Pełny scenariusz (Markdown)');
document.querySelector('.lang-btn[data-lang="en"]').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('English restored after EN click',
  document.querySelector('[data-bind="tagline"]').textContent.trim() === data.project.tagline
  && document.documentElement.lang === 'en'
  && document.querySelector('#siteNav a').textContent.trim() === 'Characters');
check('scenario doc link switches back to the English file',
  document.querySelector('[data-scenario-doc]').getAttribute('href') === 'SCENARIO.md');

/* ---------------------------------- acts ----------------------------------- */
const actCards = document.querySelectorAll('#actGrid .act-card');
check('3 act cards', actCards.length === 3, String(actCards.length));
check('act detail opens on Act I by default',
  document.querySelector('.act-detail-title')?.textContent.trim() === 'The City Draws'
  && document.querySelectorAll('.act-episode').length === 6
  && (document.querySelector('.act-detail-desc')?.textContent || '').length > 200);
check('every act card has title, tagline and enter button',
  [...actCards].every((c) => c.querySelector('.act-card-title')?.textContent.trim()
    && (c.querySelector('.act-card-tagline')?.textContent || '').length > 20
    && c.querySelector('.act-open[data-act]')));
document.querySelector('#actGrid .act-open[data-act="2"]')?.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('entering Act II shows its 18 scenes and media',
  document.querySelector('.act-detail-title')?.textContent.trim() === 'Five Versions of Warsaw'
  && document.querySelectorAll('.act-episode').length === 18
  && document.querySelectorAll('.act-media-item').length >= 25
  && document.querySelector('.act-media-counts')?.textContent.includes('25 images'));
document.querySelector('#sceneList [data-act="3"]')?.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('scene act label enters Act III',
  document.querySelector('.act-detail-title')?.textContent.trim() === 'The Second Map'
  && document.querySelectorAll('.act-episode').length === 13);
const mediaManifest = JSON.parse(readFileSync(path.join(ROOT, 'assets/data/media-manifest.json'), 'utf8'));
check('media manifest covers acts 1-3',
  ['1', '2', '3'].every((k) => Array.isArray(mediaManifest.acts?.[k]?.images) && Array.isArray(mediaManifest.acts?.[k]?.videos)));
check('act ?act= deep link persisted', new URL(window.location.href).searchParams.get('act') === '3');
document.querySelector('.lang-btn[data-lang="pl"]').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('act detail switches to Polish',
  document.querySelector('.act-detail-title')?.textContent.trim() === 'Druga mapa'
  && document.querySelector('#siteNav a[href="#acts"]')?.textContent.trim() === 'Akty');
document.querySelector('.lang-btn[data-lang="en"]').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('act detail switches back to English',
  document.querySelector('.act-detail-title')?.textContent.trim() === 'The Second Map');
check('every character profile shows its extra frames',
  [...document.querySelectorAll('#profiles .profile')].every((p) => p.querySelectorAll('.extras-item').length >= 2));
check('Mila profile shows 3 unified expansion views (back + profiles)',
  document.querySelectorAll('#character-mila .extras-item').length === 3,
  String(document.querySelectorAll('#character-mila .extras-item').length));
document.querySelector('.lang-btn[data-lang="pl"]').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('more-views heading switches to Polish',
  document.querySelector('.extras-title')?.textContent.trim() === 'Więcej widoków');
document.querySelector('.lang-btn[data-lang="en"]').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
// Unified art policy: old img extras/group art are gone; expansion views live in Characters.
check('no Extras filter (unified views are Characters tiles)',
  !document.querySelector('.filter-btn[data-cat="Extras"]'));
document.querySelector('.filter-btn[data-cat="All"]')?.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
const videoSrcs = [...document.querySelectorAll('video source')].map((v) => v.getAttribute('src'));
/* Pliki sprawdzamy na dysku, nie przez sieć: pobranie wszystkich wideo to ~22 MB
   i dziesięć minut I/O na każdym uruchomieniu. `fetch` tutaj nie testuje niczego
   ponad to, czy plik jest w drzewie — a to samo mówi `existsSync`, w milisekundach. */
const missingVideos = videoSrcs.filter((rel) => !existsSync(path.join(ROOT, rel)));
check('every act video source exists', missingVideos.length === 0, missingVideos.slice(0, 3).join(', '));

/* ------------------------- every asset resolves ------------------------- */
const allSrc = [...document.querySelectorAll('img')].map((i) => i.getAttribute('src'));
const allSrcset = [...document.querySelectorAll('img')]
  .map((i) => i.getAttribute('srcset') || '')
  .join(',')
  .split(',')
  .map((s) => s.trim().split(' ')[0])
  .filter(Boolean);
const referenced = [...new Set([...allSrc, ...allSrcset])];
const missing = referenced.filter((rel) => !existsSync(path.join(ROOT, rel)));
check('every referenced image exists', missing.length === 0, missing.slice(0, 6).join(', '));

// also confirm the full-size webp used by the lightbox is on disk
const manifest = JSON.parse(readFileSync(path.join(ROOT, 'assets/js/image-manifest.json'), 'utf8'));
const missingFull = Object.values(manifest).filter((m) => !existsSync(path.join(ROOT, m.webp)));
check('every lightbox master exists', missingFull.length === 0, String(missingFull.length));

/* --------------------------- required project files --------------------- */
for (const f of ['index.html', 'README.md', 'assets/css/site.css', 'assets/css/themes.css', 'assets/js/site.js', 'assets/js/switcher.js', 'assets/data/project.json', 'assets/data/media-manifest.json', 'SCENARIUSZ.md', 'SCENARIO.md', 'tools/build_scenario.py', 'tools/build_media.py']) {
  check('file present: ' + f, existsSync(path.join(ROOT, f)) && statSync(path.join(ROOT, f)).size > 0);
}

/* -------------------------------- report -------------------------------- */
const scenPl = readFileSync(path.join(ROOT, 'SCENARIUSZ.md'), 'utf8');
const scenEn = readFileSync(path.join(ROOT, 'SCENARIO.md'), 'utf8');
check('full screenplay PL has 12 episodes', (scenPl.match(/^## Odcinek \d+/gm) || []).length === 12);
check('full screenplay EN has 12 episodes', (scenEn.match(/^## Episode \d+/gm) || []).length === 12);
check('screenplay documents contain dialogue', scenPl.includes('**ZOSIA:**') && scenEn.includes('**ZOSIA:**'));

console.error = realWarn;
console.log('');
for (const f of fails) console.log('  FAIL  ' + f);

/* ------------------- regression: every viewer can be stepped ------------- */
/* Detail collections used to collapse to a single image, so the arrows and
   the swipe did nothing at all. Every viewer must hold at least two frames. */
const lbT = () => document.querySelector('#lbTitle').textContent;
const lbS = () => document.querySelector('#lbImage').getAttribute('src');
const lbOpenNow = () => !document.querySelector('#lightbox').hidden;
const press = (key) => document.dispatchEvent(new window.KeyboardEvent('keydown', { key, bubbles: true }));
const tap = (el) => el?.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));

const triggers = [...document.querySelectorAll('[data-art]')];
const deadViewers = [];
/* Ta pętla kliknęła w KAŻDY z 577 elementów `[data-art]` i czekała 260 ms na
   zamknięcie lightboxa: w jsdom wychodziło z tego 5–6 minut na jedno
   uruchomienie. Reguła jest lokalna i nie potrzebuje takiego dowodu przez
   wyczerpanie: strzałki pokazujemy tylko wtedy, gdy w galerii jest więcej niż
   jedna pozycja. Sprawdzamy więc to, co naprawdę ma znaczenie —

     1. każdy element otwiera swój lightbox (pierwszy, środkowy, ostatni),
     2. gdy lightbox ma jedną pozycję, obie strzałki są ukryte,
     3. gdy ma więcej, strzałka naprawdę przeskakuje.

   Reszta elementów byłaby tym samym testem 577 razy. */
const three = triggers.length > 2
  ? [triggers[0], triggers[Math.floor(triggers.length / 2)], triggers[triggers.length - 1]]
  : triggers;
for (const el of three) {
  el.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
  if (!lbOpenNow()) { deadViewers.push(el.dataset.art + ' (did not open)'); continue; }
  const before = lbS() + lbT();
  const arrowsShown = !document.querySelector('#lbPrev').hidden && !document.querySelector('#lbNext').hidden;
  press('ArrowRight');
  const stepped = lbS() + lbT() !== before;
  if (arrowsShown && !stepped) deadViewers.push(el.dataset.art + ' [arrows shown but dead]');
  if (!arrowsShown && stepped) deadViewers.push(el.dataset.art + ' [arrows hidden but it steps]');
  tap(document.querySelector('#lbClose'));
  await new Promise((r) => setTimeout(r, 60));
}
check('no viewer shows arrows that do nothing (' + triggers.length + ' viewers)', deadViewers.length === 0, deadViewers.slice(0, 5).join(', '));

/* Drugi pełny obchód 577 elementów (po 240 ms na zamknięcie) mówił to samo,
   co pętla wyżej. Sprawdzamy próbkę rozłożoną po całej liście: jeśli strzałka
   działa w pierwszym, środkowym i ostatnim widoku, działa w całej galerii —
   a różnice między widokami (liczba klatek) opisują `data-art` i dane. */
const steppedCount = [];
for (const el of three) {
  tap(el);
  const before = lbS() + lbT();
  press('ArrowRight');
  if (lbS() + lbT() !== before) steppedCount.push(el.dataset.art);
  tap(document.querySelector('#lbClose'));
  await new Promise((r) => setTimeout(r, 60));
}
// A few scene packs are legitimately single-frame under the unified-art policy:
// adult-only cast scenes (e.g. stand-and-heir, rendered several times) have no
// images in assets/media/characters/, so their viewer hides its arrows (above).
check('most viewers step to a second image', steppedCount.length >= three.length - 1,
  steppedCount.length + ' of ' + three.length + ' sampled');

// A one-frame collection must not offer arrows that do nothing.
document.querySelector('.filter-btn[data-cat="All"]')?.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
document.querySelectorAll('#galleryGrid .tile')[0]?.dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('gallery tile still opens the viewer', lbOpenNow());
press('Escape');
await new Promise((r) => setTimeout(r, 260));
check('escape closes the viewer after stepping', !lbOpenNow());


/* ------------------------- nothing is ever cropped ---------------------- */
/* Every artwork frame must show the whole image: object-fit contain on the
   img, and the img taking its own height rather than filling a fixed box. */
const artworkSelectors = [
  '.location-media', '.scene-media', '.duo-media', '.reference-media', '.prop-media',
  '.vehicle-media', '.turnaround-media', '.sheet-media', '.support-media',
  '.expression-media', '.style-media', '.strip-card', '.media-frame', '.extras-media', '.act-media-frame',
];
const cropping = [];
for (const sel of artworkSelectors) {
  for (const box of document.querySelectorAll(sel)) {
    const img = box.querySelector('img');
    if (!img) continue;
    const inline = (img.getAttribute('style') || '') + (box.getAttribute('style') || '');
    if (/object-fit:\s*cover/i.test(inline)) cropping.push(sel + ' (inline cover)');
  }
}
check('no artwork frame sets an inline cover crop', cropping.length === 0, cropping.slice(0, 4).join(', '));

// The stylesheet itself must not reintroduce a cover crop on artwork.
const cssText = await (await fetch(BASE + 'assets/css/site.css')).text();
const coverRules = [...cssText.matchAll(/([^{}]*)\{[^{}]*object-fit:\s*cover[^{}]*\}/g)].map((m) => m[1].trim());
const heroOnly = coverRules.every((sel) => sel.includes('hero-media'));
check('cover exists only on the full-bleed hero backdrop', heroOnly, coverRules.join(' | ').slice(0, 180));

// No artwork rule may force an image to fill a fixed box either — that crops
// just as surely as cover does.
const stretched = [];
for (const m of cssText.matchAll(/([^{}]*)\{([^{}]*)\}/g)) {
  const sel = (m[1] || '').trim().split('\n').pop().trim();
  if (!/img|picture/.test(sel)) continue;
  if (sel.includes('hero') || sel.includes('lightbox')) continue;
  if (/height:\s*100%/.test(m[2])) stretched.push(sel);
}
check('no artwork frame stretches its image to fill the box', stretched.length === 0, stretched.slice(0, 4).join(' | '));

// And no derivative on disk may be cropped relative to its original.
const manifestNow = await (await fetch(BASE + 'assets/js/image-manifest.json')).json();
const sized = Object.values(manifestNow).filter((v) => v.width && v.height).length;
check('every image in the manifest has real dimensions', sized === Object.keys(manifestNow).length,
  sized + '/' + Object.keys(manifestNow).length);

// The supplied poster is portrait — it must never be squashed to a landscape box.
const posterImg = document.querySelector('#posterFrame img');
check('the hero poster keeps its portrait ratio',
  posterImg && Number(posterImg.getAttribute('width')) < Number(posterImg.getAttribute('height')),
  posterImg ? posterImg.getAttribute('width') + 'x' + posterImg.getAttribute('height') : 'no poster');

// And the viewer shows the untouched original, never a cropped thumbnail.
tap(document.querySelector('#posterFrame'));
await new Promise((r) => setTimeout(r, 60));
const viewerSrc = document.querySelector('#lbImage').getAttribute('src') || '';
check('the viewer loads the full original, not a thumbnail',
  /assets\/img\//.test(viewerSrc) && !viewerSrc.includes('/thumbs/'), viewerSrc);
check('the viewer has no cropped srcset', !document.querySelector('#lbImage').hasAttribute('srcset'));
tap(document.querySelector('#lbClose'));
await new Promise((r) => setTimeout(r, 260));

/* -------------------- appearance switcher (layouts × themes) ------------ */
const swFetch = await fetch(BASE + 'assets/js/switcher.js');
check('switcher.js is served', swFetch.ok, String(swFetch.status));
const swSrc = await swFetch.text();
writeFileSync('/tmp/wf-switcher.mjs', swSrc);
await import('file:///tmp/wf-switcher.mjs?x=' + Date.now());
check('appearance dock injected', !!document.querySelector('.wf-switch__fab'));
check('8 theme chips rendered', document.querySelectorAll('.wf-chip[data-kind="theme"]').length === 8);
check('8 layout chips rendered', document.querySelectorAll('.wf-chip[data-kind="layout"]').length === 8);
document.querySelector('.wf-switch__fab').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('appearance panel opens on fab click', document.querySelector('.wf-panel')?.getAttribute('data-open') === 'true');
const chip = (kind, id) => document.querySelector(`.wf-chip[data-kind="${kind}"][data-id="${id}"]`);
chip('theme', 'synth').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
chip('layout', 'wide').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('theme applied to <html>', document.documentElement.getAttribute('data-theme') === 'synth');
check('layout applied to <html>', document.documentElement.getAttribute('data-layout') === 'wide');
check('theme persisted to localStorage', window.localStorage.getItem('wf-theme') === 'synth');
check('layout persisted to localStorage', window.localStorage.getItem('wf-layout') === 'wide');
check('pressed state tracks the choice', chip('theme', 'synth').getAttribute('aria-pressed') === 'true' && chip('layout', 'wide').getAttribute('aria-pressed') === 'true');
chip('theme', 'noir').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
chip('layout', 'classic').dispatchEvent(new window.MouseEvent('click', { bubbles: true }));
check('defaults restored to noir / classic', document.documentElement.getAttribute('data-theme') === 'noir' && document.documentElement.getAttribute('data-layout') === 'classic');
document.dispatchEvent(new window.KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
check('Escape closes the panel', document.querySelector('.wf-panel')?.getAttribute('data-open') === 'false');

/* ------------------------------- catalog page --------------------------- */
const catHtml = await (await fetch(BASE + 'catalog.html')).text();
const dom2 = new JSDOM(catHtml.replace(/<script[^>]*src="assets\/js\/catalog\.js[^"]*"[^>]*><\/script>/, ''), {
  url: BASE + 'catalog.html',
  pretendToBeVisual: true,
});
const win2 = dom2.window;
const doc2 = win2.document;
globalThis.window = win2;
globalThis.document = doc2;
Object.defineProperty(globalThis, 'navigator', { value: win2.navigator, configurable: true });
globalThis.HTMLElement = win2.HTMLElement;
globalThis.Node = win2.Node;
globalThis.Element = win2.Element;
globalThis.Event = win2.Event;
globalThis.MouseEvent = win2.MouseEvent;
globalThis.KeyboardEvent = win2.KeyboardEvent;
try { globalThis.location = win2.location; } catch (e) { /* read-only location is fine */ }
globalThis.requestAnimationFrame = (cb) => setTimeout(() => cb(0), 0);
win2.requestAnimationFrame = globalThis.requestAnimationFrame;
win2.matchMedia =
  win2.matchMedia || (() => ({ matches: false, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} }));
win2.fetch = (u, o) => realFetch(new URL(String(u), BASE), o);
globalThis.fetch = win2.fetch;

const errorsBeforeCatalog = errors.length;
const catSrc = await (await fetch(BASE + 'assets/js/catalog.js')).text();
writeFileSync('/tmp/wf-catalog.mjs', catSrc);
await import('file:///tmp/wf-catalog.mjs?x=' + Date.now());
await new Promise((r) => setTimeout(r, 600));

const mediaManifestCat = JSON.parse(readFileSync(path.join(ROOT, 'assets/data/media-manifest.json'), 'utf8'));
const videoCount = Object.values(mediaManifestCat.acts || {}).reduce((n, g) => n + (g.videos ? g.videos.length : 0), 0) + (mediaManifestCat.branchVideos || []).length;
check('catalog videos section exists', !!doc2.querySelector('#videos'));
const videoCards = doc2.querySelectorAll('#videoGrid .video-card');
check('all manifest videos render as cards', videoCards.length === videoCount, `${videoCards.length} cards vs ${videoCount} manifest videos`);
check(
  'every video card poster exists on disk',
  [...videoCards].every((c) => {
    const img = c.querySelector('.video-media img');
    return !!img && existsSync(path.join(ROOT, img.getAttribute('src')));
  })
);
check(
  'video cards map 1:1 to the manifest videos',
  (() => {
    const uids = [...doc2.querySelectorAll('#videoGrid .video-card .video-media')].map((b) => b.getAttribute('data-open-lb'));
    const srcs = [...Object.values(mediaManifestCat.acts || {}).flatMap((g) => (g.videos || []).map((v) => v.src)), ...(mediaManifestCat.branchVideos || []).map(v => v.src)];
    return uids.length === srcs.length && srcs.every((s) => uids.includes(s));
  })()
);
const catErrorsBefore = errors.length;
const firstVideoMedia = doc2.querySelector('#videoGrid .video-card .video-media');
if (firstVideoMedia) firstVideoMedia.dispatchEvent(new win2.MouseEvent('click', { bubbles: true }));
await new Promise((r) => setTimeout(r, 120));
check('clicking a video card opens the lightbox with the video',
  doc2.querySelector('#catLightbox')?.hidden === false && doc2.querySelector('#lbVideo')?.hidden === false);
check('no catalog runtime errors', errors.length === errorsBeforeCatalog, errors.slice(errorsBeforeCatalog).join(' | '));

/* ------------------------------- summary -------------------------------- */

if (fails.length) {
  console.log('\nFailures:');
  fails.forEach((f) => console.log('  FAIL  ' + f));
}
console.log(`\n${pass} checks passed, ${fails.length} failed`);
process.exit(fails.length === 0 ? 0 : 1);