# WARSAW FIVE

**An original animated series set in Warsaw — visual development package & online portfolio.**

Five teenagers from five different Warsaw districts discover that the city is drawing a map of its own
history — and that someone has been erasing parts of it for seventy years.

---

## Live portfolio

| What | URL |
|---|---|
| Portfolio (GitHub Pages) | https://adrianmikigo-cloud.github.io/04/ |
| Visual catalog & slider (new graphics) | https://adrianmikigo-cloud.github.io/04/catalog.html |
| Interactive illustrated book (PL, 42 spreads / 84 pages) | https://adrianmikigo-cloud.github.io/04/book/ |
| FLOW — trailer room: 28 cuts incl. the 10 `flow/` clips (8 themes × 8 layouts, static-first) | https://adrianmikigo-cloud.github.io/04/flow/ |
| CITY REBORN — AI reconstruction of war-damaged cities (3 variants + ORIGINAL/RESTORED) | https://adrianmikigo-cloud.github.io/04/city-reborn/ |
| FIVE VOICES — gra filmowa: *Ulica Pięciu Głosów* (4 misje, wybory, dowody, zakończenia) | https://adrianmikigo-cloud.github.io/04/cinematic/ |
| Page list — every published page in one index (94 pages, search + groups) | https://adrianmikigo-cloud.github.io/04/strony.html |

The site is fully static — no build step and no framework. Pages, scripts and artwork are served straight
from the repository; the only external calls are Google Fonts, map tiles (ArcGIS / CARTO / OSM, with
fallbacks) and jsdelivr previews. `tools/check_external_deps.py` (S-42) keeps that list honest — a new
origin without an entry in `tools/external-origins.txt` stops the deploy.

---

## What is in this folder

```text
WARSAW-FIVE/
├── index.html                    # the whole portfolio (single page, hash navigation)
├── catalog.html                  # auto-synced slider, dedicated videos section & visual catalog
├── video.html                    # dedicated video library and player (all branch videos)
├── strony.html                   # every published page in one index + search (tools/build_pages_list.py, S-45)
├── book/                         # standalone interactive illustrated book online (GSAP 3D flip + PixiJS v8 + 42 spreads / 84 pages)
├── cinematic/                    # FIVE VOICES — gra filmowa „Ulica Pięciu Głosów" (silniki: story/mission/evidence/save/audio)
├── city-reborn/                  # CITY REBORN: archival photo → historical / modern / future reconstruction
│   ├── index.html                # archive + ORIGINAL/RESTORED comparison + upload (bridge) + downloads
│   ├── ROADMAP.md                # development path: collection → sources → products → ecosystem
│   ├── data/plates.json          # source of truth: cities, districts, plates, provenance (tools/city_reborn.py)
│   ├── data/catalog.json         # derived: dimensions, hashes, counts, thumbs — what the app loads
│   ├── data/provenance/<id>.json # dossier per plate: source record, frozen prompts, output hashes
│   ├── data/prompts/<id>/        # frozen prompt per variant with cacheKey (generation cache)
│   ├── miasto/<city>/            # one page per city, built from the catalogue (tools/build_city_pages.py)
│   ├── restored/<plate>/history/ # superseded generations kept with their prompts (never overwritten)
│   ├── source/<city>/<district>/ # the archival photographs (reference only, never the subject)
│   └── restored/<plate>/         # {historical,modern,future}.png + provenance
├── warsaw-map/                   # WARSAW MAP — interactive city atlas (Leaflet, 8 layouts × 8 themes)
│   ├── index.html                # one DOM, eight layouts; map + places + routes + CINEMATIC TOUR
│   ├── data/locations.json       # 56 places, 12 categories, production links (schema.json = contract)
│   ├── data/districts.json       # 18 districts with camera anchors
│   ├── data/routes.json          # 3 routes with camera moves per stop
│   ├── data/media.json           # 218 media files indexed from existing assets (generated)
│   ├── gallery.html              # media centre: 8 presentation modes + lightbox
│   ├── css/gallery.css           # gallery modes, lightbox
│   ├── js/gallery.js             # filters, modes, keyboard lightbox
│   ├── css/tokens.css            # 8 colour themes as CSS variables
│   ├── css/app.css               # components + 8 layout grids
│   ├── js/store.js               # load + validate + search index
│   ├── js/map.js                 # tiles with fallback, markers, clustering, routes
│   ├── js/app.js                 # UI: filters, place card, presentation, tour, switches
│   └── assets/vendor/leaflet/    # Leaflet 1.9.4 (vendored, no CDN)
├── flow/                         # FLOW trailer room: 28 cuts (18 showcase films + 10 flow/ clips), 8 themes × 8 layouts
│   ├── index.html                # server-rendered catalogue (works without JS) + inlined data (tools/build_flow_page.py)
│   ├── flow.json                 # catalogue data — titles, posters, categories (tools/build_flow_manifest.py)
│   └── *.mp4 + *.jpg             # the 10 FLOW clips and their same-stem posters
├── WORKFLOW.md                   # image generation & auto-publish playbook (always deploy to Pages)
├── ANIMATION_WORKFLOW.md         # 2D/2.5D animation tests from existing plates + verified MP4 & Pages playbook
├── PROMPTY.md                    # central registry of all important prompts (chat animation prompts, image/casting pitfalls, brief history)
├── ANIMATION_TEST/               # Animation Tests 01–05 (Map Room, Bridge, Stadium, Night Tram, Warsaw in Light zoom/transition reel) + PL/EN Pages players
├── README.md                     # this file
├── assets/
│   ├── css/site.css              # dark cinematic design system, responsive
│   ├── js/
│   │   ├── site.js               # vanilla ES module: renders every section from project.json
│   │   └── image-manifest.json   # generated: real pixel size + derivative paths for every image
│   ├── data/project.json         # single source of truth: characters, locations, scenes, acts, copy
│   ├── media/acts/act-1…3/       # drop act frames/clips here — they publish automatically (see below)
│   ├── media/logos/              # series logo proposals (WARSAW MAP / WARSZAWA MAPA) & presentation boards
│   ├── favicon.svg
│   ├── img/                      # ORIGINAL full-quality PNGs (never modified)
│   │   ├── cover/                # main key art
│   │   ├── poster/               # vertical season one one-sheet
│   │   ├── characters/
│   │   │   ├── portraits/        # head-and-shoulders portraits, one per character
│   │   │   ├── full-body/        # full-figure character designs, one per character
│   │   │   ├── expressions/      # one expression study per character
│   │   │   ├── expressions-sheets/ # eight-face expression grids
│   │   │   ├── poses/            # five-figure pose sheets
│   │   │   ├── turnarounds/      # four-view model sheets
│   │   │   └── portraits/        # main cast + supporting cast
│   │   ├── props/                # hero objects and personal props
│   │   ├── vehicles/             # vehicle design sheets (trams, vans)
│   │   ├── locations/            # environment plates (Warsaw locations), 2.39:1
│   │   ├── backgrounds/          # reusable interior / backdrop plates
│   │   ├── scenes/               # finished scene illustrations, one file per scene
│   │   ├── styles/               # ten rendering styles of the same Śródmieście frame
│   │   ├── concept-art/          # visual development studies
│   │   ├── behind-the-scenes/    # process documentation
│   │   └── reference/            # photographic reference plates
│   ├── img-webp/                 # generated: full-size WebP used by the lightbox
│   └── thumbs/                   # generated: 720 px + 1400 px WebP previews
├── tools/
│   ├── build_all.py              # ONE build: manifests → catalogues → shots → integrity check
│   ├── check_site.py             # integrity gate: manifests, dead links, Pages budget, orphans
│   ├── build_shots.py            # regenerates assets/data/shots.json from project.json#keyframes
│   ├── build_assets.py           # regenerates WebP derivatives + image-manifest.json
│   ├── build_media.py            # regenerates the act multimedia manifest from assets/media/acts/
│   └── check_assets.mjs          # verifies every image referenced by the data exists
│
│   Full index of all tools: WORKFLOW_REGISTRY.md §C ("Rejestr narzędzi")
│   House style (locked, W-06): STYLE_ARCANE_OIL.md — every graphic is generated in Arcane Oil
└── tests/
    └── e2e.mjs                   # jsdom end-to-end test of the published page
```

