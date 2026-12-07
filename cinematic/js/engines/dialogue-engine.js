import { matchesRelationshipConditions } from './relationship-engine.js?v=2';
function matches(when, state) {
  for (const [key, value] of Object.entries(when?.flags || {})) if (state.flags[key] !== value) return false;
  if(!matchesRelationshipConditions(when?.relationships,state))return false;
  return true;
}
export function resolveDialogue(scene,state) {
  const line=scene?.dialogue;
  if(!line)return null;
  const variant=(line.variants||[]).find(item=>matches(item.when,state));
  return variant ? { ...line, ...variant, variants:undefined } : line;
}
export function presentDialogue(scene, elements, state) {
  const line=resolveDialogue(scene,state);
  elements.dialogue.hidden=!line;
  if(!line){elements.dialogueSpeaker.textContent='';elements.dialogueText.textContent='';return;}
  elements.dialogueSpeaker.textContent=line.speaker;
  elements.dialogueText.textContent=line.text;
}
