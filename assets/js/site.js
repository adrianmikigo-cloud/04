/* ==========================================================================
   WARSAW MAP — portfolio runtime
   Vanilla ES module. Renders every section from assets/data/project.json and
   drives the navigation, filters and lightbox. No dependencies.
   ========================================================================== */

const IMG = 'assets/img-webp/';
const THUMBS = 'assets/thumbs/';

/* Unified character art — single source of truth: assets/media/characters/.
   Main-five imagery (portrait, full body, back/profiles, turnaround board,
   Zosia's expression) resolves ONLY there (v01 Painterly Ink portraits +
   expansion full-body views), never to assets/img/characters/. Keys that
   have no unified equivalent (pose/expression sheets, extras) fall back to
   the unified portrait via unifiedCharArt(), and their blocks are hidden
   in the renderers below. */
const CHAR_ART = {
  'zosia-wisniewska': {
    portrait: 'assets/media/characters/char-01-zosia-v01-painterly-ink.png',
    fullbody: 'assets/media/characters/char-01-zosia/full_body/char-01-zosia_view-front_fullbody.jpg',
    back: 'assets/media/characters/char-01-zosia/full_body/char-01-zosia_view-back_fullbody.jpg',
    left: 'assets/media/characters/char-01-zosia/full_body/char-01-zosia_view-left-profile_fullbody.jpg',
    right: 'assets/media/characters/char-01-zosia/full_body/char-01-zosia_view-right-profile_fullbody.jpg',
    turnaround: 'assets/media/characters/char-01-zosia/full_body/char-01-zosia_turnaround-4views_board.jpg',
    expression: 'assets/media/characters/ink3d/ink3d-01-zosia-expr-laugh.jpg',
  },
  'kuba-nowak': {
    portrait: 'assets/media/characters/char-02-kuba-v01-painterly-ink.png',
    fullbody: 'assets/media/characters/char-02-kuba/full_body/char-02-kuba_view-front_fullbody.jpg',
    back: 'assets/media/characters/char-02-kuba/full_body/char-02-kuba_view-back_fullbody.jpg',
    left: 'assets/media/characters/char-02-kuba/full_body/char-02-kuba_view-left-profile_fullbody.jpg',
    right: 'assets/media/characters/char-02-kuba/full_body/char-02-kuba_view-right-profile_fullbody.jpg',
    turnaround: 'assets/media/characters/char-02-kuba/full_body/char-02-kuba_turnaround-4views_board.jpg',
  },
  'mila-kowalczyk': {
    portrait: 'assets/media/characters/char-03-mila-v01-painterly-ink.png',
    fullbody: 'assets/media/characters/char-03-mila/full_body/char-03-mila_view-front_fullbody.jpg',
    back: 'assets/media/characters/char-03-mila/full_body/char-03-mila_view-back_fullbody.jpg',
    left: 'assets/media/characters/char-03-mila/full_body/char-03-mila_view-left-profile_fullbody.jpg',
    right: 'assets/media/characters/char-03-mila/full_body/char-03-mila_view-right-profile_fullbody.jpg',
    turnaround: 'assets/media/characters/char-03-mila/full_body/char-03-mila_turnaround-4views_board.jpg',
  },
  'antek-zielinski': {
    portrait: 'assets/media/characters/char-04-antek-v01-painterly-ink.png',
    fullbody: 'assets/media/characters/char-04-antek/full_body/char-04-antek_view-front_fullbody.jpg',
    back: 'assets/media/characters/char-04-antek/full_body/char-04-antek_view-back_fullbody.jpg',
    left: 'assets/media/characters/char-04-antek/full_body/char-04-antek_view-left-profile_fullbody.jpg',
    right: 'assets/media/characters/char-04-antek/full_body/char-04-antek_view-right-profile_fullbody.jpg',
    turnaround: 'assets/media/characters/char-04-antek/full_body/char-04-antek_turnaround-4views_board.jpg',
  },
  'nina-sokolowska': {
    portrait: 'assets/media/characters/char-05-nina-v01-painterly-ink.png',
    fullbody: 'assets/media/characters/char-05-nina/full_body/char-05-nina_view-front_fullbody.jpg',
    back: 'assets/media/characters/char-05-nina/full_body/char-05-nina_view-back_fullbody.jpg',
    left: 'assets/media/characters/char-05-nina/full_body/char-05-nina_view-left-profile_fullbody.jpg',
    right: 'assets/media/characters/char-05-nina/full_body/char-05-nina_view-right-profile_fullbody.jpg',
    turnaround: 'assets/media/characters/char-05-nina/full_body/char-05-nina_turnaround-4views_board.jpg',
  },
};
const CHAR_DIMS = {
  portrait: [896, 1200], fullbody: [896, 1200], back: [896, 1200],
  left: [896, 1200], right: [896, 1200], turnaround: [3084, 1070], expression: [896, 1200],
};
function unifiedFor(c) {
  return (c && CHAR_ART[c.slug || c.id]) || null;
}
function unifiedCharArt(key) {
  const m = /^characters\/(portraits|full-body|turnarounds|expressions|poses|expressions-sheets|extras|views)\/(.+)$/.exec(key);
  if (!m) return null;
  const slug = Object.keys(CHAR_ART).find((s) => m[2].startsWith(s));
  if (!slug) return null;
  const map = CHAR_ART[slug];
  let kind = 'portrait';
  if (m[1] === 'full-body') kind = 'fullbody';
  else if (m[1] === 'turnarounds') kind = 'turnaround';
  else if (m[1] === 'expressions' && map.expression) kind = 'expression';
  else if (m[1] === 'views') {
    if (m[2].endsWith('-back.png')) kind = 'back';
    else if (m[2].endsWith('-left.png')) kind = 'left';
    else if (m[2].endsWith('-right.png')) kind = 'right';
  }
  const src = map[kind] || map.portrait;
  const dims = CHAR_DIMS[kind] || [896, 1200];
  // The canonical character art lives under assets/media/characters/, never
  // assets/img/, so `art()` cannot derive a WebP for it. studio thumbs already
  // exist for every file (tools/build_studio_thumbs.py); prefer them so a
  // portrait card does not pull a multi-megabyte PNG. `direct` keeps the <img>
  // path (no srcset) — src itself is now the light file.
  const erp = src.startsWith('assets/') ? src.slice('assets/'.length) : null;
  const light = erp ? 'assets/studio/thumbs/assets/' + erp.replace(/\.[a-z0-9]+$/i, '.webp') : null;
  const light2x = erp ? 'assets/studio/thumbs/assets/' + erp.replace(/\.[a-z0-9]+$/i, '@2x.webp') : null;
  return {
    src, thumb: light || src, thumb2x: light2x || light || src, webp: light || src,
    width: dims[0], height: dims[1], direct: true, light: light || src,
  };
}

/** @type {any} */
let DATA = null;
/** @type {Record<string, {thumb:string,thumb2x:string,webp:string,width:number,height:number}>} */
let MANIFEST = {};

/** Act multimedia manifest (assets/data/media-manifest.json), generated from assets/media/acts/. */
let MEDIA = { acts: {} };
/** Currently open act number (1–3). */
let CURRENT_ACT = 1;

const $ = (sel, root = document) => /** @type {HTMLElement|null} */ (root.querySelector(sel));
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

/* ---------- helpers ------------------------------------------------------ */

const esc = (value) =>
  String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/** Resolve an image key (e.g. "scenes/foo.png") to its derivatives. */
