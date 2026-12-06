# WARSAW FIVE — Schemat animacji 2D/2.5D i publikacji wideo (`ANIMATION_WORKFLOW.md`)

Powtarzalny przewodnik produkcyjny dla kolejnych testów i wycinków animacji z **istniejących** plansz projektu **WARSAW FIVE**.
Bliźniaczy dokument do [`WORKFLOW.md`](WORKFLOW.md) (paczki grafik): trzyma spójność postaci i lokacji, chroni oryginalne rysunki przed deformacją, wymusza realny render + dekodowanie weryfikacyjne oraz końcową publikację na GitHub Pages.  
**Moduł filmów:** [`video.html`](video.html) — biblioteka wszystkich filmów i wersji alternatywnych, indeksowana podczas publikacji przez `tools/build_media.py`.  
**Rejestr wszystkich ważnych promptów:** [`PROMPTY.md`](PROMPTY.md) — gotowe komendy do czatu (fabularne 2.5D, pokaz zoomów i przejść bez fabuły, hybryda, poprawki, warunkowe I2V, sam deploy) + pułapki promptowe z QC. **Każdy nowy ważny prompt lub trwałą korektę użytkownika dopisuj do `PROMPTY.md` przed zamknięciem PR.**

> **Preferowany tryb pracy (domyślny):** **1 spójna sekwencja 20–30 s z 5–10 istniejących plansz tego samego miejsca/ciągu**, autonomiczny wybór ujęć, deterministyczna animacja 2D/2.5D (kamera multiplane + warstwy + pose-safe puppet + FX środowiska + montaż + dźwięk), obowiązkowe klatki QA przed pełnym renderem i pełne dekodowanie gotowego MP4 przed oddaniem linku. **Nigdy** nie oddajemy samego planu, storyboardu albo niewykonanego kodu zamiast filmu.

> **OBOWIĄZKOWA REGUŁA KOŃCOWA (zawsze na końcu każdego testu animacji):**
> 1. **Wyrenderuj i zweryfikuj wideo** — finalny MP4 (1920×1080, 24 fps, H.264 + AAC, bez znaku wodnego) musi istnieć, przejść pełne dekodowanie FFmpeg (`-f null -`, exit 0) i OpenCV (`N/N` klatek), mieć pomierzony dźwięk (`ebur128`) oraz zapisane `verification.json` i `PROVENANCE` (kopie użytych masterów z identycznym SHA-256).
> 2. **Załaduj animację na stronę** — dodaj stronę odtwarzacza PL/EN w folderze testu (dla Testu 02+: `ANIMATION_TEST/<NN>-<slug>/index.html`, z rozdziałami ujęć, storyboardem i linkami do raportu), dopisz test do hubu `ANIMATION_TEST/README.md` / `ANIMATION_TEST/index.html` (i ewentualnie przycisk w `#teasers` lub `#development` na `index.html`), zaktualizuj dziennik testów w sekcji 9 tego pliku **oraz dopisz nowe ważne prompty / korekty briefu do [`PROMPTY.md`](PROMPTY.md)**. Upewnij się, że śledzona paczka Git mieści się **poniżej ~115 MB** (ciężkie bufory `layers/`, `previews/`, `audio/*.wav` wyklucz przez `.gitignore`).
> 3. **Zawsze opublikuj na GitHub Pages** — zsynchronizuj gałąź z `origin/main` (`git merge origin/main`), przejdź walidację (`node tools/check_assets.mjs`, testy E2E jeśli dostępne, sprawdzenie wszystkich linków względnych), zrób **commit** na aktywną gałąź, **push**, otwórz **PR do `main`**, wykonaj **merge** (`gh pr merge <nr> --merge`), poczekaj aż workflow **`Deploy static content to Pages`** zakończy się statusem **`success`** (`gh run watch <run-id> --exit-status`), zweryfikuj żywy URL (`fetch_page`) i zwróć użytkownikowi linki:
>    - Odtwarzacz testu: `https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/` (lub `.../ANIMATION_TEST/<NN>-<slug>/`)
>    - Bezpośredni MP4: `https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/<ścieżka-do-mp4>`
>    - Portfolio: `https://adrianmikigo-cloud.github.io/04/`
>    - Katalog z filmem (jeśli MP4 trafił do `assets/media/acts/`): `https://adrianmikigo-cloud.github.io/04/catalog.html`

---

## 0. Gotowe komendy do czatu (szybkie wywołanie)

Poniżej skróty do szybkiego wklejenia; **pełne, rozbudowane wersje promptów (A1–A9) wraz z indeksem szablonów graficznych i historią briefów są w [`PROMPTY.md`](PROMPTY.md)**.

