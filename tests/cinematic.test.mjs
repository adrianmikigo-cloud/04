import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { world, layouts, palettes, validateWorld } from '../cinematic/js/data.js';
import { createInitialState } from '../cinematic/js/engines/state-engine.js';
import { StoryEngine } from '../cinematic/js/engines/story-engine.js';
import { getMissionStatus, getObjectives } from '../cinematic/js/engines/mission-engine.js';
import { migrateSave, loadState, saveState, clearSave } from '../cinematic/js/engines/save-engine.js';
import { SAVE_KEY } from '../cinematic/js/engines/state-engine.js';

test('mission and scene graph is internally valid', () => assert.deepEqual(validateWorld(), []));
test('all referenced scene, portrait, and audio assets exist', () => {
  const checkImage = image => assert.ok(fs.existsSync(path.join('assets/img-webp', image)), `missing image ${image}`);
  const checkAudio = audio => assert.ok(fs.existsSync(path.join('book02/audio', audio)), `missing audio ${audio}`);
  for (const character of Object.values(world.characters)) checkImage(character.image);
  for (const mission of Object.values(world.missions)) {
    if (mission.audio) checkAudio(mission.audio);
    for (const scene of mission.scenes) { checkImage(scene.image); if(scene.video) assert.ok(fs.existsSync(path.join('assets/media/acts',scene.video)), `missing video ${scene.video}`); }
  }
});
test('all eight layout and palette presets are available', () => {
  assert.equal(Object.keys(layouts).length, 8);
  assert.equal(Object.keys(palettes).length, 8);
  assert.ok(layouts.cinema && palettes.nocturne);
});
test('branch choice changes route, relationship, inventory, and unlocks next mission', () => {
  const engine = new StoryEngine(world, createInitialState());
  engine.advance(); engine.advance();
  engine.choose(world.missions.prologue.scenes[2].choices[0]);
  assert.equal(engine.state.flags.route, 'archive');
  assert.equal(engine.state.relationships.halina, 1);
  assert.ok(engine.state.inventory.includes('Mosiężny żeton'));
  assert.equal(getMissionStatus('archive', world, engine.state), 'available');
  assert.equal(getMissionStatus('depot', world, engine.state), 'locked');
  assert.ok(engine.state.completedMissions.includes('prologue'));
});
test('archive evidence and the incorrect cipher still unlock the ending', () => {
  const engine = new StoryEngine(world, createInitialState());
  engine.state.flags.route = 'archive'; engine.state.unlockedMissions.push('archive');
  engine.jumpToMission('archive'); engine.advance();
  engine.choose(world.missions.archive.scenes[1].choices[1]);
  assert.equal(engine.state.flags.archive_evidence, 'map');
  engine.advance();
  engine.choose(world.missions.cipher.scenes[1].choices[1]);
  assert.equal(engine.state.flags.cipher_solved, false);
  assert.equal(getMissionStatus('dawn', world, engine.state), 'available');
  assert.equal(getObjectives(world.missions.cipher, engine.state).find(item=>item.id==='cipher-solve').done, true);
});
test('save is versioned, reloadable, and migrates the previous game key', () => {
  const memory = new Map();
  globalThis.localStorage = { getItem:key=>memory.get(key)||null, setItem:(key,value)=>memory.set(key,value), removeItem:key=>memory.delete(key) };
  try {
    const state=createInitialState(); state.flags.route='depot'; assert.equal(saveState(state),true); assert.equal(loadState().flags.route,'depot');
    memory.delete(SAVE_KEY); memory.set('wf-book02-story-game-v1',JSON.stringify({node:'archive',inventory:['Stara fotografia']}));
    assert.equal(loadState().missionId,'archive'); assert.ok(loadState().inventory.includes('Stara fotografia'));
    clearSave(); assert.equal(memory.has(SAVE_KEY),false);
  } finally { delete globalThis.localStorage; }
});
test('rewind restores the pre-choice state and save migration recognizes legacy game progress', () => {
  const engine = new StoryEngine(world, createInitialState());
  engine.advance(); engine.advance(); engine.choose(world.missions.prologue.scenes[2].choices[1]);
  assert.equal(engine.state.missionId, 'depot'); assert.equal(engine.back(), true);
  assert.equal(engine.state.missionId, 'prologue'); assert.equal(engine.state.flags.route, undefined);
  const migrated = migrateSave({ node:'archive', inventory:['Stara fotografia'], history:[], trust:2 });
  assert.equal(migrated.missionId, 'archive'); assert.ok(migrated.inventory.includes('Stara fotografia'));
});