function art(key) {
  const clean = String(key).replace(/^assets\/img\//, '');
  const unified = unifiedCharArt(clean);
  if (unified) return unified;
  const m = MANIFEST[clean];
  const base = clean.replace(/\.png$/i, '');
  const fallback = {
    src: IMG + base + '.webp',
    thumb: THUMBS + base + '.webp',
    thumb2x: THUMBS + base + '@2x.webp',
    webp: 'assets/img-webp/' + base + '.webp',
    width: 1600,
    height: 900,
  };
  return { ...fallback, ...(m || {}) };
}

/**
 * Responsive <picture> markup: WebP srcset for modern browsers, PNG as the
 * fallback, explicit width/height so nothing shifts while loading.
 *
 * @param {string} key manifest key, e.g. "scenes/scene-01-night-tram-chase.png"
 * @param {object} opts
 */
function picture(key, { alt = '', sizes = '100vw', loading = 'lazy', cls = '', priority = false } = {}) {
  const a = art(key);
  if (a.direct) {
    return `<img src="${a.src}" width="${a.width || 896}" height="${a.height || 1200}" alt="${esc(alt)}" loading="${priority ? 'eager' : loading}" decoding="async"${cls ? ` class="${cls}"` : ''} data-full="${a.src}">`;
  }
  const w = a.width || 1600;
  const h = a.height || 900;
  const srcset = `${a.thumb} 720w, ${a.thumb2x} 1400w`;
  return `<picture>
      <source type="image/webp" srcset="${srcset}" sizes="${sizes}">
      <img src="${a.src}" width="${w}" height="${h}" alt="${esc(alt)}"
        loading="${priority ? 'eager' : loading}" decoding="async"
        ${cls ? `class="${cls}"` : ''} data-full="${a.webp}">
    </picture>`;
}

/**
 * Inside <picture> the layout rules must target the img, and the wrapper must
 * fill its frame.
 */
function fill(key, opts) {
  return picture(key, { ...opts, cls: ((opts && opts.cls) || '') + ' fill' });
}

/** Build one gallery entry used by the lightbox. */
function entry(key, title, caption, category) {
  const a = art(key);
  return {
    key,
    title,
    caption,
    category,
    thumb: a.thumb,
    thumb2x: a.thumb2x,
    webp: a.webp,
    src: a.src,
    width: a.width,
    height: a.height,
  };
}

/* ---------- i18n (PL / EN) ---------------------------------------------- */
/* English is the base language of project.json. Every translatable field also
   carries a `<field>_pl` twin; when Polish is selected the loaded copy of the
   data is rewritten in place from those twins, so the renderers below stay
   language-agnostic. UI chrome strings live in the UI dictionary. */

let LANG = 'en';
let RAW = null;

const UI = {
  en: {
    "meta.title": "WARSAW MAP — Animated Series · Visual Development",
    "meta.description": "WARSAW MAP — an original animated series set in Warsaw. Character designs, location and environment art, scene illustrations and the full visual development package.",
    "skip": "Skip to content",
    "brand.aria": "WARSAW MAP — home",
    "nav.aria": "Sections",
    "nav.menu": "Menu",
    "nav.characters": "Characters",
    "nav.supporting": "Supporting cast",
    "nav.teasers": "Teasers",
    "nav.locations": "Locations",
    "nav.scenes": "Scenes",
    "nav.library": "Scenario library",
    "nav.acts": "Acts",
    "nav.props": "Props",
    "nav.vehicles": "Vehicles",
    "nav.styles": "Style studies",
    "nav.development": "Development",
    "nav.process": "Process",
    "hero.kicker": "Original animated series · Season 01 in development",
    "hero.meet": "Meet the five",
    "hero.catalog": "Slider & new art",
    "hero.browse": "Browse the gallery",
    "hero.book": "Illustrated book",
    "header.catalog": "Catalog",
    "library.catalogBtn": "Open slider & visual catalog →",
    "footer.catalog": "Catalog & slider",
    "footer.book": "Interactive book",
    "logos.eyebrow": "Series title identity · Selected Style #02 (RGBA) + 10 styles × EN / PL",
    "logos.title": "Logo proposals & selected pack: WARSAW MAP / WARSZAWA MAPA",
    "logos.sub": "Selected Style #02 refined without the outer border in both languages — full dark cartography cards plus true 32-bit RGBA transparent PNGs (classic compass 02b & PKiN spire 02c, clean and map-halo cutouts) — alongside all 20 earlier proposals (Round 1 & Round 2). Click any frame to zoom, or use PNG · RGBA ↓ to download directly.",
    "logos.openSlider": "Open all in slider →",
    "logos.boardsLabel": "Comparison & verification boards",
    "logos.singlesLabel": "Standalone files & transparent RGBA PNGs (1376×768)",
    "logos.cat": "Logo proposals",
    "logos.dlRgba": "Download PNG · RGBA ↓",
    "chars.eyebrow": "LOCKED STYLE: INK-3D (\"Tusz 3D\") · Final main cast, angles, expressions & archive",
    "chars.title": "Character lock sheets: The Five — Final „Tusz 3D” + Zosia Bible",
    "chars.sub": "Approved final rendering direction locked to Zosia #06 (sculpted 3D volume + tactile fabric weave + fine espresso hand-inked contours): unified master portraits for all 5 main heroes (5/5 PASS), panoramic height-scaled team lineup, before/after unification proof, and Production Bible #01 for Zosia (full-body, 90° profile, rear 3/4, joyful laughter close-up) — plus full Round 1 & 2 archive (#01–#20).",
    "chars.openSlider": "Open casting in slider →",
    "chars.boardsLabel": "Comparison sheets",
    "chars.singlesLabel": "Standalone character portraits (896×1200 PNG)",
    "chars.cat": "Character casting",
    "hero.posterAria": "Season one poster",
    "hero.posterTag": "Season 01 · Poster",
    "hero.pieces": "pieces of art",
    "overview.eyebrow": "The project",
    "overview.title": "A city that keeps a map of itself — and someone has been erasing it.",
    "overview.p1": "<strong>WARSAW MAP</strong> follows five teenagers from five different Warsaw districts who discover that the city is drawing a map of its own history. Every street they can name is on it; every street that was demolished is missing.",
    "overview.p2": "This package is the complete visual development for the first season: five character designs with portraits and full-body turnaround poses, twenty-four painted locations, thirty-seven key scene illustrations — one for every key beat of the season — style explorations, concept art and a documented production process.",
    "fact.format": "Format",
    "fact.audience": "Audience",
    "fact.setting": "Setting",
    "fact.status": "Status",
    "side.inside": "What is inside",
    "side.notesTitle": "Production notes",
    "side.notes": "All artwork is original and produced for this project. Images are curated at production preview resolution; full-resolution masters are kept outside the web build.",
    "side.readme": "Read the full project README",
    "characters.eyebrow": "Character design",
    "characters.title": "The Five",
    "characters.sub": "Five kids, five districts, five reasons to lie. Portraits and full-body designs for every member of the ensemble.",
    "support.eyebrow": "Supporting cast",
    "support.title": "The adults in the way",
    "support.sub": "Eight faces outside the group — the keeper, the clerk, the heir, the fighter, the hooligan, the doctor, the plumber and the driver. Nobody here is a villain: they are people with their own version of the city, and one of those versions erases someone.",
    "locations.eyebrow": "Locations & environment",
    "locations.title": "Warsaw, painted",
    "locations.sub": "Twenty-four locations that carry the season. Each one is built from the same photographic reference plate so the city stays consistent from episode to episode.",
    "scenes.eyebrow": "Scene illustrations",
    "scenes.title": "Season 01, frame by frame",
    "scenes.sub": "Key moments painted as finished frames — now expanded with episode, cast, beats and the full scene text for every shot.",
    "teasers.eyebrow": "Teasers",
    "teasers.title": "Sixty seconds that hook you",
    "teasers.sub": "Six hooks from Season 01 — one frame and one line each. Click a teaser to see its frame full size, or open the scenario library below for the full beat.",
    "teasers.animTestCta": "Watch the 2D animation test — The Map Room (28 s)",
    "teasers.animTestNote": "1080p · 24 fps · H.264 + original score & foley · animated from 6 existing plates",
    "library.eyebrow": "Scenario library",
    "library.title": "Season 01, scene by scene",
    "library.sub": "The full screenplay backbone: every key scene with its episode, location, cast, goal, conflict and turning point — plus the teaser line that sells it.",
    "backgrounds.eyebrow": "Backgrounds",
    "backgrounds.title": "Reusable city plates",
    "backgrounds.sub": "Painted once, reused all season. Clean plates with no foreground action, keyed to the same landmark list as every other frame.",
    "props.eyebrow": "Props & hero objects",
    "props.title": "The things they carry",
    "props.sub": "Designed on the same neutral studio ground as the characters, so a prop can be dropped into any shot and still catch the same key light.",
    "vehicles.eyebrow": "Vehicle design",
    "vehicles.title": "How they move through the city",
    "vehicles.sub": "Two vehicles carry the whole season — one that should not exist at 1 a.m., and one that should not be running at all.",
    "styles.eyebrow": "Illustration & style",
    "styles.title": "One city, eleven ways to paint it",
    "styles.sub": "A single drone frame of Śródmieście pushed through eleven rendering styles while the look of the series was still open. Same buildings, same camera, eleven different answers — each one a separate image. The last one is the locked house style, Arcane Oil.",
    "styles.footnote": "Every study keeps the identical composition — Palace of Culture with its clock tower and spire to the right, the twisted glass tower left of centre, the station hall far left, the roundabout, the tram tracks and the lawn squares. Only the rendering changes, which is how the background team compares candidates without losing the location.",
    "development.eyebrow": "Visual development",
    "development.title": "Concept art & reference",
    "development.sub": "The studies that decided the look — including the ones that were rejected.",
    "process.eyebrow": "Behind the scenes",
    "process.title": "How a frame gets made",
    "process.sub": "A short, honest look at the process used for every image in this portfolio.",
    "gallery.eyebrow": "Everything",
    "gallery.title": "Full gallery",
    "gallery.sub": "Every piece in the package. Click any image to view it full size.",
    "gallery.empty": "No images in this category.",
    "gallery.filterAria": "Filter gallery",
    "gallery.all": "All",
    "footer.aria": "Footer",
    "footer.overview": "Overview",
    "footer.styles": "Styles",
    "footer.gallery": "Gallery",
    "footer.note": "Visual development package",
    "footer.legal": "Adrian Miki Studio. All artwork original to this project.",
    "lb.label": "Image viewer",
    "lb.download": "Download",
    "lb.close": "Close viewer",
    "lb.prev": "Previous image",
    "lb.next": "Next image",
    "boot.error": "Project data could not be loaded. If you opened this file directly, serve it over HTTP instead.",
    "ov.characters": "Character designs",
    "ov.portraits": "Portraits",
    "ov.supporting": "Supporting cast",
    "ov.modelsheets": "Model sheets",
    "ov.locations": "Locations & environments",
    "ov.scenes": "Scene illustrations",
    "ov.backgrounds": "Background plates",
    "ov.expressions": "Expression studies",
    "ov.props": "Props & hero objects",
    "ov.vehicles": "Vehicle designs",
    "ov.styles": "Style studies",
    "ov.concept": "Concept art studies",
    "char.portraitTag": "Portrait",
    "char.fullBodyTag": "Full body",
    "char.modelSheet": "Model sheet · four views",
    "char.poseSheet": "Pose study · five figures",
    "char.exprSheet": "Expression study · eight faces",
    "char.years": "years old",
    "char.expression": "Expression",
    "char.paletteAria": "Character colour palette",
    "char.portraitAria": "View {name} portrait full size",
    "char.bodyAria": "View {name} full-body design full size",
    "char.turnaroundAria": "View the {name} four-view model sheet full size",
    "char.sheetAria": "View {name} — {label} full size",
    "char.extras": "More frames",
    "char.moreViews": "More views",
    "char.viewBack": "Back view",
    "char.viewLeft": "Left profile",
    "char.viewRight": "Right profile",
    "alt.portraitOf": "Portrait of",
    "alt.characterPortrait": "Character portrait of",
    "alt.viewFull": "View {name} full size",
    "alt.locationAlt": "{name}, {district}, Warsaw",
    "scene.inProduction": "In production",
    "scene.pendingNote": "This frame is still in the paint queue.",
    "scene.pendingAria": "{title} — illustration in production",
    "scene.word": "Scene",
    "scene.viewFrame": "View the illustration {title} full size",
    "scene.open": "Open scene",
    "duo.inProductionAria": "{title} — in production",
    "plate.seamless": "Seamless reuse",
    "prop.storyObject": "Story object",
    "style.renderingOf": "{title} rendering of Śródmieście, Warsaw",
    "style.openAria": "Open style study {title} full size",
    "reference.fallback": "Reference plate",
    "process.bts": "Behind the scenes",
    "gal.charCaption": "Character design, full figure",
    "gal.turnaroundCaption": "Four-view turnaround: front, three-quarter, profile, back",
    "gal.posesCaption": "Five full-body poses · {note}",
    "gal.exprsCaption": "Eight head studies · {note}",
    "gal.exprCaption": "Expression study · {note}",
    "gal.keyArtTitle": "Key Art — Warsaw at Dusk",
    "gal.keyArtCaption": "Main series key art",
    "gal.modelSheet": "Model Sheet",
    "gal.poseSheet": "Pose Sheet",
    "gal.exprSheet": "Expression Sheet",
    "gal.styleCaption": "Style study · Śródmieście",
    "gallery.openAria": "Open {title} full size",
    "cat.Characters": "Characters",
    "cat.Locations": "Locations",
    "cat.Scenes": "Scenes",
    "cat.Backgrounds": "Backgrounds",
    "cat.Keyframes": "Keyframes",
    "cat.Styles": "Styles",
    "cat.Concept art": "Concept art",
    "cat.Process": "Process",
    "cat.Reference": "Reference",
    "cat.Props": "Props",
    "cat.Vehicles": "Vehicles",
    "cat.Cast": "Cast",
    "cat.Extras": "Extras",
    "cat.Cover": "Cover",
    "trait.Wants": "Wants",
    "trait.Fears": "Fears",
    "trait.Flaw": "Flaw",
    "trait.Signature": "Signature",
    "teaser.openAria": "View teaser frame {title} full size",
    "teasers.cta": "Open in the scenario library",
    "library.episode": "Episode",
    "library.epShort": "Ep",
    "library.sceneShort": "Sc.",
    "library.goal": "Goal",
    "library.conflict": "Conflict",
    "library.turn": "Turning point",
    "library.cast": "Cast",
    "library.filterAria": "Filter scenario library by act and episode",
    "library.allActs": "All acts",
    "library.allEps": "All episodes",
    "library.withMedia": "With extra frames ({n})",
    "library.summary": "{shown} scenes · {linked} auto-linked frames",
    "library.framesBadge": "+{n} frames",
    "library.framesLabel": "Scene frames ({n})",
    "library.dropLabel": "Auto-media folder & name",
    "library.openShot": "Open shot {title} in scene dossier",
    "library.empty": "No scenes match this filter.",
    "scene.fullScenario": "Full screenplay (Markdown)",
    "scene.readFull": "Read the full scene",
    "act.word": "Act",
    "act.enter": "Enter the act",
    "act.episodes": "Episodes {range}",
    "act.media": "Multimedia",
    "act.counts": "{v} videos · {i} images",
    "act.episodeList": "Episodes in this act",
    "act.themes": "Themes",
    "act.mediaHint": "New frames and clips appear here and in the matching Scenario library scene automatically — drop files into assets/media/acts/act-{n}/ (or subfolder epEE-scSS-scene-id/ named a0{n}-eEE-sSS-KK-slug.png) and they publish on the next deploy.",
    "act.openAria": "Open Act {n}: {title}",
    "act.openImageAria": "Open act frame {title} full size",
    "act.sceneLink": "Ep {ep} · Sc. {sc}",
  },
  pl: {
    "meta.title": "WARSAW MAP — serial animowany · rozwój wizualny",
    "meta.description": "WARSAW MAP — oryginalny serial animowany osadzony w Warszawie. Projekty postaci, lokacje i scenografie, ilustracje scen oraz cały pakiet rozwoju wizualnego.",
    "skip": "Przejdź do treści",
    "brand.aria": "WARSAW MAP — strona główna",
    "nav.aria": "Sekcje",
    "nav.menu": "Menu",
    "nav.characters": "Postacie",
    "nav.supporting": "Bohaterowie drugoplanowi",
    "nav.teasers": "Zajawki",
    "nav.locations": "Lokacje",
    "nav.scenes": "Sceny",
    "nav.library": "Biblioteka scenariusza",
    "nav.acts": "Akty",
    "nav.props": "Rekwizyty",
    "nav.vehicles": "Pojazdy",
    "nav.styles": "Studia stylu",
    "nav.development": "Rozwój wizualny",
    "nav.process": "Proces",
    "hero.kicker": "Oryginalny serial animowany · Sezon 01 w produkcji",
    "hero.meet": "Poznaj piątkę",
    "hero.catalog": "Slider i nowe grafiki",
    "hero.browse": "Przeglądaj galerię",
    "hero.book": "Księga ilustrowana",
    "header.catalog": "Katalog",
    "library.catalogBtn": "Otwórz slider i katalog grafik →",
    "footer.catalog": "Katalog i slider",
    "footer.book": "Księga online",
    "logos.eyebrow": "Identyfikacja serii · Wybrany Styl #02 (RGBA) + 10 stylów × EN / PL",
    "logos.title": "Logo serii i wybrany pakiet: WARSAW MAP / WARSZAWA MAPA",
    "logos.sub": "Wybrany kierunek (Styl #02) dopracowany bez zewnętrznej ramki w dwóch językach — ciemne plansze z mapą oraz prawdziwe pliki PNG 32-bit RGBA na przezroczystym tle (02b klasyczny kompas i 02c z iglicą PKiN, czyste i z halo mapy) — wraz ze wszystkimi 20 wcześniejszymi propozycjami (Runda 1 i 2).",
    "logos.openSlider": "Otwórz w sliderze →",
    "logos.boardsLabel": "Plansze zbiorcze i testowe",
    "logos.singlesLabel": "Pojedyncze pliki i wersje przezroczyste RGBA (1376×768)",
    "logos.cat": "Propozycje logo",
    "logos.dlRgba": "Pobierz PNG · RGBA ↓",
    "chars.eyebrow": "ZABLOKOWANY STYL: TUSZ 3D · Ostateczna piątka, kąty, mimika i archiwum castingu",
    "chars.title": "Ostateczne postacie: Główna Piątka — „Tusz 3D” + Biblia Zosi",
    "chars.sub": "Wybrany kierunek ostateczny oparty na wzorcu Zosi #06 (aksamitny wolumen 3D + mikrofaktury tkanin + cienki kontur espresso): ujednolicone portrety master całej piątki (5/5 PASS), wspólna plansza ze skalą wzrostu, dowód ujednolicenia PRZED/PO oraz Biblia produkcyjna #01 dla Zosi (pełna sylwetka, profil 90°, tył 3/4, szczery śmiech) — poniżej pełne archiwum Rund 1 i 2 (#01–#20).",
    "chars.openSlider": "Otwórz casting w sliderze →",
    "chars.boardsLabel": "Plansze porównawcze",
    "chars.singlesLabel": "Pojedyncze portrety kandydatów (896×1200 PNG)",
    "chars.cat": "Casting postaci",
    "hero.posterAria": "Plakat pierwszego sezonu",
    "hero.posterTag": "Sezon 01 · Plakat",
    "hero.pieces": "dzieł sztuki",
    "overview.eyebrow": "Projekt",
    "overview.title": "Miasto, które trzyma własną mapę — a ktoś ją wymazuje.",
    "overview.p1": "<strong>WARSAW MAP</strong> opowiada o pięciorgu nastolatków z pięciu różnych dzielnic Warszawy, którzy odkrywają, że miasto rysuje mapę własnej historii. Każda ulica, którą potrafią nazwać, na niej jest; każdej ulicy, którą zburzono, na niej brakuje.",
    "overview.p2": "Ten pakiet to kompletny rozwój wizualny pierwszego sezonu: projekty pięciorga postaci z portretami i pozami obrotowymi całego ciała, dwadzieścia cztery namalowane lokacje, trzydzieści siedem kluczowych ilustracji scen — po jednej na każdy kluczowy beat sezonu — studia stylu, sztuka koncepcyjna i udokumentowany proces produkcji.",
    "fact.format": "Format",
    "fact.audience": "Widownia",
    "fact.setting": "Miejsce akcji",
    "fact.status": "Status",
    "side.inside": "Co jest w środku",
    "side.notesTitle": "Uwagi produkcyjne",
    "side.notes": "Cała grafika jest oryginalna i powstała na potrzeby tego projektu. Obrazy są prezentowane w rozdzielczości podglądu produkcyjnego; oryginały w pełnej rozdzielczości znajdują się poza wersją internetową.",
    "side.readme": "Przeczytaj pełny README projektu",
    "characters.eyebrow": "Projekt postaci",
    "characters.title": "Piątka",
    "characters.sub": "Pięcioro dzieci, pięć dzielnic, pięć powodów, by kłamać. Portrety i projekty całego ciała dla każdego członka zespołu.",
    "support.eyebrow": "Bohaterowie drugoplanowi",
    "support.title": "Dorośli na drodze",
    "support.sub": "Osiem twarzy spoza grupy — opiekunka, urzędniczka, spadkobierca, zawodnik, kibic, lekarka, hydraulik i motornicza. Nikt tu nie jest złoczyńcą: to ludzie z własną wersją miasta, a jedna z tych wersji kogoś wymazuje.",
    "locations.eyebrow": "Lokacje i otoczenie",
    "locations.title": "Warszawa malowana",
    "locations.sub": "Dwadzieścia cztery lokacje, które niosą sezon. Każda zbudowana z tej samej planszy fotograficznej, żeby miasto było spójne z odcinka na odcinek.",
    "scenes.eyebrow": "Ilustracje scen",
    "scenes.title": "Sezon 01, kadr po kadrze",
    "scenes.sub": "Kluczowe momenty namalowane jako gotowe kadry — teraz rozwinięte o odcinek, obsadę, beaty i pełny tekst każdej sceny.",
    "teasers.eyebrow": "Zajawki",
    "teasers.title": "Sześćdziesiąt sekund, które wciągają",
    "teasers.sub": "Sześć haczyków z sezonu 01 — po jednym kadrze i jednej linii każdy. Kliknij zajawkę, aby zobaczyć jej kadr w pełnym rozmiarze, albo otwórz bibliotekę scenariusza poniżej, aby poznać cały beat.",
    "teasers.animTestCta": "Obejrzyj test animacji 2D — Pokój map (28 s)",
    "teasers.animTestNote": "1080p · 24 fps · H.264 + autorska muzyka i foley · animacja z 6 istniejących plansz",
    "library.eyebrow": "Biblioteka scenariusza",
    "library.title": "Sezon 01, scena po scenie",
    "library.sub": "Pełny szkielet scenariusza: każda kluczowa scena z odcinkiem, lokacją, obsadą, celem, konfliktem i punktem zwrotnym — oraz linia zajawki, która ją sprzedaje.",
    "backgrounds.eyebrow": "Tła",
    "backgrounds.title": "Wielorazowe plansze miasta",
    "backgrounds.sub": "Namalowane raz, używane przez cały sezon. Czyste plansze bez akcji na pierwszym planie, dopasowane do tej samej listy punktów orientacyjnych co każdy inny kadr.",
    "props.eyebrow": "Rekwizyty i przedmioty fabularne",
    "props.title": "Rzeczy, które noszą",
    "props.sub": "Zaprojektowane na tym samym neutralnym tle studyjnym co postacie, dzięki czemu rekwizyt można wstawić do dowolnego ujęcia, a on i tak złapie to samo światło kluczowe.",
    "vehicles.eyebrow": "Projekty pojazdów",
    "vehicles.title": "Jak poruszają się po mieście",
    "vehicles.sub": "Dwa pojazdy niosą cały sezon — jeden, który o 1:00 w nocy nie powinien istnieć, i jeden, który w ogóle nie powinien jeździć.",
    "styles.eyebrow": "Ilustracja i styl",
    "styles.title": "Jedno miasto, jedenaście sposobów malowania",
    "styles.sub": "Jeden kadr z drona Śródmieścia przepuszczony przez jedenaście stylów renderowania, gdy wygląd serialu był jeszcze otwarty. Te same budynki, ta sama kamera, jedenaście różnych odpowiedzi — każda jako osobny obraz. Ostatnia z nich to zablokowany styl domu: Arcane Oil.",
    "styles.footnote": "Każde studium zachowuje identyczną kompozycję — Pałac Kultury z wieżą zegarową i iglicą po prawej, skręcona szklana wieża na lewo od środka, hala dworca daleko po lewej, rondo, tory tramwajowe i trawniki. Zmienia się tylko renderowanie — tak zespół teł porównuje kandydatów bez utraty lokacji.",
    "development.eyebrow": "Rozwój wizualny",
    "development.title": "Sztuka koncepcyjna i referencje",
    "development.sub": "Studia, które zdecydowały o wyglądzie — włącznie z tymi odrzuconymi.",
    "process.eyebrow": "Za kulisami",
    "process.title": "Jak powstaje kadr",
    "process.sub": "Krótki, uczciwy wgląd w proces użyty dla każdego obrazu w tym portfolio.",
    "gallery.eyebrow": "Wszystko",
    "gallery.title": "Pełna galeria",
    "gallery.sub": "Każdy element pakietu. Kliknij dowolny obraz, aby zobaczyć go w pełnym rozmiarze.",
    "gallery.empty": "Brak obrazów w tej kategorii.",
    "gallery.filterAria": "Filtruj galerię",
    "gallery.all": "Wszystko",
    "footer.aria": "Stopka",
    "footer.overview": "Przegląd",
    "footer.styles": "Style",
    "footer.gallery": "Galeria",
    "footer.note": "Pakiet rozwoju wizualnego",
    "footer.legal": "Adrian Miki Studio. Cała grafika oryginalna dla tego projektu.",
    "lb.label": "Przeglądarka obrazów",
    "lb.download": "Pobierz",
    "lb.close": "Zamknij przeglądarkę",
    "lb.prev": "Poprzedni obraz",
    "lb.next": "Następny obraz",
    "boot.error": "Nie udało się wczytać danych projektu. Jeśli otworzyłeś ten plik bezpośrednio, serwuj go przez HTTP.",
    "ov.characters": "Projekty postaci",
    "ov.portraits": "Portrety",
    "ov.supporting": "Bohaterowie drugoplanowi",
    "ov.modelsheets": "Plansze modeli",
    "ov.locations": "Lokacje i otoczenie",
    "ov.scenes": "Ilustracje scen",
    "ov.backgrounds": "Plansze teł",
    "ov.expressions": "Studia ekspresji",
    "ov.props": "Rekwizyty i przedmioty fabularne",
    "ov.vehicles": "Projekty pojazdów",
    "ov.styles": "Studia stylu",
    "ov.concept": "Studia sztuki koncepcyjnej",
    "char.portraitTag": "Portret",
    "char.fullBodyTag": "Cała postać",
    "char.modelSheet": "Plansza modelu · cztery widoki",
    "char.poseSheet": "Studium pozy · pięć figur",
    "char.exprSheet": "Studium ekspresji · osiem twarzy",
    "char.years": "lat",
    "char.expression": "Ekspresja",
    "char.paletteAria": "Paleta kolorów postaci",
    "char.portraitAria": "Zobacz portret {name} w pełnym rozmiarze",
    "char.bodyAria": "Zobacz projekt całej postaci {name} w pełnym rozmiarze",
    "char.turnaroundAria": "Zobacz planszę modelu {name} (cztery widoki) w pełnym rozmiarze",
    "char.sheetAria": "Zobacz {name} — {label} w pełnym rozmiarze",
    "char.extras": "Więcej kadrów",
    "char.moreViews": "Więcej widoków",
    "char.viewBack": "Widok od tyłu",
    "char.viewLeft": "Lewy profil",
    "char.viewRight": "Prawy profil",
    "alt.portraitOf": "Portret",
    "alt.characterPortrait": "Portret postaci",
    "alt.viewFull": "Zobacz {name} w pełnym rozmiarze",
    "alt.locationAlt": "{name}, {district}, Warszawa",
    "scene.inProduction": "W produkcji",
    "scene.pendingNote": "Ten kadr wciąż czeka w kolejce malarskiej.",
    "scene.pendingAria": "{title} — ilustracja w produkcji",
    "scene.word": "Scena",
    "scene.viewFrame": "Zobacz ilustrację {title} w pełnym rozmiarze",
    "scene.open": "Otwórz scenę",
    "duo.inProductionAria": "{title} — w produkcji",
    "plate.seamless": "Wielorazowe użycie",
    "prop.storyObject": "Obiekt fabularny",
    "style.renderingOf": "{title} — Śródmieście, Warszawa",
    "style.openAria": "Otwórz studium stylu {title} w pełnym rozmiarze",
    "reference.fallback": "Plansza referencyjna",
    "process.bts": "Za kulisami",
    "gal.charCaption": "Projekt postaci, cała sylwetka",
    "gal.turnaroundCaption": "Obrót w czterech widokach: przód, trzy czwarte, profil, tył",
    "gal.posesCaption": "Pięć poz całego ciała · {note}",
    "gal.exprsCaption": "Osiem studiów głowy · {note}",
    "gal.exprCaption": "Studium ekspresji · {note}",
    "gal.keyArtTitle": "Grafika główna — Warszawa o zmierzchu",
    "gal.keyArtCaption": "Główna grafika serialu",
    "gal.modelSheet": "Plansza modelu",
    "gal.poseSheet": "Plansza pozy",
    "gal.exprSheet": "Plansza ekspresji",
    "gal.styleCaption": "Studium stylu · Śródmieście",
    "gallery.openAria": "Otwórz {title} w pełnym rozmiarze",
    "cat.Characters": "Postacie",
    "cat.Locations": "Lokacje",
    "cat.Scenes": "Sceny",
    "cat.Backgrounds": "Tła",
    "cat.Keyframes": "Kadry",
    "cat.Styles": "Style",
    "cat.Concept art": "Sztuka koncepcyjna",
    "cat.Process": "Proces",
    "cat.Reference": "Referencje",
    "cat.Props": "Rekwizyty",
    "cat.Vehicles": "Pojazdy",
    "cat.Cast": "Obsada",
    "cat.Extras": "Dodatki",
    "cat.Cover": "Okładka",
    "trait.Wants": "Chce",
    "trait.Fears": "Boi się",
    "trait.Flaw": "Słabość",
    "trait.Signature": "Znak rozpoznawczy",
    "teaser.openAria": "Zobacz kadr zajawki {title} w pełnym rozmiarze",
    "teasers.cta": "Otwórz w bibliotece scenariusza",
    "library.episode": "Odcinek",
    "library.epShort": "Odc.",
    "library.sceneShort": "Sc.",
    "library.goal": "Cel",
    "library.conflict": "Konflikt",
    "library.turn": "Punkt zwrotny",
    "library.cast": "Obsada",
    "library.filterAria": "Filtruj bibliotekę scenariusza po akcie i odcinku",
    "library.allActs": "Wszystkie akty",
    "library.allEps": "Wszystkie odcinki",
    "library.withMedia": "Z dodanymi kadrami ({n})",
    "library.summary": "{shown} scen · {linked} powiązanych kadrów",
    "library.framesBadge": "+{n} kadrów",
    "library.framesLabel": "Kadry sceny ({n})",
    "library.dropLabel": "Folder i nazwa auto-kadrów",
    "library.openShot": "Otwórz kadr {title} w dossier sceny",
    "library.empty": "Brak scen spełniających ten filtr.",
    "scene.fullScenario": "Pełny scenariusz (Markdown)",
    "scene.readFull": "Przeczytaj pełną scenę",
    "act.word": "Akt",
    "act.enter": "Wejdź w akt",
    "act.episodes": "Odcinki {range}",
    "act.media": "Multimedia",
    "act.counts": "{v} wideo · {i} obrazów",
    "act.episodeList": "Odcinki w tym akcie",
    "act.themes": "Motywy",
    "act.mediaHint": "Nowe kadry i klipy pojawią się tu oraz przy odpowiedniej scenie w Bibliotece scenariusza automatycznie — wrzuć pliki do assets/media/acts/act-{n}/ (lub podfolderu epEE-scSS-id-sceny/ o nazwie a0{n}-eEE-sSS-KK-opis.png), a opublikują się przy kolejnym wdrożeniu.",
    "act.openAria": "Otwórz akt {n}: {title}",
    "act.openImageAria": "Otwórz kadr aktu {title} w pełnym rozmiarze",
    "act.sceneLink": "Odc. {ep} · Sc. {sc}",
  },
};

/** UI string with {param} interpolation, falling back to English, then the key. */
function t(key, params) {
  let v = (UI[LANG] && UI[LANG][key]) || UI.en[key] || key;
  if (params) {
    for (const [k, val] of Object.entries(params)) {
      v = v.split('{' + k + '}').join(String(val ?? ''));
    }
  }
  return v;
}

/** Display label for a gallery category (internal keys stay English). */
function tCat(cat) {
  return LANG === 'pl' ? (UI.pl['cat.' + cat] || cat) : cat;
}

/** ?lang= wins, then the saved choice, then the browser language, else EN. */
function detectLang() {
  try {
    const q = new URLSearchParams(window.location.search).get('lang');
    if (q === 'pl' || q === 'en') return q;
  } catch (e) { /* no location (tests) — fall through */ }
  try {
    const saved = window.localStorage.getItem('wf-lang');
    if (saved === 'pl' || saved === 'en') return saved;
  } catch (e) { /* storage unavailable — fall through */ }
  const nav = (typeof navigator !== 'undefined' && navigator.language) || '';
  return nav.toLowerCase().startsWith('pl') ? 'pl' : 'en';
}

/** Rewrite a loaded copy of the data in place: every `<field>_pl` twin wins. */
function localizeData(obj) {
  if (!obj || typeof obj !== 'object') return;
  for (const k of Object.keys(obj)) {
    if (k.endsWith('_pl')) continue;
    const plKey = k + '_pl';
    if (plKey in obj) {
      const plVal = obj[plKey];
      if (plVal !== undefined && plVal !== null && plVal !== '') obj[k] = plVal;
    }
  }
  for (const v of Object.values(obj)) localizeData(v);
}

/** Fresh copy of the raw data, localized when Polish is active. */
function applyLangToData() {
  if (!RAW) return;
  DATA = JSON.parse(JSON.stringify(RAW));
  if (LANG === 'pl') localizeData(DATA);
}

/** Static HTML strings, <html lang>, title/meta and the toggle state. */
function applyStaticI18n() {
  $$('[data-i18n]').forEach((el) => {
    const v = t(el.dataset.i18n);
    if (v !== el.dataset.i18n) el.innerHTML = v;
  });
  $$('[data-i18n-aria]').forEach((el) => {
    el.setAttribute('aria-label', t(el.dataset.i18nAria));
  });
  document.documentElement.lang = LANG;
  document.title = t('meta.title');
  const md = document.querySelector('meta[name="description"]');
  if (md) md.setAttribute('content', t('meta.description'));
  $$('.lang-btn').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.lang === LANG)));
  $$('[data-scenario-doc]').forEach((a) => {
    a.href = LANG === 'pl' ? 'SCENARIUSZ.md' : 'SCENARIO.md';
    a.textContent = t('scene.fullScenario');
  });
}

