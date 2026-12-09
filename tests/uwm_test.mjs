/**
 * UNIVERSAL WEBSITE MODIFIER — automated checks (jsdom).
 *
 * Loads the real index.html + scripts, then asserts that:
 *  - all 11 config sections render
 *  - 8 layout variants + 8 color themes are present
 *  - the live preview renders
 *  - the prompt generator produces a project-specific, mode-aware prompt
 *  - changing a control updates the config and the prompt
 *  - disabled options are omitted from the prompt
 *  - save/load/reset config works
 *  - the GitHub tree-building / project-detection logic is correct
 *
 *   node tests/uwm_test.mjs
 * Exit code 0 = all checks passed.
 */
import { JSDOM } from 'jsdom';
import { fileURLToPath } from 'node:url';
import http from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'universal-website-modifier');
const INDEX = path.join(ROOT, 'index.html');

let pass = 0;
const fails = [];
const check = (name, cond, detail = '') => {
  if (cond) pass++;
  else fails.push(name + (detail ? ' — ' + detail : ''));
};

/* ---- in-process static server (gives jsdom a real http origin → localStorage works) ---- */
const MIME = { '.html':'text/html', '.css':'text/css', '.js':'text/javascript', '.json':'application/json' };
const server = http.createServer(async (req, res) => {
  try {
    const rel = decodeURIComponent(req.url.split('?')[0]).replace(/^\/+/, '');
    const filePath = path.join(ROOT, rel || 'index.html');
    const st = await stat(filePath);
    if (!st.isFile()) { res.writeHead(404); res.end('not found'); return; }
    const data = await readFile(filePath);
    res.writeHead(200, { 'Content-Type': MIME[path.extname(filePath)] || 'application/octet-stream' });
    res.end(data);
  } catch (e) { res.writeHead(500); res.end(String(e)); }
});
await new Promise(r => server.listen(5321, '127.0.0.1', r));

const dom = await JSDOM.fromURL('http://127.0.0.1:5321/index.html', {
  runScripts: 'dangerously',
  resources: 'usable',
  pretendToBeVisual: true,
  beforeParse(window) {
    window.fetch = (...a) => fetch(...a);
    window.navigator.clipboard = { writeText: async () => {} };
    /* `CSS.escape` jest w każdej przeglądarce, ale jsdom go nie ma —
       panle buduje selektory z danych, więc bez tego pada każdy kontrol. */
    if (!window.CSS) window.CSS = {};
    if (typeof window.CSS.escape !== 'function') {
      window.CSS.escape = (v) => String(v).replace(/[^a-zA-Z0-9_-]/g, (c) => '\\' + c);
    }
  },
});

// wait for DOMContentLoaded + script execution
await new Promise(r => dom.window.addEventListener('load', r));
await new Promise(r => setTimeout(r, 150));

const { window } = dom;
const doc = window.document;
const UWM = window.UWM;

check('UWM namespace exists', !!UWM);
check('config loaded', !!UWM.config && !!UWM.config.mainLayout);

/* ---- sections ---- */
const sections = doc.querySelectorAll('#configPanel .cfg-section');
check('12 config sections rendered', sections.length === 12, 'got ' + sections.length);
check('Layout Editor section present', !!doc.getElementById('cfg-editor'));

/* ---- presets ---- */
const layoutChips = doc.querySelectorAll('#layoutChips .chip');
const themeChips = doc.querySelectorAll('#themeChips .chip');
check('8 layout variants', layoutChips.length === 8, 'got ' + layoutChips.length);
check('8 color themes', themeChips.length === 8, 'got ' + themeChips.length);

/* ---- preview ---- */
check('preview stage rendered', !!doc.querySelector('#previewStage .pv-stage'));
check('preview has header', !!doc.querySelector('.pv-header'));
check('preview has grid cells', doc.querySelectorAll('.pv-cell').length > 0);
check('preview has footer', !!doc.querySelector('.pv-footer'));

/* ---- prompt ---- */
const prompt0 = doc.getElementById('promptText').value;
check('prompt generated', prompt0.length > 500, 'len ' + prompt0.length);
check('prompt has project context', prompt0.includes('## 1. PROJECT CONTEXT'));
check('prompt has modification mode', prompt0.includes('## 0. MODIFICATION MODE'));
check('prompt has structure section', prompt0.includes('REQUESTED STRUCTURAL CHANGES'));
check('prompt has visual section', prompt0.includes('REQUESTED VISUAL CHANGES'));
check('prompt has implementation instructions', prompt0.includes('IMPLEMENTATION INSTRUCTIONS'));
check('prompt has quality control', prompt0.includes('QUALITY CONTROL'));
check('prompt has testing & deployment', prompt0.includes('TESTING & DEPLOYMENT'));
check('prompt has safety', prompt0.includes('SAFETY'));
check('prompt mentions repository', prompt0.includes('adrianmikigo-cloud/adrianmikigo-cloud.github.io'));