### Catalog map — source of truth

Each catalog on the site is fed straight from a real folder (katalog → foldery):

| Catalog | Source of truth |
|---|---|
| **HEROES** | `assets/img/characters` · `assets/media/characters` · `assets/media/wallpapers` |
| **KEYFRAMES** | `assets/img/keyframes` · `assets/media/keyframes` · `assets/media/acts` (frames) |
| **CINEMATIC** | `assets/img/scenes` · `styles` · `cover` · `poster` · `concept-art` · `props` · `vehicles` |
| **SCENERIE** | `assets/img/locations` · `assets/img/backgrounds` · `assets/media/scenery` |
| **VIDEO** | every tracked `.mp4` / `.webm` / `.mov` in the repository |
| **TRAILER** | cross-cutting final cuts (1080p24 tests, logo animations, lektor/ambient films) |
| **LOGOS** | `assets/media/logos` + logo animations (sting / reveal / endcard / bug) |
| **FLOW** | `flow/` — every MP4 clip + same-stem JPG poster; category **FLOW CLIPS** on the [`flow/`](flow/) trailer-room page |

### Naming convention

Descriptive English, lower-case kebab-case, subject first, type last:

```
character-<first>-<last>-portrait.png             e.g. character-zosia-wisniewska-portrait.png
character-<first>-<last>-full-body.png
location-<place>-<time-of-day>.png                e.g. location-palace-of-culture-dusk.png
background-<space>-plate.png                      e.g. background-workshop-interior-plate.png
scene-<number>-<slug>.png                         e.g. scene-01-the-night-tram.png
style-<number>-<style-name>.png                   e.g. style-01-japanese-anime.png
concept-<subject>.png / process-<subject>.png / reference-<subject>.png
```

No spaces, no Polish diacritics in filenames (diacritics are kept in the visible names).

---

## The five

| # | Character | Age | Role | District |
|---|---|---|---|---|
| 01 | Zosia Wiśniewska | 15 | The Artist | Powiśle |
| 02 | Kuba Nowak | 16 | The Tinkerer | Praga |
| 03 | Mila Kowalczyk | 15 | The Runner | Ochota |
| 04 | Antek Zieliński | 13 | The Cartographer | Śródmieście |
| 05 | Nina Sokołowska | 16 | The Storyteller | Praga |

Each character has a **portrait** (head and shoulders, defined lighting) and a **full-body design**
(complete figure on a neutral studio ground). Profiles with biography, wants/fears/flaws and colour
palette live in `assets/data/project.json` and are rendered by the site.

## Supporting cast

| Character | Age | Role | Function |
|---|---|---|---|
| Jadwiga Nowak | 78 | The Keeper | Kuba's grandmother; she has seen this map before |
| Halina Wróblewska | 54 | The Clerk | Runs the records office; the archive does not match the city |
| Wiktor Baran | 17 | The Heir | Wants the same map, for a version of the city where his family is still on it |
| Radosław Kaczmarek | 41 | The Fighter | MMA coach on Brzeska; keeps every map he was ever handed |
| Marek Sowa | 41 | The Hooligan | Stopped going the year the old stand came down; can read its numbering |
| Irena Wolska | 51 | The Doctor | Night-shift physician; her mother drew the same streets |
| Tomasz Wróbel | 45 | The Plumber | Finds a bricked-up doorway behind a Wola basement wall |
| Wanda Rutkowska | 58 | The Driver | Has driven the number 4 for thirty-one years, off the timetable |

## Model sheets

**All five friends** now have full four-view turnarounds — **front, three-quarter, profile and back** — on one line
at one height on the same neutral ground, which is what the modelling and 2D teams work from. Each sheet was checked
against its own character: Mila's braids and whistle, Antek's permanently oversized backpack, Nina's coat flare and
cassette strap.