/** Switch language in place: persist, re-localize data, re-render everything. */
function setLang(lang) {
  if (lang !== 'pl' && lang !== 'en') return;
  LANG = lang;
  try { window.localStorage.setItem('wf-lang', lang); } catch (e) { /* ignore */ }
  try {
    const u = new URL(window.location.href);
    u.searchParams.set('lang', lang);
    window.history.replaceState(null, '', u.toString());
  } catch (e) { /* ignore */ }
  applyLangToData();
  applyStaticI18n();
  renderAll();
}

/* ---------- render: overview -------------------------------------------- */

function renderOverview() {
  $$('[data-bind]').forEach((el) => {
    const key = el.dataset.bind;
    if (key && DATA.project[key]) el.textContent = DATA.project[key];
  });

  const counts = [
    [t('ov.characters'), DATA.characters.length],
    [t('ov.portraits'), DATA.characters.length],
    [t('ov.supporting'), (DATA.supporting || []).length],
    [t('ov.modelsheets'), DATA.characters.filter((c) => c.turnaround).length],
    [t('ov.locations'), DATA.locations.length],
    [t('ov.scenes'), DATA.scenes.filter((s) => !s.pending).length],
    [t('ov.backgrounds'), DATA.backgrounds.length],
    [t('ov.expressions'), DATA.characters.filter((c) => unifiedFor(c)?.expression).length],
    [t('ov.props'), (DATA.props || []).length],
    [t('ov.vehicles'), (DATA.vehicles || []).length],
    [t('ov.styles'), DATA.styles.length],
    [t('ov.concept'), DATA.conceptArt.filter((i) => !i.pending).length],
  ];
  const list = $('#insideList');
  if (list) {
    list.innerHTML = counts
      .map(([label, n]) => `<li><span>${esc(label)}</span><b>${n}</b></li>`)
      .join('');
  }

  // The hero counter is filled from the real gallery index in renderGallery();
  // summing these section counts would miss turns, pose sheets and the poster.
  const artCount = $('#artCount');
  if (artCount && GALLERY_TOTAL) artCount.textContent = String(GALLERY_TOTAL);
}

/* ---------- render: characters ------------------------------------------ */