```text
# Nowy test — autonomiczny wybór najlepszej spójnej sekwencji (jak Test 01, 03 i 04)
Wg ANIMATION_WORKFLOW.md: Test 06 — wybierz najlepszy ciąg 20–30 s z istniejących plansz, zanimuj, QC, zweryfikuj i opublikuj na Pages + katalog + link.

# Pokaz czysto wizualny bez fabuły — same zoomy i przejścia (jak Test 05)
Wg ANIMATION_WORKFLOW.md: Test 06 — podobny pokaz 28 s, same efekty zoom i przejścia, wybierz najciekawsze wizualnie nieużywane jeszcze plansze, fabuła nieważna; muzyka w rytmie przejść, QC, katalog i Pages.

# Konkretna lokacja / odcinki (rekomendowane klastry: dachy Pragi, warsztat Kuby, wnętrza „czwórki” z PR #24)
Wg ANIMATION_WORKFLOW.md: Test 06 — warsztat Kuby i kuchnia (location-kuba-workshop-praga-night → act1-ep02-ledger-drawer → scene-14-the-old-photograph → scene-13-the-kitchen-table), 28 s, spójne kostiumy, pages + katalog.

# Test z użyciem AI Image-to-Video WYŁĄCZNIE jeśli narzędzie/API jest realnie dostępne
Wg ANIMATION_WORKFLOW.md: Test 07 — dachy Pragi (zmierzch → świt), 25 s; I2V tylko na ujęciach bez twarzy / dalekich sylwetkach i tylko jeśli nie deformuje stylu; reszta kamera + warstwy; pages + katalog.

# Poprawka istniejącego testu (bez ruszania oryginałów w assets/**)
Wg ANIMATION_WORKFLOW.md: popraw Test 01 — <co zmienić: timing / przejście / miks / kadr>, prerenderuj, zweryfikuj i wrzuć na pages.

# Sama publikacja gotowego testu na GitHub Pages
commit, PR, merge i deploy na pages + link do odtwarzacza i MP4
```

---

## 0b. Pełny prompt startowy do nowej sesji (skopiuj w całości, gdy otwierasz czat bez kontekstu)

```text
Jesteś autonomicznym reżyserem, animatorem 2D/2.5D, montażystą i inżynierem pipeline’u w repozytorium „WARSAW FIVE”.
Przeczytaj najpierw ANIMATION_WORKFLOW.md (playbook animacji), WORKFLOW.md (design bible postaci i palety) oraz assets/data/project.json / SCENARIUSZ.md.

ZADANIE: Wykonaj i opublikuj realny test animacji 2D/2.5D o długości 20–30 s wyłącznie z już istniejących ilustracji projektu.
Temat testu: <np. autonomiczny wybór najlepszego ciągu ALBO dachy Pragi, odc. 4 / 12>.

ZASADY NIENARUSZALNE:
1. Nie buduj aplikacji webowej zamiast animacji; nie kończ na planie, storyboardzie ani niewykonanym kodzie — musisz faktycznie wyrenderować wideo i je zdekodować.
2. Oryginały w assets/img/** i assets/media/** traktuj jako READ-ONLY (git diff -- assets/ musi być pusty). Całą pracę prowadź w ANIMATION_TEST/ (dla kolejnych testów: ANIMATION_TEST/<NN>-<slug>/).
3. NIE generuj nowych ilustracji, postaci, lokacji ani teł. Zachowaj twarze, fryzury, proporcje ciał, stroje, kolory i styl malowania z oryginałów; zero konwersji do fotorealizmu / innego stylu 3D.
4. AI Image-to-Video stosuj WYŁĄCZNIE wtedy, gdy narzędzie jest realnie dostępne w środowisku bez przeprojektowania postaci. Jeśli deformuje rysunek — odrzuć. Dobra kamera multiplane, paralaksa i montaż są lepsze niż uszkodzona grafika.
5. Wiele kadrów tego samego miejsca traktuj jako JEDNĄ lokację z wieloma kątami. Sprawdź spójność kostiumów i pory dnia między wybranymi planszami przed wyborem (nie mieszaj wariantów garderoby w jednym ciągu bez jawnego opisu).
6. Nie pytaj, które pliki wybrać — wybierz samodzielnie i uzasadnij.

PRZEBIEG PRACY (zgodnie z ANIMATION_WORKFLOW.md):
- Zaudytuj i faktycznie przetestuj dostępne narzędzia (Python/.venv, OpenCV, NumPy/SciPy, Pillow, FFmpeg z imageio-ffmpeg, ewentualne I2V/TTS), rozdzielając gotowe od zablokowanych (instalacja / uprawnienia / sprzęt / usługa lub konto API).
- Przejrzyj grafiki repo (lub nowe pliki dodane od poprzedniego audytu), pogrupuj w klastry lokalizacyjne, wykryj duplikaty (SHA-256/dHash) i pary wspólnych plansz (SIFT+RANSAC), zbuduj contact sheet(s).
- Wybierz autonomicznie 5–15 spójnych plansz i zapisz selected_shots.json + krótkie uzasadnienie PL.
- Przygotuj warstwy RGBA i czyste tła pod paralaksę (bez duchów i szwów), zaprojektuj ruchy kamery (push/pull/pan/crane) z kontrolą granic źródła, subtelny ruch postaci pose-safe (sztywne puppetry wokół pivotów, mikro-oddechy), FX środowiska i montaż z co najmniej jednym ciekawym przejściem (np. match cut, rozbłysk światła, dissolve na wspólnej planszy SIFT).
- Zbuduj ciągłą sekwencję jak wycinek serialu: ujęcie otwierające → przejście → push/pan → inna perspektywa tej samej lokacji → ujęcie z postaciami → ciekawe przejście → kulminacja i zakończenie z kartą odcinka. Dodaj zsynchronizowaną ścieżkę audio (muzyka + foley; cel ok. −15 LUFS, TP ≤ −1,5 dBFS).
- Najpierw wyrenderuj klatki QA i obejrzyj je, usuń błędy (m.in. konwencja macierzy warpAffine i skala masek 0..1!), potem wyrenderuj pełny film: 1920×1080, 16:9 (aktywny obraz 2,39:1 z letterboxem bez cropu plansz), 24 fps, MP4 H.264 High yuv420p BT.709 + AAC 48 kHz stereo, bez znaku wodnego (+ opcjonalny _silent.mp4).
- Zweryfikuj plik wykonawczo: pełne dekodowanie FFmpeg (-f null -, exit 0) i OpenCV (liczba klatek, wymiary, fps, brak zamrożonych klatek w akcji, MAE koloru < 3/255), pomiar ebur128 na finalnym MP4, zgodność SHA-256 kopii masterów. Zapisz verification.json, PROVENANCE i 8-punktowy raport PL.
- Dodaj stronę odtwarzacza PL/EN, dopnij limit paczki Git < ~115 MB (.gitignore na regenerowalne bufory), zsynchronizuj z origin/main, przejdź walidację, zrób commit + push + PR do main + merge, poczekaj na success workflow „Deploy static content to Pages”, zweryfikuj żywy URL i zwróć link do odtwarzacza oraz bezpośredni link do MP4. Dodatkowo skopiuj MP4 (+ stem-poster) do `assets/media/acts/act-<A>/` i uruchom `python3 tools/build_media.py`, aby film pojawił się w `catalog.html` (karta FILM, inline playback) — szczegóły: WORKFLOW.md §8a.
```