## Pose and expression sheets

Every character also carries two wider sheets, the way a studio hands a character to animation:

| Sheet | What is on it |
|---|---|
| **Pose sheet** | Five full-body poses on one neutral ground at one scale — relaxed, moving, low, leaning, and a signature action. Zosia's pointing finger, Kuba hauling a crate, Mila's sprint stride, Antek scrambling with the pack in front, Nina's coat flare. |
| **Expression sheet** | Eight head studies in a 4×2 grid at identical head size and angle — neutral, surprise, anger, laughter, worry, resolve, grief, concentration. Same face in every cell, only the muscle doing the work changes. |

Both sit inside the character's profile, between the model sheet and the bio, and open in the viewer as part of that
character's set. Each sheet sits inside the character's profile and
opens in the viewer alongside their portrait, expression study and full-body design.

## The reference plates

The visual development package is built on photographic plates, and each one is kept in the site next to the
paintings made from it — so the translation can be checked:

| Plate | Source | What it decided |
|---|---|---|
| `reference/reference-national-stadium-aerial.jpg` | **Photograph supplied by the director** | The real National Stadium from the air: the woven white-and-red basket facade, the crown of masts, the green embankment above the river, the city behind. Kept at 1920 × 803, cropped to the series' 2.39:1, otherwise untouched. |
| `reference/reference-stadium-facade-study.png` | Painted study from that plate | One bay of the weave in flat light, so panel depth and mast placement read for modelling. |
| `reference/drone-srodmiescie.png` | Photographic plate | Palace of Culture, Varso Tower, the station hall and the roundabout. |

Everything drawn around the stadium — the night establishing plate, the concourse, the roof catwalk, the concept
keyframe and all three scenes — is measured against the supplied photograph, not invented from memory.

## Locations

| Location | District | Function in the season |
|---|---|---|
| Palace of Culture and Science | Śródmieście | The fixed landmark every map is measured against |
| Praga Rooftops | Praga | Kuba's workshop; the crossing that avoids the bridges |
| Vistula Boulevards | Powiśle | Where the five can actually talk |
| Centrum Metro Station | Śródmieście | The threshold — every episode passes through it |
| Ochota Athletics Track | Ochota | Mila's territory and the season's emotional barometer |
| Śródmieście Courtyard | Śródmieście | The buried centre of the mystery |

…plus eighteen more plates in `assets/img/locations/` covering the Old Town, Łazienki, the stadium
(establishing, concourse, roof catwalk), the tram depot, the bakery, the slide lot, the river beach,
the library rooftop, the Palace foyer, the neon courtyard, the observation deck, Kuba's workshop,
the map room, Rakowiecka Street, the survey archive and the construction wall.

## Scenes

Thirty-seven finished frames, each a separate illustration (never a sheet or collage) — at least one for every
episode of the season, and the last ten pair the five with the adults in the same locations:

| File | Scene | Act · Episode |
|---|---|---|
| `scenes/scene-01-the-night-tram.png` | The Night Tram | Act I · Ep 1 |
| `scenes/scene-13-the-kitchen-table.png` | The Kitchen Table | Act I · Ep 1 |
| `scenes/scene-02-the-ledger.png` | The Ledger | Act I · Ep 2 |
| `scenes/scene-14-the-old-photograph.png` | The Old Photograph | Act I · Ep 2 |
| `scenes/scene-08-the-archive.png` | The Archive | Act I · Ep 3 |
| `scenes/scene-15-the-record-room.png` | The Record Room | Act I · Ep 3 |
| `scenes/scene-03-five-against-the-skyline.png` | Five Against the Skyline | Act II · Ep 4 |
| `scenes/scene-16-the-rainy-crossing.png` | The Rainy Crossing | Act II · Ep 4 |
| `scenes/scene-09-the-first-drawing.png` | The First Drawing | Act II · Ep 5 |
| `scenes/scene-17-the-stadium-gate.png` | The Stadium Gate | Act II · Ep 5 |
| `scenes/scene-28-the-pads.png` | The Pads | Act II · Ep 5 |
| `scenes/scene-04-under-the-courtyard.png` | Under the Courtyard | Act II · Ep 6 |
| `scenes/scene-18-the-printing-house.png` | The Printing House | Act II · Ep 6 |
| `scenes/scene-06-the-map-room.png` | The Map Room | Act II · Ep 7 |
| `scenes/scene-19-the-old-intercom.png` | The Old Intercom | Act II · Ep 7 |
| `scenes/scene-11-the-empty-seats.png` | The Empty Seats | Act II · Ep 8 |
| `scenes/scene-23-the-cellar-door.png` | The Cellar Door | Act II · Ep 8 |
| `scenes/scene-24-the-night-shift.png` | The Night Shift | Act II · Ep 8 |
| `scenes/scene-29-the-basement-plans.png` | The Basement Plans | Act II · Ep 8 |
| `scenes/scene-10-under-the-stadium.png` | Under the Stadium | Act II · Ep 9 |
| `scenes/scene-20-the-bakery-back-room.png` | The Bakery Back Room | Act II · Ep 9 |
| `scenes/scene-25-the-empty-terrace.png` | The Empty Terrace | Act II · Ep 9 |
| `scenes/scene-26-the-gym.png` | The Gym | Act II · Ep 9 |
| `scenes/scene-30-two-names-on-a-chart.png` | Two Names on a Chart | Act II · Ep 9 |
| `scenes/scene-12-the-second-map.png` | The Second Map | Act III · Ep 10 |
| `scenes/scene-21-the-last-street.png` | The Last Street | Act III · Ep 10 |
| `scenes/scene-31-the-stand-and-the-heir.png` | The Stand and the Heir | Act III · Ep 10 |
| `scenes/scene-32-the-bakery-bench.png` | The Bakery Bench | Act III · Ep 10 |
| `scenes/scene-05-the-river-keeps-it.png` | The River Keeps It | Act III · Ep 11 |
| `scenes/scene-27-the-last-tram.png` | The Paper Timetable | Act III · Ep 11 |
| `scenes/scene-33-the-tape-and-the-driver.png` | The Tape and the Driver | Act III · Ep 11 |
| `scenes/scene-34-the-clerks-copy.png` | The Clerk's Copy | Act III · Ep 11 |
| `scenes/scene-07-the-rooftop-goodbye.png` | The Rooftop, at Dawn | Act III · Ep 12 |
| `scenes/scene-22-the-bridge-at-dawn.png` | The Bridge at Dawn | Act III · Ep 12 |
| `scenes/scene-35-the-track-at-six.png` | The Track at Six | Act III · Ep 12 |
| `scenes/scene-36-the-workshop-detour.png` | The Detour | Act III · Ep 12 |
| `scenes/scene-37-the-deck.png` | The Deck | Act III · Ep 12 |

