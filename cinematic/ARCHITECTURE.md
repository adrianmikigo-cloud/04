# Cinematic Story — architecture

Independent static experience served at `/04/cinematic/`. Existing `/book/`, `/book02/`, and `/catalog.html` are untouched apart from a portfolio link on the home page. The experience uses native HTML, CSS and ES modules; images and narration are referenced from shared project asset folders.

## Runtime modules

- `js/data.js` — ordered story graph, mission objectives, character data, layout/palette presets, shared-asset URL helpers, and graph validation.
- `js/engines/story-engine.js` — current mission/scene transitions, choice commits, clue inspection, and rewind.
- `js/engines/slider-engine.js` — preloaded crossfades, progress, optional auto-advance, parallax, and swipe gestures.
- `js/engines/mission-engine.js` — mission locks, completion states, and objective evaluation.
- `js/engines/scene-engine.js` — scene/mission resolution and conditional narrative text.
- `js/engines/dialogue-engine.js` — speaker dialogue presentation with ordered variants selected from story flags and relationship thresholds.
- `js/engines/evidence-engine.js` — discovered evidence, exact-pair deduction validation, and persistent deduction effects.
- `js/engines/relationship-engine.js` — relationship tiers, thresholds, and shared threshold evaluation for dialogue, side goals, and choice gates.
- `js/engines/choice-engine.js` — deterministic effects for story flags, relationships, items, unlocks, and outcomes.
- `js/engines/state-engine.js` — versioned state shape and objective progress helpers.
- `js/engines/save-engine.js` — local save/load, validation, and migration from the previous standalone game save key.
- `js/engines/audio-engine.js` — opt-in browser narration playback.
- `js/app.js` — UI wiring only; delegates state changes to the engines.

## State shape

`version`, `missionId`, `sceneIndex`, `completedMissions`, `unlockedMissions`, `flags`, `choices`, `inventory`, `clues`, `relationships`, `missionProgress`, `history`, and `preferences`. State mutations are saved at narrative boundaries, not on animation frames. Back navigation restores a prior snapshot. A choice is recorded once and applies its declared consequences.

## Mission graph

`prologue` branches to `archive` or `depot`, then converges on `cipher` and `dawn`. The route flag changes final dialogue; branch evidence and relationships persist into the shared cipher/finale. The mission drawer's evidence tab lets players select two discovered clues and validate three authored deductions; each deduction stores a flag, clue/item, and relationship change. Those flags change later dialogue and the evidence-backed cipher option. Solving or mis-solving the cipher leads to different conditions and ending text. Optional relationship/evidence objectives can unlock a Halina archive-record finale or a Kuba workshop-ledger finale; the default shared-map/keep-secret endings remain available. Finale dialogue, recorded outcomes, and the ending summary reflect which route, side goals, and relationship thresholds the player earned.

## Adding content

Add mission objects and scenes to `world.missions` in `js/data.js`. Scene image paths are relative to `assets/img-webp/`; narration filenames resolve inside `book02/audio/`. Run `npm`-free validation with `node --test tests/cinematic.test.mjs` and `node --check` on the modules. Keep new media in the shared asset folders, not inside a duplicate cinematic media tree.
