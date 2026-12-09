#!/usr/bin/env node
// Generator ostatecznej wersji głosu — jedno narzędzie, które mówi:
//   * kto kogo gra (cinematic/voice/cast.json),
//   * dokładnie jakie linie ten aktor ma do przeczytania (zawsze z js/data.js),
//   * czego jeszcze brakuje na dysku.
//
//   node tools/voice-cast.mjs status
//   node tools/voice-cast.mjs script narrator
//   node tools/voice-cast.mjs script zosia --actor voice-11
//   node tools/voice-cast.mjs verify
//
// `script` pisze gotowy do nagrania tekst: numer, klucz sceny, docelowa nazwa pliku i zdanie
// do przeczytania. Ten sam plik jest wejściem dla syntezy i dla człowieka przy mikrofonie.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const CAST_PATH = path.join(ROOT, 'cinematic/voice/cast.json');
const SCRIPT_DIR = path.join(ROOT, 'cinematic/voice/scripts');

const cast = JSON.parse(fs.readFileSync(CAST_PATH, 'utf8'));
const { world } = await import(path.join(ROOT, 'cinematic/js/data.js'));

const scenes = Object.values(world.missions).flatMap(mission => mission.scenes);
const actorById = new Map(cast.actors.map(actor => [actor.id, actor]));
const roleById = new Map(cast.roles.map(role => [role.id, role]));

/**
 * Co ta rola ma do przeczytania. Narrator czyta tekst scen, postać — swoje kwestie
 * razem z wariantami warunkowymi (każdy wariant to osobne nagranie, bo w grze
 * rozbrzmiewa tylko jeden z nich).
 */
export function linesFor(role) {
  if (role.kind === 'scene-text') {
    const files = cast.productions?.[role.id]?.files || {};
    return scenes.map((scene, index) => ({
      key: scene.id,
      index: index + 1,
      where: `${scene.kicker || ''} ${scene.title}`.trim(),
      text: scene.text,
      file: files[scene.id] || null,
    }));
  }
  if (role.kind === 'dialogue') {
    const files = cast.productions?.[role.id]?.files || {};
    const lines = [];
    for (const scene of scenes) {
      const dialogue = scene.dialogue;
      if (!dialogue) continue;
      // A variant may belong to a different character than the base line (Halina and Kuba
      // speak inside Zosia's dawn scenes), so the speaker is resolved per variant.
      if (dialogue.speaker === role.speaker) {
        lines.push({ key: scene.id, where: scene.title, text: dialogue.text, file: files[scene.id] || null });
      }
      (dialogue.variants || []).forEach((variant, i) => {
        if ((variant.speaker || dialogue.speaker) !== role.speaker) return;
        const key = `${scene.id}#v${i + 1}`;
        lines.push({ key, where: `${scene.title} (wariant)`, text: variant.text, file: files[key] || null });
      });
    }
    return lines;
  }
  return [];
}

const fileExists = (dir, name) => Boolean(name) && fs.existsSync(path.join(ROOT, dir, name));

export function stateOf(role) {
  const lines = linesFor(role);
  const dir = cast.productions?.[role.id]?.dir || null;
  const ready = lines.filter(line => line.file && fileExists(dir, line.file));
  const missing = lines.filter(line => !line.file || !fileExists(dir, line.file));
  return { lines, ready, missing, dir };
}

const pad = (value, width) => String(value).padEnd(width);

function status() {
  console.log('OBSADA');
  console.log('');
  for (const role of cast.roles) {
    const { lines, ready, missing, dir } = stateOf(role);
    const actor = role.assigned ? actorById.get(role.assigned) : null;
    const who = actor ? `${actor.id} · ${actor.register}` : '— nieobsadzona —';
    const counts = dir ? `${ready.length}/${lines.length} nagrane` : `${lines.length} linii do nagrania`;
    console.log(`  ${pad(role.name, 10)} ${pad(who, 38)} ${counts}`);
    if (missing.length && dir) {
      console.log(`             brakuje: ${missing.map(line => line.key).join(', ')}`);
    }
  }
  console.log('');
  console.log(`Aktorzy w puli: ${cast.actors.length}. Próbki: cinematic/voice/auditions/.`);
}