Each scene carries its own synopsis, goal/conflict/turning-point beats, cast, teaser line and full scene
text in `assets/data/project.json`, so it appears in the Scenes section, in the Scenario library and in the
generated `SCENARIO.md` / `SCENARIUSZ.md` without a second copy of the writing.

## Expression studies

Each character has exactly one pushed expression — the moment their default mask drops:

| Character | Study | What it reveals |
|---|---|---|
| Zosia | Determination | The set jaw she gets before doing something she has not told anyone about |
| Kuba | Laughter | The one time he forgets to be guarded |
| Mila | Exhaustion | Caught after the last lap, when nobody is watching |
| Antek | Fear | Not of the dark — of being right and nobody believing him |
| Nina | Resolve | The moment she stops asking and starts deciding |

## Props

| File | Object | Note |
|---|---|---|
| `props/prop-zosia-sketchbook.png` | Zosia's Sketchbook | The only place the map exists in full |
| `props/prop-antenna-key.png` | The Antenna Key | Brass, one piece; what the whole first season is walking toward |
| `props/prop-nina-cassette-recorder.png` | Nina's Cassette Recorder | Her archive of the city's sound |
| `props/prop-mila-stopwatch.png` | Mila's Stopwatch | Her grandfather's; she times everything, including things that are not races |
| `props/prop-antek-map-tube.png` | The Map Tube | Cardboard and brass; the only printed copy of the old street plan |
| `props/prop-wiktor-document-case.png` | The Document Case | Black leather, blank monogram. Money that expects to be obeyed |

All props are painted on the same neutral studio ground as the characters, with the same key light, so they can
be dropped into any shot.

## Vehicles

| File | Design | Note |
|---|---|---|
| `vehicles/vehicle-warsaw-tram-1948.png` | Warsaw Tram, 1948 | Cream over deep red, wooden window frames, one round headlight — the tram that should not be running |
| `vehicles/vehicle-kuba-repair-van.png` | Kuba's Repair Van | 1970s box van repainted mustard over pale blue; starts on the third try, every time |

## Supporting cast

| Character | Age | Role | Function |
|---|---|---|---|
| Jadwiga Nowak | 78 | The Keeper | Kuba's grandmother; she has seen this map before |
| Halina Wróblewska | 54 | The Clerk | Runs the records office; the archive does not match the city |
| Wiktor Baran | 17 | The Heir | Wants the same map, for a version of the city where his family is still on it |
| Radosław Kaczmarek | 41 | The Fighter | MMA coach on Brzeska; keeps every map he was ever handed |
| Marek Sowa | 41 | The Hooligan | Stopped going the year the old stand came down; can read its numbering |
| Irena Wolska | 51 | The Doctor | Night-shift physician; her mother drew the same streets |
| Tomasz Wróbel | 45 | The Plumber | Finds a bricked-up doorway behind a Wola basement wall |
| Wanda Rutkowska | 58 | The Driver | Has driven the number 4 for thirty-one years, off the timetable |

## Model sheets

**All five friends** now have full four-view turnarounds — **front, three-quarter, profile and back** — on one line
at one height on the same neutral ground, which is what the modelling and 2D teams work from. Each sheet was checked
against its own character: Mila's braids and whistle, Antek's permanently oversized backpack, Nina's coat flare and
cassette strap.

## Pose and expression sheets

Every character also carries two wider sheets, the way a studio hands a character to animation:

| Sheet | What is on it |
|---|---|
| **Pose sheet** | Five full-body poses on one neutral ground at one scale — relaxed, moving, low, leaning, and a signature action. Zosia's pointing finger, Kuba hauling a crate, Mila's sprint stride, Antek scrambling with the pack in front, Nina's coat flare. |
| **Expression sheet** | Eight head studies in a 4×2 grid at identical head size and angle — neutral, surprise, anger, laughter, worry, resolve, grief, concentration. Same face in every cell, only the muscle doing the work changes. |

Both sit inside the character's profile, between the model sheet and the bio, and open in the viewer as part of that
character's set. Each sheet sits inside the character's profile and
opens in the viewer alongside their portrait, expression study and full-body design.

## The reference plates

The visual development package is built on photographic plates, and each one is kept in the site next to the
paintings made from it — so the translation can be checked:

| Plate | Source | What it decided |
|---|---|---|
| `reference/reference-national-stadium-aerial.jpg` | **Photograph supplied by the director** | The real National Stadium from the air: the woven white-and-red basket facade, the crown of masts, the green embankment above the river, the city behind. Kept at 1920 × 803, cropped to the series' 2.39:1, otherwise untouched. |
| `reference/reference-stadium-facade-study.png` | Painted study from that plate | One bay of the weave in flat light, so panel depth and mast placement read for modelling. |
| `reference/drone-srodmiescie.png` | Photographic plate | Palace of Culture, Varso Tower, the station hall and the roundabout. |

Everything drawn around the stadium — the night establishing plate, the concourse, the roof catwalk, the concept
keyframe and all three scenes — is measured against the supplied photograph, not invented from memory.

## Locations added after the first pass

