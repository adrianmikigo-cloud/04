import { applyChoice } from './choice-engine.js';
import { getScene, getMission } from './scene-engine.js';
import { snapshotState } from './state-engine.js';
import { saveState } from './save-engine.js';

export class StoryEngine {
  constructor(world, state, onChange = () => {}) { this.world = world; this.state = state; this.onChange = onChange; }
  currentMission() { return getMission(this.world, this.state); }
  currentScene() { return getScene(this.world, this.state); }
  persist() { const ok = saveState(this.state); this.onChange(this.state, ok); }
  start() { this.state.missionId = this.world.startMission; this.state.sceneIndex = 0; this.persist(); }
  advance() {
    const scene = this.currentScene(); if (!scene || scene.choices?.length) return false;
    const nextId = scene.next; if (!nextId) return false;
    const nextIndex = this.currentMission().scenes.findIndex(item => item.id === nextId); if (nextIndex < 0) return false;
    this.state.history.push(snapshotState(this.state)); this.state.sceneIndex = nextIndex; this.persist(); return true;
  }
  choose(choice) {
    const missionId = this.state.missionId;
    this.state = applyChoice(this.state, choice, missionId);
    if (choice.nextMission && choice.nextMission !== missionId && !this.state.completedMissions.includes(missionId)) this.state.completedMissions.push(missionId);
    this.persist(); return true;
  }
  inspect() {
    const scene = this.currentScene(), clue = scene?.inspect; if (!clue) return null;
    this.state.history.push(snapshotState(this.state));
    this.state.flags[clue.flag] = true;
    if (!this.state.clues.includes(clue.clue)) this.state.clues.push(clue.clue);
    if (clue.item && !this.state.inventory.includes(clue.item)) this.state.inventory.push(clue.item);
    this.persist(); return clue;
  }
  back() {
    if (!this.state.history.length) return false;
    const history = [...this.state.history], prior = history.pop(); this.state = { ...prior, history }; this.persist(); return true;
  }
  jumpToMission(id) {
    if (!this.state.unlockedMissions.includes(id) || !this.world.missions[id]) return false;
    this.state.history.push(snapshotState(this.state)); this.state.missionId = id; this.state.sceneIndex = 0; this.persist(); return true;
  }
  restart() { this.state = { ...this.state, missionId: this.world.startMission, sceneIndex: 0, completedMissions: [], unlockedMissions: [this.world.startMission], flags: {}, choices: [], inventory: [], clues: [], relationships: { zosia:0,kuba:0,antek:0,nina:0,mila:0,halina:0 }, missionProgress: {}, history: [] }; this.persist(); }
  updatePreference(key, value) { this.state.preferences[key] = value; this.persist(); }
}
