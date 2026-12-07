import { world, layouts, palettes, media, validateWorld } from './data.js?v=2';
import { createInitialState, objectiveProgress } from './engines/state-engine.js?v=2';
import { loadState, clearSave } from './engines/save-engine.js?v=2';
import { StoryEngine } from './engines/story-engine.js?v=2';
import { SliderEngine } from './engines/slider-engine.js?v=3';
import { AudioEngine } from './engines/audio-engine.js?v=3';
import { presentDialogue } from './engines/dialogue-engine.js?v=2';
import { getMissionStatus, isMissionUnlocked } from './engines/mission-engine.js?v=2';
import { getMission, getScene, resolveConditionalText } from './engines/scene-engine.js?v=2';
import { canChoose } from './engines/choice-engine.js?v=2';
import { getFoundEvidence, canDeduce } from './engines/evidence-engine.js?v=2';
import { relationshipTier, meetsRelationship } from './engines/relationship-engine.js?v=2';

const $ = id => document.getElementById(id);
const el = Object.fromEntries(['introScreen','storyScreen','introImage','startButton','continueButton','missionLabel','sceneCounter','chapterNumber','chapterName','sceneCaption','captionKicker','captionText','narrative','sceneLocation','storyProgressLabel','sceneTitle','storyText','dialogue','dialogueSpeaker','dialogueText','choiceList','endingActions','endingSummary','endingDetails','replayButton','continueButtonStory','continueLabel','progressFill','previousButton','nextButton','inspectButton','clueNotice','missionDrawer','settingsDrawer','drawerBackdrop','journalTab','evidenceTab','evidenceCount','missionJournal','evidenceBoard','boardClues','boardInstruction','boardConnection','connectionFirst','connectionSecond','deductionOptions','deductionFeedback','missionDescription','missionLocation','missionCast','objectiveList','clueList','inventoryList','relationshipList','missionMap','saveStatus','layoutSelect','paletteSelect','motionToggle','autoSetting','autoSpeed','audioButton','captionsButton','autoButton','pauseButton','pauseOverlay','resumeButton','fullscreenButton','openMission','openSettings','restartButton','narrationAudio','toast','sceneImageA','sceneImageB','sceneVideo'].map(id => [id, $(id)]));

const initial = loadState() || createInitialState();
const hasSavedRun = Boolean(loadState());
let engine;
let paused = false;
let narrationAuto = false;
let activeDrawer = null;
let toastTimer = 0;
let selectedEvidence = [];
const audioEngine = new AudioEngine(el.narrationAudio);
const slider = new SliderEngine({ images:[el.sceneImageA,el.sceneImageB], video:el.sceneVideo, sceneCounter:el.sceneCounter, progressFill:el.progressFill, storyProgressLabel:el.storyProgressLabel, sceneCaption:el.sceneCaption, narrative:el.narrative, status:el.clueNotice }, () => advance());

function announce(message) { el.toast.textContent = message; el.toast.classList.add('is-visible'); clearTimeout(toastTimer); toastTimer = setTimeout(() => el.toast.classList.remove('is-visible'), 2600); }
function saveChanged(state, ok) { el.saveStatus.textContent = ok ? 'Zapisano automatycznie' : 'Zapis lokalny niedostępny'; el.continueButton.hidden = !ok || state.missionId === 'prologue' && state.sceneIndex === 0 && !state.choices.length; }
engine = new StoryEngine(world, initial, saveChanged);
const mediaURL = image => media.image(image);