| File | Location | Role |
|---|---|---|
| `locations/location-kuba-workshop-praga-night.png` | Kuba's Workshop, Praga | Where the past is stored and the first clue turns up |
| `locations/location-old-town-square-winter.png` | Old Town Market Square | The one square rebuilt from paintings — which is why the map is accurate here |
| `locations/location-sklad-ze-slizgawka.png` | The Slide Lot, Wola | An abandoned lot with a rusted slide; the five go here to not be found |
| `locations/location-vistula-beach-dusk.png` | Vistula Beach, Powiśle | The only place where they can be loud and unheard |
| `locations/location-tram-depot-night.png` | The Tram Depot, Wola | Where they find out the night tram is real |
| `locations/location-library-rooftop-garden.png` | Library Rooftop Garden | Neutral ground, high enough to see who is coming |
| `locations/location-palace-foyer-interior.png` | Palace Foyer | The institution that owns the version of the city on record |
| `locations/location-neon-courtyard-praga.png` | Neon Courtyard, Praga | Nina's territory — salvaged signs, salvaged history |
| `locations/location-lazienki-park-winter.png` | Łazienki Park, winter | The one place that has not changed — the reference the map is checked against |
| `locations/location-rooftop-observation-deck-night.png` | Observation Deck, night | Thirty floors of glass rail; the erased streets read as gaps in the grid |
| `locations/location-bakery-interior-dawn.png` | The Bakery, before dawn | Jadwiga's shop — the safest room in the film |
| `locations/location-national-stadium-night.png` | National Stadium, night | The building nobody has ever mapped from the inside |
| `locations/location-stadium-concourse-night.png` | Stadium Concourse | Empty concrete ring, one hour after everyone has gone |
| `locations/location-stadium-roof-catwalk.png` | Roof Catwalk, dusk | Above the masts, where the map is finally read out loud |
| `locations/location-map-room-night.png` | The Map Room, night | The wall-sized map where the finale is argued out |
| `locations/location-rakowiecka-night.png` | Rakowiecka Street, night · rain | The key street — on every old plan, on none of the new ones |
| `locations/location-archive-map-wall.png` | The Survey Archive, Praga, night | Four centuries of maps filed side by side |
| `locations/location-construction-wall-map.png` | The Construction Wall, Wola, dusk | The street the city officially refuses to have |

## Concept art

| File | Study | What it settled |
|---|---|---|
| `concept-art/early-skyline.png` | Skyline Silhouette Study | That a skyline-only frame reads instantly but says nothing about the kids — so the season moved down onto the rooftops |
| `concept-art/palette-lock.png` | Palette Lock | One painted colour strip per character over a single shared lighting rule: teal in shadow, amber in the light |

## Style studies — one city, ten ways to paint it

All ten are separate files in `assets/img/styles/`, built from the **same** drone frame of Śródmieście, so the
composition is identical and only the rendering changes:

`Japanese anime` · `hand-drawn pencil & ink` · `stylized 3D animation` · `realistic digital painting` ·
`comic book / graphic novel` · `watercolour architectural` · `Unreal Engine 5 environment` ·
`semi-realistic animated movie` (= the locked target look) · `architectural concept art` · `photorealistic original`

---

## The website

A single static page with hash navigation — no routing server needed, works on GitHub Pages out of the box.

| Section | Anchor | Contents |
|---|---|---|
| Hero | `#top` | Key art, logline, format metadata, live art count |
| Overview | `#overview` | Project description, fact table, contents index |
| Characters | `#characters` | Five-card strip + five full profiles (portrait, full body, bio, traits, palette, expression study, four-view model sheet) |
| Supporting cast | `#support` | Eight adults outside the group, each with a logline and a role |
| Locations | `#locations` | Editorial grid of twenty-four Warsaw plates, first one featured |
| Backgrounds | `#backgrounds` | Five reusable interior/backdrop plates |
| Scenes | `#scenes` | Thirty-seven alternating large-frame scene illustrations with act labels |
| Teasers | `#teasers` | Six Season 01 teaser cards — one key frame and one hook line each |
| Scenario library | `#library` | All 37 key scenes as screenplay entries: episode, location, cast, goal, conflict, turning point and teaser line — **Open scene** launches a full-screen dossier (synopsis, beats, teaser, cast, screenplay) beside the scene's graphics |
| Acts | `#acts` | Three act cards; entering an act opens its story arc, episode list and auto-growing multimedia gallery |
| Props | `#props` | Four hero objects on the neutral studio ground |
| Vehicles | `#vehicles` | Two vehicle design sheets |
| Style studies | `#styles` | The ten rendering styles of the same frame, in one contact grid |
| Development | `#development` | Concept art + the photographic reference plate |
| Process | `#process` | Behind-the-scenes board and the five-step pipeline |
| Gallery | `#gallery` | Every piece, filterable, masonry, opens the lightbox |

### Contents at a glance