---

## 1. Zasady nienaruszalne (guardrails)

1. **Read-only `assets/**`:** nigdy nie nadpisuj, nie przycinaj i nie przenoś oryginalnych plików w `assets/img/**` ani `assets/media/**`. Każda modyfikacja (maski, wyrównanie, kadrowanie kamery) dzieje się wyłącznie na kopiach/buforach w `ANIMATION_TEST/`.
2. **Zero nowej grafiki generatywnej:** wszystkie piksele plansz, postaci, rekwizytów i teł pochodzą z masterów projektu. Dozwolone są wyłącznie: transformacje geometryczne, maski alfa, rekonstrukcja tła ukrytego pod warstwami na potrzeby mikro-paralaksy, korekcja/przenoszenie światła oraz proceduralne FX 2D (deszcz, fale, para, drobiny, błyski) i typografia karty końcowej.
3. **Continuity ponad liczbę ujęć:** w jednym teście wybieraj plansze o zgodnych kostiumach i porze dnia. Uwaga: design bible w `WORKFLOW.md` (sekcja 4) opisuje docelowe atrybuty postaci (czapka Zosi, gogle Kuby, okulary Antka itd.), podczas gdy część wcześniejszych plansz `scenes/` i `acts/act-2/` przedstawia uproszczone warianty strojów. W animacji **nie „poprawiaj” ubrań AI** — dobierz plansze wzajemnie zgodne albo jawnie opisz ograniczenie w raporcie (lekcja z S3 w Testu 01).
4. **Ochrona rysunku przed deformacją:** z pojedynczej spłaszczonej ilustracji nie wyciskaj generatywnie chodu, obrotów głowy ani lip-syncu. Używaj ruchu kamery, paralaksy, sztywnych puppetów na odseparowanych elementach (latarnia, lornetka, mapa, włos/układy sztywne), mikro-oddechów `≤ 1 px` w skali mastera oraz zmiany akcji przez wyrównaną parę plansz.
5. **Prawda o wykonaniu:** każdy brakujący tool/API nazywaj wprost wraz z typem blokady (instalacja / uprawnienia / sprzęt / konto lub usługa). Nie deklaruj sukcesu przed pełnym zdekodowaniem finalnego MP4.

---

## 2. Schemat 8 kroków na każdy test animacji

### Krok 1 — Audyt i test narzędzi (2–3 min)
Sprawdź realne wykonanie, nie zakładaj dostępności:
- Izolowane środowisko `.venv/` (systemowy `pip` bywa zablokowany przez PEP 668; `.venv/` dopisz do `.git/info/exclude`):
  ```bash
  python3 -m venv .venv
  .venv/bin/pip install imageio-ffmpeg pillow numpy opencv-python-headless scipy
  FF="$(.venv/bin/python -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')"
  ```
- Próbny smoke test: zakoduj 1 s czarnego/testowego obrazu 1920×1080@24 z `libx264` + `aac` i zdekoduj OpenCV.
- Sprawdź obecność GPU, TTS, systemowego `ffmpeg`, fontów (`/usr/share/fonts/truetype/dejavu/`) oraz ewentualnych narzędzi I2V w toolsecie/konektorach. Zapisz wynik do sekcji 1 raportu.

### Krok 2 — Audyt źródeł, duplikaty i klastry lokacji
- Policz wszystkie pliki graficzne (mastery PNG + pochodne WebP/SVG). Dla nowych plików dodanych po Teście 01 dołóż je do inwentarza (SHA-256, dHash 256-bit, wymiary).
- Zgrupuj plansze w **klastry lokalizacyjne** (`LOC-NN`) — jedno miejsce = wiele kątów / czasów akcji.
- Uruchom skan **shared-plate** (podobieństwo HSV + SIFT z RANSAC na krawędziach/architekturze): pary o wspólnej geometrii tła pozwalają zrobić płynne przejście akcji na zablokowanej osi kamery.
- Wygeneruj podpisane contact sheets i obejrzyj je wizualnie.