function renderCharacters() {
  const strip = $('#characterStrip');
  const profiles = $('#profiles');
  if (!strip || !profiles || !DATA) return;

  strip.innerHTML = DATA.characters
    .map((c, i) => {
      return `<a class="strip-card reveal" href="#character-${esc(c.id)}" data-character="${esc(c.id)}"
          aria-label="${esc(c.name)} — ${esc(c.role)}">
          ${fill('characters/portraits/' + (c.slug || c.id) + '-portrait.png', {
            alt: t('alt.portraitOf') + ' ' + c.name,
            sizes: '(max-width: 720px) 45vw, 20vw',
          })}
          <figcaption>
            <span class="strip-name">${esc(c.shortName)}</span>
            <span class="strip-role">${esc(c.role)}</span>
          </figcaption>
        </a>`;
    })
    .join('');

  profiles.innerHTML = DATA.characters
    .map((c, i) => {
      const portrait = art('characters/portraits/' + (c.slug || c.id) + '-portrait.png');
      const full = art('characters/full-body/' + (c.slug || c.id) + '-full-body.png');
      const traits = (c.traits || [])
        .map((tr) => `<div><dt>${esc(t('trait.' + tr.label))}</dt><dd>${esc(tr.value)}</dd></div>`)
        .join('');
      const palette = (c.palette || []).map((p) => `<i style="background:${esc(p)}" title="${esc(p)}"></i>`).join('');

      return `<article class="profile reveal" id="character-${esc(c.id)}">
        <div class="profile-media">
          <div class="profile-pair">
            <figure class="media-frame" data-art="portrait:${esc(c.id)}" tabindex="0" role="button"
              aria-label="${esc(t('char.portraitAria', { name: c.name }))}">
              ${fill('characters/portraits/' + (c.slug || c.id) + '-portrait.png', {
                alt: t('alt.characterPortrait') + ' ' + c.name + ', ' + c.role,
                sizes: '(max-width: 900px) 45vw, 22vw',
              })}
              <span class="media-tag">${t('char.portraitTag')}</span>
            </figure>
            <figure class="media-frame" data-art="body:${esc(c.id)}" tabindex="0" role="button"
              aria-label="${esc(t('char.bodyAria', { name: c.name }))}">
              ${fill('characters/full-body/' + (c.slug || c.id) + '-full-body.png', {
                alt: 'Full-body character design of ' + c.name,
                sizes: '(max-width: 900px) 45vw, 22vw',
              })}
              <span class="media-tag">${t('char.fullBodyTag')}</span>
            </figure>
          </div>
          ${
            c.turnaround
              ? `<div class="turnaround-block">
                   <p class="turnaround-label">${t('char.modelSheet')}</p>
                   <div class="turnaround-media" data-art="turnaround:${esc(c.id)}" tabindex="0" role="button"
                     aria-label="${esc(t('char.turnaroundAria', { name: c.name }))}">
                     ${fill(c.turnaround.file, {
                       alt: c.name + ' — ' + t('gal.turnaroundCaption'),
                       sizes: '(max-width: 900px) 92vw, 40vw',
                     })}
                   </div>
                 </div>`
              : ''
          }
          ${sheetBlock(c, 'poses', t('char.poseSheet'))}
          ${sheetBlock(c, 'expressions', t('char.exprSheet'))}
        </div>
        <div class="profile-body">
          <p class="profile-index">${String(i + 1).padStart(2, '0')} — ${esc(c.district)}</p>
          <h3 class="profile-name">${esc(c.name)}</h3>
          <p class="profile-role">${esc(c.role)} · ${esc(c.age)} ${t('char.years')}</p>
          <p class="profile-epithet">${esc(c.epithet)}</p>
          <p class="profile-bio">${esc(c.bio)}</p>
          ${
            c.expression && unifiedFor(c)?.expression
              ? `<div class="expression-block">
                   <div class="expression-media" data-art="expression:${esc(c.id)}" tabindex="0" role="button"
                     aria-label="${esc(t('alt.viewFull', { name: c.name + ' — ' + c.expression.title }))}">
                     ${fill(c.expression.file, {
                       alt: c.name + ' — ' + c.expression.title + ' expression study',
                       sizes: '(max-width: 900px) 92vw, 34vw',
                     })}
                   </div>
                   <div class="expression-copy">
                     <p class="expression-label">${t('char.expression')} · ${esc(c.expression.title)}</p>
                     <p class="expression-note">${esc(c.expression.note)}</p>
                   </div>
                 </div>`
              : ''
          }
          ${extrasBlock(c)}
          <dl class="trait-grid">${traits}</dl>
          <div class="profile-foot">
            <div class="palette" aria-label="${esc(t('char.paletteAria'))}">${palette}</div>
            <span class="profile-tier">${esc(c.voice)}</span>
          </div>
        </div>
      </article>`;
    })
    .join('');
}

/* ---------- render: locations ------------------------------------------- */

/** One wide sheet (poses / expression grid) as a clickable block. */
function sheetBlock(c, kind, label) {
  // Unified character art only: pose/expression sheets have no equivalent in
  // assets/media/characters/ yet, so nothing is rendered here (never fall
  // back to assets/img/characters/). Sheets return once generated there.
  void c; void kind; void label;
  return '';
}

function extrasBlock(c) {
  // Unified expansion views (assets/media/characters/<id>/full_body/) shown
  // in place of the old assets/img extras, which have no unified equivalent.
  const uni = unifiedFor(c);
  if (!uni) return '';
  const slug = c.slug || c.id;
  const views = [
    { key: `characters/views/${slug}-back.png`, label: t('char.viewBack') },
    { key: `characters/views/${slug}-left.png`, label: t('char.viewLeft') },
    { key: `characters/views/${slug}-right.png`, label: t('char.viewRight') },
  ];
  const items = views
    .map((x, i) => `<figure class="extras-item">
      <div class="extras-media" data-art="extra:${esc(c.id)}:${i}" tabindex="0" role="button"
        aria-label="${esc(t('alt.viewFull', { name: c.name + ' — ' + x.label }))}">
        ${fill(x.key, { alt: c.name + ' — ' + x.label, sizes: '(max-width: 720px) 45vw, 18vw' })}
      </div>
      <figcaption>${esc(x.label)}</figcaption>
    </figure>`)
    .join('');
  return `<div class="extras-block">
    <p class="extras-title">${t('char.moreViews')}</p>
    <div class="extras-grid">${items}</div>
  </div>`;
}

function renderSupport() {
  const grid = $('#supportGrid');
  if (!grid || !DATA.supporting) return;
  grid.innerHTML = DATA.supporting
    .map((c) => `<article class="support-card reveal">
        <div class="support-media support-monogram" aria-hidden="true"><span>${esc(c.name.split(/\s+/).map((w) => w[0]).slice(0, 2).join(''))}</span></div>
        <div class="support-body">
          <p class="support-index">${esc(c.district)} · ${esc(c.age)}</p>
          <h3 class="support-name">${esc(c.name)}</h3>
          <p class="support-role">${esc(c.role)}</p>
          <p class="support-logline">${esc(c.logline)}</p>
          <p class="support-bio">${esc(c.bio)}</p>
        </div>
      </article>`)
    .join('');
}

function renderLocations() {
  const grid = $('#locationGrid');
  if (!grid) return;
  grid.innerHTML = DATA.locations
    .map((l) => {
      return `<article class="location-card reveal">
        <div class="location-media" data-art="location:${esc(l.id)}" tabindex="0" role="button"
          aria-label="${esc(t('alt.viewFull', { name: l.name }))}">
          ${fill(l.file, {
            alt: t('alt.locationAlt', { name: l.name, district: l.district }),
            sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 32vw',
          })}
        </div>
        <div class="location-body">
          <p class="location-district">${esc(l.district)}</p>
          <h3 class="location-name">${esc(l.name)}</h3>
          <p class="location-role">${esc(l.role)}</p>
          <p class="location-text">${esc(l.text)}</p>
        </div>
      </article>`;
    })
    .join('');
}

/** Cast chips (links to profiles) shared by the scenes + library renderers. */
function castChips(s) {
  const byId = {};
  [...DATA.characters, ...(DATA.supporting || [])].forEach((c) => { byId[c.id] = c; });
  return (s.characters || [])
    .map((id) => {
      const c = byId[id];
      if (!c) return '';
      const isMain = DATA.characters.some((x) => x.id === id);
      const href = isMain ? '#character-' + esc(c.id) : '#support';
      return `<a class="cast-chip" href="${href}">${esc(c.shortName || c.name)}</a>`;
    })
    .join('');
}

/** Goal / conflict / turning-point beats as a definition list. */
function beatsHtml(s, cls) {
  const b = s.beats || {};
  if (!b.goal && !b.conflict && !b.turn) return '';
  return `<dl class="${cls}">
    <div><dt>${t('library.goal')}</dt><dd>${esc(b.goal || '')}</dd></div>
    <div><dt>${t('library.conflict')}</dt><dd>${esc(b.conflict || '')}</dd></div>
    <div><dt>${t('library.turn')}</dt><dd>${esc(b.turn || '')}</dd></div>
  </dl>`;
}

