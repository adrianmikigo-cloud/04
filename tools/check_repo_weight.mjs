// Repository weight guard: one committed 200 MB render makes every clone painful, and
// nobody notices until the damage is in history. This runs in CI on every push and fails
// before that happens.
//
//   node tools/check_repo_weight.mjs           report + fail on a single file over 40 MB
//   node tools/check_repo_weight.mjs --strict  also fail if the tracked tree exceeds 2 GB
//
// The thresholds are the contract. Lower them as the repository gets slimmer — never
// raise them to make a build pass.

import { execFileSync } from 'node:child_process';

const SINGLE_FILE_LIMIT = 40 * 1024 * 1024;
const TREE_LIMIT = 2048 * 1024 * 1024;
const strict = process.argv.includes('--strict');

const files = execFileSync('git', ['ls-tree', '-r', '-l', 'HEAD'], { encoding: 'utf8' })
  .trim()
  .split('\n')
  .map(line => {
    const [meta, path] = line.split('\t');
    const size = Number(meta.split(/\s+/)[3]);
    return { path, size: Number.isFinite(size) ? size : 0 };
  })
  .filter(file => file.size > 0);

const total = files.reduce((sum, file) => sum + file.size, 0);
const megabytes = bytes => `${(bytes / 1048576).toFixed(1)} MB`;

console.log(`tracked files: ${files.length}`);
console.log(`tracked tree:  ${megabytes(total)}`);
console.log('');
console.log('largest:');
for (const file of [...files].sort((a, b) => b.size - a.size).slice(0, 10)) {
  console.log(`  ${megabytes(file.size).padStart(9)}  ${file.path}`);
}

const tooBig = files.filter(file => file.size > SINGLE_FILE_LIMIT);
const failures = [];
if (tooBig.length) {
  failures.push(`${tooBig.length} file(s) over ${megabytes(SINGLE_FILE_LIMIT)}: ${tooBig.slice(0, 5).map(file => file.path).join(', ')}`);
  console.log('');
  console.log('A file this size belongs in a Release, not in git: see docs/REPO_WEIGHT.md.');
}
if (strict && total > TREE_LIMIT) {
  failures.push(`tracked tree is ${megabytes(total)}, over the ${megabytes(TREE_LIMIT)} budget`);
}

if (failures.length) {
  console.log('');
  for (const failure of failures) console.log(`FAIL ${failure}`);
  process.exit(1);
}
console.log('');
console.log('ok: every tracked file is under the single-file budget');