function script(roleId, actorId) {
  const role = roleById.get(roleId);
  if (!role) {
    console.error(`Nie ma roli „${roleId}". Dostępne: ${cast.roles.map(r => r.id).join(', ')}`);
    process.exit(2);
  }
  const actor = actorById.get(actorId || role.assigned || '');
  if (!actor) {
    console.error(`Nie ma aktora „${actorId || role.assigned || '?'}" w cast.json.`);
    process.exit(2);
  }
  const { lines, ready, missing, dir } = stateOf(role);
  const header = [
    `# ${role.name} — ${actor.label} (${actor.id})`,
    `# ${actor.register}. ${lines.length} linii, ${ready.length} gotowych, ${missing.length} do nagrania.`,
    `# Tekst pochodzi z cinematic/js/data.js — nie edytuj tego pliku ręcznie, wygeneruj ponownie:`,
    `#   node tools/voice-cast.mjs script ${role.id}${actorId ? ` --actor ${actorId}` : ''}`,
    '',
  ].join('\n');
  const body = lines.map(line => [
    `== ${String(line.index).padStart(2, '0')} ${line.key}${line.file ? ` -> ${dir}/${line.file}` : ''}`,
    line.text,
    '',
  ].join('\n')).join('\n');
  fs.mkdirSync(SCRIPT_DIR, { recursive: true });
  const target = path.join(SCRIPT_DIR, `${role.id}-${actor.id}.txt`);
  fs.writeFileSync(target, header + body, 'utf8');
  console.log(`${path.relative(ROOT, target)} — ${lines.length} linii (${ready.length} gotowych, ${missing.length} do nagrania)`);
}

function verify() {
  const problems = [];
  const seen = new Set();
  for (const actor of cast.actors) {
    if (seen.has(actor.id)) problems.push(`aktor ${actor.id} powtarza się`);
    seen.add(actor.id);
    for (const file of [actor.sample, ...(actor.takes || [])]) {
      if (!file) { problems.push(`aktor ${actor.id} nie ma próbki`); continue; }
      const candidate = file.includes('/') ? path.join(ROOT, file) : path.join(ROOT, 'cinematic/voice/auditions', file);
      if (!fs.existsSync(candidate)) problems.push(`brak próbki ${file} (${actor.id})`);
    }
  }
  for (const role of cast.roles) {
    if (role.assigned && !actorById.has(role.assigned)) problems.push(`rola ${role.id} gra aktora spoza puli: ${role.assigned}`);
    for (const id of role.shortlist || []) {
      if (!actorById.has(id)) problems.push(`rola ${role.id} typuje nieznanego aktora: ${id}`);
    }
    if (role.kind === 'dialogue' && !role.speaker) problems.push(`rola ${role.id} nie ma speakera`);
    if (role.wired && !cast.productions?.[role.id]) problems.push(`rola ${role.id} jest wpięta w grę, ale nie ma produkcji`);
  }
  // dokładnie jedna rola na jednego speakera i jedno wpięcie w grę
  const speakers = new Set();
  for (const role of cast.roles.filter(r => r.kind === 'dialogue')) {
    if (speakers.has(role.speaker)) problems.push(`dwóch aktorów czyta speakera ${role.speaker}`);
    speakers.add(role.speaker);
  }
  // mapa produkcji: bez duplikatów i bez plików spoza katalogu
  for (const [roleId, production] of Object.entries(cast.productions || {})) {
    const names = Object.values(production.files || {});
    const dupes = names.filter((name, i) => names.indexOf(name) !== i);
    if (dupes.length) problems.push(`rola ${roleId} pisze dwa razy do ${dupes[0]}`);
    const role = roleById.get(roleId);
    const validKeys = new Set(linesFor(role || { kind: 'scene-text' }).map(line => line.key));
    for (const key of Object.keys(production.files || {})) {
      if (!validKeys.has(key)) problems.push(`produkcja ${roleId} mapuje nieistniejącą linię ${key}`);
    }
  }
  // żadna próbka na dysku nie może wisieć bez właściciela
  const known = new Set(cast.actors.flatMap(actor => [actor.sample, ...(actor.takes || [])])
    .filter(Boolean)
    .filter(file => !file.includes('/')));
  const onDisk = fs.readdirSync(path.join(ROOT, 'cinematic/voice/auditions')).filter(name => /\.(mp3|wav)$/.test(name));
  for (const name of onDisk) {
    if (!known.has(name)) problems.push(`próbka ${name} nie należy do żadnego aktora`);
  }
  if (problems.length) {
    console.log(`verify: ${problems.length} problemów`);
    for (const problem of problems) console.log(` - ${problem}`);
    process.exit(1);
  }
  const lines = cast.roles.reduce((sum, role) => sum + linesFor(role).length, 0);
  console.log(`verify: ok — ${cast.actors.length} aktorów, ${cast.roles.length} ról, ${lines} linii, ${onDisk.length} próbek`);
}

const [command, ...rest] = process.argv.slice(2);
const actorFlag = rest.indexOf('--actor');
if (command === 'status') status();
else if (command === 'script') script(rest[0], actorFlag >= 0 ? rest[actorFlag + 1] : undefined);
else if (command === 'verify') verify();
else {
  console.log('Użycie: node tools/voice-cast.mjs <status|script <rola> [--actor id]|verify>');
  process.exit(command ? 2 : 0);
}
