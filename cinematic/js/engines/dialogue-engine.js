export function presentDialogue(scene, elements) {
  const line = scene?.dialogue;
  elements.dialogue.hidden = !line;
  if (!line) { elements.dialogueSpeaker.textContent = ''; elements.dialogueText.textContent = ''; return; }
  elements.dialogueSpeaker.textContent = line.speaker;
  elements.dialogueText.textContent = line.text;
}
