// Narration — who reads the story, and in which voice.
//
// Until now a mission carried one recording (`book02/audio/game-*.mp3`) for several
// scenes, so the same voice described the tram stop and the confession. This engine adds a
// per-scene source: a short clip for each scene's own text, recorded with a chosen voice.
//
// Two honest states, no third:
//   • a scene has a clip → the lektor reads exactly that scene,
//   • a scene has no clip → the mission recording plays, and the code says so
//     (`reason: 'fallback'`), so nothing pretends a missing line was voiced.
//
// The preference has three values, and 'off' really means off: no clip, no mission audio,
// no clever autoplay.

export const NARRATION_VOICE = {
  id: 'voice-11',
  label: 'lektor AI · voice-11',
  recorded: '2026-12-09',
  note: 'Wybrany w przesłuchaniu, zarejestrowany w sesji roboczej; identyfikator głosu nie przenosi się między sesjami. Obsada żyje w cinematic/voice/cast.json.',
};

// The cast lives in cinematic/voice/cast.json and the line sheet is generated from data.js by
// `node tools/voice-cast.mjs script narrator` — this map stays the runtime view, kept short.
//
// Scene id → clip. Only scenes that actually have a file are listed; the test compares
// this map with the disk in both directions, so a missing file fails the build instead of
// silently degrading in production.
export const SCENE_NARRATION = {
  'intro-1': 'scene-01-intro-1.mp3',
  'intro-2': 'scene-02-intro-2.mp3',
  'intro-choice': 'scene-03-intro-choice.mp3',
  'archive-1': 'scene-04-archive-1.mp3',
  'archive-2': 'scene-05-archive-2.mp3',
  'depot-1': 'scene-06-depot-1.mp3',
  'depot-2': 'scene-07-depot-2.mp3',
  'depot-choice': 'scene-08-depot-choice.mp3',
  'cipher-1': 'scene-09-cipher-1.mp3',
  'cipher-choice': 'scene-10-cipher-choice.mp3',
};

export const NARRATION_PREFERENCES = ['ai', 'mission', 'off'];

export const NARRATION_LABEL = {
  ai: 'Lektor AI · scena po scenie',
  mission: 'Nagranie misji',
  off: 'Bez narracji',
};

export const NARRATION_HINT = {
  ai: 'Osobny klip do tekstu każdej sceny; gdy klipu nie ma, gra nagranie misji.',
  mission: 'Jedno nagranie na misję — tak działało przed lektorem AI.',
  off: 'Cisza. Napisy i tekst na ekranie zostają.',
};

export function narrationFile(sceneId) {
  return Object.prototype.hasOwnProperty.call(SCENE_NARRATION, sceneId) ? SCENE_NARRATION[sceneId] : null;
}

export function normalisePreference(value) {
  return NARRATION_PREFERENCES.includes(value) ? value : 'ai';
}

// How much of a season is voiced — used by the settings note and by the tests.
export function narrationCoverage(sceneIds = []) {
  const covered = sceneIds.filter(id => Boolean(narrationFile(id)));
  const missing = sceneIds.filter(id => !narrationFile(id));
  return { covered, missing, total: sceneIds.length, complete: missing.length === 0 };
}

// The single decision the player's preference leads to.
//   { kind: 'scene' | 'mission' | 'silent', file, reason }
export function resolveNarration({ preference = 'ai', sceneId = '', missionAudio = '' } = {}) {
  const mode = normalisePreference(preference);
  if (mode === 'off') return { kind: 'silent', file: '', reason: 'preference-off' };
  if (mode === 'mission') {
    return missionAudio
      ? { kind: 'mission', file: missionAudio, reason: 'preference-mission' }
      : { kind: 'silent', file: '', reason: 'no-mission-audio' };
  }
  const file = narrationFile(sceneId);
  if (file) return { kind: 'scene', file, reason: 'scene-clip' };
  return missionAudio
    ? { kind: 'mission', file: missionAudio, reason: 'fallback' }
    : { kind: 'silent', file: '', reason: 'no-audio' };
}

export function describeSource(source) {
  if (source.kind === 'scene') return 'lektor: ta scena';
  if (source.kind === 'mission') return source.reason === 'fallback' ? 'lektor: nagranie misji (bez klipu sceny)' : 'lektor: nagranie misji';
  return 'lektor wyłączony';
}
