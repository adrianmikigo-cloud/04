/* ==========================================================================
   WARSAW MAP — Interactive Slider & Visual Art Catalog (catalog.js)
   Auto-fed from assets/data/media-manifest.json, assets/data/project.json,
   and assets/js/image-manifest.json. Vanilla ES module, zero dependencies.
   ========================================================================== */

const UI = {
  pl: {
    'doc.title': 'WARSAW MAP — Katalog grafik i slider · Nowe kadry',
    'skip': 'Przejdź do treści',
    'brand.sub': 'Katalog & Slider',
    'nav.aria': 'Nawigacja katalogu',
    'nav.slider': 'Slider',
    'nav.latest': 'Najnowsze',
    'nav.catalog': 'Katalog',
    'nav.library': 'Biblioteka scen',
    'nav.portfolio': '← Portfolio',
    'nav.videos': 'Wideo',
    'nav.flow': 'FLOW',
    'videos.eyebrow': 'Odtwórz · Sezon 01',
    'videos.title': 'Wideo',
    'videos.sub': 'Wszystkie filmy i testy animacji z repo — kliknij plakat, aby odtworzyć w podglądzie kinowym.',
    'videos.count': '{count} filmów w kolekcji · od najstarszego do najnowszego',
    'videos.play': 'Odtwórz',
    'videos.playAria': 'Odtwórz film: {title}',
    'header.count': '{total} elementów katalogowych · {auto} auto-mediów',
    'hero.eyebrow': 'Sala projekcyjna · automatyczny podgląd',
    'hero.title': 'Slider & katalog nowych grafik',
    'hero.sub': 'Każdy nowy kadr wrzucony do repozytorium automatycznie pojawia się w sliderze, sekcji najnowszych grafik oraz pełnym katalogu — w oryginalnych proporcjach, bez przycinania.',
    'kpi.total': 'Łącznie grafik',
    'kpi.linked': 'Kadry scen',
    'kpi.scenes': 'Sceny z paczką',
    'kpi.keyframes': 'Keyframes',
    'slider.deckAria': 'Zestaw w sliderze',
    'slider.play': 'Autoprzewijanie',
    'slider.pause': 'Pauza',
    'slider.fullscreen': 'Pełny ekran',
    'slider.prev': 'Poprzedni kadr',
    'slider.next': 'Następny kadr',
    'slider.turnLabel': 'Zwrot sceny:',
    'deck.latest': 'Najnowsze',
    'deck.characters': 'Casting postaci',
    'deck.logos': 'Logo i plansze',
    'deck.scenes': 'Kadry scen',
    'deck.acts': 'Wszystkie media aktów',
    'deck.keyframes': 'Keyframes',
    'deck.flow': 'FLOW — klipy produkcyjne',
    'deck.filtered': 'Aktualny filtr',
    'badge.new': 'NOWE',
    'badge.batch': 'OSTATNIA PACZKA',
    'badge.video': 'FILM',
    'action.zoom': 'Powiększ kadr',
    'action.zoomShort': 'Powiększ',
    'action.inSlider': 'W sliderze',
    'action.openScene': 'Scena w scenariuszu →',
    'action.sceneShort': 'Scena →',
    'action.download': 'Pobierz oryginał',
    'spec.dimensions': 'Wymiary',
    'spec.ratio': 'Proporcje',
    'spec.added': 'Dodano',
    'spec.file': 'Plik',
    'spec.location': 'Lokacja',
    'spec.source': 'Sekcja',
    'latest.eyebrow': 'Ostatnio dodane · sortowane po dacie',
    'latest.title': 'Najnowsze grafiki',
    'latest.summary': 'Ostatnia wrzutka: {batchCount} nowych kadrów ({date}). Łącznie {autoCount} auto-mediów z aktów i scen — aktualizowane automatycznie na GitHub Pages.',
    'latest.playAll': 'Otwórz najnowsze w sliderze',
    'latest.showMore': 'Pokaż więcej ({shown} z {total})',
    'latest.showLess': 'Zwiń do 10 najnowszych',
    'catalog.eyebrow': 'Przeglądarka zasobów · Sezon 01',
    'catalog.title': 'Katalog wizualny',
    'catalog.sub': 'Filtruj po źródle, akcie, odcinku lub wyszukuj po tytule, opisie i postaci. Przełączaj między siatką, widokiem redakcyjnym, kinem i storyboardem scen.',
    'catalog.toSlider': 'Wrzuć filtr do slidera ↑',
    'catalog.searchPlaceholder': 'Szukaj tytułu, sceny, kodu…',
    'catalog.sortAria': 'Sortowanie',
    'catalog.viewAria': 'Tryb widoku',
    'catalog.reset': 'Resetuj filtry',
    'catalog.empty': 'Brak grafik pasujących do wybranych filtrów.',
    'catalog.status': 'Wyświetlono {shown} z {pool} grafik w tym widoku (łącznie w portfolio: {all}).',
    'source.fresh': 'Nowe: kadry, postacie, logo i keyframes',
    'source.characters': 'Casting postaci',
    'source.logos': 'Logo i plansze',
    'source.scenes': 'Kadry scen',
    'source.acts': 'Media aktów',
    'source.videos': 'Filmy',
    'deck.videos': 'Filmy',
    'nav.video': 'Kino wideo',
    'spec.duration': 'Czas / FPS',
    'spec.loudness': 'Głośność (LUFS / TP)',
    'action.openPlayer': 'Pełny odtwarzacz + rozdziały →',
    'action.openCinema': 'Kino wideo →',
    'source.keyframes': 'Keyframes',
    'source.flow': 'FLOW — klipy',
    'source.all': 'Całe portfolio',
    'act.all': 'Wszystkie akty',
    'act.word': 'Akt',
    'ep.all': 'Wszystkie odcinki',
    'ep.short': 'Odc.',
    'scene.word': 'Scena',
    'shot.word': 'Ujęcie',
    'prog.scenes': '{linked}/{total} scen',
    'prog.sub': '{shots} kadrów scen · {actImgs} łącznie w act-{n}/',
    'sort.newest': 'Najnowsze pierwsze',
    'sort.story': 'Chronologicznie (Odc. → Scena)',
    'sort.title': 'Tytuł A–Z',
    'view.grid': 'Siatka',
    'view.editorial': 'Z opisem',
    'view.cinema': 'Kino',
    'view.storyboard': 'Storyboard',
    'kind.sceneMedia': 'Kadr sceny (auto-media)',
    'kind.actMedia': 'Media aktu (auto-media)',
    'kind.logoBoard': 'Plansza zbiorcza logo',
    'kind.logo': 'Propozycja logo serii',
    'kind.charBoard': 'Plansza castingowa postaci',
    'kind.charCandidate': 'Kandydat postaci (casting)',
    'kind.video': 'Film (auto-media)',
    'kind.flow': 'Klip FLOW (produkcja)',
    'kind.keyframe': 'Keyframe',
    'kind.sceneStill': 'Główny kadr sceny',
    'kind.location': 'Lokacja',
    'kind.background': 'Tło (plate)',
    'kind.character': 'Postać',
    'kind.support': 'Obsada drugoplanowa',
    'kind.prop': 'Rekwizyt',
    'kind.vehicle': 'Pojazd',
    'kind.style': 'Studium stylu',
    'kind.concept': 'Concept art',
    'kind.bts': 'Proces / BTS',
    'kind.reference': 'Referencja',
    'kind.extra': 'Dodatkowy kadr',
    'kind.keyArt': 'Key art / Plakat',
    'sb.unlinked': 'Pozostałe grafiki w tym filtrze',
    'sb.logos': 'Propozycje logo — WARSAW MAP / WARSZAWA MAPA',
    'sb.characters': 'Casting postaci — wybór ostatecznych wersji',
    'sb.keyframes': 'Keyframes · kluczowe kadry sezonu',
    'sb.shotsCount': '{n} kadrów',
    'sb.playScene': 'Slider tej grupy',
    'drop.eyebrow': 'Automatyczna publikacja · WORKFLOW.md',
    'drop.title': 'Jak dodawać kolejne grafiki do tego katalogu?',
    'drop.copy': 'Wrzuć pliki PNG/WebP/JPG/MP4 do folderu odpowiedniej sceny według konwencji poniżej, dodaj opcjonalny <code>captions.json</code> (PL/EN) i odpal <code>python3 tools/build_media.py</code> — GitHub Pages automatycznie odświeża manifest przy każdym deployu.',
    'drop.workflow': 'Otwórz WORKFLOW.md',
    'drop.library': 'Pełna biblioteka scen',
    'footer.home': 'Portfolio główne',
    'footer.acts': 'Akty',
    'footer.library': 'Biblioteka scenariusza',
    'footer.gallery': 'Pełna galeria',
    'added.baseline': 'Pakiet główny',
    'error.load': 'Nie udało się wczytać danych katalogu. Odśwież stronę lub uruchom lokalny serwer HTTP.',
  },
  en: {
    'doc.title': 'WARSAW MAP — Visual Art Catalog & Slider · New Frames',
    'skip': 'Skip to content',
    'brand.sub': 'Catalog & Slider',
    'nav.aria': 'Catalog navigation',
    'nav.slider': 'Slider',
    'nav.latest': 'Latest',
    'nav.catalog': 'Catalog',
    'nav.library': 'Scenario library',
    'nav.portfolio': '← Portfolio',
    'nav.videos': 'Videos',
    'nav.flow': 'FLOW',
    'videos.eyebrow': 'Play · Season 01',
    'videos.title': 'Videos',
    'videos.sub': 'Every video and animation test in the repository — press a poster to play it in the cinema viewer.',
    'videos.count': '{count} videos in the collection · oldest first',
    'videos.play': 'Play',
    'videos.playAria': 'Play video: {title}',
    'header.count': '{total} catalog assets · {auto} auto-media',
    'hero.eyebrow': 'Screening room · auto-synced viewer',
    'hero.title': 'Slider & new graphics catalog',
    'hero.sub': 'Every new frame added to the repository automatically appears in the slider, the latest additions shelf, and the browsable catalog — in native aspect ratio, never cropped.',
    'kpi.total': 'Total artworks',
    'kpi.linked': 'Scene shots',
    'kpi.scenes': 'Linked scenes',
    'kpi.keyframes': 'Keyframes',
    'slider.deckAria': 'Slider deck',
    'slider.play': 'Auto-play',
    'slider.pause': 'Pause',
    'slider.fullscreen': 'Fullscreen',
    'slider.prev': 'Previous frame',
    'slider.next': 'Next frame',
    'slider.turnLabel': 'Scene turn:',
    'deck.latest': 'Latest',
    'deck.characters': 'Character casting',
    'deck.logos': 'Logos & boards',
    'deck.scenes': 'Scene shots',
    'deck.acts': 'All act media',
    'deck.keyframes': 'Keyframes',
    'deck.flow': 'FLOW — production clips',
    'deck.filtered': 'Current filter',
    'badge.new': 'NEW',
    'badge.batch': 'LATEST DROP',
    'badge.video': 'FILM',
    'action.zoom': 'Inspect full size',
    'action.zoomShort': 'Inspect',
    'action.inSlider': 'In slider',
    'action.openScene': 'Scene in script →',
    'action.sceneShort': 'Scene →',
    'action.download': 'Download original',
    'spec.dimensions': 'Dimensions',
    'spec.ratio': 'Aspect ratio',
    'spec.added': 'Added',
    'spec.file': 'Filename',
    'spec.location': 'Location',
    'spec.source': 'Section',
    'latest.eyebrow': 'Recently added · newest first',
    'latest.title': 'Latest graphics',
    'latest.summary': 'Most recent drop: {batchCount} new frames ({date}). {autoCount} auto-linked act & scene images total — refreshed automatically on GitHub Pages.',
    'latest.playAll': 'Open latest in slider',
    'latest.showMore': 'Show more ({shown} of {total})',
    'latest.showLess': 'Collapse to latest 10',
    'catalog.eyebrow': 'Visual asset browser · Season 01',
    'catalog.title': 'Visual catalog',
    'catalog.sub': 'Filter by source, act, or episode, or search titles, captions and characters. Switch between grid, editorial descriptions, widescreen cinema, and episode storyboard views.',
    'catalog.toSlider': 'Load filter into slider ↑',
    'catalog.searchPlaceholder': 'Search title, scene, code…',
    'catalog.sortAria': 'Sort order',
    'catalog.viewAria': 'View mode',
    'catalog.reset': 'Reset filters',
    'catalog.empty': 'No artworks match the current filters.',
    'catalog.status': 'Showing {shown} of {pool} frames in this view (full portfolio: {all}).',
    'source.fresh': 'New: shots, characters, logos & keyframes',
    'source.characters': 'Character casting',
    'source.logos': 'Logos & boards',
    'source.scenes': 'Scene shots',
    'source.acts': 'Act media',
    'source.videos': 'Films',
    'deck.videos': 'Films',
    'nav.video': 'Video cinema',
    'spec.duration': 'Duration / FPS',
    'spec.loudness': 'Loudness (LUFS / TP)',
    'action.openPlayer': 'Full chapter player →',
    'action.openCinema': 'Video cinema →',
    'source.keyframes': 'Keyframes',
    'source.flow': 'FLOW — clips',
    'source.all': 'Full portfolio',
    'act.all': 'All acts',
    'act.word': 'Act',
    'ep.all': 'All episodes',
    'ep.short': 'Ep.',
    'scene.word': 'Scene',
    'shot.word': 'Shot',
    'prog.scenes': '{linked}/{total} scenes',
    'prog.sub': '{shots} scene shots · {actImgs} total in act-{n}/',
    'sort.newest': 'Newest first',
    'sort.story': 'Story order (Ep. → Scene)',
    'sort.title': 'Title A–Z',
    'view.grid': 'Grid',
    'view.editorial': 'Editorial',
    'view.cinema': 'Cinema',
    'view.storyboard': 'Storyboard',
    'kind.sceneMedia': 'Scene shot (auto-media)',
    'kind.actMedia': 'Act media (auto-media)',
    'kind.logoBoard': 'Logo presentation board',
    'kind.logo': 'Series logo proposal',
    'kind.charBoard': 'Character casting board',
    'kind.charCandidate': 'Character candidate',
    'kind.video': 'Video (auto-media)',
    'kind.flow': 'FLOW production clip',
    'kind.keyframe': 'Keyframe',
    'kind.sceneStill': 'Hero scene still',
    'kind.location': 'Location plate',
    'kind.background': 'Background plate',
    'kind.character': 'Character design',
    'kind.support': 'Supporting cast',
    'kind.prop': 'Prop design',
    'kind.vehicle': 'Vehicle design',
    'kind.style': 'Style study',
    'kind.concept': 'Concept art',
    'kind.bts': 'Behind the scenes',
    'kind.reference': 'Reference plate',
    'kind.extra': 'Character extra',
    'kind.keyArt': 'Key art / Poster',
    'sb.unlinked': 'Other frames in this filter',
    'sb.logos': 'Logo proposals — WARSAW MAP / WARSZAWA MAPA',
    'sb.characters': 'Character casting — final version selection',
    'sb.keyframes': 'Keyframes · season hero beats',
    'sb.shotsCount': '{n} frames',
    'sb.playScene': 'Slide this group',
    'drop.eyebrow': 'Auto-publish · WORKFLOW.md',
    'drop.title': 'How to add more graphics to this catalog?',
    'drop.copy': 'Drop PNG/WebP/JPG/MP4 files into the matching scene folder using the naming convention below, add an optional bilingual <code>captions.json</code>, and run <code>python3 tools/build_media.py</code> — GitHub Pages rebuilds the manifest automatically on every deploy.',
    'drop.workflow': 'Open WORKFLOW.md',
    'drop.library': 'Full scenario library',
    'footer.home': 'Main portfolio',
    'footer.acts': 'Acts',
    'footer.library': 'Scenario library',
    'footer.gallery': 'Full gallery',
    'added.baseline': 'Core package',
    'error.load': 'Could not load catalog data. Reload or serve via a local HTTP server.',
  },
};

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
const pad2 = (n) => String(n).padStart(2, '0');
const ROMAN = { 1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V' };

function esc(s) {
  return String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function detectLang() {
  try {
    const q = new URLSearchParams(window.location.search).get('lang');
    if (q === 'pl' || q === 'en') return q;
  } catch (e) { /* ignore */ }
  try {
    const saved = window.localStorage.getItem('wf-lang');
    if (saved === 'pl' || saved === 'en') return saved;
  } catch (e) { /* ignore */ }
  const nav = (typeof navigator !== 'undefined' && navigator.language) || '';
  return nav.toLowerCase().startsWith('pl') ? 'pl' : 'en';
}

let LANG = detectLang();
let PROJECT = null;
let MEDIA = null;
let IMG_MANIFEST = {};

/** Unified normalized catalog of every artwork in the repository. */
let ALL_ITEMS = [];
let AUTO_LATEST = [];
let SCENE_MAP = new Map();
let CHAR_MAP = new Map();
let LATEST_BATCH_TS = '';

const STATE = {
  source: 'fresh', // fresh | scenes | acts | keyframes | all
  act: 'all',      // all | '1' | '2' | '3'
  ep: 'all',       // all | '1'..'12'
  query: '',
  sort: 'newest',  // newest | story | title
  view: 'grid',    // grid | editorial | cinema | storyboard
  latestLimit: 10,
  deck: 'latest',  // latest | scenes | acts | keyframes | ep:<n> | filtered | custom
  customDeck: [],
  sliderIndex: 0,
  autoPlay: false,
  autoTimer: null,
  autoRaf: null,
  autoStart: 0,
};

const AUTO_INTERVAL_MS = 6000;

const LB = {
  open: false,
  items: [],
  index: 0,
  lastFocus: null,
};

function t(key, vars) {
  let out = (UI[LANG] && UI[LANG][key]) || UI.pl[key] || UI.en[key] || key;
  if (vars) {
    for (const [k, v] of Object.entries(vars)) {
      out = out.replaceAll(`{${k}}`, String(v));
    }
  }
  return out;
}

function pick(en, pl) {
  return LANG === 'pl' ? (pl || en || '') : (en || pl || '');
}

function formatDate(iso) {
  if (!iso) return t('added.baseline');
  const day = String(iso).slice(0, 10);
  if (/^\d{4}-\d{2}-\d{2}$/.test(day)) {
    const time = String(iso).slice(11, 16);
    return time && /^\d{2}:\d{2}$/.test(time) ? `${day} · ${time}` : day;
  }
  return day;
}

function formatDay(iso) {
  if (!iso) return '—';
  return String(iso).slice(0, 10);
}

function formatRatio(w, h) {
  if (!w || !h) return '2.39:1';
  const r = w / h;
  if (Math.abs(r - 2.39) < 0.08) return '2.39:1 (Scope)';
  if (Math.abs(r - 16 / 9) < 0.08) return '16:9';
  if (Math.abs(r - 9 / 16) < 0.05) return '9:16';
  if (Math.abs(r - 2 / 3) < 0.06) return '2:3 (Poster)';
  return `${r.toFixed(2)}:1`;
}

function codeFor(item) {
  const parts = [];
  if (item.act) parts.push('A' + pad2(item.act));
  if (item.episode) parts.push('E' + pad2(item.episode));
  if (item.sceneNumber) parts.push('S' + pad2(item.sceneNumber));
  if (item.shot) parts.push(pad2(item.shot));
  if (parts.length) return parts.join('·');
  if (item.isCharBoard) return 'BOARD';
  if (item.isChar) {
    const map = { ink3d: 'TUSZ·3D', v01: 'A·2D', v02: 'B·3D', v03: 'C·ARC', v04: 'D·ANI' };
    return map[item.charVariant] || String(item.charVariant || 'CHAR').toUpperCase();
  }
  if (item.isLogoBoard) return 'BOARD';
  if (item.isLogo) return `${String(item.logoLang || 'LOGO').toUpperCase()}${item.logoStyle ? '·' + item.logoStyle : ''}`;
  if (item.kfNum != null) return 'KF·' + pad2(item.kfNum);
  return '';
}

/* Unified character art — single source of truth: assets/media/characters/.
   Main-five keys (portraits/full-body/turnarounds/expressions) resolve ONLY
   there (v01 Painterly Ink portraits + expansion full-body views + boards),
   never to assets/img/characters/. Sheets/extras keys without a unified
   equivalent resolve to the unified portrait and are then de-duplicated
   against the manifest-sourced character items (seen-set in buildDataset). */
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
function unifiedCharPath(relFile) {
  const m = /^characters\/(portraits|full-body|turnarounds|expressions|poses|expressions-sheets|extras|views)\/(.+)$/.exec(relFile);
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
  const dims = CHAR_DIMS[kind] || [896, 1200];
  return { src: map[kind] || map.portrait, width: dims[0], height: dims[1] };
}

function imgPaths(relFile) {
  const uni = unifiedCharPath(relFile);
  if (uni) return { src: uni.src, display: uni.src, thumb: uni.src, thumb2x: uni.src, width: uni.width, height: uni.height };
  const m = IMG_MANIFEST[relFile] || {};
  // Masters (606 MB of PNG originals) live in a Release, not in the site: the largest
  // tracked derivative is the webp in assets/img-webp/.
  const orig = 'assets/img-webp/' + relFile.replace(/\.(png|jpe?g)$/i, '.webp');
  const webp = m.webp || orig;
  const thumb = m.thumb || webp;
  const thumb2x = m.thumb2x || thumb;
  return {
    src: orig,
    display: webp,
    thumb,
    thumb2x,
    width: m.width || 1600,
    height: m.height || 672,
  };
}

function buildDataset() {
  SCENE_MAP = new Map();
  CHAR_MAP = new Map();

  (PROJECT.characters || []).forEach((c) => {
    CHAR_MAP.set(c.id, { id: c.id, name: c.shortName || c.name, name_pl: c.shortName || c.name });
  });
  (PROJECT.supporting || []).forEach((c) => {
    CHAR_MAP.set(c.id, { id: c.id, name: c.shortName || c.name, name_pl: c.shortName || c.name });
  });

  const epToAct = new Map();
  (PROJECT.acts || []).forEach((a) => {
    const n = Number(a.number);
    (a.episodes || []).forEach((e) => epToAct.set(Number(e), n));
  });

  (PROJECT.scenes || []).forEach((s, idx) => {
    const ep = s.episode != null ? Number(s.episode) : null;
    const act = ep != null && epToAct.has(ep) ? epToAct.get(ep) : 1;
    SCENE_MAP.set(s.id, { ...s, _order: idx, _actNum: act, _epNum: ep });
  });

  const seen = new Set();
  const items = [];

  // 1. Auto-media from media-manifest.json (preferring pre-sorted `latest[]`)
  const rawLatest = Array.isArray(MEDIA?.latest) && MEDIA.latest.length
    ? MEDIA.latest
    : Object.values(MEDIA?.acts || {}).flatMap((g) => g.images || []);

  LATEST_BATCH_TS = MEDIA?.lastAdded || rawLatest.reduce((acc, x) => ((x.added || '') > acc ? x.added : acc), '');

  AUTO_LATEST = [];
  rawLatest.forEach((im, idx) => {
    if (!im?.src || seen.has(im.src)) return;
    seen.add(im.src);
    const isLogo = im.category === 'logo' || im.src.startsWith('assets/media/logos/');
    const isLogoBoard = Boolean(isLogo && (im.isBoard || im.src.split('/').pop()?.startsWith('board-')));
    const isChar = im.category === 'character' || im.src.startsWith('assets/media/characters/');
    const isCharBoard = Boolean(isChar && (im.isBoard || im.src.split('/').pop()?.startsWith('board-')));
    const sc = im.scene ? SCENE_MAP.get(im.scene) : null;
    const isNew = Boolean(LATEST_BATCH_TS && im.added && im.added === LATEST_BATCH_TS);
    const rec = {
      uid: im.src,
      src: im.src,
      // The grid and the inline viewer paint `display`/`thumb`; the lightbox
      // zoom swaps in `src`. media-manifest.json now carries the light WebP
      // derivatives build_studio_thumbs.py already made for /studio/, so the
      // catalogue shows the same picture from tens of KB instead of an 8 MB
      // PNG master. `src` stays the master: "open original" still opens it.
      display: im.big || im.thumb || im.src,
      thumb: im.thumb || im.src,
      thumb2x: im.big || im.thumb || im.src,
      width: im.width || 1600,
      height: im.height || 672,
      filename: im.src.split('/').pop() || im.src,
      title: im.title || im.src.split('/').pop(),
      title_pl: im.title_pl || im.title || '',
      note: im.note || (sc ? sc.caption || '' : ''),
      note_pl: im.note_pl || im.note || (sc ? sc.caption_pl || sc.caption || '' : ''),
      act: im.act != null ? Number(im.act) : (sc ? sc._actNum : null),
      episode: im.episode != null ? Number(im.episode) : (sc ? sc._epNum : null),
      sceneId: im.scene || null,
      sceneNumber: im.sceneNumber || (sc ? sc.number : null),
      sceneOrder: isChar ? -200 + idx : (isLogo ? -100 + idx : (sc ? sc._order : 999)),
      shot: im.shot ? Number(im.shot) : 0,
      kindKey: isCharBoard ? 'kind.charBoard' : (isChar ? 'kind.charCandidate' : (isLogoBoard ? 'kind.logoBoard' : (isLogo ? 'kind.logo' : (im.scene ? 'kind.sceneMedia' : 'kind.actMedia')))),
      group: isChar ? 'characters' : (isLogo ? 'logos' : (im.scene ? 'scenes' : 'acts')),
      isAuto: true,
      isChar,
      isCharBoard,
      isLogo,
      isLogoBoard,
      isTransparent: Boolean(im.transparent),
      logoLang: im.lang || '',
      logoStyle: im.style || '',
      charVariant: im.variant || '',
      charId: im.character || '',
      isSceneMedia: Boolean(im.scene),
      isKeyframe: false,
      isNew,
      added: im.added || '',
      freshRank: idx,
      characters: (isChar && im.character && im.character !== 'all') ? [im.character] : (sc?.characters || []),
    };
    AUTO_LATEST.push(rec);
    items.push(rec);
  });

  // 1b. All branch videos: drop-zone clips + branch films outside assets/media/acts/ (deduped by videoId)
  const allVideoRecords = [
    ...Object.values(MEDIA?.acts || {}).flatMap((group) => group?.videos || []),
    ...(MEDIA?.branchVideos || []),
  ];
  const seenVideoIds = new Set();
  [allVideoRecords].forEach((groupList) => {
    groupList.forEach((vd, vidx) => {
      if (!vd?.src || seen.has(vd.src)) return;
      const vKey = `${vd.videoCategory || ''}:${vd.videoId || vd.canonicalSrc || vd.src}`;
      if (seenVideoIds.has(vKey)) return;
      seenVideoIds.add(vKey);
      seen.add(vd.src);
      const sc = vd.scene ? SCENE_MAP.get(vd.scene) : null;
      const poster = vd.poster || vd.src.replace(/\.(mp4|webm|mov)$/i, '.jpg');
      const isFlow = vd.videoCategory === 'flow' || String(vd.src || '').startsWith('flow/');
      const rec = {
        uid: vd.src,
        src: vd.src,
        video: true,
        poster,
        display: poster,
        thumb: poster,
        thumb2x: poster,
        width: 1600,
        height: 672,
        videoWidth: vd.videoWidth || 1920,
        videoHeight: vd.videoHeight || 1080,
        duration: vd.duration || 0,
        fps: vd.fps || 24,
        loudness: vd.loudness || null,
        videoId: vd.videoId || '',
        playerUrl: vd.playerUrl || '',
        reportUrl: vd.reportUrl || '',
        filename: vd.src.split('/').pop() || vd.src,
        title: vd.title || vd.src.split('/').pop(),
        title_pl: vd.title_pl || vd.title || '',
        note: vd.note || (sc ? sc.caption || '' : ''),
        note_pl: vd.note_pl || vd.note || (sc ? sc.caption_pl || sc.caption || '' : ''),
        act: vd.act != null ? Number(vd.act) : (sc ? sc._actNum : null),
        episode: vd.episode != null ? Number(vd.episode) : (sc ? sc._epNum : null),
        sceneId: vd.scene || null,
        sceneNumber: vd.sceneNumber || (sc ? sc.number : null),
        sceneOrder: sc ? sc._order : 999,
        shot: vd.shot ? Number(vd.shot) : 0,
        kindKey: isFlow ? 'kind.flow' : 'kind.video',
        group: isFlow ? 'flow' : (vd.scene ? 'scenes' : 'acts'),
        isFlow,
        isAuto: true,
        isSceneMedia: Boolean(vd.scene),
        isKeyframe: false,
        isNew: Boolean(LATEST_BATCH_TS && vd.added && vd.added === LATEST_BATCH_TS),
        added: vd.added || '',
        freshRank: 500 + vidx,
        characters: sc?.characters || [],
      };
      AUTO_LATEST.push(rec);
      items.push(rec);
    });
  });

  // 2. Keyframes (newest first: 25 -> 01)
  const kfs = [...(PROJECT.keyframes || [])];
  kfs.forEach((kf, i) => {
    if (!kf?.file) return;
    const p = imgPaths(kf.file);
    if (seen.has(p.src)) return;
    seen.add(p.src);
    const numMatch = kf.file.match(/keyframe-(\d+)/i);
    const kfNum = numMatch ? Number(numMatch[1]) : i + 1;
    items.push({
      uid: p.src,
      ...p,
      filename: kf.file.split('/').pop() || kf.file,
      title: kf.title || '',
      title_pl: kf.title_pl || kf.title || '',
      note: kf.note || '',
      note_pl: kf.note_pl || kf.note || '',
      act: null,
      episode: null,
      sceneId: null,
      sceneNumber: null,
      sceneOrder: 5000 + kfNum,
      shot: kfNum,
      kfNum,
      kindKey: 'kind.keyframe',
      group: 'keyframes',
      isAuto: false,
      isSceneMedia: false,
      isKeyframe: true,
      isNew: false,
      added: '',
      freshRank: 1000 + (kfs.length - kfNum),
      characters: [],
    });
  });

  // 3. Remaining core portfolio gallery items (for "Full portfolio" tab)
  const pushCore = (file, meta) => {
    if (!file) return;
    const p = imgPaths(file);
    if (seen.has(p.src)) return;
    seen.add(p.src);
    items.push({
      uid: p.src,
      ...p,
      filename: file.split('/').pop() || file,
      title: meta.title || '',
      title_pl: meta.title_pl || meta.title || '',
      note: meta.note || '',
      note_pl: meta.note_pl || meta.note || '',
      act: meta.act ?? null,
      episode: meta.episode ?? null,
      sceneId: meta.sceneId ?? null,
      sceneNumber: meta.sceneNumber ?? null,
      sceneOrder: meta.sceneOrder ?? 9000,
      shot: 0,
      kindKey: meta.kindKey || 'kind.keyArt',
      group: 'core',
      isAuto: false,
      isSceneMedia: false,
      isKeyframe: false,
      isNew: false,
      added: '',
      freshRank: 2000 + items.length,
      characters: meta.characters || [],
    });
  };

  pushCore('cover/key-art-warsaw-dusk.png', {
    title: 'Warsaw at Dusk — Key Art',
    title_pl: 'Warszawa o zmierzchu — Key Art',
    note: PROJECT.project?.tagline || '',
    note_pl: PROJECT.project?.tagline_pl || '',
    kindKey: 'kind.keyArt',
  });
  pushCore('poster/poster-warsaw-five-vertical.png', {
    title: 'Season 01 — Official Poster',
    title_pl: 'Sezon 01 — Oficjalny plakat',
    note: PROJECT.project?.logline || '',
    note_pl: PROJECT.project?.logline_pl || '',
    kindKey: 'kind.keyArt',
  });

  (PROJECT.scenes || []).forEach((s, idx) => {
    const sm = SCENE_MAP.get(s.id);
    pushCore(s.file, {
      title: s.title,
      title_pl: s.title_pl,
      note: s.caption || s.teaser || '',
      note_pl: s.caption_pl || s.teaser_pl || '',
      act: sm?._actNum ?? null,
      episode: sm?._epNum ?? null,
      sceneId: s.id,
      sceneNumber: s.number,
      sceneOrder: idx,
      kindKey: 'kind.sceneStill',
      characters: s.characters || [],
    });
  });

  (PROJECT.locations || []).forEach((l) => pushCore(l.file, {
    title: l.name, title_pl: l.name_pl,
    note: [l.district, l.role, l.text].filter(Boolean).join(' · '),
    note_pl: [l.district_pl || l.district, l.role_pl || l.role, l.text_pl || l.text].filter(Boolean).join(' · '),
    kindKey: 'kind.location',
  }));
  (PROJECT.backgrounds || []).forEach((b) => pushCore(b.file, {
    title: b.title, title_pl: b.title_pl, note: b.note, note_pl: b.note_pl, kindKey: 'kind.background',
  }));
  (PROJECT.characters || []).forEach((c) => {
    const slug = c.slug || c.id;
    pushCore(`characters/portraits/${slug}-portrait.png`, {
      title: `${c.name} — Portrait`, title_pl: `${c.name} — Portret`, note: c.role, note_pl: c.role_pl, kindKey: 'kind.character', characters: [c.id],
    });
    pushCore(`characters/full-body/${slug}-full-body.png`, {
      title: `${c.name} — Full body`, title_pl: `${c.name} — Cała sylwetka`, note: c.epithet || c.role, note_pl: c.epithet_pl || c.role_pl, kindKey: 'kind.character', characters: [c.id],
    });
    if (c.expression?.file && CHAR_ART[slug]?.expression) pushCore(c.expression.file, {
      title: `${c.name} — ${c.expression.title}`, title_pl: `${c.name} — ${c.expression.title_pl || c.expression.title}`, note: c.expression.note, note_pl: c.expression.note_pl, kindKey: 'kind.character', characters: [c.id],
    });
    if (c.turnaround?.file) pushCore(c.turnaround.file, {
      title: `${c.name} — Model sheet`, title_pl: `${c.name} — Arkusz obrotowy`, note: c.role, note_pl: c.role_pl, kindKey: 'kind.character', characters: [c.id],
    });
    // Pose/expression sheets and img extras: no unified equivalent in
    // assets/media/characters/ yet — omitted. The unified back/profile
    // expansion views reach the catalog via media-manifest auto items.
  });
  // groupArt + supporting cast: no unified art in assets/media/characters/ — omitted
  // from the image catalog (supporting names still appear as cast text via CHAR_MAP).
  (PROJECT.props || []).forEach((p) => pushCore(p.file, {
    title: p.title, title_pl: p.title_pl, note: p.note, note_pl: p.note_pl, kindKey: 'kind.prop',
  }));
  (PROJECT.vehicles || []).forEach((v) => pushCore(v.file, {
    title: v.title, title_pl: v.title_pl, note: `${v.role || ''} · ${v.note || ''}`, note_pl: `${v.role_pl || v.role || ''} · ${v.note_pl || v.note || ''}`, kindKey: 'kind.vehicle',
  }));
  (PROJECT.styles || []).forEach((st) => pushCore(st.file, {
    title: st.title, title_pl: st.title_pl, note: st.note, note_pl: st.note_pl, kindKey: 'kind.style',
  }));
  (PROJECT.conceptArt || []).forEach((ca) => {
    if (!ca.pending) pushCore(ca.file || `concept-art/${ca.id}.png`, {
      title: ca.title, title_pl: ca.title_pl, note: ca.note, note_pl: ca.note_pl, kindKey: 'kind.concept',
    });
  });
  (PROJECT.behindTheScenes || []).forEach((bt) => pushCore(bt.file || `behind-the-scenes/${bt.id}.png`, {
    title: bt.title, title_pl: bt.title_pl, note: bt.note, note_pl: bt.note_pl, kindKey: 'kind.bts',
  }));
  (PROJECT.reference || []).forEach((rf) => pushCore(rf.file, {
    title: rf.title, title_pl: rf.title_pl, note: rf.note, note_pl: rf.note_pl, kindKey: 'kind.reference',
  }));

  ALL_ITEMS = items;
}

function itemTitle(it) {
  return pick(it.title, it.title_pl);
}

function itemNote(it) {
  return pick(it.note, it.note_pl);
}

function itemEyebrow(it) {
  const parts = [];
  if (it.act) parts.push(`${t('act.word')} ${ROMAN[it.act] || it.act}`);
  if (it.episode) parts.push(`${t('ep.short')} ${it.episode}`);
  if (it.sceneId) {
    const sc = SCENE_MAP.get(it.sceneId);
    const scTitle = sc ? pick(sc.title, sc.title_pl) : '';
    const scLabel = it.sceneNumber ? `${t('scene.word')} ${pad2(it.sceneNumber)}` : t('scene.word');
    parts.push(scTitle ? `${scLabel} · ${scTitle}` : scLabel);
  }
  if (it.shot && it.isSceneMedia) {
    parts.push(`${t('shot.word')} ${pad2(it.shot)}`);
  }
  if (!parts.length) {
    parts.push(t(it.kindKey));
    if (it.kfNum != null) parts.push(`#${pad2(it.kfNum)}`);
  }
  return parts.join(' · ');
}

function castNames(ids) {
  return (ids || [])
    .map((id) => CHAR_MAP.get(id))
    .filter(Boolean)
    .map((c) => pick(c.name, c.name_pl));
}

function sourcePool(source = STATE.source) {
  switch (source) {
    case 'characters':
      return ALL_ITEMS.filter((x) => x.isChar);
    case 'logos':
      return ALL_ITEMS.filter((x) => x.isLogo);
    case 'scenes':
      return ALL_ITEMS.filter((x) => x.isSceneMedia);
    case 'acts':
      return ALL_ITEMS.filter((x) => x.isAuto && !x.isLogo && !x.isChar);
    case 'videos':
      return ALL_ITEMS.filter((x) => x.video);
    case 'flow':
      return ALL_ITEMS.filter((x) => x.isFlow);
    case 'keyframes':
      return ALL_ITEMS.filter((x) => x.isKeyframe);
    case 'all':
      return ALL_ITEMS;
    case 'fresh':
    default:
      return ALL_ITEMS.filter((x) => x.isAuto || x.isKeyframe);
  }
}

function filteredItems() {
  const pool = sourcePool(STATE.source);
  const q = STATE.query.trim().toLowerCase();

  const out = pool.filter((it) => {
    if (STATE.act !== 'all' && String(it.act ?? '') !== STATE.act) return false;
    if (STATE.ep !== 'all' && String(it.episode ?? '') !== STATE.ep) return false;
    if (q) {
      const sc = it.sceneId ? SCENE_MAP.get(it.sceneId) : null;
      const hay = [
        it.title,
        it.title_pl,
        it.note,
        it.note_pl,
        it.filename,
        codeFor(it),
        sc?.title,
        sc?.title_pl,
        sc?.location,
        sc?.location_pl,
        ...castNames(it.characters),
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  if (STATE.sort === 'story') {
    out.sort((a, b) =>
      (a.act ?? 99) - (b.act ?? 99) ||
      (a.episode ?? 99) - (b.episode ?? 99) ||
      (a.sceneOrder ?? 9999) - (b.sceneOrder ?? 9999) ||
      (a.shot ?? 0) - (b.shot ?? 0) ||
      a.filename.localeCompare(b.filename)
    );
  } else if (STATE.sort === 'title') {
    out.sort((a, b) => itemTitle(a).localeCompare(itemTitle(b), LANG));
  } else {
    out.sort((a, b) => a.freshRank - b.freshRank);
  }
  return out;
}

function latestDeckSize() {
  const freshNew = AUTO_LATEST.filter((x) => x.isNew).length;
  return Math.min(AUTO_LATEST.length, Math.max(12, Math.min(20, freshNew || 12)));
}

function getSliderDeck() {
  if (STATE.deck === 'custom' && STATE.customDeck.length) return STATE.customDeck;
  if (STATE.deck === 'filtered') {
    const f = filteredItems();
    return f.length ? f : AUTO_LATEST.slice(0, latestDeckSize());
  }
  if (STATE.deck === 'characters') {
    return ALL_ITEMS.filter((x) => x.isChar);
  }
  if (STATE.deck === 'logos') {
    return ALL_ITEMS.filter((x) => x.isLogo);
  }
  if (STATE.deck === 'scenes') {
    return ALL_ITEMS
      .filter((x) => x.isSceneMedia)
      .sort((a, b) => a.episode - b.episode || a.sceneOrder - b.sceneOrder || a.shot - b.shot);
  }
  if (STATE.deck === 'videos') return ALL_ITEMS.filter((x) => x.video);
  if (STATE.deck === 'flow') return ALL_ITEMS.filter((x) => x.isFlow);
  if (STATE.deck === 'acts') return AUTO_LATEST.filter((x) => !x.isLogo && !x.isChar);
  if (STATE.deck === 'keyframes') {
    return ALL_ITEMS.filter((x) => x.isKeyframe).sort((a, b) => (b.kfNum || 0) - (a.kfNum || 0));
  }
  const epM = STATE.deck.match(/^ep:(\d+)$/);
  if (epM) {
    const ep = Number(epM[1]);
    return ALL_ITEMS
      .filter((x) => x.isAuto && x.episode === ep)
      .sort((a, b) => (a.isSceneMedia ? 0 : 1) - (b.isSceneMedia ? 0 : 1) || a.sceneOrder - b.sceneOrder || a.shot - b.shot);
  }
  // default: latest batch (at least 12, up to 20 if latest batch is larger)
  return AUTO_LATEST.slice(0, latestDeckSize());
}

/* --- i18n Static Texts --------------------------------------------------- */
function applyStaticI18n() {
  document.documentElement.lang = LANG;
  document.title = t('doc.title');
  $$('[data-i18n]').forEach((el) => {
    const k = el.getAttribute('data-i18n');
    if (k === 'drop.copy') el.innerHTML = t(k);
    else el.textContent = t(k);
  });
  $$('[data-i18n-aria]').forEach((el) => {
    el.setAttribute('aria-label', t(el.getAttribute('data-i18n-aria')));
  });
  $$('[data-i18n-placeholder]').forEach((el) => {
    el.setAttribute('placeholder', t(el.getAttribute('data-i18n-placeholder')));
  });
  $$('.lang-btn').forEach((b) => {
    b.setAttribute('aria-pressed', String(b.dataset.lang === LANG));
  });
}

/* --- KPIs & Header Count ------------------------------------------------- */
function renderKpis() {
  const linkedCount = AUTO_LATEST.filter((x) => x.isSceneMedia).length;
  const linkedScenes = Object.keys(MEDIA?.scenes || {}).length;
  const totalScenes = (PROJECT?.scenes || []).length;
  const kfCount = (PROJECT?.keyframes || []).length;
  const total = ALL_ITEMS.length;

  $('#kpiTotal').textContent = String(total);
  $('#kpiLinked').textContent = String(linkedCount);
  $('#kpiScenes').textContent = `${linkedScenes}/${totalScenes}`;
  $('#kpiKeyframes').textContent = String(kfCount);
  $('#headerCount').textContent = t('header.count', { total, auto: AUTO_LATEST.length });
}

/* --- Slider Rendering ---------------------------------------------------- */
function renderDeckBar() {
  const bar = $('#sliderDeckBar');
  const sceneCount = ALL_ITEMS.filter((x) => x.isSceneMedia).length;
  const kfCount = ALL_ITEMS.filter((x) => x.isKeyframe).length;

  const epCounts = new Map();
  AUTO_LATEST.forEach((it) => {
    if (it.episode != null) epCounts.set(it.episode, (epCounts.get(it.episode) || 0) + 1);
  });
  const richEps = [...epCounts.entries()]
    .filter(([, cnt]) => cnt >= 2)
    .sort((a, b) => a[0] - b[0]);

  const charCount = ALL_ITEMS.filter((x) => x.isChar).length;
  const logoCount = ALL_ITEMS.filter((x) => x.isLogo).length;
  const actMediaCount = AUTO_LATEST.filter((x) => !x.isLogo && !x.isChar).length;
  const videoCount = ALL_ITEMS.filter((x) => x.video).length;
  const flowCount = ALL_ITEMS.filter((x) => x.isFlow).length;
  const decks = [
    { id: 'latest', label: t('deck.latest'), count: latestDeckSize() },
    { id: 'videos', label: t('deck.videos'), count: videoCount },
    ...(flowCount ? [{ id: 'flow', label: t('deck.flow'), count: flowCount }] : []),
    ...(charCount ? [{ id: 'characters', label: t('deck.characters'), count: charCount }] : []),
    ...(logoCount ? [{ id: 'logos', label: t('deck.logos'), count: logoCount }] : []),
    { id: 'scenes', label: t('deck.scenes'), count: sceneCount },
    ...richEps.map(([ep, cnt]) => ({ id: `ep:${ep}`, label: `${t('ep.short')} ${ep}`, count: cnt })),
    { id: 'acts', label: t('deck.acts'), count: actMediaCount },
    { id: 'keyframes', label: t('deck.keyframes'), count: kfCount },
  ];
  if (STATE.deck === 'filtered') {
    decks.push({ id: 'filtered', label: t('deck.filtered'), count: filteredItems().length });
  }
  if (STATE.deck === 'custom' && STATE.customDeck.length) {
    decks.push({ id: 'custom', label: t('deck.filtered'), count: STATE.customDeck.length });
  }

  bar.innerHTML = decks
    .map(
      (d) => `<button type="button" class="deck-btn" data-deck="${esc(d.id)}" aria-pressed="${STATE.deck === d.id}">
        <span>${esc(d.label)}</span>
        <span class="deck-count">${d.count}</span>
      </button>`
    )
    .join('');
}

function renderSliderRail(deck) {
  const rail = $('#sliderRail');
  rail.innerHTML = deck
    .map((it, idx) => {
      const title = itemTitle(it);
      const selected = idx === STATE.sliderIndex;
      return `<button type="button" class="rail-thumb" role="tab" data-slide="${idx}" aria-selected="${selected}" aria-label="${esc(pad2(idx + 1) + ' · ' + title)}">
        <div class="rail-thumb-media">
          <img src="${esc(it.thumb)}" alt="" width="${it.width}" height="${it.height}" loading="lazy" decoding="async" />
        </div>
        <div class="rail-thumb-cap">
          <span class="rail-thumb-idx">${pad2(idx + 1)}</span>
          <span class="rail-thumb-name">${esc(title)}</span>
        </div>
      </button>`;
    })
    .join('');
}

function renderSlider(animate = false) {
  const deck = getSliderDeck();
  if (!deck.length) return;
  STATE.sliderIndex = ((STATE.sliderIndex % deck.length) + deck.length) % deck.length;
  const it = deck[STATE.sliderIndex];
  const sc = it.sceneId ? SCENE_MAP.get(it.sceneId) : null;

  const frame = $('#sliderFrame');
  const img = $('#sliderImg');
  const vid = $('#sliderVideo');
  const title = itemTitle(it);
  const note = itemNote(it);
  const code = codeFor(it);

  const swap = () => {
    if (it.video && vid) {
      img.hidden = true;
      vid.hidden = false;
      if (vid.getAttribute('src') !== it.src) vid.src = it.src;
      if (vid.poster !== it.poster) vid.poster = it.poster;
      vid.currentTime = 0;
      vid.play().catch(() => {});
    } else if (vid) {
      vid.pause();
      vid.hidden = true;
      vid.removeAttribute('src');
      vid.load();
      img.hidden = false;
      img.src = it.display;
      img.width = it.width;
      img.height = it.height;
      img.alt = title + (note ? ' — ' + note : '');
    } else {
      img.src = it.display;
      img.width = it.width;
      img.height = it.height;
      img.alt = title + (note ? ' — ' + note : '');
    }
    frame.classList.toggle('is-transparent', Boolean(it.isTransparent));
    frame.classList.remove('is-swapping');
  };

  if (animate && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    frame.classList.add('is-swapping');
    setTimeout(swap, 90);
  } else {
    swap();
  }

  // Preload immediate neighbours for instant stepping
  if (deck.length > 1 && typeof window.Image === 'function') {
    [STATE.sliderIndex + 1, STATE.sliderIndex - 1].forEach((n) => {
      const sib = deck[(n + deck.length) % deck.length];
      if (sib && sib !== it) {
        const pre = new window.Image();
        pre.src = sib.display;
      }
    });
  }

  $('#sliderCounter').textContent = `${pad2(STATE.sliderIndex + 1)} / ${pad2(deck.length)}`;
  $('#sliderNewBadge').hidden = !it.isNew;
  const codeEl = $('#sliderCodeBadge');
  codeEl.textContent = code;
  codeEl.hidden = !code;

  $('#sliderPrev').hidden = deck.length < 2;
  $('#sliderNext').hidden = deck.length < 2;

  $('#sliderEyebrow').textContent = itemEyebrow(it);
  $('#sliderTitle').textContent = title;
  $('#sliderNote').textContent = note || (sc ? pick(sc.synopsis, sc.synopsis_pl) : '');

  const ctxBox = $('#sliderContext');
  const teaserEl = $('#sliderTeaser');
  const turnEl = $('#sliderTurn');
  const teaser = sc ? pick(sc.teaser, sc.teaser_pl) : '';
  const turn = sc ? pick(sc.beats?.turn, sc.beats_pl?.turn) : '';
  if (teaser || turn) {
    ctxBox.hidden = false;
    teaserEl.hidden = !teaser;
    if (teaser) teaserEl.textContent = `„${teaser}”`;
    turnEl.hidden = !turn;
    if (turn) turnEl.innerHTML = `<strong>${esc(t('slider.turnLabel'))}</strong> ${esc(turn)}`;
  } else {
    ctxBox.hidden = true;
  }

  const specs = [
    it.video
      ? { k: t('spec.dimensions'), v: `${it.videoWidth || 1920} × ${it.videoHeight || 1080} px · H.264` }
      : { k: t('spec.dimensions'), v: `${it.width} × ${it.height} px` },
    { k: t('spec.ratio'), v: it.video ? '16:9' : formatRatio(it.width, it.height) },
    { k: t('spec.added'), v: formatDate(it.added) },
    { k: t('spec.source'), v: t(it.kindKey) },
  ];
  if (sc && (sc.location || sc.location_pl)) {
    specs.push({ k: t('spec.location'), v: pick(sc.location, sc.location_pl) });
  }
  if (it.video) {
    const durTxt = it.duration ? `${Number(it.duration).toFixed(2)} s · ${it.fps || 24} fps` : `${it.fps || 24} fps`;
    specs.push({ k: t('spec.duration'), v: durTxt });
    if (it.loudness && it.loudness.integrated_lufs != null) {
      specs.push({ k: t('spec.loudness'), v: `${it.loudness.integrated_lufs} LUFS · ${it.loudness.true_peak_dbtp} dBTP` });
    }
  }
  specs.push({ k: t('spec.file'), v: it.filename, mono: true });

  $('#sliderSpecs').innerHTML = specs
    .map(
      (sp) => `<div>
        <dt>${esc(sp.k)}</dt>
        <dd class="${sp.mono ? 'is-mono' : ''}" title="${esc(sp.v)}">${esc(sp.v)}</dd>
      </div>`
    )
    .join('');

  const cast = castNames(it.characters);
  const castEl = $('#sliderCast');
  if (cast.length) {
    castEl.hidden = false;
    castEl.innerHTML = cast.map((name) => `<span class="cast-chip">${esc(name)}</span>`).join('');
  } else {
    castEl.hidden = true;
    castEl.innerHTML = '';
  }


  const sceneLink = $('#sliderSceneLink');
  if (it.sceneId) {
    sceneLink.hidden = false;
    sceneLink.href = `index.html#library-${encodeURIComponent(it.sceneId)}`;
  } else {
    sceneLink.hidden = true;
  }

  const isLb = false;

  const setVideoLink = (el, href, fallback) => {
    if (!el) return;
    const url = href || fallback || '';
    el.hidden = !url;
    if (url) el.href = url;
  };
  const cinemaHref = it.video ? `video.html?film=${encodeURIComponent(it.videoId || it.filename.replace(/\.[^.]+$/, ''))}` : '';
  setVideoLink($(isLb ? '#lbPlayerLink' : '#sliderPlayerLink'), it.video ? it.playerUrl : '', '');
  setVideoLink($(isLb ? '#lbCinemaLink' : '#sliderCinemaLink'), it.video ? cinemaHref : '', '');

  // Same contract as /studio/ (studio/js/app.js): when the PNG master is not
  // published, hand out the published WebP derivative instead of a dead link.
  // `origPublished` comes from tools/build_media.py (tools/pages-keep-png.txt).
  const light = it.display || it.thumb || it.src;
  const dlSrc = it.video ? it.src : (it.origPublished === false ? light : it.src);
  const dl = $('#sliderDownload');
  dl.href = dlSrc;
  dl.download = it.filename;
  dl.title = it.origPublished === false && !it.video
    ? 'Oryginalny PNG nie jest publikowany — pobierasz pochodną WebP'
    : '';

  // Update active thumb without rebuilding the rail unless length/deck changed
  const thumbs = $$('.rail-thumb', $('#sliderRail'));
  if (thumbs.length !== deck.length) {
    renderSliderRail(deck);
  } else {
    thumbs.forEach((btn, i) => {
      const sel = i === STATE.sliderIndex;
      btn.setAttribute('aria-selected', String(sel));
      if (sel && typeof btn.scrollIntoView === 'function') {
        btn.scrollIntoView({ inline: 'nearest', block: 'nearest', behavior: 'smooth' });
      }
    });
  }

  updateAutoProgressReset();
}

function stepSlider(dir) {
  const deck = getSliderDeck();
  if (deck.length < 2) return;
  STATE.sliderIndex = (STATE.sliderIndex + dir + deck.length) % deck.length;
  renderSlider(true);
}

function loadItemInSlider(uid, deckItems = null, scroll = true) {
  if (deckItems && deckItems.length) {
    STATE.deck = 'custom';
    STATE.customDeck = deckItems;
    const i = deckItems.findIndex((x) => x.uid === uid);
    STATE.sliderIndex = i >= 0 ? i : 0;
  } else {
    const cur = getSliderDeck();
    const inCur = cur.findIndex((x) => x.uid === uid);
    if (inCur >= 0) {
      STATE.sliderIndex = inCur;
    } else {
      const found = ALL_ITEMS.find((x) => x.uid === uid);
      if (!found) return;
      STATE.deck = found.video ? 'videos' : (found.isChar ? 'characters' : (found.isLogo ? 'logos' : (found.isKeyframe ? 'keyframes' : (found.isAuto ? 'acts' : 'custom'))));
      if (STATE.deck === 'custom') STATE.customDeck = filteredItems();
      const nd = getSliderDeck();
      const idx = nd.findIndex((x) => x.uid === uid);
      STATE.sliderIndex = idx >= 0 ? idx : 0;
    }
  }
  renderDeckBar();
  renderSliderRail(getSliderDeck());
  renderSlider(true);
  if (scroll) {
    $('#slider')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

/* --- Auto-play ----------------------------------------------------------- */
function updateAutoUi() {
  const btn = $('#sliderAutoBtn');
  btn.setAttribute('aria-pressed', String(STATE.autoPlay));
  $('#sliderAutoLabel').textContent = STATE.autoPlay ? t('slider.pause') : t('slider.play');
  if (!STATE.autoPlay) {
    $('#sliderProgressBar').style.width = '0%';
  }
}

function updateAutoProgressReset() {
  STATE.autoStart = performance.now();
  if (!STATE.autoPlay) $('#sliderProgressBar').style.width = '0%';
}

function tickAuto(now) {
  if (!STATE.autoPlay) return;
  const elapsed = now - STATE.autoStart;
  const pct = Math.min(100, (elapsed / AUTO_INTERVAL_MS) * 100);
  $('#sliderProgressBar').style.width = pct.toFixed(1) + '%';
  if (elapsed >= AUTO_INTERVAL_MS) {
    if (!LB.open) stepSlider(1);
    STATE.autoStart = now;
  }
  STATE.autoRaf = requestAnimationFrame(tickAuto);
}

function setAutoPlay(on) {
  STATE.autoPlay = Boolean(on);
  if (STATE.autoRaf) {
    cancelAnimationFrame(STATE.autoRaf);
    STATE.autoRaf = null;
  }
  updateAutoUi();
  if (STATE.autoPlay) {
    STATE.autoStart = performance.now();
    STATE.autoRaf = requestAnimationFrame(tickAuto);
  }
}

/* --- Latest Graphics Section --------------------------------------------- */
function renderLatest() {
  const batchCount = LATEST_BATCH_TS
    ? AUTO_LATEST.filter((x) => x.added === LATEST_BATCH_TS).length
    : AUTO_LATEST.length;
  $('#latestSummary').textContent = t('latest.summary', {
    batchCount,
    date: formatDay(LATEST_BATCH_TS),
    autoCount: AUTO_LATEST.length,
  });

  const shown = AUTO_LATEST.slice(0, STATE.latestLimit);
  const heroes = shown.slice(0, 2);
  const rest = shown.slice(2);

  $('#latestSpotlight').innerHTML = heroes
    .map((it) => {
      const title = itemTitle(it);
      const note = itemNote(it);
      const code = codeFor(it);
      return `<article class="spot-card">
        <div class="spot-media${it.isTransparent ? ' is-transparent' : ''}" data-open-lb="${esc(it.uid)}" data-lb-scope="latest" tabindex="0" role="button" aria-label="${esc(title)}">
          <img src="${esc(it.thumb2x)}" alt="${esc(title)}" width="${it.width}" height="${it.height}" loading="lazy" decoding="async" />
        </div>
        <div class="spot-body">
          <div class="card-tag-row">
            ${it.isNew ? `<span class="pill pill-new">${esc(t('badge.batch'))}</span>` : ''}
            ${code ? `<span class="pill pill-code">${esc(code)}</span>` : ''}
            <span class="card-date">${esc(formatDay(it.added))}</span>
          </div>
          <p class="card-meta-line">${esc(itemEyebrow(it))}</p>
          <h3 class="spot-title">${esc(title)}</h3>
          ${note ? `<p class="spot-note">${esc(note)}</p>` : ''}
          <div class="card-actions">
            <button type="button" class="mini-btn mini-btn-accent" data-to-slider="${esc(it.uid)}" data-slider-scope="latest">${esc(t('action.inSlider'))}</button>
            <button type="button" class="mini-btn" data-open-lb="${esc(it.uid)}" data-lb-scope="latest">${esc(t('action.zoomShort'))}</button>
            ${it.sceneId ? `<a class="mini-btn" href="index.html#library-${esc(it.sceneId)}">${esc(t('action.sceneShort'))}</a>` : ''}
          </div>
        </div>
      </article>`;
    })
    .join('');

  $('#latestGrid').innerHTML = rest.map((it) => artCardHtml(it, 'latest')).join('');

  const moreWrap = $('#latestMoreWrap');
  const moreBtn = $('#latestMoreBtn');
  if (AUTO_LATEST.length > 10) {
    moreWrap.hidden = false;
    if (STATE.latestLimit < AUTO_LATEST.length) {
      moreBtn.textContent = t('latest.showMore', { shown: shown.length, total: AUTO_LATEST.length });
    } else {
      moreBtn.textContent = t('latest.showLess');
    }
  } else {
    moreWrap.hidden = true;
  }
}

/* --- Season Coverage Progress -------------------------------------------- */
function renderSeasonProgress() {
  const acts = PROJECT.acts || [];
  const box = $('#seasonProgress');
  box.innerHTML = acts
    .map((a) => {
      const n = Number(a.number);
      const eps = new Set((a.episodes || []).map(Number));
      const scenesInAct = (PROJECT.scenes || []).filter((s) => eps.has(Number(s.episode)));
      const linkedInAct = scenesInAct.filter((s) => (MEDIA?.scenes?.[s.id]?.images || []).length > 0);
      const shotsInAct = linkedInAct.reduce((sum, s) => sum + (MEDIA.scenes[s.id].images.length || 0), 0);
      const totalActImgs = (MEDIA?.acts?.[String(n)]?.images || []).length;
      const pct = scenesInAct.length ? Math.round((linkedInAct.length / scenesInAct.length) * 100) : 0;
      const active = STATE.act === String(n);
      const title = pick(a.title, a.title_pl);
      return `<button type="button" class="prog-card${active ? ' is-active' : ''}" data-prog-act="${n}" aria-pressed="${active}">
        <div class="prog-head">
          <span class="prog-name">${esc(t('act.word'))} ${ROMAN[n] || n} · ${esc(title)}</span>
          <span class="prog-stat">${esc(t('prog.scenes', { linked: linkedInAct.length, total: scenesInAct.length }))} (${pct}%)</span>
        </div>
        <div class="prog-track"><span class="prog-fill" style="width:${pct}%"></span></div>
        <p class="prog-sub">${esc(t('prog.sub', { shots: shotsInAct, actImgs: totalActImgs, n }))}</p>
      </button>`;
    })
    .join('');
}

/* --- Catalog Toolbar & Cards --------------------------------------------- */
function renderToolbar() {
  const charTotal = sourcePool('characters').length;
  const logoTotal = sourcePool('logos').length;
  const tabs = [
    { id: 'fresh', label: t('source.fresh'), count: sourcePool('fresh').length },
    ...(charTotal ? [{ id: 'characters', label: t('source.characters'), count: charTotal }] : []),
    ...(logoTotal ? [{ id: 'logos', label: t('source.logos'), count: logoTotal }] : []),
    { id: 'scenes', label: t('source.scenes'), count: sourcePool('scenes').length },
    { id: 'acts', label: t('source.acts'), count: sourcePool('acts').length },
    { id: 'videos', label: t('source.videos'), count: sourcePool('videos').length },
    ...(sourcePool('flow').length ? [{ id: 'flow', label: t('source.flow'), count: sourcePool('flow').length }] : []),
    { id: 'keyframes', label: t('source.keyframes'), count: sourcePool('keyframes').length },
    { id: 'all', label: t('source.all'), count: sourcePool('all').length },
  ];
  $('#sourceTabs').innerHTML = tabs
    .map(
      (tb) => `<button type="button" class="tab-btn" role="tab" data-source="${tb.id}" aria-selected="${STATE.source === tb.id}">
        ${esc(tb.label)} <span>${tb.count}</span>
      </button>`
    )
    .join('');

  const pool = sourcePool(STATE.source);
  const actCounts = { 1: 0, 2: 0, 3: 0 };
  pool.forEach((it) => {
    if (it.act && actCounts[it.act] != null) actCounts[it.act]++;
  });
  const actBtns = [
    { id: 'all', label: t('act.all') },
    ...[1, 2, 3].map((n) => ({ id: String(n), label: `${t('act.word')} ${ROMAN[n]} (${actCounts[n]})` })),
  ];
  $('#actPills').innerHTML = actBtns
    .map(
      (b) => `<button type="button" class="filter-pill" data-act="${b.id}" aria-pressed="${STATE.act === b.id}">
        ${esc(b.label)}
      </button>`
    )
    .join('');

  const epCounts = new Map();
  pool.forEach((it) => {
    if (STATE.act !== 'all' && String(it.act ?? '') !== STATE.act) return;
    if (it.episode != null) epCounts.set(it.episode, (epCounts.get(it.episode) || 0) + 1);
  });
  const epRow = $('#epPills');
  if (STATE.source === 'keyframes' || STATE.source === 'flow') {
    epRow.hidden = true;
    epRow.innerHTML = '';
  } else {
    epRow.hidden = false;
    const eps = [];
    for (let e = 1; e <= 12; e++) eps.push(e);
    epRow.innerHTML =
      `<button type="button" class="filter-pill is-ep" data-ep="all" aria-pressed="${STATE.ep === 'all'}">${esc(t('ep.all'))}</button>` +
      eps
        .map((e) => {
          const c = epCounts.get(e) || 0;
          return `<button type="button" class="filter-pill is-ep${c === 0 ? ' is-empty' : ''}" data-ep="${e}" aria-pressed="${STATE.ep === String(e)}">
            ${esc(t('ep.short'))} ${e}${c > 0 ? ` · ${c}` : ''}
          </button>`;
        })
        .join('');
  }

  $$('.view-btn', $('#viewSwitch')).forEach((b) => {
    b.setAttribute('aria-pressed', String(b.dataset.view === STATE.view));
  });
  $('#catalogSort').value = STATE.sort;
  $('#catalogSearch').value = STATE.query;
  $('#catalogSearchClear').hidden = !STATE.query;
}

function artCardHtml(it, scope = 'catalog', extraContext = false) {
  const title = itemTitle(it);
  const note = itemNote(it);
  const code = codeFor(it);
  const sc = it.sceneId ? SCENE_MAP.get(it.sceneId) : null;
  const cast = extraContext ? castNames(it.characters) : [];
  const teaser = extraContext && sc ? pick(sc.teaser, sc.teaser_pl) : '';
  const imgSrc = (STATE.view === 'cinema' || STATE.view === 'editorial') && scope === 'catalog'
    ? it.display
    : it.thumb;

  return `<article class="art-card">
    <div class="art-card-media${it.isTransparent ? ' is-transparent' : ''}" data-open-lb="${esc(it.uid)}" data-lb-scope="${esc(scope)}" tabindex="0" role="button" aria-label="${esc(title)}">
      <img src="${esc(imgSrc)}" alt="${esc(title)}" width="${it.width}" height="${it.height}" loading="lazy" decoding="async" />
      ${(it.isNew || code || it.video || it.isTransparent) ? `<div class="art-card-overlay-badge">
        ${it.video ? `<span class="pill pill-video">▶ ${esc(t('badge.video'))}</span>` : ''}
        ${it.isTransparent ? `<span class="pill pill-alpha">RGBA</span>` : ''}
        ${it.isNew ? `<span class="pill pill-new">${esc(t('badge.new'))}</span>` : ''}
        ${code ? `<span class="pill pill-code">${esc(code)}</span>` : ''}
      </div>` : ''}
    </div>
    <div class="art-card-body">
      <div class="card-tag-row">
        <span class="card-meta-line">${esc(itemEyebrow(it))}</span>
        ${it.added ? `<span class="card-date">${esc(formatDay(it.added))}</span>` : ''}
      </div>
      <h3 class="art-card-title">${esc(title)}</h3>
      ${note ? `<p class="art-card-note">${esc(note)}</p>` : ''}
      ${teaser ? `<blockquote class="slider-teaser">„${esc(teaser)}”</blockquote>` : ''}
      ${cast.length ? `<div class="cast-row">${cast.map((n) => `<span class="cast-chip">${esc(n)}</span>`).join('')}</div>` : ''}
      <div class="card-actions">
        <button type="button" class="mini-btn mini-btn-accent" data-to-slider="${esc(it.uid)}" data-slider-scope="${esc(scope)}">${esc(t('action.inSlider'))}</button>
        <button type="button" class="mini-btn" data-open-lb="${esc(it.uid)}" data-lb-scope="${esc(scope)}">${esc(t('action.zoomShort'))}</button>
        ${it.sceneId ? `<a class="mini-btn" href="index.html#library-${esc(it.sceneId)}">${esc(t('action.sceneShort'))}</a>` : ''}
      </div>
    </div>
  </article>`;
}

function videoCardHtml(it) {
  const title = itemTitle(it);
  const note = itemNote(it);
  return `<article class="video-card">
    <button type="button" class="video-media" data-open-lb="${esc(it.uid)}" data-lb-scope="videos" aria-label="${esc(t('videos.playAria', { title }))}">
      <img src="${esc(it.poster)}" alt="${esc(title)}" width="1600" height="672" loading="lazy" decoding="async" />
      <span class="video-badge pill ${it.isFlow ? 'pill-flow' : 'pill-video'}">${it.isFlow ? 'FLOW' : '▶ ' + esc(t('badge.video'))}</span>
      <span class="video-play" aria-hidden="true"><span class="video-play-circle"><svg viewBox="0 0 24 24"><path d="M9.2 7.4v9.2a.8.8 0 0 0 1.22.68l7.3-4.6a.8.8 0 0 0 0-1.34l-7.3-4.6a.8.8 0 0 0-1.22.66Z" fill="currentColor"/></svg></span></span>
    </button>
    <div class="video-body">
      <div class="card-tag-row">
        <span class="card-meta-line">${esc(itemEyebrow(it))}</span>
        ${it.added ? `<span class="card-date">${esc(formatDay(it.added))}</span>` : ''}
      </div>
      <h3 class="video-title">${esc(title)}</h3>
      ${note ? `<p class="video-note">${esc(note)}</p>` : ''}
      <p class="video-spec">MP4 · H.264${it.videoWidth ? ` · ${it.videoWidth}×${it.videoHeight}` : ''}${it.fps ? ` · ${Math.round(it.fps)} fps` : ''}</p>
      <div class="card-actions">
        <button type="button" class="mini-btn mini-btn-accent" data-open-lb="${esc(it.uid)}" data-lb-scope="videos">${esc(t('videos.play'))}</button>
        <a class="mini-btn" href="${esc(it.src)}" download>${esc(t('action.download'))}</a>
      </div>
    </div>
  </article>`;
}

function renderVideos() {
  const grid = $('#videoGrid');
  if (!grid) return;
  const vids = AUTO_LATEST.filter((x) => x.video)
    .slice()
    .sort((a, b) => String(a.added).localeCompare(String(b.added)) || String(a.uid).localeCompare(String(b.uid)));
  const summary = $('#videosSummary');
  if (summary) summary.textContent = t('videos.count', { count: vids.length });
  grid.innerHTML = vids.map(videoCardHtml).join('');
}

function renderStoryboard(items) {
  const groups = new Map();
  const ordered = [...items].sort((a, b) =>
    (a.act ?? 99) - (b.act ?? 99) ||
    (a.episode ?? 99) - (b.episode ?? 99) ||
    (a.sceneOrder ?? 9999) - (b.sceneOrder ?? 9999) ||
    (a.shot ?? 0) - (b.shot ?? 0)
  );

  ordered.forEach((it) => {
    let key;
    if (it.isChar) key = 'characters';
    else if (it.isLogo) key = 'logos';
    else if (it.sceneId) key = 'scene:' + it.sceneId;
    else if (it.isKeyframe) key = 'keyframes';
    else key = 'other:' + (it.act || 0);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(it);
  });

  return [...groups.entries()]
    .map(([key, list]) => {
      let eyebrow = '';
      let title = t('sb.unlinked');
      let syn = '';
      let sceneHref = '';

      if (key === 'characters') {
        eyebrow = 'CASTING · CHARACTERS';
        title = t('sb.characters');
      } else if (key === 'logos') {
        eyebrow = 'BRAND IDENTITY · LOGO';
        title = t('sb.logos');
      } else if (key.startsWith('scene:')) {
        const sid = key.slice(6);
        const sc = SCENE_MAP.get(sid);
        if (sc) {
          eyebrow = `${t('act.word')} ${ROMAN[sc._actNum] || sc._actNum} · ${t('ep.short')} ${sc._epNum} · ${t('scene.word')} ${pad2(sc.number)}${sc.location ? ' · ' + pick(sc.location, sc.location_pl) : ''}`;
          title = pick(sc.title, sc.title_pl);
          syn = pick(sc.synopsis, sc.synopsis_pl);
          sceneHref = `index.html#library-${encodeURIComponent(sid)}`;
        }
      } else if (key === 'keyframes') {
        eyebrow = 'KEYFRAMES · 2.39:1';
        title = t('sb.keyframes');
      } else {
        const an = Number(key.split(':')[1] || 0);
        if (an) {
          eyebrow = `${t('act.word')} ${ROMAN[an] || an}`;
          const actObj = (PROJECT.acts || []).find((a) => Number(a.number) === an);
          title = actObj ? `${t('act.word')} ${ROMAN[an]} — ${pick(actObj.title, actObj.title_pl)}` : t('sb.unlinked');
        }
      }

      const uids = list.map((x) => x.uid).join('|');
      return `<section class="sb-group">
        <header class="sb-group-head">
          <div>
            ${eyebrow ? `<p class="sb-group-eyebrow">${esc(eyebrow)} · ${esc(t('sb.shotsCount', { n: list.length }))}</p>` : ''}
            <h3 class="sb-group-title">${esc(title)}</h3>
            ${syn ? `<p class="sb-group-syn">${esc(syn)}</p>` : ''}
          </div>
          <div class="card-actions" style="margin-top:0;padding-top:0">
            <button type="button" class="mini-btn mini-btn-accent" data-play-group="${esc(uids)}">${esc(t('sb.playScene'))}</button>
            ${sceneHref ? `<a class="mini-btn" href="${sceneHref}">${esc(t('action.openScene'))}</a>` : ''}
          </div>
        </header>
        <div class="sb-group-grid">
          ${list.map((it) => artCardHtml(it, 'catalog', false)).join('')}
        </div>
      </section>`;
    })
    .join('');
}

function renderCatalog() {
  const pool = sourcePool(STATE.source);
  const list = filteredItems();
  const box = $('#catalogResults');
  const empty = $('#catalogEmpty');

  $('#catalogStatus').textContent = t('catalog.status', {
    shown: list.length,
    pool: pool.length,
    all: ALL_ITEMS.length,
  });

  const dirty = STATE.act !== 'all' || STATE.ep !== 'all' || Boolean(STATE.query.trim()) || STATE.source !== 'fresh';
  $('#catalogResetBtn').hidden = !dirty;

  box.className = `catalog-results view-${STATE.view}`;
  if (!list.length) {
    box.innerHTML = '';
    empty.hidden = false;
    return;
  }
  empty.hidden = true;

  if (STATE.view === 'storyboard') {
    box.innerHTML = renderStoryboard(list);
  } else {
    const rich = STATE.view === 'editorial';
    box.innerHTML = list.map((it) => artCardHtml(it, 'catalog', rich)).join('');
  }
}

/* --- Lightbox ------------------------------------------------------------ */
function lbShow(idx) {
  if (!LB.items.length) return;
  LB.index = ((idx % LB.items.length) + LB.items.length) % LB.items.length;
  const it = LB.items[LB.index];
  const sc = it.sceneId ? SCENE_MAP.get(it.sceneId) : null;
  const title = itemTitle(it);
  const note = itemNote(it);

  const img = $('#lbImage');
  const vid = $('#lbVideo');
  if (it.video && vid) {
    img.hidden = true;
    vid.hidden = false;
    if (vid.getAttribute('src') !== it.src) vid.src = it.src;
    if (vid.poster !== it.poster) vid.poster = it.poster;
    vid.currentTime = 0;
    // play() returns a Promise in browsers (can reject under autoplay policy) and
    // undefined where media is unavailable (e.g. jsdom) — guard both.
    const playPromise = vid.play();
    if (playPromise && typeof playPromise.catch === 'function') playPromise.catch(() => {});
  } else {
    if (vid) {
      vid.pause();
      vid.hidden = true;
      vid.removeAttribute('src');
      vid.load();
    }
    img.hidden = false;
    // Preview is the light WebP (1500 px @2x); `it.src` (the PNG master) stays
    // on the download button and on "open original". A browser cannot tell the
    // difference at lightbox size, and a fully browsed catalogue no longer
    // pulls hundreds of megabytes of masters.
    img.src = it.display || it.src;
    img.width = it.width;
    img.height = it.height;
    img.alt = title;
    img.classList.toggle('is-transparent', Boolean(it.isTransparent));
  }

  $('#lbCounter').textContent = `${LB.index + 1} / ${LB.items.length}`;
  $('#lbTitle').textContent = title;
  $('#lbEyebrow').textContent = itemEyebrow(it);
  $('#lbNote').textContent = note || (sc ? pick(sc.synopsis, sc.synopsis_pl) : '');

  const teaser = sc ? pick(sc.teaser, sc.teaser_pl) : '';
  const tEl = $('#lbTeaser');
  tEl.hidden = !teaser;
  if (teaser) tEl.textContent = `„${teaser}”`;

  const specs = [
    it.video
      ? { k: t('spec.dimensions'), v: `${it.videoWidth || 1920} × ${it.videoHeight || 1080} px · H.264` }
      : { k: t('spec.dimensions'), v: `${it.width} × ${it.height} px · ${formatRatio(it.width, it.height)}` },
    { k: t('spec.added'), v: formatDate(it.added) },
    { k: t('spec.source'), v: t(it.kindKey) },
  ];
  if (sc && (sc.location || sc.location_pl)) {
    specs.push({ k: t('spec.location'), v: pick(sc.location, sc.location_pl) });
  }
  if (it.video) {
    const durTxt = it.duration ? `${Number(it.duration).toFixed(2)} s · ${it.fps || 24} fps` : `${it.fps || 24} fps`;
    specs.push({ k: t('spec.duration'), v: durTxt });
    if (it.loudness && it.loudness.integrated_lufs != null) {
      specs.push({ k: t('spec.loudness'), v: `${it.loudness.integrated_lufs} LUFS · ${it.loudness.true_peak_dbtp} dBTP` });
    }
  }
  specs.push({ k: t('spec.file'), v: it.filename, mono: true });
  $('#lbSpecs').innerHTML = specs
    .map((s) => `<div><dt>${esc(s.k)}</dt><dd class="${s.mono ? 'is-mono' : ''}" title="${esc(s.v)}">${esc(s.v)}</dd></div>`)
    .join('');

  const cast = castNames(it.characters);
  const cEl = $('#lbCast');
  cEl.hidden = !cast.length;
  cEl.innerHTML = cast.map((n) => `<span class="cast-chip">${esc(n)}</span>`).join('');


  const sLink = $('#lbSceneLink');
  if (it.sceneId) {
    sLink.hidden = false;
    sLink.href = `index.html#library-${encodeURIComponent(it.sceneId)}`;
  } else {
    sLink.hidden = true;
  }

  const isLb = true;

  const setVideoLink = (el, href, fallback) => {
    if (!el) return;
    const url = href || fallback || '';
    el.hidden = !url;
    if (url) el.href = url;
  };
  const cinemaHref = it.video ? `video.html?film=${encodeURIComponent(it.videoId || it.filename.replace(/\.[^.]+$/, ''))}` : '';
  setVideoLink($(isLb ? '#lbPlayerLink' : '#sliderPlayerLink'), it.video ? it.playerUrl : '', '');
  setVideoLink($(isLb ? '#lbCinemaLink' : '#sliderCinemaLink'), it.video ? cinemaHref : '', '');

  const lightSrc = it.display || it.thumb || it.src;
  const dl = $('#lbDownload');
  dl.href = it.video ? it.src : (it.origPublished === false ? lightSrc : it.src);
  dl.download = it.filename;
  dl.title = it.origPublished === false && !it.video
    ? 'Oryginalny PNG nie jest publikowany — pobierasz pochodną WebP'
    : '';

  const many = LB.items.length > 1;
  $('#lbPrev').hidden = !many;
  $('#lbNext').hidden = !many;
}

function lbOpen(items, index = 0) {
  if (!items.length) return;
  const box = $('#catLightbox');
  LB.items = items;
  LB.lastFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  LB.open = true;
  box.hidden = false;
  document.body.classList.add('is-locked');
  lbShow(index);
  requestAnimationFrame(() => box.classList.add('is-open'));
  $('#lbClose')?.focus();
}

function lbClose() {
  const box = $('#catLightbox');
  if (!LB.open || !box) return;
  LB.open = false;
  box.classList.remove('is-open');
  document.body.classList.remove('is-locked');
  const vid = $('#lbVideo');
  if (vid) {
    vid.pause();
    vid.hidden = true;
    vid.removeAttribute('src');
    vid.load();
  }
  const finish = () => {
    box.hidden = true;
    LB.lastFocus?.focus();
  };
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) finish();
  else setTimeout(finish, 180);
}

/* --- Scope Lookup -------------------------------------------------------- */
function itemsForScope(scope) {
  if (scope === 'latest') return AUTO_LATEST;
  if (scope === 'videos') return AUTO_LATEST.filter((x) => x.video);
  if (scope === 'slider') return getSliderDeck();
  return filteredItems();
}

/* --- Events -------------------------------------------------------------- */
function wireSwipe(el, onLeft, onRight) {
  let sx = 0;
  let sy = 0;
  el.addEventListener('touchstart', (e) => {
    if (e.touches.length !== 1) return;
    sx = e.touches[0].clientX;
    sy = e.touches[0].clientY;
  }, { passive: true });
  el.addEventListener('touchend', (e) => {
    if (!e.changedTouches.length) return;
    const dx = e.changedTouches[0].clientX - sx;
    const dy = e.changedTouches[0].clientY - sy;
    if (Math.abs(dx) > 42 && Math.abs(dx) > Math.abs(dy) * 1.4) {
      if (dx < 0) onLeft();
      else onRight();
    }
  }, { passive: true });
}

function setLang(lang) {
  if (lang !== 'pl' && lang !== 'en') return;
  LANG = lang;
  try { window.localStorage.setItem('wf-lang', lang); } catch (e) { /* ignore */ }
  renderAll();
  if (LB.open) lbShow(LB.index);
}

function resetFilters() {
  STATE.source = 'fresh';
  STATE.act = 'all';
  STATE.ep = 'all';
  STATE.query = '';
  renderSeasonProgress();
  renderToolbar();
  renderCatalog();
}

function wireEvents() {
  document.addEventListener('click', (e) => {
    const el = e.target instanceof HTMLElement ? e.target : null;
    if (!el) return;

    const langBtn = el.closest('.lang-btn');
    if (langBtn) {
      setLang(langBtn.dataset.lang);
      return;
    }

    const deckBtn = el.closest('[data-deck]');
    if (deckBtn) {
      STATE.deck = deckBtn.dataset.deck;
      STATE.sliderIndex = 0;
      renderDeckBar();
      renderSliderRail(getSliderDeck());
      renderSlider(true);
      return;
    }

    const slideThumb = el.closest('[data-slide]');
    if (slideThumb) {
      STATE.sliderIndex = Number(slideThumb.dataset.slide) || 0;
      renderSlider(true);
      return;
    }

    const srcBtn = el.closest('[data-source]');
    if (srcBtn) {
      STATE.source = srcBtn.dataset.source;
      if (STATE.source === 'keyframes') {
        STATE.act = 'all';
        STATE.ep = 'all';
      }
      renderSeasonProgress();
      renderToolbar();
      renderCatalog();
      return;
    }

    const progBtn = el.closest('[data-prog-act]');
    if (progBtn) {
      const n = progBtn.dataset.progAct;
      STATE.act = STATE.act === n ? 'all' : n;
      STATE.ep = 'all';
      if (STATE.source === 'keyframes') STATE.source = 'fresh';
      renderSeasonProgress();
      renderToolbar();
      renderCatalog();
      return;
    }

    const actBtn = el.closest('#actPills [data-act]');
    if (actBtn) {
      STATE.act = actBtn.dataset.act;
      STATE.ep = 'all';
      renderSeasonProgress();
      renderToolbar();
      renderCatalog();
      return;
    }

    const epBtn = el.closest('#epPills [data-ep]');
    if (epBtn) {
      STATE.ep = epBtn.dataset.ep;
      renderToolbar();
      renderCatalog();
      return;
    }

    const viewBtn = el.closest('[data-view]');
    if (viewBtn) {
      STATE.view = viewBtn.dataset.view;
      renderToolbar();
      renderCatalog();
      return;
    }

    const playGroup = el.closest('[data-play-group]');
    if (playGroup) {
      const uids = new Set((playGroup.dataset.playGroup || '').split('|').filter(Boolean));
      const grp = ALL_ITEMS.filter((x) => uids.has(x.uid))
        .sort((a, b) => a.sceneOrder - b.sceneOrder || a.shot - b.shot);
      if (grp.length) loadItemInSlider(grp[0].uid, grp, true);
      return;
    }

    const toSlider = el.closest('[data-to-slider]');
    if (toSlider) {
      const uid = toSlider.dataset.toSlider;
      const scope = itemsForScope(toSlider.dataset.sliderScope);
      loadItemInSlider(uid, scope, true);
      return;
    }

    const openLb = el.closest('[data-open-lb]');
    if (openLb) {
      const uid = openLb.dataset.openLb;
      const scope = itemsForScope(openLb.dataset.lbScope);
      const idx = scope.findIndex((x) => x.uid === uid);
      lbOpen(scope, idx >= 0 ? idx : 0);
      return;
    }
  });

  // Keyboard activation on [role="button"] card media
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      const active = document.activeElement;
      if (active instanceof HTMLElement && active.hasAttribute('data-open-lb') && active.tagName !== 'BUTTON') {
        e.preventDefault();
        active.click();
        return;
      }
    }

    if (LB.open) {
      if (e.key === 'Escape') { e.preventDefault(); lbClose(); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); lbShow(LB.index - 1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); lbShow(LB.index + 1); }
      return;
    }

    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === 'ArrowLeft') { e.preventDefault(); stepSlider(-1); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); stepSlider(1); }
  });

  $('#sliderPrev').addEventListener('click', () => stepSlider(-1));
  $('#sliderNext').addEventListener('click', () => stepSlider(1));
  $('#sliderAutoBtn').addEventListener('click', () => setAutoPlay(!STATE.autoPlay));

  const openCurrentInLb = () => {
    const deck = getSliderDeck();
    lbOpen(deck, STATE.sliderIndex);
  };
  $('#sliderExpandBtn').addEventListener('click', openCurrentInLb);
  $('#sliderZoomBtn').addEventListener('click', openCurrentInLb);
  $('#sliderImg').addEventListener('click', openCurrentInLb);

  $('#latestToSliderBtn').addEventListener('click', () => {
    STATE.deck = 'latest';
    STATE.sliderIndex = 0;
    renderDeckBar();
    renderSliderRail(getSliderDeck());
    renderSlider(true);
    $('#slider')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  $('#latestMoreBtn').addEventListener('click', () => {
    if (STATE.latestLimit < AUTO_LATEST.length) {
      STATE.latestLimit = Math.min(AUTO_LATEST.length, STATE.latestLimit + 12);
    } else {
      STATE.latestLimit = 10;
    }
    renderLatest();
  });

  $('#filterToSliderBtn').addEventListener('click', () => {
    const list = filteredItems();
    if (!list.length) return;
    STATE.deck = 'filtered';
    STATE.sliderIndex = 0;
    renderDeckBar();
    renderSliderRail(list);
    renderSlider(true);
    $('#slider')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  $('#catalogSearch').addEventListener('input', (e) => {
    STATE.query = e.target.value;
    $('#catalogSearchClear').hidden = !STATE.query;
    renderCatalog();
  });

  $('#catalogSearchClear').addEventListener('click', () => {
    STATE.query = '';
    $('#catalogSearch').value = '';
    $('#catalogSearchClear').hidden = true;
    renderCatalog();
    $('#catalogSearch').focus();
  });

  $('#catalogSort').addEventListener('change', (e) => {
    STATE.sort = e.target.value;
    renderCatalog();
  });

  $('#catalogResetBtn').addEventListener('click', resetFilters);
  $('#catalogEmptyReset').addEventListener('click', resetFilters);

  // Lightbox controls
  $('#lbClose').addEventListener('click', lbClose);
  $('#lbPrev').addEventListener('click', () => lbShow(LB.index - 1));
  $('#lbNext').addEventListener('click', () => lbShow(LB.index + 1));
  $('#lbToSlider').addEventListener('click', () => {
    const cur = LB.items[LB.index];
    const items = LB.items;
    lbClose();
    if (cur) loadItemInSlider(cur.uid, items, true);
  });
  $('#catLightbox').addEventListener('click', (e) => {
    if (e.target === $('#catLightbox') || e.target === $('.lb-stage')) lbClose();
  });

  wireSwipe($('#sliderStage'), () => stepSlider(1), () => stepSlider(-1));
  wireSwipe($('#catLightbox'), () => lbShow(LB.index + 1), () => lbShow(LB.index - 1));

  // Pause autoplay gently while hovering the stage
  let hoveredPause = false;
  $('#sliderStage').addEventListener('mouseenter', () => {
    if (STATE.autoPlay) {
      hoveredPause = true;
      STATE.autoStart = performance.now();
    }
  });
  $('#sliderStage').addEventListener('mouseleave', () => {
    if (hoveredPause) {
      hoveredPause = false;
      STATE.autoStart = performance.now();
    }
  });
}

function applyUrlParams() {
  try {
    const p = new URLSearchParams(window.location.search);
    const view = p.get('view');
    if (['grid', 'editorial', 'cinema', 'storyboard'].includes(view)) STATE.view = view;
    const srcTab = p.get('source');
    if (['fresh', 'characters', 'logos', 'scenes', 'acts', 'videos', 'flow', 'keyframes', 'all'].includes(srcTab)) STATE.source = srcTab;
    const act = p.get('act');
    if (['1', '2', '3'].includes(act)) STATE.act = act;
    const ep = p.get('ep');
    if (ep && /^\d+$/.test(ep)) STATE.ep = ep;
    const deck = p.get('deck');
    if (deck) STATE.deck = deck;
    const itemSrc = p.get('src');
    if (itemSrc) {
      const idx = getSliderDeck().findIndex((x) => x.uid === itemSrc);
      if (idx >= 0) STATE.sliderIndex = idx;
      else {
        const hit = ALL_ITEMS.find((x) => x.uid === itemSrc);
        if (hit) {
          STATE.deck = 'custom';
          STATE.customDeck = AUTO_LATEST.includes(hit) ? AUTO_LATEST : ALL_ITEMS;
          STATE.sliderIndex = STATE.customDeck.indexOf(hit);
        }
      }
    }
  } catch (e) { /* ignore */ }
}

function renderAll() {
  applyStaticI18n();
  renderKpis();
  renderDeckBar();
  renderSliderRail(getSliderDeck());
  renderSlider(false);
  updateAutoUi();
  renderLatest();
  renderVideos();
  renderSeasonProgress();
  renderToolbar();
  renderCatalog();
}

async function boot() {
  try {
    const fetchJson = async (url, fallback) => {
      const r = await fetch(url, { cache: 'no-cache' });
      if (!r.ok) {
        if (fallback !== undefined) return fallback;
        throw new Error(`${url}: HTTP ${r.status}`);
      }
      return r.json();
    };

    [PROJECT, MEDIA, IMG_MANIFEST] = await Promise.all([
      fetchJson('assets/data/project.json'),
      fetchJson('assets/data/media-manifest.json', { acts: {}, episodes: {}, scenes: {}, latest: [] }),
      fetchJson('assets/js/image-manifest.json', {}),
    ]);

    buildDataset();
    applyUrlParams();
    wireEvents();
    renderAll();
  } catch (err) {
    console.error('[catalog]', err);
    const main = $('#main');
    if (main) {
      main.innerHTML = `<div class="wrap" style="padding:4rem 0;text-align:center;color:var(--ink-soft)">${esc(t('error.load'))}</div>`;
    }
  }
}

boot();