### Krok 3 — Wybór 5–15 plansz i łuk dramaturgiczny
- Wybierz **jeden ciąg przyczynowo-skutkowy** (np. podejście → odkrycie → zejście → odsłonięcie wnętrza → reakcja grupy → kulminacja).
- Zadbaj o zestaw wymaganych funkcji ujęć: establishing shot, przejście, push/pan, inna perspektywa tej samej lokacji, plan z postaciami, ≥1 wyraziste przejście montażowe, finał z kartą odcinka.
- Sprawdź kostiumy, kierunek światła (petrol-teal ↔ amber) i wspólne osie kompozycyjne (drzewo, brama, torowisko, iglica PKiN) pod match cuty.
- Zapisz `01_SOURCE_SELECTION/selected_shots.json` + `UZASADNIENIE_WYBORU.md`.

### Krok 4 — Separacja warstw i rekonstrukcja pod paralaksę
- Wyrównaj pary wspólnych plansz homografią SIFT+RANSAC na nieruchomym tle (w Testu 01: 74/74 inliery).
- Wycinaj postacie / pierwsze plany przez rozszerzone poligony okluzji + głębokie rdzenie GrabCut + domykanie masek i wypełnianie dziur.
- Czyszcząc tło: dopasuj lokalny kolor brzegu, pożyczaj teksturę z bliźniaczej planszy **wyłącznie poza rozszerzoną sumą masek obu wersji**, uzupełnij Telea i dodaj ziarno z czystego paska oryginału (nigdy `np.roll` całej planszy — przenosi duchy map i włosów).
- Jeśli warstwa 1. planu tylko się powiększa względem tła (np. płyta bruku lub boczne ściany), pod spód połóż **oryginalną planszę** zamiast inpaintu — nakładające się krawędzie same ukryją mikro-paralaksę bez rozmycia.
- Zapisz plansze kontrolne: rekonstrukcja w spoczynku (musi być nierozróżnialna od oryginału) i skrajna paralaksa.

### Krok 5 — Kamera multiplane, puppet i FX 2D
- Rejestruj wszystkie głębie `p` w punkcie odniesienia przy `z = 1`: warstwa `p` skaluje się `z / p` wokół celu `(tx, ty)` i przesuwa proporcjonalnie do głębi (dalekie tło `p ≈ 0,72–0,92`, 1. plan `p = 1,0`).
- **Zawsze licz granice próbkowania źródła** dla wszystkich klatek, wszystkich głębi i 4 rogów ekranu — muszą zostać wewnątrz `[0..W]×[0..H]` (po odjęciu paddingu), żeby nie odsłonić czarnych brzegów.
- Puppet: sztywny obrót wokół anatomicznego pivota (np. uchwyt latarni w dłoni), tłumione wahadło `±1,5–2,5°`; mikro-oddechy `0,5–1,0 px` w różnych fazach.
- FX 2D w kolorystyce sceny: kafelkowany deszcz z owijaniem pionowym, fale na kałużach, sprite’y drobin pyłu, słup pary z szumu wielkoskalowego, stożki latarek, błysk wzdłuż linii mapy. Siła dodatkowych rozświetleń ma podkreślać oryginalne malowanie, nie zalewać je mgłą.

### Krok 6 — Montaż i ścieżka dźwiękowa
- Łącz twarde cięcia motywowane dźwiękiem/osią (match cut, kontrkąt, cięcie 180°) z 12–18-klatkowymi rozpuszczeniami świetlnymi. Przez rozpuszczenie prowadź **jedną ciągłą krzywą kamery** (bez szarpnięcia w środku dissolve).
- Zsynchronizuj foley co do klatki (np. kod pukań 3–2–4, klik PLAY/STOP kasety, whoosh na przejściu) i zastosuj delikatny ducking muzyki pod efektami kluczowymi.
- Miks: docelowo ok. **−16…−14 LUFS**, True Peak **≤ −1,5 dBFS**, LRA **5–8 LU**; sprawdzaj RMS w oknach 2-sekundowych, żeby druga połowa nie „siadała”.
- Zakończ fade-outem obrazu i czystą kartą tytułową (`WARSAW FIVE` + `ODCINEK … · TYTUŁ`) — napisy tylko na karcie, nie na planszach ilustracji.

### Krok 7 — Klatki QA → pełny render → twarda weryfikacja
1. `--previews`: wyrenderuj ~10–13 klatek (początek/koniec każdego ujęcia + środek każdego przejścia + karta) i **obejrzyj** złożoną planszę QA oraz pełnowymiarowe kadry z warstwami.
2. `--render`: pełny film 24 fps do `05_RENDER/` + mux audio + `_silent.mp4` (`-c:v copy -an`).
3. Weryfikacja automatyczna (`package_deliverables.py` lub odpowiednik):
   - FFmpeg `-v error -i final.mp4 -f null -` → **exit 0**,
   - OpenCV: dokładnie `N` klatek, `1920×1080`, `24.000 fps`; lista identycznych kolejnych klatek zawiera wyłącznie zamierzony hold karty końcowej,
   - porównanie 5–7 zdekodowanych klatek z buforem sprzed enkodowania: `MAE < 3/255` (poprawny BT.709),
   - `ebur128=peak=true` na strumieniu AAC finalnego MP4,
   - kopie masterów w `05_RENDER/used_masters/` → `SHA-256 == oryginał`, `git diff -- assets/` pusty.

