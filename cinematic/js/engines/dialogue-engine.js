function matches(when, state) {
  for (const [key, value] of Object.entries(when?.flags || {})) if (state.flags[key] !== value) return false;
  for (const [id, bound] of Object.entries(when?.relationships || {})) {
    const current=state.relationships[id]||0;
    if(bound.min!==undefined&&current<bound.min)return false;
    if(bound.max!==undefined&&current>bound.max)return false;
    if(bound.equals!==undefined&&current!==bound.equals)return false;
  }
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