function setTheme() {
  document.documentElement.dataset.layout = engine.state.preferences.layout;
  document.documentElement.dataset.palette = engine.state.preferences.palette;
  document.documentElement.classList.toggle('reduced-motion', Boolean(engine.state.preferences.reducedMotion));
  el.captionsButton.setAttribute('aria-pressed', String(engine.state.preferences.captions));
  el.autoButton.setAttribute('aria-pressed', String(engine.state.preferences.autoPlay));
  el.motionToggle.checked = Boolean(engine.state.preferences.reducedMotion);
  el.autoSetting.checked = Boolean(engine.state.preferences.autoPlay);
  el.autoSpeed.value = String(engine.state.preferences.autoSpeed);
  el.captionText.closest('.scene-caption').hidden = !engine.state.preferences.captions;
  el.storyText.hidden = !engine.state.preferences.captions;
}
function renderMissionDrawer() {
  const mission = getMission(world, engine.state); if (!mission) return;
  el.missionDescription.textContent = mission.description;
  el.missionLocation.textContent = mission.location;
  el.missionCast.replaceChildren(...mission.cast.map(id => { const person=world.characters[id], chip=document.createElement('span'), image=document.createElement('img'), name=document.createElement('span'); chip.className='cast-chip'; image.src=mediaURL(person.image); image.alt=''; image.loading='lazy'; name.textContent=person.name||id; chip.append(image,name); return chip; }));
  el.objectiveList.replaceChildren(...objectiveProgress(mission, engine.state).map(objective => {
    const li = document.createElement('li'); li.className = objective.done ? 'is-done' : ''; li.innerHTML = `<span class="objective-mark" aria-hidden="true">${objective.done ? '✓' : '·'}</span><span>${objective.text}${objective.optional ? '<small>opcjonalne</small>' : ''}</span>`; return li;
  }));
  el.clueList.replaceChildren(...(engine.state.clues.length ? engine.state.clues.map(text => { const span = document.createElement('span'); span.className='data-pill'; span.textContent=text; return span; }) : [emptyLabel('Brak odkrytych wskazówek')]));
  el.inventoryList.replaceChildren(...(engine.state.inventory.length ? engine.state.inventory.map(text => { const span = document.createElement('span'); span.className='data-pill item-pill'; span.textContent=text; return span; }) : [emptyLabel('Ekwipunek jest pusty')]));
  el.relationshipList.replaceChildren(...Object.entries(engine.state.relationships).filter(([,value])=>value!==0).map(([id,value]) => { const tier=relationshipTier(value),row=document.createElement('div'); row.className='relationship-row'; row.innerHTML=`<span>${world.characters[id]?.name || id}</span><span class="relationship-meter" aria-label="${tier.label}: ${value>0?'+':''}${value}">${'◆'.repeat(Math.min(Math.abs(value),4))}<small>${tier.label} · ${value>0?'+':''}${value}</small></span>`; return row; }));
  el.missionMap.replaceChildren(...world.missionOrder.map((id,index) => {
    const item=world.missions[id], status=getMissionStatus(id,world,engine.state), button=document.createElement('button'); button.type='button'; button.className=`map-mission ${status}${id===engine.state.missionId?' current':''}`; button.disabled=!isMissionUnlocked(id,world,engine.state); button.setAttribute('aria-label',`${item.title}, ${status==='completed'?'ukończona':status==='locked'?'zablokowana':id===engine.state.missionId?'aktualna':'dostępna'}`); button.innerHTML=`<span class="map-node">${status==='completed'?'✓':String(index+1).padStart(2,'0')}</span><span class="map-place"><b>${item.title}</b><small>${item.location}</small></span><b class="map-state">${status==='locked'?'⌑':id===engine.state.missionId?'●':'↗'}</b>`; button.onclick=()=>{ if(engine.jumpToMission(id)){closeDrawer();render();announce(`Wznowiono: ${item.title}`);} }; return button;
  }));
  renderEvidenceBoard();
}
function renderEvidenceBoard() {
  const found=getFoundEvidence(world,engine.state); el.evidenceCount.textContent=String(found.length);
  el.boardClues.replaceChildren(...(found.length?found.map(item=>{
    const button=document.createElement('button'); button.type='button'; button.className=`evidence-card${selectedEvidence.includes(item.flag)?' is-selected':''}`; button.setAttribute('aria-pressed',String(selectedEvidence.includes(item.flag)));
    button.innerHTML=`<span class="evidence-symbol">${selectedEvidence.includes(item.flag)?'✓':'+'}</span><span><b>${item.title}</b><small>${item.text}</small></span>`;
    button.onclick=()=>{if(selectedEvidence.includes(item.flag))selectedEvidence=selectedEvidence.filter(flag=>flag!==item.flag);else selectedEvidence=[...selectedEvidence.slice(-1),item.flag];renderEvidenceBoard();};return button;
  }):[emptyLabel('Najpierw zbadaj ślady w scenach. Odkryte wskazówki pojawią się tutaj.')]));
  const selected=selectedEvidence.map(flag=>world.evidence.find(item=>item.flag===flag)).filter(Boolean);
  el.boardConnection.hidden=selected.length!==2;
  el.connectionFirst.textContent=selected[0]?.title||'';el.connectionSecond.textContent=selected[1]?.title||'';
  el.boardInstruction.textContent=selected.length===0?'Wybierz pierwszą wskazówkę.':selected.length===1?'Wybierz drugą wskazówkę do połączenia.':'Sprawdź, jaki wniosek wynika z tych dwóch śladów.';
  el.deductionOptions.replaceChildren(...world.deductions.map(deduction=>{
    const done=Boolean(engine.state.flags[deduction.flag]),valid=canDeduce(deduction,selectedEvidence,engine.state),button=document.createElement('button');button.type='button';button.className=`deduction-option${done?' is-solved':''}`;button.disabled=done||!valid;
    const missing=deduction.requires.map(flag=>world.evidence.find(item=>item.flag===flag)?.title||flag).join(' + ');
    button.innerHTML=`<span class="deduction-mark">${done?'✓':'↗'}</span><span><b>${deduction.title}</b><small>${done?'Połączono · wiedza zapisana w dzienniku':valid?deduction.clue:`Połącz: ${missing}`}</small></span>`;
    button.onclick=()=>{if(!engine.deduce(deduction.id,selectedEvidence))return;selectedEvidence=[];el.deductionFeedback.textContent=deduction.response;render();};return button;
  }));
}
function choiceLockReason(choice) {
  for(const requirement of choice.requires||[]) {
    if(requirement.flag && (requirement.equals===undefined?!engine.state.flags[requirement.flag]:engine.state.flags[requirement.flag]!==requirement.equals)) {
      return requirement.flag==='deduction_timing'?'Połącz dzwonek z zegarem na tablicy dowodów.':'Wykonaj wymagany cel poboczny.';
    }
    if(requirement.relationship && !meetsRelationship(engine.state,{character:requirement.relationship,min:requirement.min,max:requirement.max,equals:requirement.equals})) {
      return `Zdobądź zaufanie: ${world.characters[requirement.relationship]?.name||requirement.relationship} (${requirement.min||0}+).`;
    }
    if(requirement.item&&!engine.state.inventory.includes(requirement.item))return `Zdobądź przedmiot: ${requirement.item}.`;
  }
  return 'Najpierw spełnij warunki zadania pobocznego.';
}
function emptyLabel(text) { const node=document.createElement('span'); node.className='empty-label'; node.textContent=text; return node; }
function render() {
  if (!el.storyScreen.hidden) {
    const mission=getMission(world,engine.state), scene=getScene(world,engine.state); if (!mission || !scene) return;
    el.missionLabel.textContent=`MISJA ${mission.number} · ${mission.title.toLocaleUpperCase('pl')}`;
    el.chapterNumber.textContent=mission.number;
    el.chapterName.textContent=mission.chapter;
    el.sceneLocation.textContent=scene.location || mission.location;
    el.sceneTitle.textContent=scene.title;
    el.captionKicker.textContent=scene.kicker || mission.chapter;
    const conditional=resolveConditionalText(scene.conditionText,engine.state);
    el.captionText.textContent=scene.caption || '';
    el.storyText.textContent=conditional || scene.text;
    el.storyText.classList.toggle('has-text',Boolean(conditional));
    presentDialogue(scene,{dialogue:el.dialogue,dialogueSpeaker:el.dialogueSpeaker,dialogueText:el.dialogueText},engine.state);
    el.choiceList.replaceChildren();
    const choices=scene.choices || [];
    for(const choice of choices){
      const button=document.createElement('button'); button.type='button'; button.className='choice-button'; button.disabled=!canChoose(choice,engine.state,world); const lockText=button.disabled?choiceLockReason(choice):''; button.innerHTML=`<span class="choice-index">${String(choices.indexOf(choice)+1).padStart(2,'0')}</span><span>${choice.label}${lockText?`<small class="choice-requirement">${lockText}</small>`:''}</span><b aria-hidden="true">${button.disabled?'⌑':'↗'}</b>`; button.onclick=()=>selectChoice(choice); el.choiceList.append(button);
    }
    const finished=Boolean(engine.state.flags.story_complete);
    el.choiceList.hidden=!choices.length || finished;
    el.endingActions.hidden=!finished;
    if(finished){
      const finalChoice=engine.state.flags.final_choice,route=engine.state.flags.route==='archive'?'archiwum':'zajezdnię';
      const ending={
        'archive-record':'Halina zaufała wam na tyle, by wspólnie ujawnić oryginalny rejestr. Ulica nie może już zniknąć z oficjalnej mapy.',
        'workshop-ledger':'Kuba powierzył wam księgę dziadka. Jej kopie trafią do mieszkańców, którzy pamiętali wymazaną ulicę.',
        shared:'Oddaliście mapę mieszkańcom i ocaliliście wspólną pamięć miasta.',
        hidden:'Zachowaliście mapę w tajemnicy, dopóki Warszawa nie będzie gotowa ją zobaczyć.',
      }[finalChoice]||'Wasza decyzja dopisała nową wersję historii.';
      const bonds=Object.entries(engine.state.relationships).filter(([,value])=>value>=2).map(([id])=>world.characters[id]?.name).filter(Boolean);
      const bondNote=bonds.length?` Silne zaufanie: ${bonds.join(' i ')}.`:'';
      el.endingSummary.textContent=`Wybraliście drogę przez ${route}, a szyfr rozwiązaliście ${engine.state.flags.cipher_solved?'rytmem 3–2–4':'własną drogą'}. ${ending}${bondNote} Zapis historii jest gotowy do ponownego rozegrania.`;
      const completed=world.missionOrder.filter(id=>engine.state.completedMissions.includes(id)).length;
      const optionalDone=world.missionOrder.flatMap(id=>objectiveProgress(world.missions[id],engine.state)).filter(objective=>objective.optional&&objective.done).length;
      const details=[['TRASA',route],['MISJE',`${completed} / ${world.missionOrder.length}`],['CELE POB.,',String(optionalDone)],['ZAUFANIE',bonds.join(' · ')||'Każda relacja ma swoją historię']];
      el.endingDetails.replaceChildren(...details.map(([label,value])=>{const item=document.createElement('div');item.className='ending-detail';const caption=document.createElement('small');caption.textContent=label;const text=document.createElement('b');text.textContent=value;item.append(caption,text);return item;}));
    }
    const canAdvance=Boolean(scene.next) && !choices.length && !finished;
    el.continueButtonStory.hidden=!canAdvance;
    el.continueLabel.textContent=scene.next && mission.scenes.findIndex(s=>s.id===scene.next) < engine.state.sceneIndex ? 'Wróć' : 'Dalej';
    el.inspectButton.hidden=!scene.inspect || Boolean(engine.state.flags[scene.inspect?.flag]);
    el.previousButton.disabled=!engine.state.history.length;
    el.nextButton.hidden=!canAdvance;
    el.narrative.setAttribute('aria-label',`${mission.title}: ${scene.title}`);
    slider.setScene(scene,engine.state,mission);
    if(activeDrawer==='missionDrawer') renderMissionDrawer();
    const audioPath=mission.audio;
    if(audioEngine.currentPath && audioEngine.currentPath!==audioPath) audioEngine.stop();
    if(narrationAuto&&!paused) audioEngine.play(audioPath).then(enabled=>{el.audioButton.setAttribute('aria-pressed',String(enabled));el.audioButton.classList.toggle('is-on',enabled);});
    el.audioButton.setAttribute('aria-pressed',String(audioEngine.enabled));
    el.audioButton.classList.toggle('is-on',audioEngine.enabled);
    slider.setAuto(engine.state.preferences.autoPlay && !paused && !choices.length, Number(engine.state.preferences.autoSpeed));
  }
  setTheme();
}
function begin(continueRun=false) {
  if(!continueRun){engine.restart();engine.start();}
  narrationAuto=true;
  if(!document.fullscreenElement) document.documentElement.requestFullscreen?.().catch(()=>{});
  el.introScreen.hidden=true; el.storyScreen.hidden=false; paused=false; render();
}
function advance() {
  if(paused) return;
  if(engine.advance()){render();return;}
  const scene=getScene(world,engine.state);
  if(scene?.choices?.length) announce('Wybierz, jak potoczy się dalsza historia.');
}
function selectChoice(choice) {
  slider.stopAuto(); engine.choose(choice); render();
  if(engine.state.flags.story_complete) announce(engine.state.flags.ending==='shared'?'Mapa trafiła do mieszkańców. Twoja historia jest zapisana.':'Mapa pozostaje tajemnicą. Twoja historia jest zapisana.');
  else announce(`Decyzja zapisana: ${choice.label}`);
}
function inspect() {
  const clue=engine.inspect(); if(!clue) return;
  render(); el.clueNotice.textContent=`ŚLAD ODKRYTY · ${clue.clue}${clue.item?` · EKWIPUNEK: ${clue.item}`:''}`; el.clueNotice.hidden=false; setTimeout(()=>{el.clueNotice.hidden=true;},4200); announce('Wskazówka dodana do dziennika.');
}
function openDrawer(id) {
  closeDrawer(); activeDrawer=id; const drawer=$(id); drawer.hidden=false; el.drawerBackdrop.hidden=false; document.body.classList.add('drawer-open'); if(id==='missionDrawer')renderMissionDrawer(); drawer.querySelector('.close-button')?.focus();
}
function closeDrawer() { if(!activeDrawer)return; $(activeDrawer).hidden=true; activeDrawer=null; el.drawerBackdrop.hidden=true; document.body.classList.remove('drawer-open'); }
function showMissionTab(tab) { const board=tab==='evidence'; el.missionJournal.hidden=board; el.evidenceBoard.hidden=!board; el.journalTab.classList.toggle('is-active',!board); el.evidenceTab.classList.toggle('is-active',board); el.journalTab.setAttribute('aria-selected',String(!board)); el.evidenceTab.setAttribute('aria-selected',String(board)); if(board)renderEvidenceBoard(); }
function togglePause(value=!paused) { paused=value; el.pauseOverlay.hidden=!paused; el.pauseButton.setAttribute('aria-pressed',String(paused)); el.storyScreen.classList.toggle('is-paused',paused); if(paused){slider.stopAuto();audioEngine.pause();el.sceneVideo.pause();} else {render();const scene=getScene(world,engine.state);if(scene?.video)el.sceneVideo.play().catch(()=>{});} }
function populateSettings() {
  for(const [value,item] of Object.entries(layouts)){const opt=document.createElement('option');opt.value=value;opt.textContent=item.label;el.layoutSelect.append(opt);}
  for(const [value,item] of Object.entries(palettes)){const opt=document.createElement('option');opt.value=value;opt.textContent=item.label;el.paletteSelect.append(opt);}
  el.layoutSelect.value=engine.state.preferences.layout;el.paletteSelect.value=engine.state.preferences.palette;
}
function bind() {
  el.startButton.onclick=()=>begin(false);
  el.continueButton.onclick=()=>begin(true);
  el.continueButtonStory.onclick=advance;el.nextButton.onclick=advance;
  el.previousButton.onclick=()=>{slider.stopAuto();if(engine.back())render();};
  el.inspectButton.onclick=inspect;
  el.openMission.onclick=()=>{openDrawer('missionDrawer');showMissionTab('journal');};el.openSettings.onclick=()=>openDrawer('settingsDrawer');
  el.journalTab.onclick=()=>showMissionTab('journal');el.evidenceTab.onclick=()=>showMissionTab('evidence');
  document.querySelectorAll('[data-close]').forEach(button=>button.onclick=closeDrawer);el.drawerBackdrop.onclick=closeDrawer;
  el.pauseButton.onclick=()=>togglePause();el.resumeButton.onclick=()=>togglePause(false);
  el.fullscreenButton.onclick=()=>{ if(!document.fullscreenElement)document.documentElement.requestFullscreen?.().catch(()=>{}); else document.exitFullscreen?.(); };
  el.audioButton.onclick=async()=>{const mission=getMission(world,engine.state);const enabled=await audioEngine.toggle(mission.audio);narrationAuto=enabled;el.audioButton.setAttribute('aria-pressed',String(enabled));el.audioButton.classList.toggle('is-on',enabled);if(!enabled)announce('Narracja zatrzymana lub niedostępna.');};
  el.captionsButton.onclick=()=>{engine.updatePreference('captions',!engine.state.preferences.captions);render();};
  el.autoButton.onclick=()=>{engine.updatePreference('autoPlay',!engine.state.preferences.autoPlay);render();announce(engine.state.preferences.autoPlay?'Automatyczne przewijanie włączone.':'Automatyczne przewijanie wyłączone.');};
  el.autoSetting.onchange=()=>{engine.updatePreference('autoPlay',el.autoSetting.checked);render();};
  el.autoSpeed.onchange=()=>{engine.updatePreference('autoSpeed',Number(el.autoSpeed.value));render();};
  el.layoutSelect.onchange=()=>{engine.updatePreference('layout',el.layoutSelect.value);render();};
  el.paletteSelect.onchange=()=>{engine.updatePreference('palette',el.paletteSelect.value);render();};
  el.motionToggle.onchange=()=>{engine.updatePreference('reducedMotion',el.motionToggle.checked);render();};
  el.restartButton.onclick=()=>{if(confirm('Usunąć zapis i rozpocząć opowieść od początku?')){clearSave();audioEngine.stop();closeDrawer();engine.restart();render();announce('Nowa opowieść gotowa.');}};
  el.replayButton.onclick=()=>{audioEngine.stop();narrationAuto=false;engine.restart();el.storyScreen.hidden=true;el.introScreen.hidden=false;el.continueButton.hidden=true;};
  document.addEventListener('keydown',event=>{
    if(event.key==='Escape'){if(activeDrawer)closeDrawer();else if(paused)togglePause(false);else if(!el.storyScreen.hidden)togglePause(true);return;}
    if(activeDrawer || paused || el.storyScreen.hidden || /INPUT|SELECT|TEXTAREA/.test(document.activeElement?.tagName||''))return;
    if(event.key===' '&&event.target.closest('button,a'))return;
    if(event.key==='ArrowRight'||event.key===' '){event.preventDefault();advance();}
    if(event.key==='ArrowLeft'||event.key==='Backspace'){event.preventDefault();if(engine.back())render();}
    if(event.key==='m'||event.key==='M')openDrawer('missionDrawer');
    if(event.key==='p'||event.key==='P')togglePause();
  });
  slider.bindGestures(el.storyScreen,()=>{if(engine.back())render();},advance);
  document.addEventListener('visibilitychange',()=>{if(document.hidden){slider.stopAuto();audioEngine.pause();}else if(narrationAuto&&!paused&&!el.storyScreen.hidden)render();});
  document.addEventListener('fullscreenchange',()=>{el.fullscreenButton.setAttribute('aria-pressed',String(Boolean(document.fullscreenElement)));});
}

const errors=validateWorld();
if(errors.length) console.error('[cinematic] Invalid story graph',errors);
const cover=mediaURL('cover/key-art-warsaw-dusk.webp');el.introImage.style.backgroundImage=`linear-gradient(90deg,rgba(5,8,13,.76),rgba(5,8,13,.08)),url("${cover}")`;
populateSettings();bind();
if(hasSavedRun){el.continueButton.hidden=false;el.continueButton.textContent=`Kontynuuj · ${world.missions[initial.missionId]?.title || 'zapis'}`;}
