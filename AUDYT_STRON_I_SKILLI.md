# Audyt stron, zawartości i skillo — 2026-12-10

**Zakres:** cały repo (94 strony HTML), zawartość (obrazy/wideo/audio/dokumentacja),
stan bramek CI i testów, rejestr 36 skillo (S-01…S-36) i 8 workflowów (W-01…W-08)
oraz rekomendacje nowych skillo.

**Metoda (wszystko odtwarzalne):**

| Co sprawdziłem | Narzędzie / komenda |
|---|---|
| Integralność site'u | `python3 tools/check_site.py` (12 checków) |
| Testy | `npm install --no-save jsdom@26 axe-core@4 && node tests/run-all.mjs` |
| Metadane 94 stron | analiza statyczna: `<title>`, `meta description`, `canonical`, `og:`, `lang`, `h1` |
| Graf linków | BFS od `index.html` po `href` (z obsługą prefiksu `/04/` i linków katalogowych) |
| Zależności zewnętrzne | skan `https://…` w HTML/CSS/JS |
| Rejestry | `nav.json` ↔ `PROJECTS.md` ↔ `README.md` ↔ `WORKFLOW_REGISTRY.md` |
| CI | `.github/workflows/{tests,pages}.yml` + ostatnie runy `gh run list` |

Stan gałęzi: `arena/d6c342c5-04` (od `f0dc071`, merge PR #208).

---

## 1. Podsumowanie (TL;DR)

**Jest dobrze:** bramki zielone (12/12 w `check_site`), 18/18 suite'ów testowych
(862 asercje, w tym axe-core 0 naruszeń serious/critical), 243/243 `<img>` ma `alt`,
1406 wewnętrznych linków OK, budżet Pages 745 MB / 1 GiB (73%).

**Główne ryzyka znalezione w audycie:**

1. **8 stron nie ma żadnej ścieżki nawigacji** — da się wejść tylko bezpośrednio URL-em.
   `nav.json` je rejestruje, ale **żadna strona nie renderuje `nav.json`**, więc
   check „sieroty" w `check_site` jest zielony nieświadomie (seed z rejestru zamiast realnych linków).
2. **Metadane niespójne:** 4 strony bez `meta description`, 23 bez `canonical`/`og:`,
   6 bez `h1`, zduplikowany `<title>` (book i book02 — oba „Tom I").
3. **Brak `robots.txt` i root `sitemap.xml`** (istnieje tylko `warsaw-map/miejsce/sitemap.xml`).
4. **README kłamie w jednym miejscu:** deklaruje „no external requests", a 10 stron ładuje
   Google Fonts, mapa ciągnie kafelki ArcGIS/CARTO/OSM, `podglad-galezi.html` sięga po jsdelivr.
5. **Brak `package.json`** — zależności testowe (jsdom, axe-core) instalowane ad-hoc w CI,
   w dwóch jobach w różnych wersjach (jsdom@26 vs jsdom@31); lokalnie bez ręcznej komendy testy nie wstaną.

---

## 2. Inwentarz stron i zawartości

### 2.1 Strony (94 pliki HTML)

| Grupa | Liczba | Uwagi |
|---|---|---|
| `warsaw-map/` | 62 | atlas + 47+ stron miejsc + galeria/admin/produkcja/world |
| root (`index`, `catalog`, `video`, `wallpaper`, `glos`, `plansze`, `podglad-galezi`) | 7 | hub portfolio i galerie |
| `ANIMATION_TEST/` | 6 | testy animacji 2D (01–06) |
| `cinematic/` | 3 | gra + obsada + przesłuchania |
| `book/`, `book02/` (+gra) | 3 | dwie edycje księgi |
| `city-reborn/` | 2 | archiwum + strona Warszawy |
| moduły po 1 stronie (`flow`, `flow-test`, `heroes`, `keyframes`, `library`, `studio`, `story-studio`, `demo`, `anim/demo`, `uwm`, `wallpapers_arcane_oil`) | 11 | |

### 2.2 Zawartość

| Typ | Pliki | Rozmiar |
|---|---|---|
| PNG (masters + plansze) | 476 | 1106 MB |
| WebP (pochodne, to ładują strony) | 1984 | 119 MB |
| JPG | 505 | 156 MB |
| MP4 | 36 | 351 MB |
| Audio (mp3/wav/ogg/…) | 110 | 10 MB |
| JSON (dane/manifesty) | 71 | 3,4 MB |
| Markdown (dokumentacja) | 71 | 0,7 MB |
| JS | 127 | 3,5 MB |

Katalogi dominujące: `assets/` 1,3 GB, `ANIMATION_TEST/` 374 MB, `flow/` 42 MB.
`.git` ~1,5 GB (wg `docs/REPO_WEIGHT.md`), artifact Pages 745 MB / 1 GiB — **73% budżetu**.

### 2.3 Jakość metadanych (audyt 94 stron)

| Miara | Wynik |
|---|---|
| Strony z `<title>` | 94/94 (1 duplikat: book = book02) |
| Strony z `meta description` | 90/94 — brak: `anim/demo`, `cinematic/voice/auditions`, `cinematic/voice/casting`, `video.html` |
| Strony z `lang=` | 94/94 |
| Strony z dokładnie jednym `h1` | 88/94 — brak: `book`, `book02`, `story-studio`, `warsaw-map/{admin,gallery,production}` |
| Strony z `canonical` + `og:` | 71/94 — bez: m.in. `video`, `library`, `studio`, `glos`, `plansze`, `podglad-galezi`, `story-studio`, `book*`, `demo`, `heroes`, `keyframes`, `wallpapers_arcane_oil`, `uwm`, `warsaw-map/{admin,gallery,production,world}` |
| `<img>` z `alt` | 243/243 ✓ |
| Obsługa przełącznika PL/EN | ~10/94 stron (index ma `?lang=pl/en`) |

---

## 3. Znalezione problemy (z dowodami)

### P1 — 8 stron bez ścieżki nawigacji (najważniejszy)

BFS od `index.html` po statycznych `href`: **osiągalnych 86/94**. Niedostępne z żadnej strony:

```
heroes/index.html                 wallpapers_arcane_oil/index.html
keyframes/index.html              demo/index.html
book02/index.html                 book02/game/index.html
cinematic/voice/casting.html      cinematic/voice/auditions/index.html
```

Wszystkie są w `assets/data/nav.json` (kanon modułów), a `check_site.py` seeduje
listę „powiązanych" z `nav.json` → check **sieroty: 0 OK**.
Ale `grep -rn "nav.json"` po stronach i JS **nie daje żadnego trafienia** — registry
czyta wyłącznie `check_site.py`. Efekt: zielona bramka, a użytkownik wchodząc na
`/04/` nie dotrze do hero/keyframes/wallpaperów z poziomu interfejsu
(dopiero z README na GitHubie albo wpisem URL-a).

Dodatkowo 3 strony tworzą „wyspę": `casting ↔ auditions` linkują się nawzajem,
a `demo/index.html` linkuje `heroes`, `keyframes`, `book02` — ale `demo` sam jest
nieosiągalny, więc cała wyspa jest odcięta.

### P2 — metadane

- 4 strony bez `meta description` (patrz 2.3).
- 23 bez `canonical` i `og:title` — w tym kluczowe strony galerii (`video`, `glos`, `plansze`, `podglad-galezi`, `library`, `studio`).
- Zduplikowany `<title>`: `book/` i `book02/` oba „WARSZAWA MAPA — Interaktywna Księga Ilustrowana · Tom I" (nav.json rozróżnia: „Tom I" vs „ed. 2", HTML — nie).
- 6 stron bez `h1`.

### P3 — SEO podstawowe nie istnieje na poziomie root

- Brak `robots.txt`.
- Brak `sitemap.xml` dla 94 stron — jest tylko `warsaw-map/miejsce/sitemap.xml` (47 miejsc).
- Brak `hreflang` mimo dwujęzycznego `?lang=`.

### P4 — deklaracje README vs rzeczywistość

README: *„The site is fully static — no build step, no framework, no external requests."*

Fakty:
- **Google Fonts** (`fonts.googleapis.com` / `fonts.gstatic.com`) na 10 stronach: `book`, `book02` (×2), `city-reborn` (×2), `demo`, `flow`, `heroes`, `keyframes`, `studio`.
- **Kafelki mapy** w `warsaw-map/js/map.js`: ArcGIS, CARTO, OSM (z fallbackami — OK technicznie, ale to zewnętrzne zależności).
- **cdn.jsdelivr.net**: `podglad-galezi.html` (podglądy PR) i transkoder KTX2 w PixiJS (`book`).

Nie jest to awaria (mapa ma fallbacki, `cinematic` ma test offline), ale deklaracja
w README jest nieprawdziwa i**żadna bramka tego nie pilnuje** — nowa zależność
zewnętrzna może wejść bez śladu.

### P5 — zależności testowe nie są spięte

- Brak `package.json` w repo → brak `npm ci`, brak pinów, brak `npm audit`.
- CI instaluje ad-hoc: `jsdom@26` (job `dom`) i `jsdom@31 axe-core@4` (job a11y) — **dwie różne wersje jsdom w jednym workflowie**.
- Lokalnie: bez znajomości dwóch komend `npm install --no-save …` testy nie wstaną
  (dokładnie to przytrafiło się przy tym audycie: 14/18 suite'ów padło z `ERR_MODULE_NOT_FOUND`).

### P6 — a11y tylko w jednym miejscu

`tests/cinematic-axe.mjs` skanuje 6 stanów gry i stron obsady — świetnie, ale
**pozostałe ~88 stron nie ma żadnego skanu** (index, catalog, warsaw-map, flow, book, glos…).

### P7 — obserwacje CI / wagi

- Ostatni push na `main` (run `48374821000`): wszystkie kroki build OK, **padł krok
  „Deploy to GitHub Pages"**; godzinę później ręczny `workflow_dispatch` zielony.
  Warto sprawdzić, czy to jednorazowy kaprys Pages, czy problem z artefaktem.
- Budżet Pages 73% — przy obecnym tempie serii (W-01…W-08) sufit 1 GiB osiągalny
  w kilku sprintach. `ANIMATION_TEST/` (374 MB) i `flow/` (42 MB) to główni winowajcy.
- 4 wpisy `nav.json` mają status `legacy` (`keyframes`, `story-studio`, `book02`, `demo`) —
  „kandydat do scalenia", ale plan scalenia nie jest spięty z żadną bramką ani terminem.
  Nietrzy z nich to jednocześnie strony z problemu P1.

---

## 4. Co już mamy (stan posiadania)

### 4.1 Workflowy — `WORKFLOW_REGISTRY.md` §A (8 szt.)

| ID | Workflow | Status |
|---|---|---|
| W-01 | Generowanie i publikacja grafik WARSAW FIVE | aktywny |
| W-02 | Testy animacji 2D/2.5D + odtwarzacz | aktywny |
| W-03 | Wallpapery Arcane/Fortiche (70 kompozycji / 140 obrazów) | aktywny |
| W-04 | Ujęcia ze scenariusza | aktywny |
| W-05 | Gra FIVE VOICES — produkcja i publikacja | aktywny |
| W-06 | ARCANE OIL — zablokowany styl domu (+`style_lock --audit`) | aktywny |
| W-07 | Keyframe → Full HD (1376×768 → 1920×1080, QC palety) | aktywny |
| W-08 | CITY REBORN — rekonstrukcja z fotografii archiwalnej | aktywny |

### 4.2 Skille — `WORKFLOW_REGISTRY.md` §C (36 szt., S-01…S-36)

| Kategoria | Skille | Zakres |
|---|---|---|
| Build i publikacja | S-01…S-08 (8) | jeden build, integralność, kanon kadrów, manifesty, artefakt Pages, allow-lista, scenariusz |
| Grafika | S-09…S-13 (5) | normalizacja kadrów, WebP, plansze casting/logo, logo RGBA |
| Katalogi modułów | S-14…S-18 (5) | FLOW manifest/strona, indeksy studio, CITY REBORN publish |
| Wideo i audio | S-19…S-22 (4) | film z kadrów (Ken Burns), smoke test, SFX proceduralne, audyt PDF |
| QC | S-23…S-28 (6) | kompletność assetów, pomiar requestów, batch keyframes, pre-flight pary pod Flow, kontrola WARSAW MAP, indeks mediów |
| Styl / produkty / voice | S-29…S-36 (8) | lock stylu, keyframe Full HD, kompletność webp, plansze informacyjne, galeria plansz, dane galerii, Voice Lab, silnik głosu DSP |

**Plus poza rejestrem:** `universal-website-modifier/` (konfigurator → prompt dla agenta),
`PROMPTY.md` (rejestr promptów), `STYLE_ARCANE_OIL.md` (lock stylu), `tools/voice-cast.mjs`
(casting pipeline).

### 4.3 Testy i bramki (to, co realnie chroni jakość)

- **18 suite'ów / 862 asercje** — zielone lokalnie po instalacji `jsdom@26 axe-core@4`
  (w tym `site-assets`, `warsaw-map-*`, `gallery`, `flow`, `studio`, `uwm`, `city-reborn`, `e2e`).
- **`check_site.py` — 12 checków:** allow-lista, manifesty, podpisy, linki (1406), shots,
  heroes, budżet, sieroty, styl domu, kadry webp, galeria, voice lab.
- **CI `pages.yml` — 16+ kroków build/check przed deployem** (`--check` w stylu:
  galeria, strony miast, media, place pages, voice presets, voice lab, idempotencja…).
- **axe-core** na 6 stanach gry/obsady — 0 naruszeń serious/critical.
- Kultura rejestrowania: „nowy skrypt w `tools/` bez wpisu w tabeli jest nieskończony".

---

## 5. Proponowane nowe skille (S-37…S-44)

Kolejność = priorytet. Każdy skil w konwencji repo: jeden plik w `tools/`,
wpis w `WORKFLOW_REGISTRY.md` §C, tryb `--check` podpięty pod CI.

| ID | Skill | Co robi | Co wykryłby już teraz | Priorytet |
|---|---|---|---|---|
| **S-37** | **Prawdziwy graf linków** | BFS od `index.html` po statycznych `href` **i** linkach budowanych w JS (wzór: mój audyt); `--strict` przestaje traktować `nav.json` jako link — registry musi być albo renderowany na stronie, albo nie liczyć się jako nawigacja | **8 stron bez ścieżki** (P1); regresje: nowa strona dodana „byle gdzie" | **P0** |
| **S-38** | **Bramka metadanych** | na każdej stronie: unikalny `<title>`, `description` ≥ 80 znaków, `canonical`, `og:title`, dokładnie jedno `h1`, `lang`; raport + `--check` w CI | 4 bez description, 23 bez canonical/og, duplikat title book/book02, 6 bez h1 (P2) | **P0** |
| **S-39** | **sitemap.xml + robots.txt** | generator z `nav.json` + stron miejsc (+`hreflang` dla `?lang=`), `--check` w CI | brak root sitemap/robots (P3) | P1 |
| **S-40** | **Sync rejestrów** | spójność `README` live-table ↔ `PROJECTS.md` ↔ `nav.json` (href, tytuł, status) + alert na `legacy` bez planu | 3 rejestry żyją osobno, 4 × `legacy` bez terminu (P7) | P1 |
| **S-41** | **axe na top-strony** | rozszerzenie wzorca `tests/cinematic-axe.mjs` na index, catalog, warsaw-map, flow, book, glos, library | ~88 stron bez skanu a11y (P6) | P1 |
| **S-42** | **Audyt zależności zewnętrznych** | inwentarz originów per strona (fonts/tiles/CDN), flaga vs deklaracja „no external requests", opcjonalny HEAD (`--online`, wzór: `check_city_reborn --online`) | Google Fonts na 10 stronach + kafelki + jsdelivr, README w błędzie (P4) | P1 |
| **S-43** | **Budżet per strona** | rozwinięcie S-24 (`measure_pages_requests`): bajty + requesty na stronę, próg w CI, ranking top-grosser | 73% budżetu 1 GiB, brak wglądu która strona ile zjada (P7) | P2 |
| **S-44** | **Regresja wizualna** | Playwright: zrzuty kluczowych stron vs baseline PNG w repo, diff w PR (opcjonalnie, najcięższy) | brak pokrycia zmian layoutu/CSS | P2 |

**Nie-skil, ale warunek wstępny (higiena):** `package.json` z pinami `jsdom` i `axe-core`
(+ drop wersji w CI do jednej) — bez tego S-37…S-44 trudno rozwijać i testować lokalnie.

### Szybkie poprawki bez nowych skillo (z tego audytu, ~1 godzina)

1. `meta description` na 4 strony (P2).
2. Rozróżnić `<title>` book vs book02 („Tom I" / „ed. 2").
3. `canonical` + `og:` na 23 strony (może zrobić S-38 od razu jako fixer).
4. Dodać brakujące `h1` (6 stron).
5. Podlinkować 8 odciętych stron — np. stopka „Więcej" lub sekcja w `index.html` (albo zdecydować: renderować nawigację z `nav.json` — wtedy P1 znika systemowo).
6. Poprawić zdanie w README o „no external requests" (albo vendorować fonty — wtedy zdanie stanie się prawdą).

### Proponowana kolejność wdrożenia

| Tydzień | Co | Dlaczego |
|---|---|---|
| 1 | `package.json` + **S-38** (z fixerem) + **S-37** + podlinkowanie 8 stron | zamyka wszystkie „czerwone" znaleziska audytu |
| 2 | **S-39** (sitemap/robots) + **S-40** (sync rejestrów) + **S-41** (axe) | domyka SEO i a11y |
| 3+ | **S-42**, potem **S-43**; **S-44** opcjonalnie | długofalowa ochrona |

---

## 6. Jak odtworzyć tę analizę

```bash
python3 tools/check_site.py                        # bramka integralności
npm install --no-save jsdom@26 axe-core@4          # (do momentu powstania package.json)
node tests/run-all.mjs                             # 18 suite'ów / 862 asercje

# graf linków: BFS od index.html po href (prefiks /04/ + linki katalogowe)
# — wynik na 2026-12-10: 86/94 osiągalnych, 8 odciętych (patrz P1)

# metadane: <title>, meta description, canonical, og:, lang, h1 na 94 stronach
# zewnętrzne originy: grep -rhoE 'https?://[a-zA-Z0-9.-]+' --include='*.html' --include='*.js'
```

Rejestr skillo, do którego dopisujemy nowe pozycje:
[`WORKFLOW_REGISTRY.md`](WORKFLOW_REGISTRY.md) §C (i §A dla workflowów, §B dla dziennika serii).

---

## 7. Status wdrożenia (aktualizacja 2026-12-10, gałąź `arena/d6c342c5-04`)

### Zrobione (P0 — pełne)

| Element | Szczegóły |
|---|---|
| **S-37 `tools/check_link_graph.py`** | BFS od `index.html` po `href` (prefiks `/04/`, linki katalogowe); strona poza grafem = błąd kodu 1. Zarejestrowany w §C, kroki CI w `tests.yml` (job python) i `pages.yml` |
| **S-38 `tools/check_meta.py`** | tytuł unikalny ≥ 10, description 40–300, `lang`, dokładnie jedno `h1`, `canonical` dokładnie pod bazą, `og:title`; `--fix` dopisuje canonical/og:* (idempotentny). Zarejestrowany w §C, kroki CI jak wyżej |
| Odcięte strony (P1 audytu) | 7 linków w stopce `index.html` → **94/94 osiągalnych** (heroes, keyframes, wallpapers_arcane_oil, book02 ×2, demo, casting; auditions osiągalne przez casting) |
| Metadane (P2 audytu) | 4 × `meta description`, 6 × sr-only `h1`, tytuł `book02` → „Tom I (ed. 2)"; `--fix` dopisał canonical/og na 26 stron → **S-38: 94/94, 0 błędów** |
| Zależności testowe | **Korekta rekomendacji:** `.gitignore` świadomie wyklucza `package.json` („test tooling is installed locally, never committed") — zamiast package.json: `tests/setup-deps.sh` (piny `jsdom@26.1.0` + `axe-core@4.14.1`) i ujednolicone piny w obu jobach CI (było: jsdom@26 *i* jsdom@31) |

### Walidacja po wdrożeniu

```
python3 tools/check_meta.py       → 94/94, 0 błędów (i --fix idempotentny)
python3 tools/check_link_graph.py → 94/94 osiągalnych
python3 tools/check_site.py       → 12/12 OK, linki 1413 (było 1406)
node tests/run-all.mjs            → 18/18 suite'ów, 862 asercje
suite'y spoza run-all (e2e, gallery, warsaw-map ×3, flow) → wszystkie zielone
YAML workflows → poprawny (4 joby / 22 kroki deploy)
```

### Zrobione (P1 — pełne, ten sam dzień)

| Element | Szczegóły |
|---|---|
| **S-39 `tools/build_sitemap.py`** | root `sitemap.xml` (93 URL-e: wszystkie strony poza panelem admin, konwencja adresów jak `canonical` S-38) + `robots.txt` z linkiem do sitemapu; `--check` w tests.yml, build + `--check` w pages.yml |
| **S-40 `tools/check_registries.py`** | nav.json ↔ PROJECTS.md ↔ README.md: href-y na istniejące pliki, pliki marek zarejestrowane w nav.json, unikalność id/href, `baseUrl`; 4 × `legacy` jako ostrzeżenie (nie blokuje). Wynik: 0 rozjazdów |
| **S-41 `tests/site-axe.mjs`** | axe-core (WCAG 2.1 A/AA) na **18 top-stronach**, automatycznie w `run-all` (rodzina `site-*`), z kontrolą negatywną. **Wyłapał realne naruszenia** `aria-prohibited-attr` (serious) na 4 stronach: `#seasonProgress` (catalog), `#legend`/`.kpi`/`.timeline` (warsaw-map), `#segments` (keyframes) — wszystkie z `aria-label` na gołym `<div>`; naprawione przez `role="group"` |
| **S-42 `tools/check_external_deps.py`** | inwentarz 27 originów z klasyfikacją (load/js/link/data/text) + allow-lista `tools/external-origins.txt` z komentarzami „po co"; nowy host bez wpisu = błąd CI. Tryb `--online` (HEAD, warning-only) do użycia w sieci bez restrykcji (Actions) |
| **README** | zdanie „no external requests" zastąpione prawdziwym opisem (Google Fonts, kafelki z fallbackami, jsdelivr) + wskazówką na S-42 |

### Walidacja po P1

```
S-39 --check        → sitemap.xml (93) + robots.txt aktualne, idempotentne
S-40                → 0 rozjazdów, 4 ostrzeżenia legacy
S-41 site-axe       → 18/18 stron bez naruszeń + kontrola negatywna
S-42                → 27/27 originów na allow-liście
S-37 / S-38 / check_site / build_* --check → zielone (jak wyżej)
run-all             → 19 kroków (teraz z site-axe), wszystkie zielone
```

### Zrobione (P2 — pełne, ten sam dzień)

| Element | Szczegóły |
|---|---|
| **S-43 `tools/check_page_budget.py`** | statyczna inwentaryzacja referencji 94 stron (HTML+CSS+svg; `<script>` wycięty, bo to szablony), media osobno (na żądanie, nie w sumie); `--check`: suma ≤ 16 MiB i 0 brakujących plików. Baseline: suma 81,46 MB, media 379,50 MB (flow 245 MB), max hero 11,77 MB, mediana 0,20 MB, 0 braków. Krok `S-43` w tests.yml (job quality) |
| **S-44 `tools/visual_baseline.mjs`** | `capture` = zrzuty 10 stron (Chromium z @sparticuz, JS wyłączony, bez sieci zewnętrznej, 1440×900) + `compare` = pixelmatch, limit 0,10 % pikseli/stronę. Walidacja: self-compare 0,0000 %, sztuczna regresja `--amber` → exit 1 + diff PNG, main↔gałąź 0 %. Nowy job `visual` w tests.yml: worktree `origin/main` → `capture` obu drzew → `compare` → artefakt `visual-diff` przy failure |
| Zależności testowe | `tests/setup-deps.sh` rozszerzony o `puppeteer-core@24`, `@sparticuz/chromium@141`, `pixelmatch@7`, `pngjs@7` (piny lustrzane w jobie `visual`) |

### Walidacja po P2

```
S-43 --check          → exit 0 (suma 81,46 MB ≤ 16 MiB, 0 braków)
S-44 self-compare     → 10/10 stron 0,0000 %
S-44 regresja CSS     → exit 1 + diff PNG (wykrywa poprawnie)
S-44 main vs gałąź    → 0 różnic (symulacja CI, worktree origin/main)
gates (S-37…S-42)     → zielone jak wyżej
run-all               → 19/19, 902 asercje
spoza run-all         → e2e 153, gallery, flow 38, warsaw-map ×5 — zielone
YAML tests.yml        → poprawny (5 jobów)
```

### Zostało do zrobienia

- **Decyzje użytkownika:** 4 × `legacy` w nav.json (keyframes, story-studio, book02, demo) — scalić albo zdjąć status; `noindex` na `warsaw-map/admin.html`; duplikat linku stopki `flow/`.