/** Full screenplay scene text: headings, action paragraphs and dialogue. */
function scriptHtml(s) {
  const text = s.script || '';
  if (!text) return '';
  const paras = text
    .split('\n')
    .map((l) => l.trim())
    .filter(Boolean)
    .map((line) => {
      if (/^(INT\.|EXT\.|WN\.|ZEWN\.)/.test(line)) {
        return `<p class="script-heading">${esc(line)}</p>`;
      }
      const m = line.match(/^([A-ZĄĆĘŁŃÓŚŹŻ][A-ZĄĆĘŁŃÓŚŹŻ .'-]{1,28}):\s+(.*)$/);
      if (m) {
        return `<p class="script-dialogue"><span class="script-speaker">${esc(m[1])}</span>${esc(m[2])}</p>`;
      }
      return `<p>${esc(line)}</p>`;
    })
    .join('');
  return paras ? `<div class="scene-script">${paras}</div>` : '';
}

/* ---------- render: scenes ---------------------------------------------- */

function renderScenes() {
  const list = $('#sceneList');
  if (!list) return;
  list.innerHTML = DATA.scenes
    .map((s, i) => {
      return `<article class="scene reveal">
        ${
          s.pending
            ? `<div class="scene-media is-pending" aria-label="${esc(t('scene.pendingAria', { title: s.title }))}">
                 <div class="pending-slot">
                   <span class="pending-tag">${t('scene.inProduction')}</span>
                   <p class="pending-text">${esc(s.title)}</p>
                   <p class="pending-note">${t('scene.pendingNote')}</p>
                 </div>
               </div>`
            : `<div class="scene-media" data-art="scene:${esc(s.id)}" tabindex="0" role="button"
                 aria-label="${esc(t('scene.viewFrame', { title: s.title }))}">
                 ${fill(s.file, {
                   alt: s.title + ' — ' + s.caption,
                   sizes: '(max-width: 900px) 92vw, 55vw',
                 })}
               </div>`
        }
        <div class="scene-body">
          <span class="scene-num" aria-hidden="true">${String(i + 1).padStart(2, '0')}</span>
          <p class="scene-act">${actLink(s)} · ${t('scene.word')} ${i + 1}</p>
          <h3 class="scene-title">${esc(s.title)}</h3>
          <p class="scene-caption">${esc(s.caption)}</p>
          <p class="scene-meta">${t('library.episode')} ${esc(s.episode ?? '')}${s.location ? ' · ' + esc(s.location) : ''}</p>
          ${s.synopsis ? `<p class="scene-synopsis">${esc(s.synopsis)}</p>` : ''}
          ${beatsHtml(s, 'scene-beats')}
          ${s.teaser ? `<blockquote class="library-teaser scene-teaser">${esc(s.teaser)}</blockquote>` : ''}
          ${s.characters && s.characters.length ? `<div class="library-cast scene-cast">${castChips(s)}</div>` : ''}
          ${s.script ? `<details class="scene-full"><summary>${t('scene.readFull')}</summary>${scriptHtml(s)}</details>` : ''}
          <p class="scene-doclink"><a class="text-link" href="${LANG === 'pl' ? 'SCENARIUSZ.md' : 'SCENARIO.md'}" data-scenario-doc>${t('scene.fullScenario')}</a></p>
        </div>
      </article>`;
    })
    .join('');
}

/* ---------- render: illustrations & concept art ------------------------- */

function renderDuo(target, items, folder, category, tag) {
  const grid = $(target);
  if (!grid) return;
  grid.innerHTML = items
    .map((item) => {
      const media = item.pending
        ? `<div class="duo-media is-pending" aria-label="${esc(t('duo.inProductionAria', { title: item.title }))}">
             <div class="pending-slot">
               <span class="pending-tag">${t('scene.inProduction')}</span>
               <p class="pending-text">${esc(item.title)}</p>
             </div>
           </div>`
        : `<div class="duo-media" data-art="${esc(category)}:${esc(item.id)}" tabindex="0" role="button"
             aria-label="${esc(t('alt.viewFull', { name: item.title }))}">
             ${fill(item.file || folder + item.id + '.png', {
               alt: item.title,
               sizes: '(max-width: 720px) 92vw, 46vw',
             })}
           </div>`;
      return `<article class="duo-card reveal">
        ${media}
        <div class="duo-body">
          <p class="eyebrow" style="margin-bottom:.35rem">${esc(tag)}</p>
          <h3 class="duo-title">${esc(item.title)}</h3>
          <p class="duo-note">${esc(item.note)}</p>
        </div>
      </article>`;
    })
    .join('');
}

function renderBackgrounds() {
  const grid = $('#backgroundGrid');
  if (!grid) return;
  grid.innerHTML = DATA.backgrounds
    .map((b) => {
      return `<article class="plate-card reveal">
        <div class="plate-media" data-art="background:${esc(b.id)}" tabindex="0" role="button"
          aria-label="${esc(t('alt.viewFull', { name: b.title }))}">
          ${fill(b.file, {
            alt: b.title,
            sizes: '(max-width: 900px) 92vw, 48vw',
          })}
        </div>
        <div class="plate-body">
          <div class="plate-head">
            <h3 class="plate-title">${esc(b.title)}</h3>
            <span class="plate-mode">${t('plate.seamless')}</span>
          </div>
          <p class="plate-note">${esc(b.note)}</p>
        </div>
      </article>`;
    })
    .join('');
}

function renderProps() {
  const grid = $('#propGrid');
  if (!grid || !DATA.props) return;
  grid.innerHTML = DATA.props
    .map((p) => {
      const owner = p.owner ? DATA.characters.find((c) => c.id === p.owner) : null;
      return `<article class="prop-card reveal">
        <div class="prop-media" data-art="prop:${esc(p.id)}" tabindex="0" role="button"
          aria-label="${esc(t('alt.viewFull', { name: p.title }))}">
          ${fill(p.file, {
            alt: p.title,
            sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 31vw',
          })}
        </div>
        <div class="prop-body">
          <div class="prop-head">
            <h3 class="prop-title">${esc(p.title)}</h3>
            ${owner ? `<span class="prop-owner">${esc(owner.shortName)}</span>` : '<span class="prop-owner">' + t('prop.storyObject') + '</span>'}
          </div>
          <p class="prop-note">${esc(p.note)}</p>
        </div>
      </article>`;
    })
    .join('');
}

function renderVehicles() {
  const grid = $('#vehicleGrid');
  if (!grid || !DATA.vehicles) return;
  grid.innerHTML = DATA.vehicles
    .map((v) => `<article class="vehicle-card reveal">
        <div class="vehicle-media" data-art="vehicle:${esc(v.id)}" tabindex="0" role="button"
          aria-label="${esc(t('alt.viewFull', { name: v.title }))}">
          ${fill(v.file, {
            alt: v.title + ' — ' + v.role,
            sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 46vw',
          })}
        </div>
        <div class="vehicle-body">
          <p class="eyebrow" style="margin-bottom:.3rem">${esc(v.role)}</p>
          <h3 class="vehicle-title">${esc(v.title)}</h3>
          <p class="vehicle-note">${esc(v.note)}</p>
        </div>
      </article>`)
    .join('');
}

function renderStyles() {
  const grid = $('#styleGrid');
  if (!grid) return;
  grid.innerHTML = DATA.styles
    .map((s, i) => {
      return `<figure class="style-card reveal">
        <button class="style-media" type="button" data-art="style:${esc(s.id)}"
          aria-label="${esc(t('style.openAria', { title: s.title }))}">
          ${fill(s.file || 'styles/' + s.id + '.png', {
            alt: t('style.renderingOf', { title: s.title }),
            sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 31vw',
          })}
          <span class="style-badge">${String(i + 1).padStart(2, '0')}</span>
        </button>
        <figcaption class="style-body">
          <h3 class="style-title">${esc(s.title)}</h3>
          <p class="style-note">${esc(s.note)}</p>
        </figcaption>
      </figure>`;
    })
    .join('');
}

function renderReference() {
  const block = $('#referenceBlock');
  if (!block) return;
  block.innerHTML = DATA.reference
    .map((r) => {
      return `<div class="reference-card reveal">
        <div class="reference-media" data-art="reference:${esc(r.id)}" tabindex="0" role="button"
          aria-label="${esc(t('alt.viewFull', { name: r.title }))}">
          ${fill(r.file || 'reference/' + r.id + '.png', {
            alt: r.title,
            sizes: '(max-width: 900px) 92vw, 55vw',
          })}
        </div>
        <div class="reference-body">
          <p class="reference-tag">${esc(r.source || t('reference.fallback'))}</p>
          <h3 class="reference-title">${esc(r.title)}</h3>
          <p class="reference-note">${esc(r.note)}</p>
        </div>
      </div>`;
    })
    .join('');
}

function renderLogoBoards() {
  const block = $('#logoBoardsBlock');
  if (!block) return;
  const list = Array.isArray(MEDIA?.logos) ? MEDIA.logos : [];
  if (!list.length) {
    block.innerHTML = '';
    block.hidden = true;
    return;
  }
  block.hidden = false;
  const pickTxt = (im, field) => (LANG === 'pl' ? (im[field + '_pl'] || im[field] || '') : (im[field] || im[field + '_pl'] || ''));
  const boards = list
    .map((im, idx) => ({ im, idx }))
    .filter((x) => x.im.isBoard)
    .sort((a, b) => {
      const cmpDate = (b.im.added || '').localeCompare(a.im.added || '');
      if (cmpDate) return cmpDate;
      const aMega = a.im.src.includes('mega') ? 1 : 0;
      const bMega = b.im.src.includes('mega') ? 1 : 0;
      if (bMega !== aMega) return bMega - aMega;
      return a.im.src.localeCompare(b.im.src);
    });
  const singles = list
    .map((im, idx) => ({ im, idx }))
    .filter((x) => !x.im.isBoard)
    .sort((a, b) => {
      const cmpDate = (b.im.added || '').localeCompare(a.im.added || '');
      if (cmpDate) return cmpDate;
      const rank = (im) => (im.transparent && !im.src.includes('-map-transparent') ? 0 : (im.transparent ? 1 : 2));
      const cmpRank = rank(a.im) - rank(b.im);
      return cmpRank || a.idx - b.idx;
    });
  const heroBoard = boards[0];
  const moreBoards = boards.slice(1);

  block.innerHTML = `
    <div class="logo-boards-head">
      <div>
        <p class="eyebrow">${esc(t('logos.eyebrow'))}</p>
        <h3 class="logo-boards-title">${esc(t('logos.title'))}</h3>
        <p class="logo-boards-sub">${esc(t('logos.sub'))}</p>
      </div>
      <a class="btn btn-primary" href="catalog.html?source=logos&amp;deck=logos">${esc(t('logos.openSlider'))}</a>
    </div>
    ${heroBoard ? `
      <figure class="logo-hero-card reveal">
        <div class="logo-card-frame" data-art="logo:${heroBoard.idx}" tabindex="0" role="button"
          aria-label="${esc(t('alt.viewFull', { name: pickTxt(heroBoard.im, 'title') }))}">
          <img src="${esc(heroBoard.im.thumb || heroBoard.im.src)}" alt="${esc(pickTxt(heroBoard.im, 'title'))}"
            width="${heroBoard.im.width || 3200}" height="${heroBoard.im.height || 1420}" loading="lazy" decoding="async"
            data-full="${esc(heroBoard.im.big || heroBoard.im.src)}" />
        </div>
        <figcaption class="logo-card-cap">
          <strong>${esc(pickTxt(heroBoard.im, 'title'))}</strong>
          <span>${esc(pickTxt(heroBoard.im, 'note'))}</span>
        </figcaption>
      </figure>
    ` : ''}
    ${moreBoards.length ? `
      <p class="logo-strip-label">${esc(t('logos.boardsLabel'))} (${boards.length})</p>
      <div class="logo-boards-row">
        ${moreBoards.map(({ im, idx }) => `
          <figure class="logo-mini-card reveal">
            <div class="logo-card-frame" data-art="logo:${idx}" tabindex="0" role="button"
              aria-label="${esc(t('alt.viewFull', { name: pickTxt(im, 'title') }))}">
              <img src="${esc(im.thumb || im.src)}" alt="${esc(pickTxt(im, 'title'))}"
                width="${im.width || 2560}" height="${im.height || 1620}" loading="lazy" decoding="async"
                data-full="${esc(im.big || im.src)}" />
            </div>
            <figcaption class="logo-card-cap">
              <strong>${esc(pickTxt(im, 'title'))}</strong>
            </figcaption>
          </figure>
        `).join('')}
      </div>
    ` : ''}
    ${singles.length ? `
      <p class="logo-strip-label">${esc(t('logos.singlesLabel'))} (${singles.length})</p>
      <div class="logo-singles-grid">
        ${singles.map(({ im, idx }) => `
          <figure class="logo-mini-card reveal">
            <div class="logo-card-frame${im.transparent ? ' is-transparent' : ''}" data-art="logo:${idx}" tabindex="0" role="button"
              aria-label="${esc(t('alt.viewFull', { name: pickTxt(im, 'title') }))}">
              <img src="${esc(im.thumb || im.src)}" alt="${esc(pickTxt(im, 'title'))}"
                width="${im.width || 1376}" height="${im.height || 768}" loading="lazy" decoding="async"
                data-full="${esc(im.big || im.src)}" />
            </div>
            <figcaption class="logo-card-cap">
              <strong>${esc(pickTxt(im, 'title'))}</strong>
              ${im.transparent ? `<a class="logo-dl-pill" href="${esc(im.src)}" download>${esc(t('logos.dlRgba'))}</a>` : ''}
            </figcaption>
          </figure>
        `).join('')}
      </div>
    ` : ''}
  `;
}

function renderCharBoards() {
  const block = $('#charBoardsBlock');
  if (!block) return;
  const list = Array.isArray(MEDIA?.characters) ? MEDIA.characters : [];
  if (!list.length) {
    block.innerHTML = '';
    block.hidden = true;
    return;
  }
  block.hidden = false;
  const pickTxt = (im, field) => (LANG === 'pl' ? (im[field + '_pl'] || im[field] || '') : (im[field] || im[field + '_pl'] || ''));
  const boardPriority = (src) => {
    const fn = (src || '').split('/').pop() || '';
    const order = [
      'board-ink3d-01-main-five-final.jpg',
      'board-ink3d-03-zosia-production-bible.jpg',
      'board-ink3d-02-before-after-unify.jpg',
      'board-char-05-mega-all-20-matrix.jpg',
      'board-char-06-team-lineups-4styles.jpg',
      'board-char-04-round2-cd-lineup.jpg',
      'board-char-07-closeups-by-hero.jpg',
      'board-char-01-all-10-lineup.jpg',
      'board-char-02-before-after-3row.jpg',
      'board-char-03-side-by-side-pairs.jpg',
    ];
    const i = order.indexOf(fn);
    return i >= 0 ? i : 99;
  };
  const boards = list
    .map((im, idx) => ({ im, idx }))
    .filter((x) => x.im.isBoard)
    .sort((a, b) => boardPriority(a.im.src) - boardPriority(b.im.src) || a.im.src.localeCompare(b.im.src));
  const singles = list
    .map((im, idx) => ({ im, idx }))
    .filter((x) => !x.im.isBoard)
    .sort((a, b) => {
      const cmpDate = (b.im.added || '').localeCompare(a.im.added || '');
      if (cmpDate) return cmpDate;
      const cmpVar = (a.im.variant || '').localeCompare(b.im.variant || '');
      return cmpVar || a.im.src.localeCompare(b.im.src);
    });
  const heroBoard = boards[0];
  const moreBoards = boards.slice(1);

  block.innerHTML = `
    <div class="logo-boards-head">
      <div>
        <p class="eyebrow">${esc(t('chars.eyebrow'))}</p>
        <h3 class="logo-boards-title">${esc(t('chars.title'))}</h3>
        <p class="logo-boards-sub">${esc(t('chars.sub'))}</p>
      </div>
      <a class="btn btn-primary" href="catalog.html?source=characters&amp;deck=characters">${esc(t('chars.openSlider'))}</a>
    </div>
    ${heroBoard ? `
      <figure class="logo-hero-card reveal">
        <div class="logo-card-frame" data-art="char:${heroBoard.idx}" tabindex="0" role="button"
          aria-label="${esc(t('alt.viewFull', { name: pickTxt(heroBoard.im, 'title') }))}">
          <img src="${esc(heroBoard.im.thumb || heroBoard.im.src)}" alt="${esc(pickTxt(heroBoard.im, 'title'))}"
            width="${heroBoard.im.width || 3000}" height="${heroBoard.im.height || 2010}" loading="lazy" decoding="async"
            data-full="${esc(heroBoard.im.big || heroBoard.im.src)}" />
        </div>
        <figcaption class="logo-card-cap">
          <strong>${esc(pickTxt(heroBoard.im, 'title'))}</strong>
          <span>${esc(pickTxt(heroBoard.im, 'note'))}</span>
        </figcaption>
      </figure>
    ` : ''}
    ${moreBoards.length ? `
      <p class="logo-strip-label">${esc(t('chars.boardsLabel'))} (${boards.length})</p>
      <div class="logo-boards-row">
        ${moreBoards.map(({ im, idx }) => `
          <figure class="logo-mini-card reveal">
            <div class="logo-card-frame" data-art="char:${idx}" tabindex="0" role="button"
              aria-label="${esc(t('alt.viewFull', { name: pickTxt(im, 'title') }))}">
              <img src="${esc(im.thumb || im.src)}" alt="${esc(pickTxt(im, 'title'))}"
                width="${im.width || 2640}" height="${im.height || 2120}" loading="lazy" decoding="async"
                data-full="${esc(im.big || im.src)}" />
            </div>
            <figcaption class="logo-card-cap">
              <strong>${esc(pickTxt(im, 'title'))}</strong>
            </figcaption>
          </figure>
        `).join('')}
      </div>
    ` : ''}
    ${singles.length ? `
      <p class="logo-strip-label">${esc(t('chars.singlesLabel'))} (${singles.length})</p>
      <div class="logo-singles-grid">
        ${singles.map(({ im, idx }) => `
          <figure class="logo-mini-card reveal">
            <div class="logo-card-frame" data-art="char:${idx}" tabindex="0" role="button"
              aria-label="${esc(t('alt.viewFull', { name: pickTxt(im, 'title') }))}">
              <img src="${esc(im.thumb || im.src)}" alt="${esc(pickTxt(im, 'title'))}"
                width="${im.width || 896}" height="${im.height || 1200}" loading="lazy" decoding="async"
                data-full="${esc(im.big || im.src)}" />
            </div>
            <figcaption class="logo-card-cap">
              <strong>${esc(pickTxt(im, 'title'))}</strong>
            </figcaption>
          </figure>
        `).join('')}
      </div>
    ` : ''}
  `;
}

function renderProcess() {
  const layout = $('#processLayout');
  if (!layout) return;
  const items = DATA.behindTheScenes || [];
  layout.innerHTML = items
    .map((item, i) => {
      const a = item.file || `behind-the-scenes/${item.id}.png`;
      return `<article class="process-layout reveal ${i > 0 ? 'process-layout--reverse' : ''}">
        <div class="process-media" data-art="bts:${esc(item.id)}" tabindex="0" role="button"
          aria-label="${esc(t('alt.viewFull', { name: item.title }))}">
          ${fill(item.file || a, {
            alt: item.title,
            sizes: '(max-width: 900px) 92vw, 58vw',
          })}
        </div>
        <div class="process-body">
          <p class="eyebrow" style="margin-bottom:.4rem">${t('process.bts')} · ${String(i + 1).padStart(2, '0')}</p>
          <h3 class="duo-title">${esc(item.title)}</h3>
          <p class="duo-note" style="margin-top:.6rem">${esc(item.note)}</p>
          <ol class="process-steps" style="margin-top:1.25rem">
            ${item.steps.map((st) => `<li><span>${esc(st)}</span></li>`).join('')}
          </ol>
        </div>
      </article>`;
    })
    .join('');
}

/* ---------- render: teasers & scenario library -------------------------- */

function renderTeasers() {
  const grid = $('#teaserGrid');
  if (!grid || !DATA) return;
  grid.innerHTML = DATA.scenes
    .filter((s) => s.teaserCard)
    .map((s) => {
      const ep = s.episode ? `${t('library.episode')} ${s.episode}` : '';
      return `<article class="teaser-card reveal">
        <div class="teaser-media" data-art="scene:${esc(s.id)}" tabindex="0" role="button"
          aria-label="${esc(t('teaser.openAria', { title: s.title }))}">
          ${fill(s.file, {
            alt: s.title + ' — ' + s.caption,
            sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 31vw',
          })}
          ${ep ? `<span class="teaser-badge">${esc(ep)}</span>` : ''}
        </div>
        <div class="teaser-body">
          <p class="teaser-act">${actLink(s)}${ep ? ' · ' + esc(ep) : ''}</p>
          <h3 class="teaser-title">${esc(s.title)}</h3>
          <blockquote class="teaser-text">${esc(s.teaser || '')}</blockquote>
          <a class="text-link teaser-cta" href="#library-${esc(s.id)}">${t('teasers.cta')}</a>
        </div>
      </article>`;
    })
    .join('');
}

const LIB_FILTER = { act: 'all', ep: 'all', mediaOnly: false };

const pad2 = (n) => String(Number(n) || 0).padStart(2, '0');

/** Auto-linked multimedia for one scene from assets/data/media-manifest.json. */
function sceneMedia(s) {
  const bucket = (MEDIA && MEDIA.scenes && MEDIA.scenes[s.id]) || {};
  return {
    images: Array.isArray(bucket.images) ? bucket.images : [],
    videos: Array.isArray(bucket.videos) ? bucket.videos : [],
  };
}

/** Canonical folder & file-name template for dropping auto-linked scene media. */
function sceneDropSpec(s) {
  const act = actNumberOfScene(s);
  const ep = s.episode != null ? pad2(s.episode) : '00';
  const num = s.number != null && String(s.number).trim() ? pad2(s.number) : '00';
  return {
    act,
    ep,
    num,
    folder: `assets/media/acts/act-${act}/ep${ep}-sc${num}-${s.id}/`,
    pattern: `a${pad2(act)}-e${ep}-s${num}-01-slug.png`,
  };
}

function mediaTitle(im) {
  return (LANG === 'pl' && im.title_pl) ? im.title_pl : (im.title || '');
}

function mediaNote(im) {
  return (LANG === 'pl' && im.note_pl) ? im.note_pl : (im.note || '');
}

function mediaCode(im) {
  const parts = [];
  if (im.act != null) parts.push('A' + pad2(im.act));
  if (im.episode != null) parts.push('E' + pad2(im.episode));
  if (im.sceneNumber) parts.push('S' + pad2(im.sceneNumber));
  if (im.shot) parts.push(pad2(im.shot));
  return parts.join('·');
}

function mediaToEntry(im, fallbackCaption, category) {
  const note = mediaNote(im);
  const code = mediaCode(im);
  const caption = [code, note || fallbackCaption].filter(Boolean).join(' · ');
  return {
    key: im.src,
    title: mediaTitle(im),
    caption,
    category,
    // Strip thumbnails and the inline slide use the light WebP; `src` stays the
    // PNG master for the "open original" link (same split as the catalogue).
    thumb: im.thumb || im.src,
    thumb2x: im.big || im.thumb || im.src,
    webp: im.big || im.thumb || im.src,
    src: im.src,
    width: im.width || 1600,
    height: im.height || 672,
  };
}

function renderLibraryFilters() {
  const bar = $('#libraryFilters');
  if (!bar || !DATA) return;
  const scenes = DATA.scenes || [];
  const acts = actsData();
  const withMediaCount = scenes.filter((s) => {
    const m = sceneMedia(s);
    return m.images.length > 0 || m.videos.length > 0;
  }).length;
  const epSet = new Set(scenes.map((s) => Number(s.episode)).filter((n) => Number.isFinite(n) && n > 0));
  const eps = [...epSet].sort((a, b) => a - b);
  const epHasMedia = new Set(
    scenes
      .filter((s) => {
        const m = sceneMedia(s);
        return m.images.length > 0 || m.videos.length > 0;
      })
      .map((s) => Number(s.episode))
  );

  const actBtns = [
    `<button type="button" class="lib-filter-btn" data-lib-act="all" aria-pressed="${LIB_FILTER.act === 'all'}">${esc(t('library.allActs'))}</button>`,
    ...acts.map((a) => {
      const n = String(a.number);
      return `<button type="button" class="lib-filter-btn" data-lib-act="${esc(n)}" aria-pressed="${LIB_FILTER.act === n}">${esc(t('act.word'))} ${roman(Number(n))}</button>`;
    }),
  ].join('');

  const mediaToggle = `<button type="button" class="lib-filter-btn lib-filter-accent" data-lib-media="1" aria-pressed="${LIB_FILTER.mediaOnly}">${esc(t('library.withMedia', { n: withMediaCount }))}</button>`;

  const epBtns = [
    `<button type="button" class="lib-ep-btn" data-lib-ep="all" aria-pressed="${LIB_FILTER.ep === 'all'}">${esc(t('library.allEps'))}</button>`,
    ...eps.map((ep) => {
      const k = String(ep);
      const hasM = epHasMedia.has(ep);
      return `<button type="button" class="lib-ep-btn${hasM ? ' has-media' : ''}" data-lib-ep="${esc(k)}" aria-pressed="${LIB_FILTER.ep === k}">${esc(t('library.epShort'))} ${ep}</button>`;
    }),
  ].join('');

  bar.innerHTML = `
    <div class="library-filter-row">
      <div class="library-filter-group">${actBtns}${mediaToggle}</div>
      <p class="library-summary" id="librarySummary"></p>
    </div>
    <div class="library-ep-row">${epBtns}</div>
  `;
}

function applyLibraryFilter() {
  const list = $('#libraryList');
  if (!list) return;
  const cards = [...list.querySelectorAll('.library-card')];
  let shown = 0;
  let linked = 0;
  cards.forEach((card) => {
    const matchAct = LIB_FILTER.act === 'all' || card.dataset.sceneAct === LIB_FILTER.act;
    const matchEp = LIB_FILTER.ep === 'all' || card.dataset.episode === LIB_FILTER.ep;
    const count = Number(card.dataset.mediaCount || '0');
    const matchMedia = !LIB_FILTER.mediaOnly || count > 0;
    const vis = matchAct && matchEp && matchMedia;
    card.hidden = !vis;
    if (vis) {
      shown++;
      linked += count;
    }
  });
  const sum = $('#librarySummary');
  if (sum) sum.textContent = t('library.summary', { shown, linked });
  const empty = $('#libraryEmpty');
  if (empty) empty.hidden = shown > 0;
}

function wireLibraryFilters() {
  document.addEventListener('click', (e) => {
    const target = /** @type {HTMLElement} */ (e.target);
    const actBtn = target.closest('[data-lib-act]');
    if (actBtn) {
      LIB_FILTER.act = actBtn.getAttribute('data-lib-act') || 'all';
      LIB_FILTER.ep = 'all';
      renderLibraryFilters();
      applyLibraryFilter();
      return;
    }
    const epBtn = target.closest('[data-lib-ep]');
    if (epBtn) {
      LIB_FILTER.ep = epBtn.getAttribute('data-lib-ep') || 'all';
      if (LIB_FILTER.ep !== 'all') {
        const match = (DATA && DATA.scenes || []).find((s) => String(s.episode) === LIB_FILTER.ep);
        if (match) LIB_FILTER.act = String(actNumberOfScene(match));
      }
      renderLibraryFilters();
      applyLibraryFilter();
      return;
    }
    const mediaBtn = target.closest('[data-lib-media]');
    if (mediaBtn) {
      LIB_FILTER.mediaOnly = !LIB_FILTER.mediaOnly;
      renderLibraryFilters();
      applyLibraryFilter();
      return;
    }
    const anchor = target.closest('a[href^="#library-"]');
    if (anchor) {
      const id = (anchor.getAttribute('href') || '').slice(1);
      const card = id ? document.getElementById(id) : null;
      if (card && card.hidden) {
        LIB_FILTER.act = 'all';
        LIB_FILTER.ep = 'all';
        LIB_FILTER.mediaOnly = false;
        renderLibraryFilters();
        applyLibraryFilter();
      }
    }
  });
}

function renderLibrary() {
  const list = $('#libraryList');
  if (!list || !DATA) return;
  renderLibraryFilters();
  const ordered = [...DATA.scenes].sort((a, b) => (a.episode || 99) - (b.episode || 99));
  list.innerHTML = ordered
    .map((s) => {
      const chips = castChips(s);
      const actNum = actNumberOfScene(s);
      const sm = sceneMedia(s);
      const extraTotal = sm.images.length + sm.videos.length;
      const spec = sceneDropSpec(s);
      const stripHtml = sm.images.length
        ? `<div class="library-strip-wrap">
            <p class="library-strip-label">${esc(t('library.framesLabel', { n: sm.images.length }))}</p>
            <div class="library-strip">
              ${sm.images
                .map((im, idx) => {
                  const title = mediaTitle(im);
                  const w = im.width ? ` width="${im.width}"` : '';
                  const h = im.height ? ` height="${im.height}"` : '';
                  const shotTag = im.shot ? `<span class="library-shot-num">${esc(im.shot)}</span>` : '';
                  return `<button type="button" class="library-thumb" data-art="scene:${esc(s.id)}:${idx + 1}"
                    aria-label="${esc(t('library.openShot', { title }))}" title="${esc(title)}">
                    <img src="${esc(im.src)}" alt="${esc(title)}"${w}${h} loading="lazy" decoding="async">
                    ${shotTag}
                  </button>`;
                })
                .join('')}
            </div>
          </div>`
        : '';
      const vidsHtml = sm.videos.length
        ? `<div class="library-videos">${sm.videos.map(actVideoHtml).join('')}</div>`
        : '';
      const packTotal = 1 + sm.images.length + (s.characters ? s.characters.length : 0);
      const openLabel = sm.images.length ? `${t('scene.open')} (${packTotal})` : t('scene.open');
      return `<article class="library-card reveal" id="library-${esc(s.id)}" data-scene-act="${actNum}" data-episode="${esc(s.episode ?? '')}" data-media-count="${extraTotal}">
        <div class="library-media-col">
          <div class="library-media" data-art="scene:${esc(s.id)}" tabindex="0" role="button"
            aria-label="${esc(t('scene.viewFrame', { title: s.title }))}">
            ${fill(s.file, {
              alt: s.title + ' — ' + s.caption,
              sizes: '(max-width: 900px) 92vw, 34vw',
            })}
            ${extraTotal > 0 ? `<span class="library-frame-badge">${esc(t('library.framesBadge', { n: extraTotal }))}</span>` : ''}
          </div>
          ${stripHtml}
          ${vidsHtml}
        </div>
        <div class="library-body">
          <p class="library-meta">${actLink(s)} · ${t('library.episode')} ${esc(s.episode ?? '')}${s.number ? ` · ${esc(t('library.sceneShort'))} ${esc(pad2(s.number))}` : ''}${s.location ? ' · ' + esc(s.location) : ''}</p>
          <h3 class="library-title">${esc(s.title)}</h3>
          <p class="library-synopsis">${esc(s.synopsis || s.caption || '')}</p>
          ${beatsHtml(s, 'library-beats')}
          <blockquote class="library-teaser">${esc(s.teaser || '')}</blockquote>
          ${chips ? `<div class="library-cast" aria-label="${esc(t('library.cast'))}">${chips}</div>` : ''}
          ${s.script ? `<details class="scene-full"><summary>${t('scene.readFull')}</summary>${scriptHtml(s)}</details>` : ''}
          <button type="button" class="scene-open" data-art="scene:${esc(s.id)}">${openLabel}</button>
          <p class="library-drop"><span>${esc(t('library.dropLabel'))}:</span> <code>${esc(spec.folder)}${esc(spec.pattern)}</code></p>
          <p class="scene-doclink"><a class="text-link" href="${LANG === 'pl' ? 'SCENARIUSZ.md' : 'SCENARIO.md'}" data-scenario-doc>${t('scene.fullScenario')}</a></p>
        </div>
      </article>`;
    })
    .join('');
  applyLibraryFilter();
}

/* ---------- render: acts ------------------------------------------------- */

const ROMAN = ['I', 'II', 'III', 'IV', 'V'];
const roman = (n) => ROMAN[n - 1] || String(n);

/** Act number from a scene's act label ("Act II" / "Akt II"). */
function actNumberFromLabel(label) {
  const romanMap = { I: 1, II: 2, III: 3, IV: 4, V: 5 };
  const token = String(label || '').trim().split(/\s+/).pop();
  return romanMap[token] || 1;
}

/** The act a scene belongs to (from DATA.acts episode ranges when present). */
function actNumberOfScene(s) {
  if (DATA && Array.isArray(DATA.acts) && s.episode != null) {
    const found = DATA.acts.find((a) => (a.episodes || []).map(Number).includes(Number(s.episode)));
    if (found) return Number(found.number);
  }
  return actNumberFromLabel(s.act);
}

/** Act definitions from the data, with a scene-derived fallback. */
function actsData() {
  if (DATA && Array.isArray(DATA.acts) && DATA.acts.length) return DATA.acts;
  const map = new Map();
  ((DATA && DATA.scenes) || []).forEach((s) => {
    const n = actNumberOfScene(s);
    if (!map.has(n)) map.set(n, []);
    if (s.episode != null) map.get(n).push(Number(s.episode));
  });
  return [...map.entries()]
    .sort((a, b) => a[0] - b[0])
    .map(([n, eps]) => ({ number: n, episodes: eps.sort((a, b) => a - b), title: '', tagline: '', description: '', themes: [] }));
}

function actByNumber(n) {
  return actsData().find((a) => Number(a.number) === Number(n)) || null;
}

/** Scenes of an act, in episode order. */
function actScenes(a) {
  const eps = (a.episodes || []).map(Number);
  return [...((DATA && DATA.scenes) || [])]
    .filter((s) => (eps.length ? eps.includes(Number(s.episode)) : actNumberOfScene(s) === Number(a.number)))
    .sort((x, y) => (x.episode || 99) - (y.episode || 99));
}

function episodeRange(a) {
  const eps = (a.episodes || []).map(Number);
  if (!eps.length) return '';
  return eps.length === 1 ? String(eps[0]) : `${eps[0]}–${eps[eps.length - 1]}`;
}

/** Inline button that enters an act (used in scene / teaser / library meta lines). */
function actLink(s) {
  const n = actNumberOfScene(s);
  const a = actByNumber(n);
  return `<button type="button" class="act-link" data-act="${n}" aria-label="${esc(t('act.openAria', { n, title: (a && a.title) || '' }))}">${esc(t('act.word'))} ${roman(n)}</button>`;
}

/** Multimedia for an act: manifest files (assets/media/acts/) + scene stills. */
function actMedia(a) {
  const n = Number(a.number);
  const entry = (MEDIA && MEDIA.acts && (MEDIA.acts[String(n)] || MEDIA.acts[n])) || {};
  return {
    videos: Array.isArray(entry.videos) ? entry.videos : [],
    images: Array.isArray(entry.images) ? entry.images : [],
    stills: actScenes(a).filter((s) => !s.pending),
  };
}

const VIDEO_TYPES = { mp4: 'video/mp4', webm: 'video/webm', mov: 'video/quicktime', m4v: 'video/mp4', ogv: 'video/ogg' };

function actVideoHtml(v) {
  const ext = String(v.src || '').split('.').pop().toLowerCase();
  return `<figure class="act-video">
    <video controls preload="none"${v.poster ? ` poster="${esc(v.poster)}"` : ''}>
      <source src="${esc(v.src)}" type="${VIDEO_TYPES[ext] || 'video/mp4'}">
    </video>
    <figcaption>${esc(v.title || '')}</figcaption>
  </figure>`;
}

function renderActs() {
  const grid = $('#actGrid');
  if (!grid || !DATA) return;
  grid.innerHTML = actsData()
    .map((a) => {
      const n = Number(a.number);
      const scenes = actScenes(a).filter((s) => !s.pending);
      const collage = scenes
        .slice(0, 3)
        .map((s) => fill(s.file, { alt: '', sizes: '(max-width: 720px) 30vw, 22vw' }))
        .join('');
      return `<article class="act-card reveal${n === CURRENT_ACT ? ' is-active' : ''}">
        ${collage ? `<div class="act-collage">${collage}</div>` : ''}
        <div class="act-card-body">
          <p class="act-card-eyebrow">${esc(t('act.word'))} ${roman(n)} · ${esc(t('act.episodes', { range: episodeRange(a) }))}</p>
          <h3 class="act-card-title">${esc(a.title || '')}</h3>
          <p class="act-card-tagline">${esc(a.tagline || '')}</p>
          <button type="button" class="btn btn-ghost act-open" data-act="${n}" aria-pressed="${n === CURRENT_ACT}" aria-label="${esc(t('act.openAria', { n, title: a.title || '' }))}">${t('act.enter')}</button>
        </div>
      </article>`;
    })
    .join('');
}

function renderActDetail() {
  const box = $('#actDetail');
  if (!box || !DATA) return;
  const a = actByNumber(CURRENT_ACT) || actsData()[0];
  if (!a) { box.innerHTML = ''; return; }
  const n = Number(a.number);
  const scenes = actScenes(a);
  const media = actMedia(a);
  const desc = String(a.description || '').split(/\n{2,}/).map((p) => p.trim()).filter(Boolean);
  const episodeRows = scenes
    .map((s) => `<li><a class="act-episode" href="#library-${esc(s.id)}"><span class="act-episode-num">${esc(t('library.episode'))} ${esc(s.episode ?? '')}</span><span class="act-episode-title">${esc(s.title)}</span><span class="act-episode-teaser">${esc(s.teaser || '')}</span></a></li>`)
    .join('');
  const stillsHtml = media.stills
    .map((s) => `<figure class="act-media-item">
        <div class="act-media-frame" data-art="scene:${esc(s.id)}" tabindex="0" role="button" aria-label="${esc(t('scene.viewFrame', { title: s.title }))}">${fill(s.file, { alt: s.title + ' — ' + s.caption, sizes: '(max-width: 720px) 92vw, (max-width: 1080px) 46vw, 31vw' })}</div>
        <figcaption>${esc(t('library.episode'))} ${esc(s.episode ?? '')} · ${esc(s.title)}</figcaption>
      </figure>`)
    .join('');
  const imagesHtml = media.images
    .map((im, idx) => {
      const title = mediaTitle(im);
      const w = im.width ? ` width="${im.width}"` : '';
      const h = im.height ? ` height="${im.height}"` : '';
      const sceneTag = im.scene && im.episode != null && im.sceneNumber
        ? `<a class="act-scene-tag" href="#library-${esc(im.scene)}">${esc(t('act.sceneLink', { ep: im.episode, sc: pad2(im.sceneNumber) }))}</a> `
        : (im.episode != null ? `<span class="act-ep-tag">${esc(t('library.epShort'))} ${esc(im.episode)}</span> ` : '');
      return `<figure class="act-media-item">
        <div class="act-media-frame" data-art="actimg:${n}:${idx}" tabindex="0" role="button" aria-label="${esc(t('act.openImageAria', { title }))}">
          <img src="${esc(im.src)}" alt="${esc(title)}"${w}${h} loading="lazy" decoding="async">
        </div>
        <figcaption>${sceneTag}${esc(title)}</figcaption>
      </figure>`;
    })
    .join('');
  const videosHtml = media.videos.map(actVideoHtml).join('');
  const imageCount = media.stills.length + media.images.length;
  box.innerHTML = `<article class="act-detail-card" id="act-${n}">
    <p class="act-detail-eyebrow">${esc(t('act.word'))} ${roman(n)} · ${esc(t('act.episodes', { range: episodeRange(a) }))}</p>
    <h3 class="act-detail-title">${esc(a.title || '')}</h3>
    ${a.tagline ? `<blockquote class="library-teaser act-detail-tagline">${esc(a.tagline)}</blockquote>` : ''}
    ${desc.map((p) => `<p class="act-detail-desc">${esc(p)}</p>`).join('')}
    ${a.themes && a.themes.length ? `<div class="act-themes" aria-label="${esc(t('act.themes'))}">${a.themes.map((th) => `<span class="cast-chip">${esc(th)}</span>`).join('')}</div>` : ''}
    ${episodeRows ? `<h4 class="act-subhead">${t('act.episodeList')}</h4><ul class="act-episodes">${episodeRows}</ul>` : ''}
    <h4 class="act-subhead">${t('act.media')}</h4>
    <p class="act-media-counts">${esc(t('act.counts', { v: media.videos.length, i: imageCount }))}</p>
    ${videosHtml ? `<div class="act-video-grid">${videosHtml}</div>` : ''}
    ${stillsHtml || imagesHtml ? `<div class="act-media-grid">${stillsHtml}${imagesHtml}</div>` : ''}
    <p class="act-media-hint">${esc(t('act.mediaHint', { n }))}</p>
  </article>`;
}

/** Open an act: re-render cards + detail, persist ?act=, scroll to the detail. */
function selectAct(n, scroll = true) {
  const num = Number(n);
  if (!actByNumber(num)) return;
  CURRENT_ACT = num;
  renderActs();
  renderActDetail();
  wireReveals();
  try {
    const u = new URL(window.location.href);
    u.searchParams.set('act', String(num));
    window.history.replaceState(null, '', u.toString());
  } catch (e) { /* ignore */ }
  if (scroll) {
    const el = $('#actDetail');
    try { el?.scrollIntoView?.({ behavior: 'smooth', block: 'start' }); } catch (e) { /* ignore */ }
  }
}

/** Initial act from ?act= / #act-N deep links. */
function initialAct() {
  try {
    const u = new URL(window.location.href);
    const q = Number(u.searchParams.get('act'));
    if (q >= 1) return q;
    const m = u.hash.match(/^#act-(\d+)$/);
    if (m) return Number(m[1]);
  } catch (e) { /* ignore */ }
  return 1;
}

/* ---------- render: gallery --------------------------------------------- */

/** Every piece in the package, in one flat list for the gallery + lightbox. */
function buildIndex() {
  const out = [];
  const push = (key, title, caption, category) => out.push(entry(key, title, caption, category));

  DATA.characters.forEach((c) => {
    push('characters/portraits/' + (c.slug || c.id) + '-portrait.png', c.name + ' — ' + t('char.portraitTag'), c.role + ' · ' + c.epithet, 'Characters');
    push('characters/full-body/' + (c.slug || c.id) + '-full-body.png', c.name + ' — ' + t('char.fullBodyTag'), t('gal.charCaption'), 'Characters');
    if (c.expression && unifiedFor(c)?.expression) push(c.expression.file, c.name + ' — ' + c.expression.title, t('gal.exprCaption', { note: c.expression.note }), 'Characters');
    if (c.turnaround) push(c.turnaround.file, c.name + ' — ' + t('gal.modelSheet'), t('gal.turnaroundCaption'), 'Characters');
    // Pose/expression sheets: no unified equivalent in assets/media/characters/ yet — omitted.
  });
  DATA.locations.forEach((l) => push(l.file, l.name, l.district + ' · ' + l.role + (l.text ? ' — ' + l.text : ''), 'Locations'));
  DATA.scenes.filter((s) => !s.pending).forEach((s) => {
    const e = entry(s.file, s.title, s.act + ' · ' + s.caption, 'Scenes');
    e.sceneId = s.id;
    out.push(e);
  });
  (DATA.backgrounds || []).forEach((i) => push(i.file, i.title, i.note, 'Backgrounds'));
  (DATA.keyframes || []).forEach((i) => push(i.file, i.title, i.note, 'Keyframes'));
  (DATA.styles || []).forEach((i) => push(i.file || 'styles/' + i.id + '.png', i.title, i.note, 'Styles'));
  DATA.conceptArt
    .filter((i) => !i.pending)
    .forEach((i) => push(i.file || 'concept-art/' + i.id + '.png', i.title, i.note, 'Concept art'));
  DATA.behindTheScenes.forEach((i) => push(i.file || 'behind-the-scenes/' + i.id + '.png', i.title, i.note, 'Process'));
  DATA.reference.forEach((i) => push(i.file || 'reference/' + i.id + '.png', i.title, i.source || i.note, 'Reference'));
  (DATA.props || []).forEach((i) => push(i.file, i.title, i.note, 'Props'));
  (DATA.vehicles || []).forEach((i) => push(i.file, i.title, i.role, 'Vehicles'));
  DATA.characters.forEach((c) => {
    const slug = c.slug || c.id;
    push(`characters/views/${slug}-back.png`, c.name + ' — ' + t('char.viewBack'), t('char.fullBodyTag'), 'Characters');
    push(`characters/views/${slug}-left.png`, c.name + ' — ' + t('char.viewLeft'), t('char.fullBodyTag'), 'Characters');
    push(`characters/views/${slug}-right.png`, c.name + ' — ' + t('char.viewRight'), t('char.fullBodyTag'), 'Characters');
  });
  if (DATA.poster) push(DATA.poster.file, DATA.poster.title, DATA.poster.note, 'Cover');
  push('cover/key-art-warsaw-dusk.png', t('gal.keyArtTitle'), t('gal.keyArtCaption'), 'Cover');
  return out;
}

/** @type {ReturnType<typeof buildIndex>} */
let INDEX = [];
/** Total pieces in the gallery — shown in the hero counter. */
let GALLERY_TOTAL = 0;

function renderGallery() {
  INDEX = buildIndex();
  // The hero count is the real number of pieces in the gallery, not a sum of
  // section totals (which misses turns, pose sheets, the poster and key art).
  GALLERY_TOTAL = INDEX.length;
  const artCount = $('#artCount');
  if (artCount) artCount.textContent = String(GALLERY_TOTAL);
  const grid = $('#galleryGrid');
  const bar = $('#filterBar');
  if (!grid || !bar) return;

  const cats = ['All', ...Array.from(new Set(INDEX.map((i) => i.category)))];
  bar.innerHTML = cats
    .map(
      (c) =>
        `<button class="filter-btn" type="button" data-cat="${esc(c)}" aria-pressed="${c === 'All'}">${esc(c === 'All' ? t('gallery.all') : tCat(c))}</button>`
    )
    .join('');

  grid.innerHTML = INDEX.map((item, i) => {
    const alt = item.title + (item.caption ? ' — ' + item.caption : '');
    return `<button class="tile" type="button" data-index="${i}" data-cat="${esc(item.category)}"
        aria-label="${esc(t('gallery.openAria', { title: item.title }))}">
        ${picture(item.key, { alt, sizes: '(max-width: 720px) 92vw, 24vw' })}
        <span class="tile-cap">${esc(item.title)}</span>
      </button>`;
  }).join('');

  if (!bar.dataset.wired) {
    bar.dataset.wired = '1';
    bar.addEventListener('click', (e) => {
    const btn = /** @type {HTMLElement} */ (e.target).closest('.filter-btn');
    if (!btn) return;
    const cat = btn.dataset.cat;
    $$('.filter-btn', bar).forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
    let shown = 0;
    $$('.tile', grid).forEach((tile) => {
      const match = cat === 'All' || tile.dataset.cat === cat;
      tile.hidden = !match;
      if (match) shown++;
    });
    const empty = $('#galleryEmpty');
    if (empty) empty.hidden = shown > 0;
    });
  }
}

/* ---------- lightbox ---------------------------------------------------- */

const LB = {
  open: false,
  index: 0,
  items: /** @type {any[]} */ ([]),
  info: /** @type {string|null} */ (null),
  lastFocus: /** @type {HTMLElement|null} */ (null),
};

function lbEls() {
  return {
    box: $('#lightbox'),
    img: /** @type {HTMLImageElement|null} */ ($('#lbImage')),
    title: $('#lbTitle'),
    caption: $('#lbCaption'),
    foot: $('#lbFoot'),
    download: /** @type {HTMLAnchorElement|null} */ ($('#lbDownload')),
  };
}

function lbShow(i) {
  const { img, title, caption, foot, download } = lbEls();
  if (!img || !LB.items.length) return;
  LB.index = (i + LB.items.length) % LB.items.length;
  const item = LB.items[LB.index];

  // A collection of one cannot be stepped: hide the arrows instead of leaving
  // two buttons that appear to do nothing.
  const many = LB.items.length > 1;
  ['#lbPrev', '#lbNext'].forEach((sel) => {
    const b = $(sel);
    if (b) b.hidden = !many;
  });

  // Preload the neighbours so the next tap switches instantly instead of
  // looking like it was ignored while the file is still arriving.
  if (many && typeof window !== 'undefined' && typeof window.Image === 'function') {
    [LB.index + 1, LB.index - 1].forEach((n) => {
      const sib = LB.items[(n + LB.items.length) % LB.items.length];
      if (sib && sib !== item) {
        const pre = new window.Image();
        pre.src = sib.src || sib.webp;
      }
    });
  }

  // Always load the full-resolution file in the viewer. The thumbs are cropped
  // derivatives (4:5 for character art), so using them here would silently cut
  // the image inside the lightbox — the one place it must never be cropped.
  img.src = item.src;
  img.removeAttribute('srcset');
  img.sizes = '100vw';
  img.width = item.width;
  img.height = item.height;
  img.alt = item.title + (item.caption ? ' — ' + item.caption : '');
  if (title) title.textContent = item.title;
  if (caption) caption.textContent = item.caption || '';
  if (foot) foot.textContent = many
    ? `${LB.index + 1} / ${LB.items.length} · ${tCat(item.category)}`
    : tCat(item.category);
  const stage = img.closest('.lightbox-stage');
  if (stage) {
    stage.classList.add('is-loading');
    const clear = () => stage.classList.remove('is-loading');
    if (typeof img.decode === 'function') {
      img.decode().then(clear).catch(clear);
    } else if (img.complete) {
      clear();
    } else {
      img.addEventListener('load', clear, { once: true });
      img.addEventListener('error', clear, { once: true });
    }
  }
  if (download) {
    download.href = item.webp;
    download.download = item.webp.split('/').pop() || 'image.webp';
  }

  // Optional side dossier (scenes): stays put while stepping through the pack.
  const info = document.getElementById('lbInfo');
  const boxNow = lbEls().box;
  if (info) {
    if (LB.info) {
      info.innerHTML = LB.info;
      info.hidden = false;
      boxNow?.classList.add('has-info');
    } else {
      info.innerHTML = '';
      info.hidden = true;
      boxNow?.classList.remove('has-info');
    }
  }
}

function lbOpen(items, index, info) {
  const { box } = lbEls();
  if (!box) return;
  LB.items = items;
  LB.info = info || null;
  LB.lastFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  box.hidden = false;
  document.body.classList.add('is-locked');
  lbShow(index);
  requestAnimationFrame(() => box.classList.add('is-open'));
  LB.open = true;
  $('#lbClose')?.focus();
}

function lbClose() {
  const { box } = lbEls();
  if (!box || !LB.open) return;
  LB.open = false;
  LB.info = null;
  const infoEl = document.getElementById('lbInfo');
  if (infoEl) {
    infoEl.innerHTML = '';
    infoEl.hidden = true;
  }
  box.classList.remove('has-info');
  box.classList.remove('is-open');
  document.body.classList.remove('is-locked');
  const done = () => {
    box.hidden = true;
    LB.lastFocus?.focus();
  };
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) done();
  else setTimeout(done, 220);
}

function lbStep(dir) {
  if (LB.items.length < 2) return;
  lbShow(LB.index + dir);
}

/** Graphics segmented to one scene: hero still, auto-linked scene frames, then cast portraits. */
function scenePack(s) {
  const byId = {};
  [...DATA.characters, ...(DATA.supporting || [])].forEach((c) => { byId[c.id] = c; });
  const still = entry(s.file, s.title, s.act + ' · ' + (s.location || ''), 'Scenes');
  const linked = sceneMedia(s).images.map((im) =>
    mediaToEntry(im, s.title + (s.location ? ' · ' + s.location : ''), 'Scenes')
  );
  const cast = (s.characters || [])
    .map((id) => byId[id])
    .filter(Boolean)
    .filter((c) => DATA.characters.some((x) => x.id === c.id))
    .map((c) => entry(
      'characters/portraits/' + (c.slug || c.id) + '-portrait.png',
      c.name + ' — ' + t('char.portraitTag'),
      c.role + (c.epithet ? ' · ' + c.epithet : ''),
      'Scenes'
    ));
  return [still, ...linked, ...cast];
}

/** The scene dossier rendered in the lightbox side panel. */
function sceneInfo(s) {
  const chips = castChips(s);
  return `
    <p class="lb-info-meta">${actLink(s)} · ${t('library.episode')} ${esc(s.episode ?? '')}${s.location ? ' · ' + esc(s.location) : ''}</p>
    <p class="lb-info-synopsis">${esc(s.synopsis || s.caption || '')}</p>
    ${beatsHtml(s, 'lb-info-beats')}
    ${s.teaser ? `<blockquote class="lb-info-teaser">${esc(s.teaser)}</blockquote>` : ''}
    ${chips ? `<div class="lb-info-cast" aria-label="${esc(t('library.cast'))}">${chips}</div>` : ''}
    ${s.script ? `<details class="lb-info-script"><summary>${t('scene.readFull')}</summary>${scriptHtml(s)}</details>` : ''}
    <p class="lb-info-doc"><a class="text-link" href="${LANG === 'pl' ? 'SCENARIUSZ.md' : 'SCENARIO.md'}" data-scenario-doc>${t('scene.fullScenario')}</a></p>`;
}

/** Resolve a data-art token ("portrait:zosia") to { items, index, title }. */
function collectionFor(token) {
  const [kind, id, subIdx] = token.split(':');
  const c = DATA.characters.find((x) => x.id === id);
  const loc = DATA.locations.find((x) => x.id === id);
  const sc = DATA.scenes.find((x) => x.id === id);
  const ca = DATA.conceptArt.find((x) => x.id === id);
  const bt = DATA.behindTheScenes.find((x) => x.id === id);
  const rf = DATA.reference.find((x) => x.id === id);

  if (kind === 'portrait' && c) {
    return {
      items: [
        entry('characters/portraits/' + (c.slug || c.id) + '-portrait.png', c.name + ' — ' + t('char.portraitTag'), c.role, 'Characters'),
        entry('characters/full-body/' + (c.slug || c.id) + '-full-body.png', c.name + ' — ' + t('char.fullBodyTag'), t('gal.charCaption'), 'Characters'),
      ],
      index: 0,
    };
  }
  if (kind === 'body' && c) {
    return {
      items: [
        entry('characters/portraits/' + (c.slug || c.id) + '-portrait.png', c.name + ' — ' + t('char.portraitTag'), c.role, 'Characters'),
        entry('characters/full-body/' + (c.slug || c.id) + '-full-body.png', c.name + ' — ' + t('char.fullBodyTag'), t('gal.charCaption'), 'Characters'),
      ],
      index: 1,
    };
  }
  if (kind === 'expression' && c && c.expression && unifiedFor(c)?.expression) {
    const items = [
      entry('characters/portraits/' + (c.slug || c.id) + '-portrait.png', c.name + ' — ' + t('char.portraitTag'), c.role, 'Characters'),
      entry(c.expression.file, c.name + ' — ' + c.expression.title, t('gal.exprCaption', { note: c.expression.note }), 'Characters'),
      entry('characters/full-body/' + (c.slug || c.id) + '-full-body.png', c.name + ' — ' + t('char.fullBodyTag'), t('gal.charCaption'), 'Characters'),
    ];
    return { items, index: 1 };
  }
  const pr = (DATA.props || []).find((x) => x.id === id);
  const vh = (DATA.vehicles || []).find((x) => x.id === id);
  if (kind === 'vehicle' && vh) {
    const items = DATA.vehicles.map((x) => entry(x.file, x.title, x.role + ' · ' + x.note, 'Vehicles'));
    return { items, index: DATA.vehicles.indexOf(vh) };
  }
  if (kind === 'prop' && pr) {
    const items = DATA.props.map((x) => entry(x.file, x.title, x.note, 'Props'));
    return { items, index: DATA.props.indexOf(pr) };
  }
  if (kind === 'turnaround' && c && c.turnaround) {
    const items = [
      entry('characters/portraits/' + (c.slug || c.id) + '-portrait.png', c.name + ' — ' + t('char.portraitTag'), c.role, 'Characters'),
      entry('characters/full-body/' + (c.slug || c.id) + '-full-body.png', c.name + ' — ' + t('char.fullBodyTag'), t('gal.charCaption'), 'Characters'),
    ];
    if (c.expression && unifiedFor(c)?.expression) items.push(entry(c.expression.file, c.name + ' — ' + c.expression.title, t('char.exprSheet'), 'Characters'));
    const uslug = c.slug || c.id;
    items.push(entry(`characters/views/${uslug}-back.png`, c.name + ' — ' + t('char.viewBack'), t('char.fullBodyTag'), 'Characters'));
    items.push(entry(`characters/views/${uslug}-left.png`, c.name + ' — ' + t('char.viewLeft'), t('char.fullBodyTag'), 'Characters'));
    items.push(entry(`characters/views/${uslug}-right.png`, c.name + ' — ' + t('char.viewRight'), t('char.fullBodyTag'), 'Characters'));
    items.push(entry(c.turnaround.file, c.name + ' — ' + t('gal.modelSheet'), t('gal.turnaroundCaption'), 'Characters'));
    return { items, index: items.length - 1 };
  }
  const extraMatch = token.match(/^extra:([^:]+):(\d+)$/);
  if (extraMatch) {
    const ec = DATA.characters.find((x) => x.id === extraMatch[1]);
    if (ec && unifiedFor(ec)) {
      const eslug = ec.slug || ec.id;
      const items = [
        entry('characters/portraits/' + eslug + '-portrait.png', ec.name + ' — ' + t('char.portraitTag'), ec.role, 'Characters'),
        entry('characters/full-body/' + eslug + '-full-body.png', ec.name + ' — ' + t('char.fullBodyTag'), t('gal.charCaption'), 'Characters'),
        entry(`characters/views/${eslug}-back.png`, ec.name + ' — ' + t('char.viewBack'), t('char.fullBodyTag'), 'Characters'),
        entry(`characters/views/${eslug}-left.png`, ec.name + ' — ' + t('char.viewLeft'), t('char.fullBodyTag'), 'Characters'),
        entry(`characters/views/${eslug}-right.png`, ec.name + ' — ' + t('char.viewRight'), t('char.fullBodyTag'), 'Characters'),
      ];
      return { items, index: Math.min(Number(extraMatch[2]) || 0, 2) + 2 };
    }
  }
  const sheetMatch = token.match(/^sheet:([^:]+):(poses|expressions)$/);
  if (sheetMatch) {
    const sc2 = DATA.characters.find((x) => x.id === sheetMatch[1]);
    if (sc2 && sc2.sheets) {
      const slug = sc2.slug || sc2.id;
      const items = [
        entry('characters/portraits/' + slug + '-portrait.png', sc2.name + ' — ' + t('char.portraitTag'), sc2.role, 'Characters'),
        entry('characters/full-body/' + slug + '-full-body.png', sc2.name + ' — ' + t('char.fullBodyTag'), t('gal.charCaption'), 'Characters'),
      ];
      if (sc2.expression && unifiedFor(sc2)?.expression) items.push(entry(sc2.expression.file, sc2.name + ' — ' + sc2.expression.title, t('char.exprSheet'), 'Characters'));
      if (sc2.turnaround) items.push(entry(sc2.turnaround.file, sc2.name + ' — ' + t('gal.modelSheet'), t('gal.turnaroundCaption'), 'Characters'));
      const wanted = sc2.sheets[sheetMatch[2]];
      items.push(entry(wanted.file, sc2.name + ' — ' + (sheetMatch[2] === 'poses' ? t('gal.poseSheet') : t('gal.exprSheet')), wanted.note, 'Characters'));
      return { items, index: items.length - 1 };
    }
  }
  const sp = (DATA.supporting || []).find((x) => x.id === id);
  const bg = (DATA.backgrounds || []).find((x) => x.id === id);
  const st = (DATA.styles || []).find((x) => x.id === id);
  // 'support' tokens are no longer generated: supporting cast cards are
  // text-only (monograms), because no unified art exists for them in
  // assets/media/characters/. `sp` intentionally unused.
  void sp;
  if (kind === 'location' && loc) {
    const items = DATA.locations.map((x) => entry(x.file, x.name, x.district + ' · ' + x.role + (x.text ? ' — ' + x.text : ''), 'Locations'));
    return { items, index: DATA.locations.indexOf(loc) };
  }
  if (kind === 'scene' && sc) {
    const items = scenePack(sc);
    const idx = subIdx != null ? Math.max(0, Math.min(Number(subIdx) || 0, items.length - 1)) : 0;
    return { items, index: idx, info: sceneInfo(sc) };
  }
  if (kind === 'actimg') {
    const actObj = actByNumber(id);
    if (actObj) {
      const m = actMedia(actObj);
      const actLabel = `${t('act.word')} ${roman(Number(actObj.number))}`;
      const items = m.images.map((im) => mediaToEntry(im, actLabel + (actObj.title ? ' · ' + actObj.title : ''), 'Scenes'));
      const idx = Math.max(0, Math.min(Number(subIdx) || 0, Math.max(0, items.length - 1)));
      return { items, index: idx };
    }
  }
  if (kind === 'logo') {
    const list = Array.isArray(MEDIA?.logos) ? MEDIA.logos : [];
    if (list.length) {
      const items = list.map((im) => mediaToEntry(im, t('logos.cat'), 'Concept art'));
      const idx = Math.max(0, Math.min(Number(id) || 0, items.length - 1));
      return { items, index: idx };
    }
  }
  if (kind === 'char') {
    const list = Array.isArray(MEDIA?.characters) ? MEDIA.characters : [];
    if (list.length) {
      const items = list.map((im) => mediaToEntry(im, t('chars.cat'), 'Characters'));
      const idx = Math.max(0, Math.min(Number(id) || 0, items.length - 1));
      return { items, index: idx };
    }
  }
  if (kind === 'concept' && ca) {
    const items = DATA.conceptArt.filter((x) => !x.pending).map((x) => entry(x.file || 'concept-art/' + x.id + '.png', x.title, x.note, 'Concept art'));
    return { items, index: items.findIndex((_, i) => DATA.conceptArt.filter((x) => !x.pending)[i] === ca) };
  }
  if (kind === 'bts' && bt) {
    const items = DATA.behindTheScenes.map((x) => entry(x.file || 'behind-the-scenes/' + x.id + '.png', x.title, x.note, 'Process'));
    return { items, index: DATA.behindTheScenes.indexOf(bt) };
  }
  if (kind === 'background' && bg) {
    const items = DATA.backgrounds.map((x) => entry(x.file, x.title, x.note, 'Backgrounds'));
    return { items, index: DATA.backgrounds.indexOf(bg) };
  }
  if (kind === 'style' && st) {
    const items = DATA.styles.map((x) =>
      entry(x.file || 'styles/' + x.id + '.png', x.title, t('gal.styleCaption'), 'Styles')
    );
    return { items, index: DATA.styles.findIndex((x) => x.id === id) };
  }
  if (kind === 'reference' && rf) {
    const items = DATA.reference.map((x) => entry(x.file || 'reference/' + x.id + '.png', x.title, x.source || x.note, 'Reference'));
    return { items, index: DATA.reference.indexOf(rf) };
  }
  return { items: [], index: 0 };
}

function wireLightbox() {
  document.addEventListener('click', (e) => {
    const target = /** @type {HTMLElement} */ (e.target);

    const tile = target.closest('.tile');
  if (tile) {
    e.preventDefault();
    const i = Number(tile.dataset.index);
    const sceneEntry = INDEX[i];
    if (sceneEntry && sceneEntry.sceneId) {
      const sc2 = DATA.scenes.find((x) => x.id === sceneEntry.sceneId);
      if (sc2) {
        lbOpen(scenePack(sc2), 0, sceneInfo(sc2));
        return;
      }
    }
    const visible = INDEX.filter((item) => {
        const cat = tile.getAttribute('data-cat');
        const pressed = $('.filter-btn[aria-pressed="true"]');
        const active = pressed?.dataset.cat || 'All';
        return active === 'All' || item.category === active || cat === active;
      });
      const idx = visible.findIndex((item) => item === INDEX[i]);
      lbOpen(visible.length ? visible : INDEX, idx >= 0 ? idx : 0);
      return;
    }

  const artEl = target.closest('[data-art]');
  if (artEl) {
    e.preventDefault();
    const { items, index, info } = collectionFor(artEl.dataset.art || '');
    if (items.length) lbOpen(items, index, info);
    return;
  }

    if (target.closest('#lbClose') || target.id === 'lightbox') {
      lbClose();
      return;
    }
    if (target.closest('#lbPrev')) {
      lbStep(-1);
      return;
    }
    if (target.closest('#lbNext')) {
      lbStep(1);
    }
  });

  document.addEventListener('keydown', (e) => {
    if (!LB.open) return;
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      lbClose();
    } else if (e.key === 'ArrowLeft') {
      e.preventDefault();
      e.stopPropagation();
      lbStep(-1);
    } else if (e.key === 'ArrowRight') {
      e.preventDefault();
      e.stopPropagation();
      lbStep(1);
    } else if (e.key === 'Tab') {
      // keep the dialog's focus order inside the viewer
      const focusable = $$('#lightbox button:not([hidden]), #lightbox a[href]').filter((el) => !el.hidden);
      if (!focusable.length) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  });

  // Swipe on touch, so the viewer is usable where the buttons are thumb-sized
  let touchX = 0;
  let touchY = 0;
  document.addEventListener(
    'touchstart',
    (e) => {
      if (!LB.open || e.touches.length !== 1) return;
      touchX = e.touches[0].clientX;
      touchY = e.touches[0].clientY;
    },
    { passive: true }
  );
  document.addEventListener(
    'touchend',
    (e) => {
      if (!LB.open || !e.changedTouches.length) return;
      const dx = e.changedTouches[0].clientX - touchX;
      const dy = e.changedTouches[0].clientY - touchY;
      if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.6) lbStep(dx < 0 ? 1 : -1);
    },
    { passive: true }
  );

  // Keyboard activation for the figure-style triggers
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    const el = document.activeElement;
    if (el && el.matches('[data-art]')) {
      e.preventDefault();
      const { items, index, info } = collectionFor(/** @type {HTMLElement} */ (el).dataset.art || '');
      if (items.length) lbOpen(items, index, info);
    }
  });
}