/* ---- control binding: change columns and verify prompt updates ---- */
const colsInput = doc.querySelector('[data-bind="mainLayout.columns"]');
check('columns control exists', !!colsInput);
colsInput.value = '8';
colsInput.dispatchEvent(new window.Event('change', { bubbles: true }));
check('columns updated in config', UWM.config.mainLayout.columns === 8, 'got ' + UWM.config.mainLayout.columns);
check('prompt reflects new columns', doc.getElementById('promptText').value.includes('Columns — desktop: 8'));

/* ---- per-breakpoint columns ---- */
const tabCols = doc.querySelector('[data-bind="mainLayout.columnsTablet"]');
tabCols.value = '4';
tabCols.dispatchEvent(new window.Event('change', { bubbles: true }));
check('tablet columns updated', UWM.config.mainLayout.columnsTablet === 4);
check('prompt reflects tablet columns', doc.getElementById('promptText').value.includes('tablet: 4'));

/* ---- Layout Editor consolidated controls ---- */
check('Layout Editor has menu toggles', doc.querySelectorAll('#cfg-editor [data-bind^="menus."][data-bind$=".enabled"]').length >= 4);
check('Layout Editor has footer toggle', !!doc.querySelector('#cfg-editor [data-bind="footer.enabled"]'));
check('Layout Editor has column selects', doc.querySelectorAll('#cfg-editor [data-bind^="mainLayout.columns"]').length >= 3);

/* ---- layout chip selection ---- */
const magazineChip = [...layoutChips].find(c => c.dataset.layout === 'magazine');
magazineChip.dispatchEvent(new window.Event('click', { bubbles: true }));
check('layout variant switched', UWM.config.design.layoutVariant === 'magazine');
check('magazine chip active', magazineChip.classList.contains('active'));

/* ---- theme chip selection ---- */
const neonChip = [...themeChips].find(c => c.dataset.theme === 'neon');
neonChip.dispatchEvent(new window.Event('click', { bubbles: true }));
check('color theme switched', UWM.config.design.colorTheme === 'neon');
check('prompt mentions Neon theme', doc.getElementById('promptText').value.includes('Neon'));

/* ---- disabled menus are omitted from prompt ---- */
// disable every menu
Object.keys(UWM.config.menus).forEach(k => { UWM.config.menus[k].enabled = false; });
UWM.controls.render(doc.getElementById('configPanel'));
UWM.refresh();
const promptNoMenus = doc.getElementById('promptText').value;
check('disabled menus omitted', promptNoMenus.includes('No menus are enabled'), 'menu text found');
// re-enable
Object.keys(UWM.config.menus).forEach(k => { UWM.config.menus[k].enabled = true; });

/* ---- mode: structure only ---- */
UWM.config.mode = { structureOnly: true, visualOnly: false, fullModification: false };
UWM.refresh();
const promptStruct = doc.getElementById('promptText').value;
check('structure-only mode line', promptStruct.includes('STRUCTURE-ONLY'));
check('structure-only still has structural section', promptStruct.includes('REQUESTED STRUCTURAL CHANGES'));
// in structure-only, visual changes should be told to be off
check('structure-only visual off note', /Visual-only changes are OFF|visual-only changes are OFF|Visual changes/.test(promptStruct) || promptStruct.includes('Do not change visual styling'));

/* ---- mode: visual only ---- */
UWM.config.mode = { structureOnly: false, visualOnly: true, fullModification: false };
UWM.refresh();
const promptVis = doc.getElementById('promptText').value;
check('visual-only mode line', promptVis.includes('VISUAL-ONLY'));
check('visual-only structure off note', promptVis.includes('Do not alter the page structure'));

/* ---- mode: full ---- */
UWM.config.mode = { structureOnly: false, visualOnly: false, fullModification: true };
UWM.refresh();
const promptFull = doc.getElementById('promptText').value;
check('full modification mode line', promptFull.includes('FULL modification'));

/* ---- custom instructions appear ---- */
UWM.config.additional.customInstructions = 'Keep the hero image and change copyright to 2026.';
UWM.refresh();
check('custom instructions in prompt', doc.getElementById('promptText').value.includes('Keep the hero image and change copyright to 2026.'));

/* ---- backgrounds: gradient + transparent ---- */
UWM.config.backgrounds.main.gradient = true;
UWM.config.backgrounds.main.gradientStops = ['#ff0000', '#0000ff'];
UWM.refresh();
check('gradient background in prompt', doc.getElementById('promptText').value.includes('linear gradient from #ff0000 to #0000ff'));

/* ---- device switching ---- */
doc.querySelector('[data-device="mobile"]').dispatchEvent(new window.Event('click', { bubbles: true }));
check('mobile device applied', doc.querySelector('#previewStage .pv-stage').dataset.device === 'mobile');
doc.querySelector('[data-device="desktop"]').dispatchEvent(new window.Event('click', { bubbles: true }));
check('desktop device restored', doc.querySelector('#previewStage .pv-stage').dataset.device === 'desktop');

