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
import { canDeduce, getFoundEvidence } from '../cinematic/js/engines/evidence-engine.js';
import { resolveDialogue } from '../cinematic/js/engines/dialogue-engine.js';
import { canChoose } from '../cinematic/js/engines/choice-engine.js';
import { AudioEngine } from '../cinematic/js/engines/audio-engine.js';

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
test('narration playback starts, resumes without rewinding, and can be toggled off', async () => {
  const audio={paused:true,currentTime:0,src:'',playCount:0,play(){this.paused=false;this.playCount++;return Promise.resolve();},pause(){this.paused=true;},removeAttribute(){this.src='';},load(){}};
  const engine=new AudioEngine(audio);
  assert.equal(await engine.play('game-intro.mp3'),true);
  assert.equal(engine.enabled,true);
  audio.currentTime=18;
  await engine.play('game-intro.mp3');
  assert.equal(audio.currentTime,18);
  assert.equal(await engine.toggle('game-intro.mp3'),false);
  assert.equal(audio.paused,true);
  assert.equal(await engine.toggle('game-intro.mp3'),true);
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
  engine.choose(world.missions.cipher.scenes[1].choices.find(choice=>choice.id==='code-342'));
  assert.equal(engine.state.flags.cipher_solved, false);
  assert.equal(getMissionStatus('dawn', world, engine.state), 'available');
  assert.equal(getObjectives(world.missions.cipher, engine.state).find(item=>item.id==='cipher-solve').done, true);
});
test('evidence deductions connect only valid discovered pairs and create persistent consequences', () => {
  const engine=new StoryEngine(world,createInitialState());
  engine.state.flags.found_stop=true;engine.state.flags.found_map_line=true;
  assert.equal(getFoundEvidence(world,engine.state).length,2);
  assert.equal(canDeduce(world.deductions[0],['found_map_line','found_stop'],engine.state),true);
  assert.equal(canDeduce(world.deductions[0],['found_stop'],engine.state),false);
  assert.equal(engine.deduce('route-memory',['found_map_line','found_stop']).flag,'deduction_route');
  assert.ok(engine.state.clues.some(clue=>clue.includes('Ślepa 4')));
  assert.equal(engine.state.relationships.zosia,1);
  assert.ok(engine.state.inventory.includes('Połączona mapa Ślepej 4'));
});
test('dialogue reacts to deductions and a solved board unlocks the evidence-based cipher choice', () => {
  const state=createInitialState(),archiveScene=world.missions.archive.scenes[0];
  assert.match(resolveDialogue(archiveScene,state).text,/1988/);
  state.flags.deduction_route=true;
  assert.match(resolveDialogue(archiveScene,state).text,/Połączyliście bilet/);
  const special=world.missions.cipher.scenes[1].choices.find(choice=>choice.id==='code-324-deduced');
  assert.equal(canChoose(special,state,world),false);state.flags.deduction_timing=true;
  assert.equal(canChoose(special,state,world),true);
});
test('side objectives track relationship thresholds and evidence choices', () => {
  const state=createInitialState();state.missionId='archive';state.relationships.halina=1;state.flags.archive_evidence='map';
  const archive=world.missions.archive;
  assert.equal(getObjectives(archive,state).find(item=>item.id==='archive-trust').done,false);
  state.relationships.halina=2;
  assert.equal(getObjectives(archive,state).find(item=>item.id==='archive-trust').done,true);
  assert.equal(getObjectives(archive,state).find(item=>item.id==='archive-copy').done,true);
});
test('relationship side objectives unlock alternate finales that record real outcomes', () => {
  const state=createInitialState();state.missionId='dawn';state.sceneIndex=1;state.flags={route:'archive',archive_evidence:'map',future_date:true};state.relationships.halina=1;
  const engine=new StoryEngine(world,state),choices=world.missions.dawn.scenes[1].choices;
  const archiveChoice=choices.find(choice=>choice.id==='archive-record');
  assert.equal(canChoose(archiveChoice,engine.state,world),false);
  engine.state.relationships.halina=2;
  assert.equal(canChoose(archiveChoice,engine.state,world),true);
  assert.equal(engine.choose(archiveChoice),true);
  assert.equal(engine.state.flags.final_choice,'archive-record');
  assert.ok(engine.state.completedMissions.includes('dawn'));
  assert.ok(engine.state.inventory.includes('Ujawniony rejestr'));

  const depotState=createInitialState();depotState.missionId='dawn';depotState.sceneIndex=1;depotState.flags={route:'depot',token_on_tracks:true};depotState.relationships.kuba=2;
  const depotEngine=new StoryEngine(world,depotState),workshop=choices.find(choice=>choice.id==='workshop-ledger');
  assert.equal(canChoose(workshop,depotEngine.state,world),true);
  depotEngine.choose(workshop);assert.equal(depotEngine.state.flags.final_choice,'workshop-ledger');
  assert.ok(depotEngine.state.inventory.includes('Księga warsztatowa'));
});
test('final dialogue reacts to the relationship earned through optional tasks', () => {
  const scene=world.missions.dawn.scenes[1],state=createInitialState();
  state.flags={route:'archive',archive_evidence:'map',future_date:true};state.relationships.halina=2;
  assert.match(resolveDialogue(scene,state).text,/oryginalny rejestr/);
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

test('project identity: FIVE VOICES, stable URL, registered in PROJECTS.md', () => {
  const html = fs.readFileSync('cinematic/index.html', 'utf8');
  assert.match(html, /<title>FIVE VOICES — Ulica Pięciu Głosów/, 'title must lead with the brand');
  assert.match(html, /FIVE VOICES/, 'brand mark missing');
  assert.doesNotMatch(html, /Cinematic Story/, 'old working title left behind');
  assert.match(html, /<h1[^>]*>Ulica<br><em>Pięci(u|u) Głosów<\/em>/, 'work title must stay the h1');

  const registry = fs.readFileSync('PROJECTS.md', 'utf8');
  assert.match(registry, /\|\s*\*\*FIVE VOICES\*\*\s*\|\s*\*Ulica Pięciu Głosów\*\s*\|\s*`cinematic\/`/, 'FIVE VOICES missing from the project registry');
  const folders = [...registry.matchAll(/\|\s*`([a-z0-9_-]+)\/`\s*\|/g)].map(m => m[1]);
  for (const folder of folders) assert.ok(fs.existsSync(folder), `registry points at a missing folder: ${folder}`);
});
