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
- `js/engines/situation-engine.js` — derives the "right now" layer from state: place and clock parsed from the scene location, phase of the night, tension step, evidence and objective counters, the mission storyboard, and the atlas places with visited/locked flags. Pure functions, no DOM.
- `js/engines/reveal-engine.js` — staggered word entrance for narration and dialogue. Words sit in the DOM from the first frame (CSS animates opacity), so screen readers receive the whole line, layout never reflows, and a skip is one class switch instead of per-character timers. `planReveal()` caps every line to ~1.65 s.
- `js/engines/sfx-engine.js` — the soundscape bus: one ambient bed per act (city night, lamp buzz, rain), a tram-bell sting when the tension steps up and a knock when a scene hides an unexamined clue. `resolveCue()` is a pure function of state, so the same scene always sounds the same; the bus is opt-out and silenced on pause.
- `js/engines/score-engine.js` — a two-layer dynamic score. `resolveScore()` maps the tension step to a calm/tension mix (1–2 calm only, 3 even, 4–5 pulse), the ending card returns zeros, and `ScoreEngine` glides one small step per tick instead of jumping. While narration speaks the mix sits at 55 %; silent stems pause themselves.
- `js/engines/bridge-engine.js` — CITY REBORN bridge: normalises the published `city-reborn/data/catalog.json`, picks a plate by the selected place's `districtKey` (district → city → general archive) and exposes its ready variants plus the reason it was chosen. Nothing published → no panel, so the game never fakes a reconstruction.
- `js/engines/city-engine.js` — the archive of the city: reads the published `warsaw-map/data/locations.json`, keeps only the fields the stage needs and joins it to a story place by its anchor id. The game never copies a photograph into its own tree — a place without an image in the city archive simply shows no still, so a fictional street is never illustrated with an invented photo.
- `js/engines/credits-engine.js` — end credits built from the save: missions finished, decisions, clues, deductions, optional objectives, route, cipher method, bonds, the characters in the order the story gives them a voice, and the ending the player actually reached. Nothing is invented — a run that found no deduction says zero. `ENDING_TEXT` lives here so the ending card and the credits cannot drift apart.
- `js/app.js` — UI wiring only; delegates state changes to the engines.

## Interface layers

- **Situation strip** (`#situationStrip`, inside the narrative card) — six chips that always describe the scene on screen: place, hour, phase of the night (☾/◐/☀/◑), tension (1–5), evidence found, objectives done. Place and hour open the atlas; tension and objectives open the journal; evidence opens the evidence board. Values come from `getSituation()`, never from hard-coded UI strings.
- **Atlas drawer** (`#atlasDrawer`, key `A`) — a stylised SVG map of the six places of the season (`world.atlas`), with the current place highlighted, visited places ticked and places from unreached acts locked; a storyboard of the current mission's frames (active / remembered / ahead) and a frame card that shows the keyframe with its scene text. Selecting a place or a frame never mutates story state — the atlas is a viewer, not a shortcut.
- **Soundscape** — the bed follows the act (`world.soundscape.byMission`), the sting follows the story: a tension step rings the tram bell, a scene with a fresh clue knocks. The switch lives in *Ustawienia → Dźwięki sceny*; the bed is mixed at ~0.16 so narration always sits on top.
- **Score** — two music stems from `story-studio/assets/audio` mixed from the same tension value the strip shows, so what the player hears always matches what the screen says. Master 0.12, narration mix 0.55, faded out at the ending card; the switch is *Ustawienia → Muzyka*.
- **City anchors** — every atlas place carries `map: { id, label, precision }` pointing at a place in `warsaw-map/data/locations.json`, and the panel links `../warsaw-map/?place=<id>`. The test compares id, label and precision against the city data, so the two modules cannot drift apart; precision (`exact` / `approx` / `fiction`) is always shown, because a fictional street is never presented as a real one.
- **Archive photographs** — the reverse of the city anchors: the scene card under the narration (`#sceneArchive`), the atlas frame card (`#atlasCityShot`) and the clue popup (`#cluePhoto`) borrow a photograph from the city database for the anchored place. Each one is captioned `Zdjęcie z archiwum miasta · <dzielnica>` and names the place with its coordinates plus a `karta miejsca w atlasie miasta` link (`?place=`), because the frame is documentation, not a still from the fiction. No photograph in the archive → no strip. Media errors from the slider write into a separate `#mediaNotice`, so they can never overwrite a clue card.
- **CITY REBORN bridge** (atlas, below the storyboard) — the archival plate next to its AI reconstruction with a split slider and the three variants (historical / modern / future), plus the honest note that a reconstruction is a hypothesis, not documentation. Both images come from the published catalog; the panel is hidden when the catalog is empty.
- **Cinema mode** (`preferences.cinema`, default on, switch in *Ustawienia → Tryb kinowy*) — letterbox bars and stronger grain on the stage; the HUD, the narrative card and the caption move inwards by `--bar`, so nothing hides behind the black edges. The mode also gates the chapter cards, and it is a real saved preference, not a CSS class.
- **Chapter cards** (`#chapterCard`) — one full-screen title card per mission, built from the mission's own number, chapter, title and location; dismissed by click, *Pomiń kartę*, Enter/Space/→/Esc or after 3.6 s. The key handler swallows the press that closes the card, so closing it never advances the story.
- **End credits** (`#creditsScreen`) — opened from the ending card, scrolled over the `endcard` clip from `assets/media/acts`, paused on hover/focus, static under reduced motion. The switch to the credits pauses the score and the soundscape and restores them on close; `Esc` closes it.
- **Text reveal** — narration and dialogue play word by word; the first ✕ press on *Dalej* (or a click on the text) completes the line, the next press advances. Auto-advance starts only after the line is fully visible, so timing never cuts a sentence in half.

## State shape

`version`, `missionId`, `sceneIndex`, `completedMissions`, `unlockedMissions`, `flags`, `choices`, `inventory`, `clues`, `relationships`, `missionProgress`, `history`, and `preferences`. State mutations are saved at narrative boundaries, not on animation frames. Back navigation restores a prior snapshot. A choice is recorded once and applies its declared consequences.

## Mission graph

`prologue` branches to `archive` or `depot`, then converges on `cipher` and `dawn`. The route flag changes final dialogue; branch evidence and relationships persist into the shared cipher/finale. The mission drawer's evidence tab lets players select two discovered clues and validate three authored deductions; each deduction stores a flag, clue/item, and relationship change. Those flags change later dialogue and the evidence-backed cipher option. Solving or mis-solving the cipher leads to different conditions and ending text. Optional relationship/evidence objectives can unlock a Halina archive-record finale or a Kuba workshop-ledger finale; the default shared-map/keep-secret endings remain available. Finale dialogue, recorded outcomes, and the ending summary reflect which route, side goals, and relationship thresholds the player earned.

## Adding content

Add mission objects and scenes to `world.missions` in `js/data.js`. Scene image paths are relative to `assets/img-webp/`; narration filenames resolve inside `book02/audio/`. Run `npm`-free validation with `node --test tests/cinematic.test.mjs` (story graph, situation layer, reveal engine) and `node tests/cinematic-ui.mjs` (boots the real `app.js` in jsdom and walks the strip, the atlas and the reveal), plus `node --check` on the modules. Atlas places must point at a real mission and scene — `validateWorld()` fails the build otherwise. Keep new media in the shared asset folders, not inside a duplicate cinematic media tree.
