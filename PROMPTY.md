# WARSAW FIVE — Rejestr ważnych promptów (`PROMPTY.md`)

Jedno miejsce na **wszystkie ważne prompty projektu**: gotowe komendy do czatu dla kolejnych testów animacji, warianty pokazowe i poprawkowe, wskazówki do promptów ilustracyjnych oraz wykryte pułapki promptowe.  
Wersja online: https://adrianmikigo-cloud.github.io/04/PROMPTY.md

> **Stała zasada (od 2026-12-06):** każdy nowy, istotny prompt albo trwała korekta użytkownika (zmiana trybu pracy, formatu, dźwięku, publikacji, stylu postaci) jest dopisywana do tego pliku przed zamknięciem PR — z datą i numerem PR. Szczegóły produkcyjne: [`ANIMATION_WORKFLOW.md`](ANIMATION_WORKFLOW.md) (animacje) oraz [`WORKFLOW.md`](WORKFLOW.md) (grafiki, casting, paczki).

---

## Spis treści

- **A. Prompty czatowe — animacje wideo (`ANIMATION_WORKFLOW.md`)**
  - [A1. Uniwersalny pełny prompt fabularny 2.5D (jak Testy 01, 03, 04)](#a1)
  - [A2. Pokaz wizualny bez fabuły — same zoomy i przejścia (jak Test 05)](#a2)
  - [A3. Autonomiczny wybór najlepszej sekwencji — wersja krótka](#a3)
  - [A4. Konkretna lokacja / klaster (dachy Pragi, warsztat Kuby, wnętrza „czwórki”)](#a4)
  - [A5. Konkretne sceny / pliki wejściowe (pełna kontrola ujęć)](#a5)
  - [A6. Hybryda: pokaz przejść z głębią 2.5D (Test 05 + Test 04)](#a6)
  - [A7. Warunkowe AI Image-to-Video (tylko gdy narzędzie jest realnie dostępne)](#a7)
  - [A8. Poprawka istniejącego testu (bez ruszania oryginałów)](#a8)
  - [A9. Sama publikacja gotowego testu na GitHub Pages](#a9)
- **B. Prompty graficzne i casting (`WORKFLOW.md`)**
  - [B1. Indeks szablonów ilustracji (`WORKFLOW.md` §5 A–D)](#b1)
  - [B2. Final Lock postaci — „Tusz 3D” (Ink-3D) i Biblia Zosi](#b2)
  - [B3. Kluczowe pułapki promptowe wykryte w QC (nie powtarzać błędów)](#b3)
  - [B4. Overlay logo na gotowym wideo / logo sting](#b4)
  - [B5. Google Flow / Veo — „Frames to Video” (prompt przejścia + zasady)](#b5)
- [C. Briefy historyczne użytkownika (źródła promptów)](#c)
- [D. Dziennik zmian rejestru](#d)

---

<a id="a"></a>

## A. Prompty czatowe — animacje wideo (`ANIMATION_WORKFLOW.md`)

W polach `<...>` podstaw własne wartości (np. `06` zamiast `<NN>`). Jeśli nie podasz numeru, agent przyjmie kolejny wolny numer testu po sprawdzeniu `ANIMATION_TEST/` i `origin/main`.

<a id="a1"></a>

### A1. Uniwersalny pełny prompt fabularny 2.5D (jak Testy 01, 03, 04)

Najpełniejszy wariant z separacją warstw, paralaksą, pose-safe puppetami, FX środowiska i pełnym audytem wykonawczym.

```text
Wg ANIMATION_WORKFLOW.md i WORKFLOW.md §8a: wykonaj i opublikuj Test <NN> — <scena / odcinek / klaster lokacji>, 28 s (672 kl. @ 24 fps), wieloplanowa animacja 2.5D wyłącznie z istniejących plansz (0 nowych ilustracji AI, oryginały assets/** read-only, jawne ujawnienia rozbieżności źródeł zamiast retuszu), kamera multiplane + pose-safe puppet/rekwizyty + FX środowiska + przejścia motywowane światłem + autorska muzyka i foley proceduralne (−15 LUFS, TP ≤ −1,5 dBTP), obowiązkowe klatki QA przed pełnym renderem 1080p24 H.264 High BT.709 (SPS VUI + kontener) + AAC 256k bez znaku wodnego (+ wersja niema), pełna weryfikacja wykonawcza FFmpeg null-decode / OpenCV 672 kl. / SPS VUI trace_headers / MAE < 3/255 vs PNG / ebur128 na finalnym AAC / SHA-256 + verification.json + PROVENANCE, raport PL (8 pkt) i polskie uzasadnienie wyboru, odtwarzacz PL/EN z rozdziałami, aktualizacja hubu i playbooka oraz dopisanie ważnych promptów do PROMPTY.md, publikacja MP4 + postera o identycznym stemie w assets/media/acts/act-<A>/ (slot bez kolizji z grafikami, np. sXX-90 lub act<A>-anim<NN>-<slug>) + python3 tools/build_media.py, paczka PR < 115 MB, scalenie z origin/main, walidacja check_assets + E2E + linki, PR → merge → czekaj na success workflow Pages → zweryfikuj przez fetch_page odtwarzacz, raport i kartę FILM w katalogu i podaj linki.
```

<a id="a2"></a>

### A2. Pokaz wizualny bez fabuły — same zoomy i przejścia (jak Test 05)

Tryb z briefu *„same efekty zoom i przejścia, wybierz ciekawe zdjęcia, żeby był dobry efekt wizualny, fabuła nieważna”*. Zero puppetów i cząsteczek — porusza się wyłącznie kamera (`smootherstep`) i geometria 9 przejść w siatce muzycznej.

```text
Wg ANIMATION_WORKFLOW.md i WORKFLOW.md §8a: wykonaj i opublikuj Test <NN> — przekrojowy pokaz wizualny 28 s (672 kl. @ 24 fps) bez fabuły, w tym samym stylu co Test 05 „Warszawa w świetle”: wybierz 10 najciekawszych plastycznie plansz 1600×672, które NIE były użyte w żadnym wcześniejszym teście (sprawdź selected_shots.json / used_masters), pod siłę kompozycji, światła i koloru. Same płynne ruchy kamery smootherstep (najazdy, cofnięcia, dryfy) i 9 zróżnicowanych przejść po 16 klatek (m.in. zoom-through z radial blur, luma-wipe, anchor_glide match-zoom na wspólnym elemencie, whip-pan z automatycznym overscanem, counter-zoom, zasłona mgły, match na horyzoncie) — bez puppetów, bez retuszu oryginałów (read-only assets/**), 0 nowych ilustracji AI. Autorska muzyka i foley przejść w tempie zsynchronizowanym z siatką klatek (np. 90 lub 96 BPM), −15 LUFS, TP ≤ −1,5 dBTP. Obowiązkowo: 19 klatek QA przed renderem, 1080p24 H.264 High BT.709 (SPS VUI trace_headers + kontener, CRF dobrany tak, by paczka PR < 115 MB) + AAC 256k bez znaku wodnego + wersja niema, pełna weryfikacja FFmpeg/OpenCV 672 kl./MAE < 3/255 na 10 PNG/kontrola czarnych brzegów we wszystkich klatkach przejść/ebur128 na finalnym AAC/SHA-256 + verification.json + PROVENANCE, raport PL (8 pkt) i uzasadnienie wyboru, odtwarzacz PL/EN z 19 rozdziałami, aktualizacja hubu i playbooka oraz PROMPTY.md, publikacja MP4 + postera o identycznym stemie w assets/media/acts/act-<A>/ + python3 tools/build_media.py, scalenie z origin/main, check_assets + E2E + linki, PR → merge → czekaj na success Pages → zweryfikuj przez fetch_page odtwarzacz i katalog i podaj linki.
```

<a id="a3"></a>

### A3. Autonomiczny wybór najlepszej sekwencji — wersja krótka

```text
Wg ANIMATION_WORKFLOW.md: Test <NN> — wybierz najlepszy spójny ciąg 20–30 s z istniejących plansz (0 powtórzeń z wcześniejszych testów), zanimuj 2.5D, wykonaj klatki QA i pełny QC (FFmpeg/OpenCV/SPS VUI/MAE/ebur128/SHA-256), zaktualizuj PROMPTY.md, opublikuj na Pages + katalog i podaj zweryfikowane linki.
```

<a id="a4"></a>

### A4. Konkretna lokacja / klaster (dachy Pragi, warsztat Kuby, wnętrza „czwórki”)

Rekomendowane, jeszcze niewykorzystane klastry:
- **Dachy Pragi / zmierzch → noc → świt** (`LOC-03`, odc. 4 / 12 — ujęcia nieużywane w Testach 01–05),
- **Warsztat Kuby i kuchnia** (`location-kuba-workshop-praga-night`, `act1-ep02-ledger-drawer`, `scene-14-the-old-photograph`, `scene-13-the-kitchen-table`),
- **Wnętrza nocnej „czwórki” z 1948 r.** — 7 nowych plansz z PR #24 (`a01-e01-s01-06, -08, -09, -11, -13, -14, -15`).

```text
Wg ANIMATION_WORKFLOW.md: Test <NN> — <nazwa klastra i odcinki>, 28 s, wieloplanowa animacja 2.5D z istniejących plansz (0 AI, read-only assets/**, spójne kostiumy wg Final Lock Ink-3D z WORKFLOW.md), autorska muzyka + foley (−15 LUFS, TP ≤ −1,5 dBTP), klatki QA przed renderem, pełny QC z verification.json + PROVENANCE, odtwarzacz PL/EN z rozdziałami, dopisanie promptu do PROMPTY.md, publikacja MP4 + postera w katalogu wg WORKFLOW.md §8a, PR → merge → Pages success i zweryfikowane linki.
```

<a id="a5"></a>

### A5. Konkretne sceny / pliki wejściowe (pełna kontrola ujęć)

```text
Wg ANIMATION_WORKFLOW.md: Test <NN> — użyj dokładnie tego ciągu istniejących plansz: <plik 1 → plik 2 → plik 3 → ...>, 28 s @ 24 fps, spójne kostiumy i światło (bez retuszu oryginałów; rozbieżności ujawnij w raporcie), kamera multiplane + pose-safe puppet + przejścia motywowane światłem + autorska muzyka i foley (−15 LUFS, TP ≤ −1,5 dBTP), klatki QA przed renderem, pełny QC, odtwarzacz PL/EN, aktualizacja PROMPTY.md, katalog wg WORKFLOW.md §8a, paczka < 115 MB, PR → merge → Pages i zweryfikowane linki.
```

<a id="a6"></a>

### A6. Hybryda: pokaz przejść z głębią 2.5D (Test 05 + Test 04)

Łączy choreografię 9 przejść i match-zoomy z Testu 05 z paralaksą warstwową z Testu 04 (zalecane 6–8 plansz zamiast 10, żeby utrzymać budżet PR < 115 MB).

```text
Wg ANIMATION_WORKFLOW.md: Test <NN> — pokaz wizualny 28 s bez wymuszania fabuły, łączący 9 przejść i match-zoomy z Testu 05 (zoom-through, luma-wipe, anchor_glide match-zoom, whip-pan z overscanem) z delikatną separacją warstw 2.5D i pose-safe puppetami z Testu 04. Wybierz 6–8 świeżych plansz 1600×672 nieużywanych w Testach 01–05, 0 AI, read-only assets/**, muzyka 90–96 BPM zsynchronizowana z przejściami (−15 LUFS, TP ≤ −1,5 dBTP), klatki QA przed renderem, pełny QC (spoczynek warstw MAE = 0/255, brak czarnych brzegów w przejściach, SPS VUI 1/1/1, MAE koloru < 3/255), CRF dobrany do paczki < 115 MB, aktualizacja PROMPTY.md, katalog wg §8a, PR → merge → Pages i zweryfikowane linki.
```

<a id="a7"></a>

### A7. Warunkowe AI Image-to-Video (tylko gdy narzędzie jest realnie dostępne)

```text
Wg ANIMATION_WORKFLOW.md: Test <NN> — <lokacja / ciąg>, 25–28 s; AI Image-to-Video użyj WYŁĄCZNIE jeśli realne narzędzie/API jest dostępne w środowisku i tylko na ujęciach bez twarzy / z dalekimi sylwetkami oraz tylko wtedy, gdy nie deformuje stylu ani anatomii (zachowaj oryginały read-only i zapisz prompt + seed + model w PROVENANCE). Jeśli I2V nie jest dostępne lub psuje kadr — wykonaj deterministyczną animację 2.5D jak w A1/A2 bez wydawania kodu zamiast filmu; pełny QC, PROMPTY.md, katalog i Pages.
```

<a id="a8"></a>

### A8. Poprawka istniejącego testu (bez ruszenia oryginałów)

```text
Wg ANIMATION_WORKFLOW.md: popraw Test <NN-istniejący> — <co zmienić: timing / krzywa kamery / konkretne przejście / miks dźwięku / kadr / karta końcowa>, prerenderuj, uruchom ponownie package_deliverables.py (odśwież SHA-256, verification.json i PROVENANCE; jeśli zmienił się MP4 w katalogu, podmień kopię i poster o tym samym stemie + build_media.py), zaktualizuj raport i PROMPTY.md (jeśli powstał nowy wzorzec promptu), PR → merge → Pages i zweryfikowane linki.
```

<a id="a9"></a>

### A9. Sama publikacja gotowego testu na GitHub Pages

```text
Opublikuj gotowy Test <NN>: zsynchronizuj gałąź z origin/main, uruchom node tools/check_assets.mjs + E2E + kontrolę linków i budżetu paczki (< 115 MB), upewnij się, że kopia MP4 + postera i media-manifest.json w katalogu są aktualne (WORKFLOW.md §8a) oraz że ważne prompty są w PROMPTY.md, następnie commit → push → PR → gh pr merge <nr> --merge → czekaj na success workflow „Deploy static content to Pages” → zweryfikuj przez fetch_page odtwarzacz, MP4/verification.json i katalog i podaj linki.
```

---

<a id="b"></a>

## B. Prompty graficzne i casting (`WORKFLOW.md`)

<a id="b1"></a>

### B1. Indeks szablonów ilustracji (`WORKFLOW.md` §5 A–D)

Kanoniczne szablony promptów obrazowych (język angielski dla generatora obrazów) są utrzymywane w [`WORKFLOW.md` §5](WORKFLOW.md#5-szablony-promptów-gotowe-do-użycia):

| Szablon | Format / wymiar | Gdzie / kiedy używać |
|---|---|---|
| **A. Keyframe / szeroki kadr klimatyczny** | `wide`, `1600×672` (2,39:1) | Nowe klatki kluczowe; stały blok `LIGHTING & COLOR`: petrol-teal `#1E3B3A / #2B3A42` ↔ amber `#E9A03C / #C9932F` |
| **B. Kadr scenowy z bohaterami** | `wide`, `1600×672` | Referencje `full-body`/`portraits` wszystkich widocznych postaci + jasne przypisanie lewo/środek/prawo, gest, wzrok, rekwizyt |
| **C. Full-body postaci drugoplanowej** | `portrait`, `768×1376` (9:16) | Neutralno-pewna poza, obie dłonie widoczne, ciemne tło studyjne slate-teal, `single figure only` |
| **D. Rekwizyt lub pojazd** | `sheet`, `1408×768` | Ciemne tło `#1e252b`, ujęcie 3/4 (hero angle), ciepły key + chłodny rim, bez tekstu i siatek |

Sprawdzenie wymiaru po wygenerowaniu: `python3 tools/fit_frame.py <preset> --check ...` musi zwrócić `OK`.

<a id="b2"></a>

### B2. Final Lock postaci — „Tusz 3D” (Ink-3D) i Biblia Zosi

Od paczki **#19 (PR #30)** jedynym zatwierdzonym stylem piątki jest **„Tusz 3D” (Ink-3D / 2.5D)** z `assets/media/characters/ink3d/`:
- master board: `board-ink3d-01-main-five-final.jpg` (5 portretów + lineup ze skalą wzrostu 151–176 cm),
- dowód ujednolicenia: `board-ink3d-02-before-after-unify.jpg`,
- **Biblia Zosi #01**: `board-ink3d-03-zosia-production-bible.jpg` (pełna sylwetka, front 3/4, profil 90°, tył 3/4, emocje, kostium i paleta HEX).

Opis shadera do promptu obrazowego (bazowy rdzeń stylu Ink-3D):

```text
Official locked Ink-3D ("Tusz 3D") shader for WARSAW FIVE, anchored to Zosia #06 and the attached Final Lock master board: lush sculpted semi-realistic 3D animated volume, tactile knit / denim / fleece / fur micro-textures, warm golden-amber key and rim glow against deep petrol-teal shadows, and delicate thin dark-espresso hand-inked contours (no 2D cross-hatching, no flat cel-shading, no glossy plastic skin). Exact on-model face, age, hair, proportions, costume lock and signature prop from the attached production bible / master portrait. Single clear pose with both hands explicitly placed and anatomically correct. No text, no labels, no watermark.
```

<a id="b3"></a>

### B3. Kluczowe pułapki promptowe wykryte w QC (nie powtarzać błędów)

1. **Nigdy nie pisz alternatywy pozy „A or B”** (np. *„hand holding a stopwatch or resting on her hip”*) — w Rundzie 2 castingu (Mila `#18`, `v04-anime-europa`) wygenerowało to **3 dłonie**. Opisuj **jednoznacznie pozycję lewej i prawej dłoni osobno** (*„left hand holds X at chest height; right arm relaxed along the thigh”*).
2. **Nie używaj `zero brand text` na etykietach/puszkach** — generator potrafi wytłoczyć dosłowne słowo **`ZERO`**. Pisz: `blank unadorned surface, plain embossed pattern, no letters`.
3. **Wnętrza tramwaju „czwórki” (PR #24):** doprecyzuj `empty vintage wooden tram interior, only the named five kids visible, no background passengers, no strangers outside the windows` — 3 z 10 kadrów odrzucono w QC z powodu obcych pasażerów w tle.
4. **Skala wzrostu i rekwizyty obowiązkowe:** Antek zawsze najniższy (okulary), Zosia (musztardowa czapka z ołówkiem, miedziane loki, dżinsy z farbą), Kuba (gogle), Mila (gwizdek/stoper), Nina (spinki i magnetofon kasetowy).
5. **Filtr treści generatora przy emocjach nastolatków:** w PR #30 slot `zosia-expr-resolve` odrzucił filtr treści — przy emocjach spokojnych/stanowczych opisuj neutralnie mimikę i postawę (*„calm determined expression, steady gaze, relaxed shoulders”*), unikając ładowanych słów opisujących napięcie/konflikt.

<a id="b4"></a>

### B4. Overlay logo na gotowym wideo / logo sting

Kontekst z PR #27 i #29 (klip użytkownika `Train_moving_on_bridge_4d0a1deb.mp4` → `a01-e01-s01-16..19`):
- logo: wyłącznie **Styl #02 RGBA** z `assets/media/logos/` (`logo-en-02c-spire-map-transparent` / wariant `02b` kompas),
- 3 warianty statycznego overlayu: **bug** w prawym dolnym rogu, wyśrodkowany **reveal** (fade in/out), **end-card** z fade z czerni,
- wariant animowany (**logo sting**): intro logo (fade/zoom/glow) → klip z bugiem → karta końcowa; **zero klatek AI**, każdy wariant ma stem-poster o tej samej nazwie co MP4.

```text
Wg WORKFLOW.md §8a: nałóż zatwierdzone logo Styl #02 RGBA (assets/media/logos/, wersja EN i/lub PL) na <plik MP4> bez rekompresji psującej kolor (zachowaj BT.709 i AAC; jeśli trzeba przeliczyć wideo, H.264 High BT.709 SPS VUI + kontener). Wariant: <bug w rogu / wyśrodkowany reveal / end-card / pełny logo sting intro→klip→outro>. Zapisz do assets/media/acts/act-<A>/ z unikalnym kodem ujęcia + stem-poster o identycznej nazwie, uruchom python3 tools/build_media.py, dopisz wpis do WORKFLOW.md §9 i (jeśli nowy wariant) PROMPTY.md, PR → merge → Pages.
```

---

<a id="b5"></a>

### B5. Google Flow / Veo — „Frames to Video” (prompt przejścia + zasady)

Tryb: **Frames to Video** (Veo 3.1), 16:9, 8 s. IMAGE 1 = pierwsza klatka, IMAGE 2 = ostatnia klatka.
Prompt opisuje **ruch między klatkami**, a nie wygląd klatek — wygląd narzucają referencje.
Poprawiona wersja briefu użytkownika (*„popraw ten prompt dla Google Flow”*, 2026-12-08):

```text
GOOGLE FLOW · Frames to Video · Veo 3.1 · 16:9 · 8 s

Start frame: IMAGE 1. End frame: IMAGE 2.

One continuous take, a single unbroken camera move from the first frame to the last.

Camera: a slow dolly forward at walking pace, lens height at chest level, 35 mm, a faint handheld drift. The move never stops and never cuts; it decelerates over the final second and settles into IMAGE 2, holding that composition for the last half-second.

Transition: as the camera advances, thin topographic contour lines rise through the ground and the facades like ink through wet paper, catch the light, then dissolve. The dissolve is carried by a soft bloom of light and a brief thickening of fog at the midpoint, so the two places read as one continuous space rather than two shots joined.

Light and grade: natural directional light consistent with both reference frames, deep shadow, warm highlights, cool shadow tones, fine film grain, gentle halation on the brightest windows. Photoreal high-end documentary cinematography.

Physics: people, vehicles and architecture keep their true proportions, scale and weight throughout; only the contour overlay and the fog move unrealistically.

Audio: low city hum, distant traffic, a soft orchestral pad swelling through the dissolve, no narration, no dialogue, no percussion.

The frame stays free of lettering, numbers and signage from first frame to last — only the shapes, materials and light of the two reference images.
```

**Zasady poprawki (dlaczego tak):**
- **Jeden efekt przejścia zamiast menu.** Oryginalny brief wymieniał 8 urządzeń naraz (linie map, kontury, markery, współrzędne, overlaye, dissolve, mgła, particles) — model uśrednia listę i wychodzi „mush”. Wybieramy jedno i trzymamy się go.
- **Zero negacji.** „No text”, „no random scene cuts”, „do not distort” Veo często ignoruje albo odwraca (nazwane → renderowane). Zamieniamy na stwierdzenia pozytywne: *„the frame stays free of lettering”*, *„one continuous take”*.
- **Bez słów przywołujących tekst.** „Coordinates”, „location markers”, „map labels”, „signage” generują napisy i cyfry — a w kadrach obowiązuje zakaz tekstu.
- **Kamera opisana konkretnie** (wysokość, ogniskowa, tempo, jeden ruch), bo „subtle cinematic zoom and depth” daje losowy ruch.
- **Krócej.** ~200 słów zamiast ~600 — długi prompt rozmywa priorytety; wygląd i tak niosą referencje.
- **Dźwięk opisany wprost** — Veo 3 generuje audio, więc warto go zadysponować zamiast zostawiać przypadkowi.

**Zamienniki przejścia (podmień akapit `Transition`):**
- *„A soft bloom of light and a sheet of drifting fog carry the dissolve; the architecture of IMAGE 2 emerges through the light.”* — najbezpieczniejszy, zero nakładek.
- *„The dissolve is matched on a shared vertical — a mast, a pylon, a chimney — which stays fixed while the space around it changes.”* — match-cut na wspólnym elemencie.
- *„Rain sheets across the lens; the drops clear to reveal IMAGE 2.”* — wilgotne, miejskie.

**Gotowy przykład — para `a01-e01-s01-24` → `a01-e01-s01-25`** (scena 01, ten sam wagon, kamera wjeżdża od kłótni do szkicownika). Pre-flight: `python3 tools/flow_precheck.py` → GOTOWA (Δ jasności 9,2, Δ koloru 16,4).

```text
GOOGLE FLOW · Frames to Video · Veo 3.1 · 16:9 · 8 s

Start frame: IMAGE 1. End frame: IMAGE 2.

One continuous take. A slow dolly forward at walking pace, lens at chest height, 35 mm, faint handheld drift. The camera pushes in from the argument among the five passengers, past the shoulder of the boy in the shearling bomber, and settles on the girl in the mustard beanie and the open sketchbook on her knees. The move decelerates over the final second and holds IMAGE 2.

Between the frames: the tram interior tilts gently as it climbs, the window light shifts from warm amber to a colder river blue, and the sketchbook begins to glow — a thin teal light rising off the page. The pencil lifts and draws by itself while the girl's hands stay clear of the paper. A soft bloom of light carries the dissolve so the two compositions read as one space, never as a cut.

Art direction: oil-painted Arcane / Fortiche animation — visible brushstrokes, deep shadows, volumetric light, painterly reflected light, fine film grain. Painterly cinematic animation, not photoreal, not a 3D render.

Physics: the five teenagers keep their exact faces, hairstyles, outfits and proportions throughout. They move only through natural body motion; nobody morphs, duplicates or disappears.

Audio: low tram rumble, rain on glass, a soft orchestral pad swelling as the pencil moves, no narration, no dialogue.

The frame stays free of lettering, numbers and signage — only the shapes, materials and light of the two reference images.
```

Kontrola wyniku: (1) twarze i stroje identyczne w obu klatkach, (2) ołówek rysuje sam, dłonie Zosi nad kartką, (3) zero napisów i cyfr, (4) brak „rozmycia” postaci w połowie przejścia, (5) koniec trzyma kompozycję IMAGE 2 przez ~0,5 s.

**Wariant dla kadrów „Arcane oil”** (np. `a01-e01-s01-24` → `a01-e01-s01-25`): zamień akapit `Light and grade` na *„Oil-painted Arcane / Fortiche animation style, visible brushstrokes, deep shadows, volumetric light, painterly reflected light, fine film grain. Painterly cinematic animation, not photoreal.”* — reszta bez zmian.

---

<a id="c"></a>

## C. Briefy historyczne użytkownika (źródła promptów)

Krótki zapis poleceń, które ukształtowały obecne prompty (pełna dokumentacja techniczna w raportach poszczególnych testów):

| Data | Test / obszar | Sedno briefu użytkownika | Efekt w rejestrze |
|---|---|---|---|
| 2026-12-06 | Testy 01–04 | Autonomiczny wybór spójnych scen z istniejących plansz, animacja 2D/2.5D bez generowania nowych kadrów AI, muzyka + foley, pełny raport po polsku, strona z odtwarzaczem i publikacja na GitHub Pages | **A1, A3, A4, A5** + reguły końcowe w `ANIMATION_WORKFLOW.md` |
| 2026-12-06 | Test 04 → publikacja w katalogu | Każdy gotowy test ma trafiać także jako film z posterem do katalogu (`assets/media/acts/`, manifest) | `WORKFLOW.md` §8a + krok katalogowy we wszystkich promptach A1–A6 |
| 2026-12-06 | **Test 05 — „Warszawa w świetle”** (PR #32) | *„podobne film ale sam efekty zoom i przejscia, wybierz ciekawe zdjecia zeby byl dobry efekt wizualny, fabula nie warzna”* | **A2** (czysty pokaz zoomów i 9 przejść w rytmie 90 BPM) oraz **A6** (hybryda z głębią 2.5D) |
| 2026-12-07 | **Test 06 — „Keyframe Cinema”** | *„zbuduj z key frame ciekawe przejscia z zoom i przejsciem bocznym, generalnie efekt filmowy i wchodzacy tekst z czcionka pisana”* | **A2** (kinematyczny pokaz z istniejących keyframe'ów postaci: Ken Burns zoom-in/out + pany boczne + wchodzący tekst pisany czcionką Kalam; twarde klatki zamiast xfade, który jest niewykonalny na 2 coreach sandboxa) |
| 2026-12-06 | Rejestr promptów (PR #33) | *„zapisuj wszystkie wazne promnty w odzielnym pliku”* | Utworzenie **`PROMPTY.md`** i stała zasada dopisywania każdego ważnego promptu przed zamknięciem PR |

---

<a id="d"></a>

## D. Dziennik zmian rejestru

| Data (UTC) | PR | Zmiana |
|---|---|---|
| 2026-12-06 | [#33](https://github.com/adrianmikigo-cloud/04/pull/33) | Utworzenie `PROMPTY.md`: pełne prompty animacyjne A1–A9 (fabularne 2.5D, pokaz zoomów i przejść bez fabuły, hybryda, warunkowe I2V, poprawki, sam deploy), indeks szablonów ilustracyjnych `WORKFLOW.md` §5, rdzeń shadera Final Lock „Tusz 3D”, 5 pułapek promptowych z QC, warianty overlay logo oraz historia briefów. |

### Publikacja całej zawartości i moduł wideo — 2026-12-06

> „wszystko co jest w galezi umiesc na pages i na strone catalog, strone glowna , wszystkie strony uaktualnic, zrobic oddzielny modul do samego wideo”

Przy kolejnych publikacjach sprawdź zawartość gałęzi, manifesty, katalog, stronę główną, nawigację modułów oraz `video.html`. Nie kopiuj dużych plików wideo bez potrzeby; wersje i kopie oznaczaj jawnie.

### Zmiana nazwy i logo — 2026-12-06

> „strona zmienia nazwe na warsaw map, wstawiaj logo glowne na przezorczu gdzie to mozliwe”

Nazwa strony i projektu to **WARSAW MAP**. Używaj zatwierdzonego przezroczystego logo `assets/media/logos/logo-en-02c-spire-transparent.png`; nie zmieniaj historycznych filmów ani ilustracji z wcześniejszą nazwą.
| 2026-12-08 | [#138](https://github.com/adrianmikigo-cloud/04/pull/138) | **B5** — prompt Google Flow / Veo „Frames to Video” (poprawiona wersja briefu: jeden efekt przejścia, zero negacji, konkretne parametry kamery i dźwięku) + zamienniki przejścia i wariant dla kadrów „Arcane oil”. |

### Mapa z lotu ptaka, bez klucza API — 2026-12-08

> „z google maps z lotu ptaka i przerobic”

Podkład mapy to zdjęcia lotnicze **Esri World Imagery** (Maxar / Earthstar Geographics) — publiczne kafelki bez klucza API, z atrybucją w rogu mapy. Google nie udostępnia kafelków satelitarnych bez klucza ani poza własnym API, więc „Google Maps z lotu ptaka” zastępuje się legalnym źródłem o zbliżonym wyglądzie. Zdjęcia dostają winietę i redukcję nasycenia (przycisk ◐ wyłącza kolor kinowy), a kontury dzielnic — ciemną obwódkę pod złotą linią, żeby były czytelne na zdjęciach. Fallback: `satellite → night → osm → vector`; wektor działa bez sieci i bez klucza. Przełącznik **Satelita / Wektor / Noc** zapamiętuje wybór w `localStorage`.

### Panel administracyjny bez backendu — 2026-12-08

> „rozwijaj dalej ten projekt”

Faza 7 z master specu: `warsaw-map/admin.html` + `js/admin.js`. Edycja 47 miejsc zapisuje się w `localStorage` jako nakładka `warsaw-map.edits.v1` (`{ locations: { id: pola }, order: [id] }`), a atlas stosuje ją przy każdym starcie — działa na GitHub Pages, bez serwera i bez klucza API. Walidacja tym samym `validateLocation` co atlas (złe współrzędne blokują zapis), cofnięcie miejsca, kolejność ▲ ▼, eksport `warsaw-map.edits.v1.json` i import z walidacją. Test: `node tests/warsaw-map-admin.mjs`. Zasada: repo pozostaje źródłem prawdy, a wyeksportowany JSON scalamy ręcznie z `data/locations.json` i sprawdzamy `python3 tools/check_warsaw_map.py`.

### Panel produkcji KEYFRAME / SHOT / ACTION — 2026-12-08

> „dalej”

Faza 3 z master specu: `warsaw-map/production.html`. Trzy zakładki — **KADRY** (112 kadrów z `assets/data/shots.json`, filtry: z miejscem / bez miejsca / bez mastera, wyszukiwarka, badge „wg tytułu” przy dopasowaniu niepewnym), **SCENY** (29 scen z pól `production.scenes` i obrazów `sc-*`) oraz **POSTACIE** (5 bohaterów z `heroes.json`, wyłącznie zatwierdzone portrety `char-0N-*-v03-arcane-painted.png`). Przypisanie kadru do miejsca zapisuje się w nakładce `warsaw-map.edits.v1.shotLocations`, więc eksport JSON z panelu admina zabiera je ze sobą. Przy okazji naprawiono dane: `locations.json` wskazywał stare id postaci (`char-03-hania`, `char-04-marek`, `char-05-bartek`) — zamieniono na aktualną obsadę (`char-03-mila`, `char-04-antek`, `char-05-nina`). Test: `node tests/warsaw-map-production.mjs`.

### Świat gry i księga — 2026-12-08

> „jedz dalej”

Faza 6 z master specu: `warsaw-map/world.html`. **GAME WORLD** to migawka z `cinematic/js/data.js` (FIVE VOICES · Sezon 01): 5 misji i 6 miejsc gry, z których każde ma `map.id` wskazujące na miejsce w atlasie — link `index.html?place=<id>` i badge precyzji (`exact` / `approx` / `fiction`). **BOOK/COMIC** to 42 rozkładówki z `book/js/chapters.js` (`window.BOOK_SPREADS`) z linkami `../book/index.html#s=<index>`. Piątka głównych postaci używa wyłącznie zatwierdzonych portretów `char-0N-*-v03-arcane-painted.png`; Halina (postać drugoplanowa) ma portret z modułu gry. Dane gry są w `warsaw-map/data/world.json` (migawka — przy zmianie `cinematic/js/data.js` trzeba ją odświeżyć), a `check_world` pilnuje, by każde `map.id` istniało w `locations.json`. Test: `node tests/warsaw-map-world.mjs`.

### Lista stron — indeks całego serwisu (S-45) — 2026-12-15

> „Pages 04 lista stron”

Nowa strona `strony.html` (S-45, `tools/build_pages_list.py`): jedna lista wszystkich opublikowanych stron `/04/` — ten sam zbiór co `sitemap.xml` (S-39), poza panelem administracyjnym. Wpisy z linkiem względnym, opisem, ścieżką w repozytorium i adresem publikacji; moduły biorą tytuł i opis z `nav.json`, miejsca atlasu z `locations.json` (56), reszta stron z własnych `<title>` / `meta description`. Grupy: Moduły główne, Warsaw Map · Miejsca, Testy animacji, Narzędzia, Dema, Indeks i panele. Strona działa bez JS (pełna lista jest w HTML), a skrypt dokłada wyszukiwarkę i filtr grup. Link do listy jest w stopce `index.html`, w kreatorach `plansze.html`/`glos.html`, w `nav.json` (moduł `strony`) i w `sitemap.xml`. Bramki: `python3 tests/pages-list.py` (35 asercji) + `python3 tools/build_pages_list.py --check` w CI; krok `pages-list` w `tools/build_all.py`; S-41 skanuje teraz 19 stron (z `strony.html`). Reguła: nowa strona pojawia się na liście po `python3 tools/build_pages_list.py` — nigdy z ręcznej listy.
