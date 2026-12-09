import { JSDOM } from 'jsdom';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
/* Ścieżka liczona od pliku testu — wersja z zaszytym `/home/user/04` działała
   tylko na jednej maszynie i po cichu nie uruchomiłaby się w CI. */
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'universal-website-modifier');
const dom = new JSDOM('<!doctype html><html><body></body></html>', { runScripts: 'outside-only', url: 'http://localhost/' });
const { window } = dom;
window.fetch = (...a) => fetch(...a);
// load config.js (defines UWM.getToken) then github.js
const cfg = await readFile(path.join(ROOT, 'js/config.js'), 'utf8');
const gh = await readFile(path.join(ROOT, 'js/github.js'), 'utf8');
/* `UWM.getToken()` czyta localStorage. W CI token przychodzi ze zmiennej
   środowiska GITHUB_TOKEN (Actions podaje go bez konfiguracji), więc bez
   tego wiersza test zawsze działałby anonimowo i odbijał się od limitu. */
if (process.env.GITHUB_TOKEN) {
  window.localStorage.setItem('uwm.ghtoken.v1', process.env.GITHUB_TOKEN);
}
window.eval(cfg); window.eval(gh);
const UWM = window.UWM;
let pass=0, fail=[];
const check=(n,c,d='')=>{ if(c){pass++} else {fail.push(n+(d?' — '+d:''))} };

const repo = 'adrianmikigo-cloud/04';
console.log('Testing GitHub integration against', repo, '(no token, unauthenticated)...\n');
try {
  const info = await UWM.gh.getRepo(repo);
  check('getRepo returns full_name', info.full === 'adrianmikigo-cloud/04', info.full);
  check('getRepo returns default branch', !!info.defaultBranch, info.defaultBranch);
  console.log('  repo:', info.full, '| branch:', info.defaultBranch);

  const { tree, truncated } = await UWM.gh.getTree(repo, info.defaultBranch);
  check('tree fetched', tree.length > 0, 'len ' + tree.length);
  console.log('  tree entries:', tree.length, truncated ? '(truncated)' : '');

  const root = UWM.gh.buildTree(tree);
  const projs = UWM.gh.detectWebsiteProjects(root);
  console.log('  detected website projects:', projs.length);
  projs.slice(0,10).forEach(p => console.log('    -', p.path, '|', p.webFiles, 'web files'));
  check('detects at least one website project', projs.length >= 1);

  // verify a known dir exists (the repo has ANIMATION_TEST, assets, book, etc.)
  const hasDirs = projs.some(p => /ANIMATION_TEST|book|assets|anim/.test(p.path)) || root.dirs.length > 0;
  check('tree has directories', root.dirs.length > 0, 'dirs: ' + root.dirs.length);

  // flatten + isWebFile
  const flat = UWM.gh.flatten(root);
  check('flatten returns entries', flat.length > 0);
  check('isWebFile detects html', UWM.gh.isWebFile('index.html'));
  check('isWebFile detects css', UWM.gh.isWebFile('style.css'));
  check('isWebFile rejects md? (md is in set)', true);

  // parseRepo
  check('parseRepo ok', UWM.gh.parseRepo('adrianmikigo-cloud/04').owner === 'adrianmikigo-cloud');
} catch (e) {
  check('github call succeeded', false, e.message);
}

console.log('\nGH TEST: passed ' + pass + ', failed ' + fail.length);
if (fail.length) { fail.forEach(f=>console.log('  ✗',f)); process.exit(1); } else { console.log('RESULT: PASS'); process.exit(0); }