### Krok 8 — Publikacja na Pages, raport PL i log
- Zbuduj `index.html` odtwarzacza PL/EN (wzór: `ANIMATION_TEST/index.html` — względne ścieżki, `poster`, `download`, rozdziały ujęć, storyboard, linki do raportu/JSON), podepnij w hubu `ANIMATION_TEST/` i opcjonalnie na stronie głównej.
- Sprawdź rozmiar śledzonych plików (`< 115 MB`), walidację repo i wszystkie względne linki.
- Napisz `06_REPORT/RAPORT_KONCOWY.md` wg 8 punktów (narzędzia i blokady; możliwości; liczba przeanalizowanych grafik; wybór; techniki; co wyrenderowano i jak zweryfikowano; ścieżki; ograniczenia i kolejne ulepszenia).
- Dopisz wiersz do sekcji 9 poniżej → `git merge origin/main` → commit → push → PR → merge → `gh run watch` do `success` → `fetch_page` na żywym URL → podaj linki.
- **Obowiązkowo dla nowych MP4 — film do katalogu:** finalny MP4 (+ identyczny stem `.png`/`.jpg` jako poster — zwykle ten sam master) skopiuj do `assets/media/acts/act-<A>/` jako `a<AA>-e<EE>-s<SS>-<KK>-<slug>.mp4`, uruchom `python3 tools/build_media.py`. `catalog.html` pokaże kartę **FILM** (odtwarzanie inline w sliderze i lightboxie; patrz `WORKFLOW.md` §8a). Przy zmianach CSS/JS podbij cache-bust `?v=YYYYMMDDn`. Pełny odtwarzacz testu zostaje w `ANIMATION_TEST/<NN>-<slug>/` — katalog pokazuje ten sam film jako auto-media, nie zastępuje strony testu.
- **Awaria deployu Pages („Deployment failed, try again later”):** build/upload mogą przejść, a deploy odpaść po stronie GitHuba — to nie błąd paczki. Nie zgłaszaj „gotowe” bez żywego URL; `gh run rerun <run-id> --failed` + re-fetch; po kilku nieudanych próbach raportuj uczciwie (dziś: deploy przeszedł dopiero przy kolejnym wejściu).

---

## 3. Format docelowy, enkodowanie i limit rozmiaru paczki

| Element | Standard WARSAW FIVE |
|---|---|
| Mastery wejściowe | `1600×672` (2,381:1) — skala 1,2× do `1920×806` (bez kadrowania i rozciągania) |
| Kontener wyjściowy | `1920×1080` (16:9) z letterboxem **137 px** góra/dół; `+faststart` |
| Klatkaż / czas | **24 fps**, **20–30 s** (Test 01: 28,00 s = 672 kl.) |
| Wideo | `libx264 -preset slow -crf 16 -profile:v high -level:v 4.1 -pix_fmt yuv420p -g 48`, tagowanie **BT.709** |
| Audio | Master WAV `48000 Hz / 24-bit stereo` → **AAC-LC 256 kb/s** (`-ar 48000`) |
| Finishing | Winieta ~10–14% + subtelny dither/ziarno (chroni gradienty przed bandingiem w 8-bit 4:2:0) |
| Wersja niema | `ffmpeg -i final.mp4 -map 0:v:0 -c:v copy -an <nazwa>_silent.mp4` |

**Limit paczki Git (~128 MB):**
- W `04_WORKING_FILES/.gitignore` wyklucz regenerowalne bufory: `__pycache__/`, `*.pyc`, `layers/`, `previews/`, `audio/*.wav`.
- W Git zapisuj: skrypty `.py`, finalny MP4 (+ opcjonalny `_silent.mp4`), kopie użytych masterów, contact sheets, storyboard JPG, pliki `.json` / `.md` / `index.html`.
- Przed PR policz bajty wszystkich nowych/zmienionych plików — cel **< 115 MB** (Test 01: ~100 MB).

---

## 4. Pułapki techniczne z Testu 01 (lista regresji — sprawdź przed pełnym renderem)

