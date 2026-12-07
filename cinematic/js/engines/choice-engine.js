import { snapshotState } from './state-engine.js?v=2';
export function applyChoice(state, choice, currentMission) {
  const next = structuredClone(state);
  next.history.push(snapshotState(state));
  next.choices.push({ missionId: state.missionId, sceneIndex: state.sceneIndex, choiceId: choice.id, at: new Date().toISOString() });
  for (const [key, value] of Object.entries(choice.set || {})) next.flags[key] = value;
  for (const [key, amount] of Object.entries(choice.relationships || {})) next.relationships[key] = (next.relationships[key] || 0) + amount;
  if (choice.item && !next.inventory.includes(choice.item)) next.inventory.push(choice.item);
  if (choice.missionComplete && !next.completedMissions.includes(state.missionId)) next.completedMissions.push(state.missionId);
  if (choice.nextMission && !next.unlockedMissions.includes(choice.nextMission)) next.unlockedMissions.push(choice.nextMission);
  if (choice.end) { if (!next.completedMissions.includes(currentMission)) next.completedMissions.push(currentMission); next.flags.story_complete = true; }
  if (choice.nextMission && choice.nextMission !== state.missionId) { next.missionId = choice.nextMission; next.sceneIndex = 0; }
  else if (choice.nextSceneIndex !== undefined) next.sceneIndex = choice.nextSceneIndex;
  return next;
}
export function canChoose(choice, state, world) {
  return !choice.requires || choice.requires.every(requirement => requirement.flag ? Boolean(state.flags[requirement.flag]) : requirement.item ? state.inventory.includes(requirement.item) : world.missions[requirement.mission] && state.completedMissions.includes(requirement.mission));
}
