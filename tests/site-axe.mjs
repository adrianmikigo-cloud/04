// Dostępność głównych stron serwisu, nie tylko gry (S-41).
//
// `tests/cinematic-axe.mjs` skanuje sześć stanów FIVE VOICES — świetnie, ale
// pozostałe ~88 stron nie miało żadnego skanu a11y (audyt 2026-12-10, P6).
// Ten test ten sam wzorzec (jsdom + axe-core, WCAG 2.1 A/AA, bez przeglądarki)
// przenosi na statyczny DOM top-stron: portfolio, katalogi, mapa, biblioteki.
//
// Świadome ograniczenia, jak w cinematic-axe:
//   • `color-contrast` wyłączony — jsdom nie liczy layoutu ani kolorów;
//   • skanowany jest DOM z pliku, bez bootu aplikacji — łapiemy naruszenia
//     obecne w wysyłanym HTML (role, etykiety, lang, tytuły, aria-*), a nie
//     stan po JS. Stany po JS pilnuje cinematic-axe i e2e.
//
// Uruchamiane automatycznie przez `node tests/run-all.mjs` (rodzina site-*).

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { JSDOM, VirtualConsole } from 'jsdom';

// jsdom krzyczy „Not implemented: getContext" na stronach z canvasem — to
// znane ograniczenie, nie błąd testu. Wszystko inne przepuszczamy dalej.
const quietConsole = () => {
  const vc = new VirtualConsole();
  vc.on('jsdomError', error => {
    if (!/Not implemented/.test(error.message || '')) console.error(error);
  });
  return vc;
};

const require = createRequire(import.meta.url);
const failures = [];
const check = (name, condition, detail = '') => {
  if (condition) { console.log(`ok   ${name}`); return; }
  failures.push(`${name}${detail ? ` — ${detail}` : ''}`);
  console.log(`FAIL ${name}${detail ? ` — ${detail}` : ''}`);
};

let axePath = null;
try {
  axePath = require.resolve('axe-core/axe.min.js', { paths: [process.cwd(), '/tmp/deps'] });
} catch {
  axePath = null;
}
if (!axePath) {
  console.log('FAIL axe-core is not installed — run: ./tests/setup-deps.sh');
  process.exit(1);
}
const axeSource = fs.readFileSync(axePath, 'utf8');
let axeVersion = 'unknown';
for (let dir = path.dirname(axePath); dir !== path.dirname(dir); dir = path.dirname(dir)) {
  const candidate = path.join(dir, 'package.json');
  if (!fs.existsSync(candidate)) continue;
  const meta = JSON.parse(fs.readFileSync(candidate, 'utf8'));
  if (meta.name === 'axe-core') { axeVersion = meta.version; break; }
}
check('axe-core jest dostępny', Boolean(axeSource), axeVersion);

// Top strony z trzech rejestrów: nav.json (moduły główne), PROJECTS.md (marki)
// i tabela live w README — plus galerie, bez stron generowanych per miejsce.
const PAGES = [
  'index.html',
  'catalog.html',
  'video.html',
  'wallpaper.html',
  'glos.html',
  'plansze.html',
  'strony.html',
  'podglad-galezi.html',
  'library/index.html',
  'flow/index.html',
  'studio/index.html',
  'story-studio/index.html',
  'warsaw-map/index.html',
  'warsaw-map/gallery.html',
  'book/index.html',
  'city-reborn/index.html',
  'cinematic/index.html',
  'heroes/index.html',
  'keyframes/index.html',
];

const SEVERITY = { critical: 3, serious: 2, moderate: 1, minor: 0 };
const results = [];

const describe = violations => violations
  .map(violation => `${violation.id}: ${violation.nodes.slice(0, 2).map(node => node.target.join(' ')).join(', ')}`)
  .join(' / ');

for (const file of PAGES) {
  if (!fs.existsSync(file)) {
    check(`${file} istnieje`, false, 'brak pliku');
    continue;
  }
  const dom = new JSDOM(fs.readFileSync(file, 'utf8'), {
    url: `http://localhost/${file}`,
    pretendToBeVisual: true,
    runScripts: 'outside-only',
    virtualConsole: quietConsole(),
  });
  dom.window.eval(axeSource);
  try {
    const outcome = await dom.window.axe.run(dom.window.document, {
      runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] },
      rules: { 'color-contrast': { enabled: false } },
    });
    const violations = outcome.violations.filter(v => SEVERITY[v.impact] >= 1);
    const scanned = outcome.passes.length + outcome.violations.length + outcome.incomplete.length;
    results.push({ file, violations, scanned });
    for (const violation of violations) {
      const targets = violation.nodes.slice(0, 3).map(node => node.target.join(' ')).join(' | ');
      console.log(`  ${violation.impact.padEnd(8)} ${file} — ${violation.id} (${violation.nodes.length}) ${targets}`);
    }
    check(`${file} bez naruszeń WCAG`, violations.length === 0, describe(violations));
    // Skan musi objąć realną liczbę reguł — pusty dokument przechodziłby „po cichu".
    // Próg5, nie 10: plansze.html to celowo minimalistyczna strona (52 tagi).
    check(`${file}: skan objął reguły`, scanned >= 5, String(scanned));
    dom.window.close();
  } catch (error) {
    check(`${file} przeskanowany`, false, error.message);
  }
}

// Kontrola negatywna: gdyby axe przestał widzieć cokolwiek, test przechodziłby
// na zawsze. Wstrzykujemy znane naruszenie i wymagamy, że je złapie.
try {
  const dom = new JSDOM('<!doctype html><html lang="pl"><head><title>t</title></head><body></body></html>', {
    url: 'http://localhost/probe.html', pretendToBeVisual: true, runScripts: 'outside-only', virtualConsole: quietConsole(),
  });
  dom.window.eval(axeSource);
  const probe = dom.window.document.createElement('button');
  probe.type = 'button';
  probe.innerHTML = '<span aria-hidden="true">×</span>';
  dom.window.document.body.append(probe);
  const outcome = await dom.window.axe.run(probe, {
    runOnly: { type: 'rule', values: ['button-name'] },
    rules: { 'color-contrast': { enabled: false } },
  });
  check('axe łapie znane naruszenie (kontrola negatywna)',
    outcome.violations.some(v => v.id === 'button-name'),
    outcome.violations.map(v => v.id).join(', ') || 'brak naruszeń');
  dom.window.close();
} catch (error) {
  check('kontrola negatywna', false, error.message);
}

const worst = results.flatMap(r => r.violations).filter(v => SEVERITY[v.impact] >= 2);
check(`przeskanowano ${PAGES.length} stron`, results.length === PAGES.length, String(results.length));
check('brak naruszeń serious i critical', worst.length === 0, describe(worst));

console.log('');
if (failures.length) {
  console.log(`${failures.length} failed`);
  for (const failure of failures) console.log(` - ${failure}`);
  process.exit(1);
}
console.log(`all top pages passed (axe-core ${axeVersion}, ${PAGES.length} pages)`);
process.exit(0);