1. **`cv2.warpAffine` oczekuje macierzy FORWARD (`src → dst`)**, o ile nie ustawisz flagi `WARP_INVERSE_MAP`. Przekazanie `inv(F)` bez flagi odwraca zoom i paralaksę oraz odsłania czarne pola. Test: porównaj wynik szybkiego `over_cel` na ROI z pełnoklatkowym `warp_full` — maks. różnica powinna wynosić `< 0,05 / 255`.
2. **Skala masek `0..1` vs `0..255`:** maski z `cv2.fillPoly` / `poly_mask` mają wartości `0..255`. Przed `screen_light` dziel przez `255.0` (w loaderze `.npy`: `if a.max() > 1.5: a /= 255.0`), inaczej `mask * strength` uderza w clip `0.95` i wypala mapę/postacie na biało.
3. **`rng.uniform(low, high)` dla wartości ujemnych:** przy `rise < 0` warunek `rise*0.5 > rise*1.5` rzuca `ValueError` — używaj `min(...)`, `max(...)`.
4. **Wysokość kafelka ziarna/tekstury:** przy powielaniu paska `np.tile` wymiar docelowy musi pokryć pełne `H` źródła (np. `(2, 11, 1)[:H, :W]`, nie `(1, 11, 1)`).
5. **Globalny diff warpowanych plansz daje podwójne duchy:** zgodność pikseli po samej homografii bywa < 15% przez przemalowanie światła — maskuj sumą poligonów okluzji obu wersji, nie surową różnicą pikseli.
6. **Zbyt mocne `screen_light` niszczy oryginalne światło:** zaczynaj od `0,03–0,15` dla świateł praktycznych i `0,04–0,12` dla snopów; sprawdź klatkę QA w 100% skali.
7. **Padding `PAD=72` współrzędnych cela (lekcja z Testu 03):** macierz `cam_forward` operuje na współrzędnych powiększonych o `PAD`. Jeśli cel zapisujesz przycięty do bbox alfa (zalecane `uint8` — 4× mniej RAM), przechowuj jego początek jako `(x0 + PAD, y0 + PAD)`. Cel 1600×672 bez przesunięcia o `PAD` przesunie się o `−86,4 px` i odsłoni kopię postaci w tle (fałszywe „dodatkowe osoby”).
8. **Fałszywe dopasowania SIFT na powtarzalnej architekturze (Test 03):** rzędy filarów/krzyseł stadionu potrafią dać kilkadziesiąt inlierów RANSAC przy anizotropowej skali (np. `1,13 × 1,30`). Zawsze sprawdzaj `|sx − sy| / max(sx, sy)` — przy rozjazdzie > 5–8% odrzuć parę jako shared-plate i użyj przejścia świetlnego na wspólnej osi zamiast morfingu.
9. **Pełny BT.709 wymaga też VUI w SPS H.264:** same flagi `-color_primaries/-color_trc/-colorspace bt709` ustawiają atom `colr` MP4, ale strumień pokazuje `bt709/unknown/unknown`. Po enkodowaniu wykonaj bezstratny zapis VUI: `-c:v copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1`. Do pomiaru MAE koloru zapisuj przy renderze **bezstratne PNG** klatek kontrolnych (nie JPEG).

---

## 5. Struktura katalogów (Test 01 i kolejne testy)

Test 01 (*Pokój map*) leży bezpośrednio w `ANIMATION_TEST/`; **każdy kolejny test** twórz w osobnym podkatalogu `ANIMATION_TEST/<NN>-<slug>/`, żeby nie nadpisywać wcześniejszych renderów:

```text
ANIMATION_TEST/
├── index.html                        # Hub / odtwarzacz PL/EN (linki do wszystkich testów)
├── README.md                         # Indeks testów + komendy odtworzenia
├── 01_SOURCE_SELECTION/ … 06_REPORT/ # Test 01 — Pokój map (PR #13)
└── <NN>-<slug>/                      # Test NN, np. 02-stadion-noca/
    ├── index.html                    # Odtwarzacz PL/EN tego testu (ścieżki względne)
    ├── 01_SOURCE_SELECTION/          # selected_shots.json, klastry/duplikaty, uzasadnienie PL
    ├── 02_CONTACT_SHEETS/            # Plansze kontaktowe użytych klastrów
    ├── 03_STORYBOARD/                # Plan montażu MD + storyboard_sheet.jpg + frames/
    ├── 04_WORKING_FILES/             # Skrypty .py + .gitignore (bufory poza Git)
    ├── 05_RENDER/                    # final.mp4, _silent.mp4, used_masters/, PROVENANCE, verification.json
    └── 06_REPORT/                    # RAPORT_KONCOWY.md (8 punktów)
```

Nazwa pliku wideo: `warsaw_five_<slug>_1080p24.mp4` (np. `warsaw_five_stadion_noca_1080p24.mp4`).

---

## 6. Checklista kontroli jakości (QC) przed publikacją

- [ ] **Spójna sekwencja, nie slideshow:** logiczna akcja w jednym miejscu/ciągu; widać establishing, rozwinięcie, zmianę perspektywy, plan z postaciami, wyraziste przejście i finał z kartą odcinka.
- [ ] **Oryginały nietknięte:** `git diff -- assets/` pusty; kopie w `used_masters/` mają zgodne SHA-256; brak nowych ilustracji AI.
- [ ] **Postacie on-model względem źródeł:** brak deformacji twarzy/dłoni, zgodne kostiumy między ujęciami (lub jawnie opisany wyjątek źródłowy), brak przypadkowych nowych osób dodanych przez pipeline.
- [ ] **Warstwy bez duchów i szwów:** brak bliźniaczych twarzy w tle, czarnych ramek przy paralaksie, rozmazanego `np.roll` i wypalonych masek `0..255`.
- [ ] **Kamera płynna:** brak skoku prędkości na przejściach; każda klatka akcji (poza kartą końcową) się zmienia; granice źródła mieszczą się w planszy.
- [ ] **Kolor i finishing:** BT.709 bez przesunięcia barw (`MAE < 3/255`), brak znaku wodnego, poprawne polskie znaki na karcie końcowej.
- [ ] **Dźwięk:** sync efektów z obrazem, brak przesterów (`TP ≤ −1,5 dBFS`), głośność ok. `−16…−14 LUFS`, brak „dziury” głośności w drugiej połowie.
- [ ] **Plik i strona zweryfikowane:** FFmpeg null-decode exit 0 + OpenCV `N/N` klatek; wszystkie względne linki w HTML istnieją; paczka Git `< 115 MB`; workflow Pages `success`; żywy URL otwiera się przez `fetch_page`.