/* ---------- nav, sticky header, reveals --------------------------------- */

function wireNav() {
  const header = $('#siteHeader');
  const nav = $('#siteNav');
  const toggle = $('#navToggle');

  const onScroll = () => {
    if (header) header.classList.toggle('is-stuck', window.scrollY > 24);
  };
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  toggle?.addEventListener('click', () => {
    const open = toggle.getAttribute('aria-expanded') === 'true';
    toggle.setAttribute('aria-expanded', String(!open));
    nav?.classList.toggle('is-open', !open);
  });

  $$('.lang-btn').forEach((btn) => {
    btn.addEventListener('click', () => setLang(btn.dataset.lang));
  });

  nav?.addEventListener('click', (e) => {
    if (!(e.target instanceof HTMLElement) || !e.target.closest('a')) return;
    nav.classList.remove('is-open');
    toggle?.setAttribute('aria-expanded', 'false');
  });

  const posterFrame = $('#posterFrame');
  posterFrame?.addEventListener('click', (e) => {
    e.preventDefault();
    if (DATA?.poster) lbOpen([entry(DATA.poster.file, DATA.poster.title, DATA.poster.note, 'Cover')], 0);
  });

  // Character strip → profile anchors (delegated, so it survives re-renders)
  document.addEventListener('click', (e) => {
    if (!(e.target instanceof HTMLElement) || !e.target.closest('[data-character]')) return;
    nav?.classList.remove('is-open');
    toggle?.setAttribute('aria-expanded', 'false');
  });

  // Act cards + act labels → open that act (delegated, survives re-renders)
  document.addEventListener('click', (e) => {
    if (!(e.target instanceof HTMLElement)) return;
    const btn = e.target.closest('button[data-act], a[data-act]');
    if (!btn) return;
    selectAct(btn.dataset.act);
    nav?.classList.remove('is-open');
    toggle?.setAttribute('aria-expanded', 'false');
  });

  // Active section in the nav
  const links = $$('#siteNav a');
  const sections = links
    .map((a) => document.querySelector(a.getAttribute('href') || ''))
    .filter(Boolean);
  if ('IntersectionObserver' in window && sections.length) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((en) => {
          if (!en.isIntersecting) return;
          links.forEach((a) => a.classList.toggle('is-active', a.getAttribute('href') === '#' + en.target.id));
        });
      },
      { rootMargin: '-45% 0px -50% 0px', threshold: 0 }
    );
    sections.forEach((s) => io.observe(s));
  }
}