| Category | Count | Folder |
|---|---|---|
| Poster | 1 | `poster/` |
| Characters (portrait + full body + expression) | 5 + 5 + 5 | `characters/portraits/`, `characters/full-body/`, `characters/expressions/` |
| Four-view model sheets | 5 | `characters/turnarounds/` |
| Pose sheets (5 figures each) | 5 | `characters/poses/` |
| Expression sheets (8 faces each) | 5 | `characters/expressions-sheets/` |
| Supporting cast | 8 | `characters/portraits/` |
| Props & hero objects | 7 | `props/` |
| Vehicle designs | 3 | `vehicles/` |
| Locations | 24 | `locations/` |
| Background plates | 5 | `backgrounds/` |
| Character extras (solo + group) | 23 | `characters/extras/` |
| Keyframes | 75 | `keyframes/` |
| Scene illustrations | 37 | `scenes/` |
| Style studies | 10 | `styles/` |
| Concept art | 3 | `concept-art/` |
| Behind the scenes | 2 | `behind-the-scenes/` |
| Reference plates | 3 | `reference/` |
| Key art | 1 | `cover/` |
| **Total (`assets/img/`)** | **182** | |
| Auto-linked act & scene media | 58 (+7 MP4) | `assets/media/acts/act-1…3/` (`46` + 7 MP4 / `7` / `5`; incl. `40` scene-linked Act I shots + 7 MP4 across Ep 1–3) |
| Series logo proposals & boards | 41 | `assets/media/logos/` (selected Style #02 frameless pack: 4 dark + 8 true 32-bit RGBA transparent PNGs + 20 R1/R2 proposals + 9 composed boards incl. `board-09` RGBA showcase & Mega 20) |
| Character lock & casting (`Tusz 3D` + R1/R2) | 38 | `assets/media/characters/` (`ink3d/`: locked final **Tusz 3D** master portraits for Kuba/Mila/Antek/Nina matching Zosia `#06` + Zosia full-body, 90° profile, rear 3/4, laughter close-up + 3 production boards `board-ink3d-01..03.jpg`; plus R1/R2 archive of 20 `896×1200` PNGs & `board-char-01..07.jpg`) |
| **Combined portfolio frames** | **319** (+7 MP4) | All full-resolution originals (`326` items in `catalog.html`) |

**Design** — near-black surface (`#0a0c0f`), warm amber accent (`#e5a340`), teal secondary
(`#4e9d95`), condensed display type over a neutral body face. Motion is limited to short, purposeful
transitions and disabled entirely under `prefers-reduced-motion`.

**Appearance (8 layouts × 8 palettes)** — a floating dock, bottom-right on both pages (`index.html`
and `catalog.html`), switches between **8 page layouts** (Classic, Editorial, Compact, Gallery wide,
Brutalist, Soft round, Screening room, Poster) and **8 color palettes** (Cinematic Noir, Paper
Editorial, Sepia Archive, Midnight Petrol, Propaganda Oxblood, Forest Brass, Neon Dusk, Mono Slate).
Layouts re-rhythm the page (measure, gutters, section spacing, radii, display type, header chrome);
palettes redefine the whole surface/ink/accent ramp. Selections persist in `localStorage`
(`wf-layout` / `wf-theme`), apply before first paint (no flash) and follow the PL/EN chrome language.
Implementation: `assets/css/themes.css` + `assets/js/switcher.js` on top of the base stylesheets,
which default to Classic + Noir.

**Behaviour**
- Lightbox viewer: full-size WebP, title, caption, position counter, download, `←`/`→`/`Esc` keys,
  focus returned to the trigger on close.
- Gallery category filter.
- Sticky header with scroll-spy on the current section.
- Mobile drawer navigation below 900 px.
- Every image is lazy-loaded with explicit `width`/`height` (no layout shift) and served through
  `srcset` (720 px / 1400 px WebP).
- **Polish / English:** the PL|EN toggle in the header switches the whole page between English and
  Polish without reloading. The choice is saved (`localStorage`) and can be deep-linked with
  `?lang=pl` / `?lang=en`; with neither, the browser language decides. Polish copy lives in
  `project.json` as `<field>_pl` twins of the English fields, and the UI strings in the `UI`
  dictionary in `assets/js/site.js` — the loaded data copy is localized in place, so the renderers
  stay language-agnostic.
- **Scenario library:** every entry in `assets/data/project.json` `scenes[]` carries `episode`,
  `location`, `characters`, `synopsis`, `beats` (goal / conflict / turning point) and a one-line
  `teaser` (each with a `_pl` twin). Scenes flagged `teaserCard` additionally appear in the Teasers
  section near the top of the page. The Scenes section itself is expanded the same way (synopsis, beats, cast and the full scene text in a
  `<details>` block), and the complete screenplay is generated from the same data into `SCENARIUSZ.md`
  (Polish) and `SCENARIO.md` (English) with `python3 tools/build_scenario.py` — both files are linked
  from the Scenes and Scenario library sections and follow the active page language.
- **Acts:** `project.json` `acts[]` defines the three acts (episode ranges, tagline, long description,
  themes — each with a `_pl` twin). The Acts section (`#acts`) renders one card per act; clicking
  "Enter the act" (or any act label in Scenes / Teasers / Scenario library) opens that act's detail:
  full text, themes, its episodes and a multimedia gallery. The gallery combines the act's scene
  stills with whatever lives in `assets/media/acts/act-<n>/` — the Pages workflow runs
  `tools/build_media.py` on every deploy to regenerate `assets/data/media-manifest.json` from the
  folder contents, so new frames (PNG/JPG/WebP/GIF/AVIF/SVG) and clips (MP4/WebM/MOV/M4V/OGV)
  publish with no code changes. A clip's poster comes from a same-named image next to it.
- **Character extras:** profiles carry extra generated frames (`characters[].extras` in
  `project.json`, files under `assets/img/characters/extras/`): action poses, expressions,
  childhood versions of the five and group shots (`groupArt`). They render as a "More frames"
  grid inside each profile, open in the lightbox, and appear in the full gallery under the
  Extras filter. Scene frames for acts live in `assets/media/acts/act-<n>/` (see above).

---

## Working on it locally

Any static server works; the page fetches its JSON, so `file://` will not do.

```bash
cd WARSAW-FIVE
python3 -m http.server 5300 --bind 0.0.0.0
# open http://localhost:5300/
```

### Tests

Every suite runs without a browser. `jsdom` is needed only by the DOM tests; the
workflow [`.github/workflows/tests.yml`](.github/workflows/tests.yml) installs it
on the runner, and runs the same commands on every push and pull request.

```bash
python3 tests/city-reborn-check.py        # the evidence gate's own tests (24)
python3 tests/place-pages.py              # permanent place pages (24)
python3 tests/build-idempotent.py         # a second build must not touch the tree (5)
python3 tools/check_city_reborn.py        # the gate on the real archive
python3 tools/check_site.py               # manifests, dead links, orphan pages
node --test tests/cinematic.test.mjs      # FIVE VOICES engines (59)
npm i jsdom                               # only for the DOM suites below
node tests/warsaw-map.mjs                 # WARSAW MAP app (map, card, reconstructions)
node tests/warsaw-map-real.mjs            # same map with the real Leaflet 1.9.4
node tests/warsaw-map-production.mjs      # production panel: frames, assignments
node tests/gallery.mjs                    # gallery: dossier links, dimensions
node --test tests/cinematic-a11y.mjs      # game contrast, focus, poster frame
node tests/cinematic-controls.mjs         # game controls and credits
node tests/cinematic-ui.mjs               # the game interface
node tests/cinematic-deeplink.mjs         # ?place=<id> from CITY REBORN into the game
node tests/uwm_test.mjs                  # Universal Website Modifier (66)
python3 -m http.server 5310 &
node tests/city-reborn.mjs http://127.0.0.1:5310/city-reborn/    # archive e2e (60)
python3 -m http.server 5300 &
node tests/e2e.mjs http://127.0.0.1:5300/          # the portfolio page (153)
node tests/flow.mjs http://127.0.0.1:5300/flow/    # FLOW catalogue (38)
node tests/studio.mjs http://127.0.0.1:5300/studio/ # asset studio (86)
```

The numbers in those suites are read from the data (`studio-index.json`,
`project.json`, `shots.json`), not written into the test — adding a frame or
a style is supposed to change the count, not break the suite.

`tests/build-idempotent.py` is worth a word: it copies the repo through
`git archive` into a temp directory, runs the six catalogue builders twice and
fails if the second run changes a single byte. It exists because the builders
used to re-date published files and rank ties by `PYTHONHASHSEED`.

The archive test also runs with `CITY_REBORN_ANCHOR=pkin`, which boots the page
against a copy of the catalogue where the plate is anchored in the city map —
that is how the map link is checked without editing published data.

### Rebuilding image derivatives

Run this after adding or replacing any PNG in `assets/img/`:

```bash
python3 tools/build_assets.py
```

It writes `assets/thumbs/**` (720 px + 1400 px WebP), `assets/img-webp/**` (full-size WebP) and
refreshes `assets/js/image-manifest.json`. Every derivative keeps the source aspect ratio exactly — the
build crops nothing. (Character art used to be forced into a 4:5 frame, which cut the background out of wide
compositions; that is gone, and the check suite now rejects it.)

### Adding media to an act or scene

Drop files into `assets/media/acts/act-<A>/ep<EE>-sc<SS>-<scene-id>/` using the naming convention
`a<AA>-e<EE>-s<SS>-<KK>-<slug>.png` (with an optional bilingual `captions.json`) and push — see
`assets/media/acts/README.md` and `WORKFLOW.md`. The Pages workflow runs pure-stdlib
`python3 tools/build_media.py` on deploy, automatically attaching new frames/clips to the act
gallery, the matching Scenario Library card filmstrip (`#library`), and the Scene Dossier viewer.
To refresh locally:

```bash
python3 tools/build_media.py
```

### FIVE VOICES — the film game

`cinematic/` is **FIVE VOICES**, an interactive film in the WARSAW FIVE universe, Season 01:
*Ulica Pięciu Głosów*. Four missions, choices that persist, evidence and deductions, relationship
thresholds, several endings, versioned save/load, captions and opt-in narration.

The rules live in [`PROJECTS.md`](PROJECTS.md): the **brand** is short and uppercase (`FIVE VOICES`,
like `FLOW` and `CITY REBORN`), the **work title** stays Polish (*Ulica Pięciu Głosów*), and the
**folder** `cinematic/` is a stable URL contract. Engines are separate modules
(`js/engines/*-engine.js`) so new multimedia layers — FMV beats, a dynamic score, a run trailer —
are added without touching the UI wiring. On screen the game describes itself: a **situation strip**
(place, hour, phase of the night, tension, evidence, objectives) reacts to every scene, an **atlas**
menu maps the six places of the season with a storyboard of the current mission's frames, and the
narration enters **word by word** without cutting the line in half or fighting the auto-advance.
Project doc: [`cinematic/README.md`](cinematic/README.md).

### CITY REBORN — rebuilding war-damaged cities

`city-reborn/` turns an archival photograph of a destroyed city into three reconstructions of
*the same place*: historical, modern and future. The photograph is the reference — the framing,
street axis, building masses and landmarks stay put; only the damage is repaired.

```bash
python3 tools/city_reborn.py doctor                       # which model (if any) is connected
python3 tools/city_reborn.py ingest ~/photo.jpg --city warsaw --district srodmiescie --date 1945
python3 tools/city_reborn.py prompts <plate-id>           # exactly what goes to the model
python3 tools/city_reborn.py generate <plate-id> --variant all
python3 tools/city_reborn.py publish                      # rebuild data/catalog.json
```

Generation needs a key — `GEMINI_API_KEY`, `OPENAI_API_KEY` or a ComfyUI workflow; without one the
command refuses with exit code 3 and prints the configuration, so nothing is ever filled with stock
imagery. For the browser workflow (upload, assign, generate) run the local bridge:
`python3 tools/city_reborn_server.py` → `http://127.0.0.1:8765/city-reborn/`. The static Pages build
stays read-only: gallery, comparison and downloads, with the exact CLI command shown for uploads.
Details, data model and limits: [`city-reborn/README.md`](city-reborn/README.md).

### Adding FLOW clips

`flow/` is the source of truth for the FLOW clips — the production MP4s kept outside the act drop-zone
(camera transitions, trailer cuts, tram and bridge motion references). Drop the `*.mp4` into `flow/`,
add a poster with the **same stem** (`<name>.jpg`, a frame grab works fine) and run the chain:

```bash
python3 tools/build_video_manifest.py   # probes the clips, category "flow"
python3 tools/build_media.py            # media-manifest + catalog deck
python3 tools/build_studio_index.py     # studio FLOW catalog
python3 tools/build_flow_manifest.py    # the trailer-room catalogue (18 films + 10 clips)
python3 tools/build_flow_page.py        # renders the static cards + inlined data into flow/index.html
```

`tools/build_video_manifest.py` indexes every MP4 it finds in `flow/`, probes width/height/fps/duration
from the MP4 boxes and marks it `category: "flow"`. The clip then appears in: the **FLOW CLIPS**
category of the [`flow/`](flow/) trailer room, the FLOW source tab and slider deck in
[`catalog.html`](catalog.html), and the FLOW filter in [`video.html`](video.html). Bilingual titles and
notes are curated in the `FLOW_CLIPS` table at the top of `tools/build_video_manifest.py`; a new file
without an entry still works, using its filename as the title. Folder conventions live in
[`flow/README.md`](flow/README.md).

`flow/index.html` is deliberately **static-first**: every film is a real `<a href="…mp4">` card rendered
at build time, the catalogue is inlined as JSON, and `flow.js` only adds the player, filters and layouts
on top. Nothing is fetched at runtime, so a blocked script, a cached JSON file or an old browser can no
longer leave the page empty. `node tests/flow.mjs <url>` checks all three layers.

### Tests

```bash
# with the server above running
node tests/e2e.mjs http://127.0.0.1:5300/
node tests/flow.mjs http://127.0.0.1:5300/flow/
node tests/studio.mjs http://127.0.0.1:5300/studio/
node tools/check_assets.mjs
```

The end-to-end test loads the real page in jsdom, runs the real `site.js`, and asserts that every
section rendered, every referenced image resolves, the filters work and the lightbox opens, pages and
closes. It also walks **every `[data-art]` trigger** one at a time and checks that none of them show
arrow buttons that do nothing — a viewer with a single frame must hide its arrows instead. `check_assets.mjs`
verifies the data → file mapping without a browser.

### Viewer behaviour

The lightbox is a *collection* viewer, not a single-image viewer. Clicking a portrait, a full-body
design, an expression study or a model sheet opens that character's whole set and lands on the frame you
clicked; clicking a prop, a vehicle, a location, a scene or a piece of concept art opens that whole
category. So the arrows always have somewhere to go.

**Nothing is ever cropped.** Every artwork frame — portraits, full bodies, model sheets, pose sheets,
locations, scenes, props, vehicles, posters — shows the whole image, with the frame taking the image's own
aspect ratio. Where a layout slot cannot match an image's ratio, the image is letterboxed on a dark ground
rather than cut. The viewer loads the **full original file**, not a cropped thumbnail, so what you click is
exactly what you get at full screen. The only intentional `cover` left in the stylesheet is the full-bleed
hero backdrop, which is a background by design — and \`tests/e2e.mjs\` fails if any other rule reintroduces a
crop, or if any artwork image is stretched to fill a fixed box.

Navigation: **← →** keys, the two round buttons, and a horizontal **swipe** on touch. Neighbouring frames
are preloaded so a tap switches immediately instead of appearing to stall. `Tab` is trapped inside the
dialog, `Esc` closes it, and focus returns to whatever you clicked. A one-frame collection (the single
drone reference plate) hides its arrows rather than showing dead controls.

---

## Publication

GitHub Pages serves this repository from the `main` branch root, so this folder is published as
`/01/WARSAW-FIVE/` exactly as committed. There is **no build step at deploy time** — what is in the
repository is what is online.

- All asset paths inside `index.html` are **relative** (`assets/...`), so the site works both at
  `/01/WARSAW-FIVE/` and at a domain root.
- `.nojekyll` exists at the repository root, so folders are served verbatim.
- After any asset change: rebuild derivatives, commit, push, then hard-refresh (Pages caches for a few
  minutes).

---

## Production notes & honesty

- Every image in this package was produced for this project. No third-party stock art is used.
- **Resolution:** the image pipeline outputs at production *preview* resolution (roughly 1376 px on the
  long edge). The site therefore ships WebP derivatives at 720/1400 px, which is what is displayed; the
  full-size WebP is what the lightbox opens. We do not label anything as 4K, and we do not upscale.
  Full-resolution masters, once rendered, drop into the same filenames and only `build_assets.py` needs
  to run again.
- **Style consistency:** locations and scenes are generated from a locked landmark list (Palace of
  Culture with its clock tower and spire right of centre, the twisted glass tower to its left, the station
  hall far left, the roundabout, tram tracks, lawn squares) so the city reads as the same place in every
  frame.
- The series itself is fiction. Real Warsaw landmarks are used as setting; the story, characters and
  events are invented.

---

© 2026 Adrian Miki Studio. All artwork original to this project.

## Licencja i prace w toku

**Grafiki:** strona ładuje derivatywy webp z `assets/img-webp/` (31 MB). Oryginały PNG
(`assets/img/`, 606 MB) nie są już w repozytorium — są w historii git i w Release
`masters-v1` (archiwum do wgrania ręcznie, patrz `docs/REPO_WEIGHT.md`), a narzędzia piszą
do tego folderu lokalnie. Tak samo wallpapery: galeria pokazuje JPG z `assets/media/wallpapers/`,
a PNG 3840×2160 leżą w Release `wallpapers-v1`. Pilnuje tego `tests/site-assets.mjs`.

Kod jest na licencji **MIT** (plik `LICENSE`). Fabuła, dialogi, keyframe'y, filmy,
nagrania lektora i dźwięk to **dzieła autorskie — wszelkie prawa zastrzeżone**: repozytorium
jest portfolio, nie biblioteką assetów. Fonty w `cinematic/fonts/` są na licencji SIL OFL 1.1
(Cormorant Garamond, Manrope, DM Mono, Caveat — przez Fontsource), więc lecą z nami offline,
bez pytania Google o zgodę.

Testy: `npm install --no-save jsdom && node tests/run-all.mjs` — 74 testy jednostkowe i jedenaście
suit jsdom (532 asercje). `package.json` celowo nie jest w repo (`.gitignore`: narzędzia testowe
instaluje się lokalnie), więc CI dokłada `jsdom@31` jedną komendą i uruchamia ten sam plik.