---

## 7. Komendy odtworzenia i weryfikacji (krok po krok)

```bash
# 0. Środowisko (jednorazowo)
python3 -m venv .venv
.venv/bin/pip install imageio-ffmpeg pillow numpy opencv-python-headless scipy
printf '\n.venv/\n' >> .git/info/exclude
T=ANIMATION_TEST/04_WORKING_FILES   # dla Testu 02+: ANIMATION_TEST/<NN>-<slug>/04_WORKING_FILES

# 1. Audyt + warstwy + audio
.venv/bin/python "$T/build_contact_sheets.py"
.venv/bin/python "$T/prepare_layers_maproom.py"
.venv/bin/python "$T/prepare_layers_shots1to4.py"
.venv/bin/python "$T/build_soundtrack.py"

# 2. Klatki QA (obejrzyj!) i pełny render
.venv/bin/python "$T/render_animation.py" --previews
.venv/bin/python "$T/render_animation.py" --render

# 3. Kopie masterów + pełna weryfikacja + provenance + storyboard
.venv/bin/python "$T/package_deliverables.py"

# 4. Walidacja repo i integralności oryginałów
git diff --exit-code -- assets/
node tools/check_assets.mjs
python3 tools/build_media.py   # tylko jeśli dotknięto assets/media/acts/; używa czystego stdlib

# 5. OBOWIĄZKOWA publikacja na GitHub Pages
git fetch origin main
git merge origin/main --no-edit
git add ANIMATION_TEST ANIMATION_WORKFLOW.md WORKFLOW.md README.md
git commit -m "Add animation test <NN>: <slug> (1080p24) + Pages player"
git push origin <bieżąca-gałąź>
gh pr create --base main --head <bieżąca-gałąź> --title "..." --body "..."
gh pr merge <numer-PR> --merge
gh run watch "$(gh run list --workflow=pages.yml --branch main --limit 1 --json databaseId --jq '.[0].databaseId')" --exit-status
```

---

## 8. Kandydaci na kolejne testy (z audytu klastrów — realne pliki w repo)

Pełna mapa 10 klastrów: `ANIMATION_TEST/01_SOURCE_SELECTION/location_clusters.json`. Najmocniejsze kandydatury:

| Klaster | Lokacja / odcinki | Plansze 1600×672 | Propozycja łuku 25–30 s i techniki |
|---|---|---:|---|
| **LOC-02** ✅ *(zrealizowano w Teście 03)* | **Stadion Narodowy nocą → świt** (odc. 5, 8, 9, 10, 12) | 16 | `location-national-stadium-night` → `scene-17-the-stadium-gate` → `act2-ep09-stadium-tunnel` (najazd w tunel, echo kroków) → `scene-10-under-the-stadium` → `scene-11-the-empty-seats` / `act2-ep08-empty-seats-glow` → `act3-ep10-second-map-floor` (świetlna mapa na płycie) → `act3-group-stadium-dawn` (finał o świcie). Duży potencjał na pulsujące oświetlenie trybun i mgłę nad boiskiem. |
| **LOC-04** ✅ *(zrealizowano w Teście 04)* | **Nocny tramwaj „Czwórka” / Miodowa / kabina Wandy / most / wiata-widmo** (odc. 1, sc. 01; establishing z odc. 4, sc. 16) | 15 w audycie (8 użytych `1600×672`) | `scene-16-the-rainy-crossing` *(ujawniony establishing z odc. 4)* → `a01-e01-s01-01-boarding-the-four` → `act1-ep01-tram-interior` → `s01-02-pulling-the-cord` (puppet ramienia Kuby) → `s01-03-counting-the-turns` (3 zakręty) → `s01-04-cab-of-wanda` → `scene-01-the-night-tram` *(ujawniony wariant żółto-czerwony)* → `keyframe-14-the-ghost-stop`. `s01-05-the-unmapped-bridge` wyłączono (Test 02). Pozostały kandydat na osobny krótki test: zajezdnia Wola + `scene-33-the-tape-and-the-driver` (odc. 11). |
| **LOC-03** | **Dachy Pragi i panorama Warszawy — zmierzch → świt** (odc. 4, 12) | 15 | `location-praga-rooftops-night` / `keyframe-09-the-antenna-forest` → `act2-ep04-street-goes-dark` (wygaszanie dzielnicy w oknach) → `scene-03-five-against-the-skyline` → `scene-07-the-rooftop-goodbye` → `act3-ep12-rooftop-dawn` (przejście czasu noc → świt przez rozpuszczenie nieba i światła na PKiN). |
| **LOC-05** | **Warsztat Kuby i kuchnia na Pradze** (odc. 1, 2, 12) | 9 (+ 8 kadrów Odc. 2) | `location-kuba-workshop-praga-night` → `scene-02-the-ledger` / `act1-ep02-ledger-drawer` → `scene-14-the-old-photograph` (powolny push na zdjęcie i datę z przyszłości, ciepła lampa warsztatowa, iskry/pył w snopie) → `scene-13-the-kitchen-table`. |
| **LOC-06** | **Piekarnia Jadwigi o świcie** (odc. 9, 10) | 3 + `keyframe-12-the-midnight-bakery` | Krótszy, kameralny test 15–20 s: nocna witryna piekarni → `location-bakery-interior-dawn` → `scene-20-the-bakery-back-room` → `scene-32-the-bakery-bench`; para od pieczywa, kurz w porannym świetle, ciepły kontrast bursztynu z chłodem ulicy. |