function wireReveals() {
  const els = $$('.reveal');
  if (!('IntersectionObserver' in window)) {
    els.forEach((el) => el.classList.add('is-visible'));
    return;
  }
  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          en.target.classList.add('is-visible');
          io.unobserve(en.target);
        }
      });
    },
    { rootMargin: '0px 0px -8% 0px', threshold: 0.05 }
  );
  els.forEach((el) => io.observe(el));
}

/* ---------- render everything (also used on language switch) ------------ */

function renderAll() {
  renderOverview();
  renderCharacters();
  renderSupport();
  renderLocations();
  renderScenes();
  renderTeasers();
  renderLibrary();
  renderActs();
  renderActDetail();
  renderBackgrounds();
  renderProps();
  renderVehicles();
  renderStyles();
  renderDuo('#conceptGrid', DATA.conceptArt, '', 'concept', t('cat.Concept art'));
  renderReference();
  renderLogoBoards();
  renderCharBoards();
  renderProcess();
  renderGallery();
  wireReveals();
}

/* ---------- boot -------------------------------------------------------- */

async function boot() {
  LANG = detectLang();
  CURRENT_ACT = initialAct();
  const year = new Date().getFullYear();
  const y1 = $('#year');
  const y2 = $('#year2');
  if (y1) y1.textContent = String(year);
  if (y2) y2.textContent = String(year);

  try {
    const [dataRes, manifestRes, mediaRes] = await Promise.all([
      fetch('assets/data/project.json', { cache: 'no-cache' }),
      fetch('assets/js/image-manifest.json', { cache: 'no-cache' }),
      fetch('assets/data/media-manifest.json', { cache: 'no-cache' }),
    ]);
    if (!dataRes.ok) throw new Error('project.json ' + dataRes.status);
    DATA = await dataRes.json();
    RAW = DATA;
    applyLangToData();
    MANIFEST = manifestRes.ok ? await manifestRes.json() : {};
    MEDIA = mediaRes.ok ? await mediaRes.json() : { acts: {} };
  } catch (err) {
    console.error('[warsaw-five] failed to load data', err);
    const main = $('#main');
    if (main) {
      const note = document.createElement('p');
      note.className = 'wrap';
      note.style.color = 'var(--ink-mute)';
      note.textContent = t('boot.error');
      main.prepend(note);
    }
    return;
  }

  applyStaticI18n();
  renderAll();

  wireNav();
  wireLibraryFilters();
  wireLightbox();
  document.body.dataset.ready = 'true';
}

boot();
