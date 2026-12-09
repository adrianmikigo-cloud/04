// One command, one verdict: run the cinematic unit tests and every jsdom suite.
//
// `node tests/run-all.mjs`         everything, verbose on failure only
// `node tests/run-all.mjs --list`  print what would run
//
// The unit file uses `node:test` and prints its own TAP summary; the suites are plain
// scripts that `process.exit(1)` on a failed check. A suite that crashes counts as a
// failure even if it never reached its own summary.

import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const unit = 'tests/cinematic.test.mjs';
// Every suite in the folder: `cinematic-*` for the film, `site-*` for the pages around it.
const suites = fs
  .readdirSync(path.join(root, 'tests'))
  .filter(file => /^(cinematic|site)-.+\.mjs$/.test(file))
  .sort()
  .map(file => `tests/${file}`);

const steps = [
  { name: 'unit', args: ['--test', unit], timeout: 120_000 },
  ...suites.map(file => ({ name: path.basename(file, '.mjs'), args: [file], timeout: 300_000 })),
];

if (process.argv.includes('--list')) {
  for (const step of steps) console.log(`${step.name.padEnd(24)} node ${step.args.join(' ')}`);
  process.exit(0);
}

const results = [];
for (const step of steps) {
  const started = Date.now();
  const run = spawnSync(process.execPath, step.args, { cwd: root, encoding: 'utf8', timeout: step.timeout });
  const output = `${run.stdout || ''}${run.stderr || ''}`;
  const ok = run.status === 0;
  const checks = (output.match(/^(ok|✔) /gm) || []).length;
  const failures = (output.match(/^(FAIL|not ok) /gm) || []).length;
  const seconds = ((Date.now() - started) / 1000).toFixed(1);
  results.push({ name: step.name, ok, checks, failures, seconds, output });
  const state = ok ? 'ok  ' : 'FAIL';
  console.log(`${state} ${step.name.padEnd(24)} ${String(checks).padStart(3)} checks, ${String(failures).padStart(2)} failed, ${seconds}s`);
  if (!ok) {
    console.log('-'.repeat(72));
    console.log(output.trim().split('\n').slice(-25).join('\n'));
    console.log('-'.repeat(72));
  }
}

const failed = results.filter(result => !result.ok);
const checks = results.reduce((sum, result) => sum + result.checks, 0);
console.log('');
console.log(failed.length ? `${failed.length} of ${results.length} steps failed` : `all ${results.length} steps passed, ${checks} checks`);
process.exit(failed.length ? 1 : 0);