---

## 9. Dziennik testów animacji (historia produkcji)

| Test | PR | Lokacja / klaster | Czas | Plansze źródłowe | Specyfikacja | Link (GitHub Pages) |
|---|---|---|---|---:|---|---|
| **01 — Pokój map** | #13 | `LOC-01` Podwórko Śródmieście → właz → Pokój map (odc. 6–7) | **28,00 s** (672 kl.) | 6 × 1600×672 | 1080p24 H.264 High + AAC, −15,3 LUFS / −1,5 dBTP, 7-planowa paralaksa, SIFT dissolve S5→S6, 0 AI | [Odtwarzacz](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/) · [MP4](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/05_RENDER/warsaw_five_pokoj_map_1080p24.mp4) |
| **02 — The Unmapped Bridge** | #11, #16 | Odc. 1, sc. 01.05 — nocny tramwaj na moście ku widzowi (`a01-e01-s01-05`) | **6,00 s** (144 kl.) | 1 × 1600×672 | 1080p24 H.264 + AAC, zamrożona kamera, ruch tła/rekwizytów z pojedynczego kadru autora, 0 AI | [Odtwarzacz](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/02-unmapped-bridge/) · [MP4](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/02-unmapped-bridge/05_RENDER/the-unmapped-bridge_1080p24.mp4) |
| **03 — Stadion Narodowy / Druga mapa** | #17 | `LOC-02` Wisła → Brama 7 → tunel → balustrada → trybuny (ślad 41) → druga mapa → siatka ulic → świt (odc. 5, 8–10) | **28,00 s** (672 kl.) | 8 × 1600×672 | 1080p24 H.264 High BT.709 (VUI + kontener) + AAC 256k, **−15,3 LUFS / −1,8 dBTP / LRA 7,4 LU**, 34 cele fringe-RGBA (spoczynek MAE = 0/255), 5 przejść świetlnych (0 par SIFT), puppet latarki, MAE koloru 1,92/255, 0 AI | [Odtwarzacz](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/03-stadion-druga-mapa/) · [MP4](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/03-stadion-druga-mapa/05_RENDER/warsaw_five_stadion_druga_mapa_1080p24.mp4) · [Raport](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/03-stadion-druga-mapa/06_REPORT/RAPORT_KONCOWY.md) |
| **04 — Nocny tramwaj „Czwórka”** | #26 | `LOC-04` Miodowa (establishing) → wsiadanie → mapa → linka → 3 zakręty → kabina Wandy → most nad Wisłą → wiata-widmo (odc. 1, sc. 01) | **28,00 s** (672 kl.) | 8 × 1600×672 | 1080p24 H.264 High CRF 17 BT.709 (**SPS VUI 1/1/1** `trace_headers` + kontener) + AAC 256k, **−15,0 LUFS / −1,9 dBTP / LRA 6,5 LU**, 27 celów fringe-RGBA (spoczynek MAE = 0/255), 1 cut + 6 przejść świetlnych, puppet ramienia Kuby, deszcz w głębi, MAE koloru **1,97/255** (8 PNG), karta FILM w katalogu, 0 AI | [Odtwarzacz](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/04-nocny-tramwaj-czworka/) · [MP4](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/04-nocny-tramwaj-czworka/05_RENDER/warsaw_five_nocny_tramwaj_1080p24.mp4) · [Raport](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/04-nocny-tramwaj-czworka/06_REPORT/RAPORT_KONCOWY.md) |
| **05 — Warszawa w świetle (pokaz zoomów i przejść)** | #32 | Przekrojowy pokaz **bez fabuły**: metro 00:47 → schody → „Patelnia” → zegar PKiN → neon Pragi → piekarnia → śnieg → mgła Wisły → las anten → świt na dachu (0 plansz z Testów 01–04) | **28,00 s** (672 kl.) | 10 × 1600×672 | 1080p24 H.264 High **CRF 18** BT.709 (**SPS VUI 1/1/1**) + AAC 256k, **−15,2 LUFS / −1,9 dBTP / LRA 5,0 LU**, **90 BPM** (16 kl. = 1 beat), same zoomy `smootherstep` + **9 przejść** (zoom-through radial blur, luma-wipe, `anchor_glide` match-zoom PKiN/neon/mapa/słońce, whip-pan z overscanem, mgła, horyzont), MAE **2,29/255** (10 PNG), brzegi przejść **153/153 PASS**, karta FILM w katalogu, 0 AI | [Odtwarzacz](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/05-warszawa-w-swietle/) · [MP4](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/05-warszawa-w-swietle/05_RENDER/warsaw_five_warszawa_w_swietle_1080p24.mp4) · [Raport](https://adrianmikigo-cloud.github.io/04/ANIMATION_TEST/05-warszawa-w-swietle/06_REPORT/RAPORT_KONCOWY.md) |