/* ---- all 8 layouts + all 8 themes render without crashing ---- */
let presetOk = true;
for (const v of UWM.LAYOUT_VARIANTS) {
  try {
    UWM.config.design.layoutVariant = v.id;
    UWM.refresh();
    if (!doc.querySelector('#previewStage .pv-stage')) { presetOk = false; fails.push('layout ' + v.id + ' did not render preview'); }
  } catch (e) { presetOk = false; fails.push('layout ' + v.id + ' threw: ' + e.message); }
}
for (const t of UWM.COLOR_THEMES) {
  try {
    UWM.config.design.colorTheme = t.id;
    UWM.refresh();
    const css = doc.querySelector('#previewStage .pv-stage').getAttribute('style') || '';
    if (!css.includes(t.bg)) { presetOk = false; fails.push('theme ' + t.id + ' palette not applied'); }
  } catch (e) { presetOk = false; fails.push('theme ' + t.id + ' threw: ' + e.message); }
}
check('all 8 layouts render', presetOk);

/* ---- new advanced layout variant IDs ---- */
const expectedLayouts = ['classic','leftSidebar','rightSidebar','dualSidebar','wideContent','dashboard','magazine','minimal'];
check('8 layout variants are the advanced set', JSON.stringify(UWM.LAYOUT_VARIANTS.map(v => v.id)) === JSON.stringify(expectedLayouts));
check('COLUMN_OPTIONS present', JSON.stringify(UWM.COLUMN_OPTIONS) === JSON.stringify([1,2,3,4,5,6,8,12]));

/* ---- menu & sidebar behaviors exist and reach prompt ---- */
UWM.config.menus.leftVertical.collapsible = true;
UWM.config.menus.leftVertical.display = 'icons';
UWM.config.menus.leftVertical.autoHide = true;
UWM.config.menus.leftVertical.slideOut = true;
UWM.config.sidebars.left.display = 'icons-labels';
UWM.config.sidebars.left.slideOut = true;
UWM.config.design.layoutVariant = 'dualSidebar';
UWM.refresh();
const promptBeh = doc.getElementById('promptText').value;
check('prompt mentions collapsible', promptBeh.includes('collapsible'));
check('prompt mentions display mode', promptBeh.includes('display mode: icons'));
check('prompt mentions auto-hide', promptBeh.includes('auto-hide'));
check('prompt mentions slide-out', promptBeh.includes('slide-out'));
check('prompt mentions sidebar edge menus', promptBeh.includes('Left sidebar menu') && promptBeh.includes('Right sidebar menu'));
check('prompt mentions 8 layout variants', promptBeh.includes('Layout variant: Dual Sidebar'));

/* ---- per-breakpoint column defaults (from a fresh default config) ---- */
const def = UWM.defaultConfig();
check('tablet columns default 6', def.mainLayout.columnsTablet === 6);
check('mobile columns default 1', def.mainLayout.columnsMobile === 1);
check('column ratio default', def.mainLayout.columnRatio === 'equal');

/* ---- save / load / reset config ---- */
UWM.config.mainLayout.columns = 9;
UWM.config.footer.enabled = false;
const saved = UWM.saveConfig();
check('save config works', saved);
UWM.resetConfig();
check('reset clears columns', UWM.config.mainLayout.columns === 12);
check('reset re-enables footer', UWM.config.footer.enabled === true);
UWM.loadConfig();
check('load restores columns', UWM.config.mainLayout.columns === 9);
check('load restores footer disabled', UWM.config.footer.enabled === false);

/* ---- GitHub tree logic (mock) ---- */
const flat = [
  { path: 'index.html', type: 'blob' },
  { path: '01/index.html', type: 'blob' },
  { path: '01/css/style.css', type: 'blob' },
  { path: '01/js/app.js', type: 'blob' },
  { path: '02/index.html', type: 'blob' },
  { path: 'www01/index.html', type: 'blob' },
  { path: 'assets/img/logo.png', type: 'blob' },
  { path: 'readme.md', type: 'blob' },
];
const tree = UWM.gh.buildTree(flat);
const projs = UWM.gh.detectWebsiteProjects(tree);
check('detects website projects', projs.length >= 3, 'got ' + projs.length);
check('detects /01 project', projs.some(p => p.path === '01'));
check('detects /www01 project', projs.some(p => p.path === 'www01'));
check('does not treat assets as project', !projs.some(p => p.path === 'assets'));
check('parseRepo works', UWM.gh.parseRepo('https://github.com/adrianmikigo-cloud/04').repo === '04');
check('parseRepo rejects bad input', UWM.gh.parseRepo('nope') === null);

/* ---- report ---- */
console.log('\nUWM TEST RESULTS');
console.log('----------------');
console.log('Passed: ' + pass);
console.log('Failed: ' + fails.length);
if (fails.length) {
  fails.forEach(f => console.log('  ✗ ' + f));
  console.log('\nRESULT: FAIL');
  process.exit(1);
} else {
  console.log('\nRESULT: PASS — all ' + pass + ' checks passed.');
  process.exit(0);
}
