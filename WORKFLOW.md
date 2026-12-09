# WARSAW FIVE — Schemat generowania i publikacji grafik (`WORKFLOW.md`)

Powtarzalny przewodnik produkcyjny dla kolejnych paczek grafik do portfolio **WARSAW FIVE**.
Trzyma spójny styl wizualny, rozpoznawalność postaci, dokładne formaty plików i pełną synchronizację ze stroną.

> **Dokument bliźniaczy — animacja:** testy animacji 2D/2.5D z istniejących plansz (kamera multiplane, separacja warstw, montaż, dźwięk, weryfikacja MP4 i publikacja odtwarzacza) prowadzimy według [`ANIMATION_WORKFLOW.md`](ANIMATION_WORKFLOW.md). Postacie, paleta i geografia miasta poniżej (sekcje 3–4) obowiązują w obu dokumentach.

> **Preferowany tryb pracy (domyślny):** **paczki 5–9 grafik na turę bez wybierania wariantów** (`offer_options: false`), następnie szybki przegląd jakości (QC) i regeneracja wyłącznie wskazanych kadrów. Limit generatora to **10 wywołań na jedną turę** — przy paczce 10 grafik poprawki QC przesuwają 1–2 ostatnie kadry do kolejnej wiadomości. Jeśli użytkownik poprosi o warianty, przełączamy na 2 kandydatów na kadr.

> **OBOWIĄZKOWA REGUŁA KOŃCOWA (zawsze na końcu każdej paczki grafik):**
> 1. **Załaduj nowe zdjęcia na stronę** — zapisz pliki w docelowym folderze (`assets/media/acts/act-<A>/ep<EE>-sc<SS>-<scene-id>/` + dwujęzyczny `captions.json` lub `assets/img/<kategoria>/` + `assets/data/project.json`), przebuduj manifesty (`python3 tools/build_media.py`, a dla `assets/img/` także `python3 tools/build_assets.py`), sprawdź wymiary (`tools/fit_frame.py --check`), zaktualizuj log paczek w `WORKFLOW.md` i liczniki w `README.md`. Nowe zdjęcia **automatycznie** pojawiają się w:
>    - **`index.html`** — Biblioteka scenariusza (`#library`, pasek miniatur + badge + dossier sceny) i widok Aktu (`#acts`),
>    - **`catalog.html`** — podstrona **Slider z opisem · Najnowsze grafiki · Katalog wizualny** (karmiona automatycznie z `assets/data/media-manifest.json` → `latest[]`, `scenes`, `acts` oraz `assets/data/project.json`).
> 2. **Zawsze opublikuj na GitHub Pages** — przejdź walidację (`node tools/check_assets.mjs` i testy E2E), zrób **commit** na aktywną gałąź, **push**, otwórz **PR do `main`**, wykonaj **merge** (`gh pr merge <nr> --merge`), poczekaj aż workflow **`Deploy static content to Pages`** zakończy się statusem **`success`** i zwróć użytkownikowi oba linki:
>    - Portfolio: `https://adrianmikigo-cloud.github.io/04/`
>    - Katalog & slider nowych grafik: `https://adrianmikigo-cloud.github.io/04/catalog.html`

---

## 0. Gotowe komendy do czatu (szybkie wywołanie)

```text
# Kolejny odcinek (auto-media do #library, #acts i catalog.html + Pages)
Wg WORKFLOW.md: Odcinek 4, 10 grafik (batch bez wariantów), QC, build_media, testy i deploy na GitHub Pages.

# Bezpieczna paczka z zapasem 1–2 slotów na poprawki QC w tej samej turze
Wg WORKFLOW.md: Odcinek 4, 8 grafik z zapasem na QC, build_media, testy i pages.

# Jedna konkretna scena
Wg WORKFLOW.md: scena 03 rooftop-argument, 5 grafik, captions PL/EN, build_media i pages.

# Nowe keyframes do głównej galerii
Wg WORKFLOW.md: keyframe-26 do keyframe-33 (8 grafik, batch bez wariantów), motyw: <opis>, zintegruj i wrzuć na pages.

# Poprawka konkretnego kadru (opcjonalnie dopisz „pokaż warianty”)
Popraw <nazwa-pliku.png> — <co zmienić>, reszta bez zmian, wrzuć na pages.

# Test animacji 2D/2.5D z istniejących plansz (patrz ANIMATION_WORKFLOW.md)
Wg ANIMATION_WORKFLOW.md: Test 02 — wybierz najlepszy ciąg 20–30 s z istniejących plansz, zanimuj, QC, zweryfikuj i opublikuj na Pages + link.

# Sama publikacja zmian na GitHub Pages
commit, PR, merge i deploy na pages + link

# Jeden build całego site'u (manifesty + katalogi + kontrola integralności)
python3 tools/build_all.py            # wszystko oprócz artefaktu Pages
python3 tools/build_all.py --publish  # + .pages-out (ciężkie, ~1 GiB)
python3 tools/build_all.py --only media,check
python3 tools/check_site.py           # same kontrole: manifesty, linki, budżet, sieroty

# Publikacja gotowego MP4 do katalogu + Pages (sekcja 8a)
Wg WORKFLOW.md: nowy MP4 do catalog.html — skopiuj do assets/media/acts/act-<A>/<stem-poster>.png + .mp4, build_media, PR + Pages.
```

---

## 1. Schemat 6 kroków na każdą paczkę

1. **Brief paczki**
   Ustal listę kadrów przed generowaniem: kategoria, kolejna numeracja, tytuły **PL / EN**, opis **PL / EN**, lokacja, pora dnia, postacie w kadrze i cel na stronie (`keyframes`, `scenes`, `locations`, `backgrounds`, `props`, `vehicles`, `supporting`, `characters/extras`, lub `assets/media/acts/act-N/`).
2. **Lock referencji**
   Do każdego wywołania generatora podaj:
   - **1–2 referencje stylu / światła** — **jako pierwszy obraz** zawsze podaj gotowy kadr w docelowych proporcjach (np. `1600×672` `keyframe-01`, `scene-28`, `location-*`). Generator wtedy naturalnie trzyma dokładny format `1600×672` i miękkie, półrealistyczne cieniowanie 3D (sama tablica `palette-lock.png` jako pierwsza referencja lekko ciągnie render w stronę wyraźniejszego konturu ilustracyjnego).
   - **konkretne referencje postaci** (jeśli bohaterowie są rozpoznawalni w kadrze — nie polegaj na samym opisie tekstowym!),
   - opcjonalnie **referencję lokacji lub rekwizytu** dla spójności architektury.
3. **Generowanie ze stałym DNA promptu**
   Zawsze generuj **jeden samodzielny kadr** (nigdy kolaż, siatkę ani kilka wariantów w jednym obrazie — wyjątek stanowią jawnie zamawiane arkusze `turnarounds`, `poses`, `expressions-sheets`).
4. **Kadrowanie i kontrola jakości (QC)**
   - Przytnij/zeskaluj surowy PNG do dokładnego rozmiaru kategorii przez `tools/fit_frame.py`.
   - Obejrzyj **każdy** wygenerowany obraz i sprawdź listę QC (sekcja 6).
   - Słabsze lub błędne kadry (artefakty, złe stroje, losowe „krzaczki” zamiast tekstu) od razu popraw/wygeneruj ponownie.
5. **Integracja i ładowanie nowych zdjęć na stronę (zawsze obowiązkowe)**
   - **Auto-media scen / aktów (domyślnie dla odcinków):** zapisz PNG w `assets/media/acts/act-<A>/ep<EE>-sc<SS>-<scene-id>/a<AA>-e<EE>-s<SS>-<KK>-<slug>.png`, dopisz tytuły i opisy **PL/EN** w `captions.json` i uruchom `python3 tools/build_media.py`. Nowe ujęcia automatycznie pojawią się w `#library`, `#acts`, dossier sceny **oraz** na podstronie **`catalog.html`** (slider z opisem + sekcja „Najnowsze grafiki” z prawdziwą datą `added` + katalog wizualny).
   - **Główna galeria (`assets/img/`):** zapisz oryginał PNG w `assets/img/<kategoria>/...` (nigdy nie nadpisuj istniejących plików bez powodu), dopisz wpisy **EN + `_pl`** do `assets/data/project.json` i uruchom `python3 tools/build_assets.py`.
   - Przy nowych/zmienionych scenach w `project.json`: `python3 tools/build_scenario.py`.
   - Dopisz paczkę do tabeli w sekcji 9 `WORKFLOW.md` i zaktualizuj liczniki w `README.md` (tabela *Contents at a glance*).
   - Przy zmianach w CSS/JS podbij cache-bust `?v=YYYYMMDDn` w `index.html` i `catalog.html`.
6. **Weryfikacja i obowiązkowa publikacja na GitHub Pages (zawsze na końcu)**
   - `node tools/check_assets.mjs` → musi zwrócić `N/N declared images complete` i zero sierot.
   - `node tests/e2e.mjs http://127.0.0.1:8000/` → wszystkie testy zielone (oraz weryfikacja `catalog.html`, jeśli zmieniano UI/manifest).
   - **Zawsze** na końcu każdej zakończonej paczki: `git add` → `git commit` na aktywną gałąź → `git push origin <bieżąca-gałąź>` → `gh pr create --base main` → `gh pr merge <nr> --merge`.
   - Obserwuj workflow **`Deploy static content to Pages`** (`gh run watch <run-id> --exit-status`) aż do statusu **`success`** i zwróć użytkownikowi oba linki: portfolio (`https://adrianmikigo-cloud.github.io/04/`) oraz katalog ze sliderem (`https://adrianmikigo-cloud.github.io/04/catalog.html`).

---

## 2. Formaty docelowe i `tools/fit_frame.py`

| Preset | Rozmiar | Proporcje | Kategorie w `assets/img/` |
|---|---|---|---|
| `wide` | **1600×672** | `2.39:1` (anamorphic) | `keyframes/`, `scenes/`, `locations/`, `backgrounds/`, `concept-art/`, `cover/` |
| `sheet` | **1408×768** | `~16:9` | `props/`, `vehicles/`, `characters/turnarounds/`, `characters/poses/`, `characters/expressions-sheets/` |
| `portrait` | **768×1376** | `9:16` | `characters/portraits/`, `characters/full-body/`, `characters/expressions/` |
| `poster` | **848×1264** | `~2:3` | `poster/` |

```bash
# Przycięcie i skalowanie w miejscu do 1600x672 (środek)
python3 tools/fit_frame.py wide assets/img/keyframes/keyframe-11-*.png

# Przesunięcie kadru w górę (np. żeby nie uciąć głów albo iglicy PKiN; 0.0=góra, 0.5=środek, 1.0=dół)
python3 tools/fit_frame.py wide --anchor 0.35 assets/img/keyframes/keyframe-11-*.png

# Kontrola wymiarów całej kategorii bez modyfikacji plików
python3 tools/fit_frame.py wide --check assets/img/keyframes/*.png
```

---

## 3. DNA stylu i zablokowana paleta

- **Docelowy wygląd:** *semi-realistic stylized 3D animated feature film* — półrealistyczna animacja kinowa 3D z wyczuwalną, malarską fakturą cegły, tynku, drewna, tkanin, mokrego bruku i lekkim ziarnem filmowym (nie płaskie anime, nie czysty fotorealizm, nie plastikowe CGI).
- **Zasada światła (wspólna dla całego serialu):**
  - **Cienie i niebo:** chłodny **petrol teal / ciemny granat / łupek** (`#0A0C0F`, `#1E3B3A`, `#2B3A42`, `#2C4A63`).
  - **Światła praktyczne:** ciepły **bursztyn / sodowe latarnie / lampy wolframowe / okna** (`#E5A340`, `#E9A03C`, `#C9932F`, `#F2E3C6`).
  - **Separacja postaci:** subtelny ciepły lub chłodny *rim light* na ramionach, włosach i krawędziach sylwetek.
- **Stała geografia Warszawy (przy szerokich panoramach):**
  - Pałac Kultury i Nauki (zegar + iglica) lekko na prawo od środka, skręcona szklana wieża (Złota 44) i wieżowce Śródmieścia na lewo,
  - Stadion Narodowy — biało-czerwona pleciona fasada + korona masztów nad Wisłą (wg `assets/img/reference/reference-national-stadium-aerial.jpg`),
  - Warszawskie tramwaje: **czerwono-żółte** (współczesne 105Na/Swing) lub **kremowo-bordowy wagon z 1948 r.** (`vehicle-warsaw-tram-1948.png`).

### Główne pliki referencyjne stylu
- `assets/img/concept-art/palette-lock.png` — zablokowana paleta 5 postaci + gradient teal→amber
- `assets/img/styles/style-08-semi-realistic-animated-movie.png` — docelowy render miasta
- `assets/img/cover/key-art-warsaw-dusk.png` — kluczowy kadr panoramy o zmierzchu
- `assets/img/keyframes/keyframe-01-the-depot-at-dawn.png` — wzorzec atmosferycznego keyframe'u (świt, zajezdnia)
- `assets/img/keyframes/keyframe-03-bikes-on-the-bridge.png` — wzorzec nocnego mostu i odbić w deszczu
- `assets/img/scenes/scene-28-the-pads.png` — wzorzec wspólnego wnętrza z postaciami i czytelnym napisem
- `assets/img/scenes/scene-37-the-deck.png` — wzorzec ujęcia grupowego na tle nocnej Warszawy

---

## 4. Ściągawka postaci (lock wyglądu i ścieżek)

### Główna piątka

| Postać | Wiek · Dzielnica | Paleta | Cechy obowiązkowe (do promptu i QC) | Pliki referencyjne |
|---|---|---|---|---|
| **Zosia Wiśniewska** | 15 · Powiśle | `#E9A03C` `#C4552F` `#2E6E6A` `#F2E3C6` | Kręcone rude włosy, **musztardowa dzianinowa czapka (beanie)**, piegi i ślady farby na policzkach, kurtka jeansowa z przypinkami (paleta, gwiazdki), koszulka w granatowo-białe paski, jeansy zachlapane farbą, płócienna torba z pędzlami, szkicownik na spirali, kremowe trampki | `characters/portraits/zosia-wisniewska-portrait.png`<br>`characters/full-body/zosia-wisniewska-full-body.png`<br>`characters/turnarounds/zosia-wisniewska-turnaround.png` |
| **Kuba Nowak** | 16 · Praga | `#6E7F4B` `#C9A227` `#2B3A42` `#D8CFC0` | Krótkie ciemnobrązowe włosy, **mosiężne gogle warsztatowe na czole**, słuchawki nauszne na szyi, **oliwkowa kurtka bomberka/mechanika** (z przetarciami/naszywkami) na ciemnoszarej bluzie z kapturem, grafitowe bojówki z kaburą na narzędzia, brązowe buty robocze | `characters/portraits/kuba-nowak-portrait.png`<br>`characters/full-body/kuba-nowak-full-body.png`<br>`characters/turnarounds/kuba-nowak-turnaround.png` |
| **Mila Kowalczyk** | 15 · Ochota | `#B3242B` `#EFE7DD` `#1E3B3A` `#7E8C8D` | Ciemne włosy splecione w **dwa warkocze bokserskie**, **srebrny gwizdek na czarnej smyczy**, **biało-karmazynowy dres sportowy** na zamek z lampasami (lub czerwona bluza z białym pasem), czarne rękawiczki bez palców, białe wysokie sneakersy | `characters/portraits/mila-kowalczyk-portrait.png`<br>`characters/full-body/mila-kowalczyk-full-body.png`<br>`characters/turnarounds/mila-kowalczyk-turnaround.png` |
| **Antek Zieliński** | 13 · Śródmieście | `#2C4A63` `#8C9E6E` `#D9B26A` `#EAE2D6` | **Najniższy z piątki**, rozczochrane jasnobrązowe włosy (ołówek za uchem), **okrągłe okulary w cienkiej oprawce**, granatowa parka z jasnym kożuszkiem na zielonym swetrze, **za duży oliwkowy plecak z wystającymi zrolowanymi mapami**, podwinięte spodnie khaki, skarpety w romby, brązowe trzewiki | `characters/portraits/antek-zielinski-portrait.png`<br>`characters/full-body/antek-zielinski-full-body.png`<br>`characters/turnarounds/antek-zielinski-turnaround.png` |
| **Nina Sokołowska** | 16 · Praga | `#C9932F` `#3A2A22` `#7A2E36` `#E6D6BE` | Ciemnoskóra nastolatka, **naturalne kręcone afro ze srebrnymi spinkami (księżyc i gwiazdka)**, małe złote kolczyki koła, **słuchawki retro z pomarańczową gąbką na szyi**, **płaszcz w panterkę z brązowym futrzanym kołnierzem**, czarny golf, **magnetofon kasetowy na pasku**, musztardowe sztruksy, ciemne mokasyny | `characters/portraits/nina-sokolowska-portrait.png`<br>`characters/full-body/nina-sokolowska-full-body.png`<br>`characters/turnarounds/nina-sokolowska-turnaround.png` |

### Postacie drugoplanowe (portrety w `assets/img/characters/portraits/`)
- `jadwiga-nowak-portrait.png` — Jadwiga Nowak (78, piekarnia, babcia Kuby)
- `halina-wroblewska-portrait.png` — Halina Wróblewska (54, archiwistka)
- `wiktor-baran-portrait.png` — Wiktor Baran (17, antagonista/rywal, czarna teczka)
- `radoslaw-kaczmarek-portrait.png` — Radosław Kaczmarek (41, trener MMA na Brzeskiej)
- `marek-sowa-portrait.png` — Marek Sowa (41, były kibic ze starej trybuny)
- `irena-wolska-portrait.png` — Irena Wolska (51, lekarka nocnego dyżuru)
- `tomasz-wrobel-portrait.png` — Tomasz Wróbel (45, hydraulik, ogrodniczki, czołówka)
- `wanda-rutkowska-portrait.png` — Wanda Rutkowska (58, motornicza linii 4, granatowy mundur i czapka)

### Kluczowe rekwizyty i pojazdy
- `assets/img/props/prop-zosia-sketchbook.png`, `prop-antenna-key.png`, `prop-nina-cassette-recorder.png`, `prop-mila-stopwatch.png`, `prop-antek-map-tube.png`, `prop-wiktor-document-case.png`, `prop-stadium-ticket-stub.png`
- `assets/img/vehicles/vehicle-warsaw-tram-1948.png`, `vehicle-kuba-repair-van.png`, `vehicle-stadium-floodlight-rig.png`

---

## 5. Szablony promptów (gotowe do użycia)

> **Rejestr wszystkich ważnych promptów projektu:** [`PROMPTY.md`](PROMPTY.md) — pełne prompty czatowe do animacji (fabularne 2.5D, pokaz zoomów i przejść bez fabuły, hybryda, poprawki, deploy), rdzeń stylu Final Lock „Tusz 3D” oraz spis pułapek promptowych z QC (m.in. poza „A or B” → 3 dłonie w Mili `#18`, `zero brand text` → wytłoczone słowo ZERO, obcy pasażerowie w tramwaju). Każdy nowy ważny prompt dopisuj do `PROMPTY.md` przed zamknięciem PR.

### A. Keyframe / szeroki kadr klimatyczny (`wide`, `1600×672`)
```text
Single standalone widescreen 2.39:1 cinematic keyframe illustration for the animated series "WARSAW FIVE", matching the exact style, tactile painterly 3D textures, and color palette of the reference images. Semi-realistic stylized 3D animated feature film look (not flat anime, not stock photography, not glossy plastic CGI).

SCENE: <dokładny opis miejsca w Warszawie, planu pierwszego/środkowego/tła, pogody i motywu mapy/pamięci miasta>.
CHARACTERS (optional): <wyłącznie konkretne postacie zgodne z załączonymi referencjami — podaj dokładny strój i proporcje wzrostu — ALBO dalekie sylwetki / brak postaci>.
CAMERA & COMPOSITION: ultra-wide anamorphic 2.39:1 framing, <poziom kamery, linie prowadzące, głębia ostrości, pusta przestrzeń dla skali miasta>.
LIGHTING & COLOR: deep petrol-teal and slate-blue shadows (#1E3B3A, #2B3A42) contrasted with warm golden-amber sodium streetlamps and tungsten practical lights (#E9A03C, #C9932F), subtle atmospheric mist/rain reflections, crisp rim lights.
TEXT / SIGNAGE: <no text, logos, watermarks, or gibberish signs — ALBO dokładny krótki polski napis, np. "PIEKARNIA" lub numer "4">.
```

### B. Kadr scenowy z bohaterami (`wide`, `1600×672`)
Dodaj referencje `full-body` lub `portraits` wszystkich widocznych postaci + `scene-28-the-pads.png` lub `scene-37-the-deck.png`, a w sekcji `CHARACTERS` jasno przypisz każdą osobę po lewej / w środku / po prawej wraz z gestem, emocją, kierunkiem wzroku i charakterystycznym rekwizytem.

### C. Full-body postaci drugoplanowej (`portrait`, `768×1376`)
```text
Single standalone vertical 9:16 character design full-body illustration for the animated series "WARSAW FIVE", matching the exact face, age, hair, and stylized semi-realistic 3D animated feature film rendering of the attached portrait reference. Head-to-toe standing neutral-confident pose with hands visible, authentic weathered everyday clothing suited to Warsaw, standing on a clean dark slate-teal studio gradient backdrop with soft floor shadow, warm amber key light and cool teal rim light. No text, no labels, no turnarounds, single figure only.
```

### D. Rekwizyt lub pojazd (`sheet`, `1408×768`)
Neutralne, ciemne tło studyjne (`#1e252b` gradient), miękki cień kontaktowy, ujęcie trzy czwarte (hero angle), spójne malarskie ślady zużycia (rysy, patyna, kurz), ciepły *key light* + chłodny *rim light*, bez tekstu i bez siatek.

---

## 6. Checklista kontroli jakości (QC)

Przed dodaniem pliku do `project.json` sprawdź każdy obraz:
- [ ] **Jeden kadr** (brak ramek, czarnych pasów letterbox w samym PNG, kolaży, podpisów).
- [ ] **Styl i paleta:** spójny półrealistyczny 3D z fakturą; kontrast *petrol teal ↔ amber* bez przypadkowego fioletu/cukierkowego neonu (chyba że fabularnie uzasadniony).
- [ ] **Postacie on-model:** jeśli bohaterowie są rozpoznawalni, zgadzają się fryzury, kolor skóry, wzrost (Antek najniższy!), stroje i rekwizyty (gogle Kuby, gwizdek Mili, czapka Zosi, okulary Antka, spinki i magnetofon Niny).
- [ ] **Napisy i szyldy:** brak losowych „krzaczków” AI; polskie napisy poprawne ortograficznie. *(Wskazówka do promptów: zamiast dosłownego słowa `zero brand text` przy obiektach typu puszka/etykieta pisz `blank unadorned surface, plain embossed pattern, no letters`, bo generator potrafi dosłownie wytłoczyć słowo „zero”.)*
- [ ] **Anatomia i detale:** dłonie, rowery, szyny tramwajowe, pantografy, odbicia w kałużach.
- [ ] **Dokładny rozmiar:** `python3 tools/fit_frame.py <preset> --check ...` zwraca `OK`.

---

## 7. Nazewnictwo plików i schematy `project.json`

| Kategoria | Wzorzec pliku w `assets/img/` | Klucz w `project.json` |
|---|---|---|
| Keyframes | `keyframes/keyframe-NN-slug.png` | `keyframes[]` (`id`, `title`, `file`, `note`, `title_pl`, `note_pl`) |
| Scenes | `scenes/scene-NN-slug.png` | `scenes[]` (+ `episode`, `act`, `location`, `characters`, `synopsis`, `beats`, `teaser`, `script` oraz `_pl`) |
| Locations | `locations/location-slug-time.png` | `locations[]` |
| Backgrounds | `backgrounds/background-slug.png` | `backgrounds[]` |
| Props | `props/prop-slug.png` | `props[]` |
| Vehicles | `vehicles/vehicle-slug.png` | `vehicles[]` |
| Supporting full-body | `characters/full-body/<slug>-full-body.png` | `supporting[]` |
| **Kadry sceny i aktu (auto-media)** | `assets/media/acts/act-<A>/ep<EE>-sc<SS>-<scene-id>/a<AA>-e<EE>-s<SS>-<KK>-<opis>.png` | **automatycznie** → `tools/build_media.py` (przypina się do `#acts`, `#library` i dossier sceny!) |
| Media ogólne aktu (auto-media) | `assets/media/acts/act-<1\|2\|3>/act<A>-ep<EE>-<opis>.png` | automatycznie → `tools/build_media.py` |

### Standard nazewnictwa auto-kadrów sceny (Odcinki 1–12)
Format pliku: **`a{ACT:02d}-e{EP:02d}-s{SCENE:02d}-{SHOT:02d}-{slug}.png`**
- `a01` = Akt I, `e01` = Odcinek 1, `s01` = Scena 01, `01` = numer ujęcia w scenie, `slug` = krótki angielski opis.
- **Odcinek 1 (Akt I):**
  - Scena 01 (*Nocny tramwaj*, `tram-chase`): `assets/media/acts/act-1/ep01-sc01-tram-chase/a01-e01-s01-01-slug.png`
  - Scena 13 (*Stół w kuchni*, `kitchen-table`): `assets/media/acts/act-1/ep01-sc13-kitchen-table/a01-e01-s13-01-slug.png`
- Opcjonalny plik **`captions.json`** w tym samym folderze dodaje własne tytuły i opisy **PL/EN** (`title`, `title_pl`, `note`, `note_pl`). Bez niego tytuł powstaje sam z nazwy pliku (po odcięciu prefiksu `a01-e01-s01-01-`).
- Dokładna ścieżka dla **każdej z 37 scen** jest też widoczna bezpośrednio na jej karcie w **Bibliotece scenariusza (`#library`)**.
- Uwaga: `tools/build_media.py` używa wyłącznie biblioteki standardowej Pythona (bez Pillow), bo GitHub Actions uruchamia go przy każdym wdrożeniu na Pages.

Przykładowy wpis w `assets/data/project.json` → `keyframes[]`:
```json
{
  "id": "the-rain-over-powisle",
  "title": "Rain Over Powiśle",
  "file": "keyframes/keyframe-11-the-rain-over-powisle.png",
  "note": "Short evocative English caption describing the beat.",
  "title_pl": "Deszcz nad Powiślem",
  "note_pl": "Krótki, obrazowy polski podpis opisujący moment."
}
```

---

## 8. Komendy integracji i weryfikacji (krok po kroku)

```bash
# 1. Przycięcie nowych oryginałów do dokładnego rozmiaru
python3 tools/fit_frame.py wide assets/img/keyframes/keyframe-11-*.png

# 2. Przebudowa miniatur (720px, 1400px @2x), pełnych WebP i image-manifest.json
python3 tools/build_assets.py

# 3. Jeśli dodano pliki w assets/media/acts/ (karmi index.html ORAZ catalog.html — zachowuje daty `added` i buduje `latest[]`)
python3 tools/build_media.py

# 4. Jeśli dodano/zmieniono sceny w project.json
python3 tools/build_scenario.py

# 5. Przy zmianach CSS/JS podbij ?v=YYYYMMDDn w index.html i catalog.html; zaktualizuj liczniki w README.md

# 6. Walidacja kompletności assetów (0 braków, 0 sierot)
node tools/check_assets.mjs

# 7. Testy E2E (wymaga działającego lokalnego serwera HTTP, np. na porcie 8000)
node tests/e2e.mjs http://127.0.0.1:8000/

# 8. OBOWIĄZKOWA publikacja na GitHub Pages na końcu każdej paczki
git add <zmienione-pliki>
git commit -m "Opis paczki (+N grafik)"
git push origin <bieżąca-gałąź>
gh pr create --base main --head <bieżąca-gałąź> --title "..." --body "..."
gh pr merge <numer-PR> --merge
gh run watch "$(gh run list --branch main --limit 1 --json databaseId --jq '.[0].databaseId')" --exit-status
```

> **Live po deployu:**
> - Portfolio: `https://adrianmikigo-cloud.github.io/04/`
> - Podstrona **Slider + Najnowsze + Katalog**: `https://adrianmikigo-cloud.github.io/04/catalog.html`

---

## 8a. Nowe multimedia wideo (MP4) — identyczny łańcuch publikacji (Pages + portfolio + katalog)

WORKFLOW.md pozostaje schematem **grafik**, ale łańcuch publikacji jest wspólny — to ten sam obowiązkowy proces co paczka grafik, tylko we/wy to wideo. Produkcję filmów prowadzi [`ANIMATION_WORKFLOW.md`](ANIMATION_WORKFLOW.md); ten rozdział opisuje wyłącznie **publikację gotowego MP4 na stronę i do katalogu**.

1. **Drop-zone (auto-media):** gotowy MP4 (np. z Testu animacji) skopiuj do `assets/media/acts/act-<A>/` pod nazwą `a<AA>-e<EE>-s<SS>-<KK>-<slug>.mp4`, a obok **identyczny stem `.png`** (lub `.jpg`) jako poster — zwykle ten sam master, z którego renderowano film. Uruchom `python3 tools/build_media.py`:
   - MP4 trafia do `assets/data/media-manifest.json` w `acts.<A>.videos[]` (pole `poster` = stem-poster),
   - manifest (`counts`, `latest[]`, daty `added`) regeneruje się automatycznie; poster = stem-named image.
2. **Katalog / slider (`catalog.html`):** `assets/js/catalog.js` wczytuje `acts[*].videos[]` i renderuje je jako karty **FILM** (plakietka + data); odtwarzanie **inline** w sliderze i w lightboxie (element `<video>` obok `<img>`, muted + `playsinline`); poster z manifestu; źródło pliku = pełny MP4; karta linkuje do sceny (`#library-<sceneId>`) i do pobrania MP4.
3. **Cache-bust** `?v=YYYYMMDDn` w `index.html` i `catalog.html` przy każdej zmianie CSS/JS.
4. **Walidacja i publikacja** — identyczna jak sekcje 6 i 8: `node tools/check_assets.mjs` → commit → push → PR do `main` → `gh pr merge <nr> --merge` → `gh run watch <run-id> --exit-status` do `success` → `fetch_page` na żywym URL → podaj linki: portfolio, katalog, odtwarzacz (jeśli film pochodzi z testu animacji: `…/ANIMATION_TEST/<NN>-<slug>/`) oraz bezpośredni MP4.
5. **Awaria deployu Pages („Deployment failed, try again later”):** build i upload artefaktu mogą zakończyć się sukcesem, a krok deploy odpaść po stronie GitHuba — to nie blokada paczki. **Nie zgłaszaj „gotowe”** bez zweryfikowanego żywego URL; ponów (`gh run rerun <run-id> --failed`), sprawdź ponownie przez `fetch_page`; po kilku nieudanych próbach raportuj uczciwie i pozostaw re-run użytkownikowi / administratorowi repo.

**MP4 w katalogu ≠ zamiennik odtwarzacza testu:** pełna strona odtwarzacza (rozdziały, raport, weryfikacja) zostaje w `ANIMATION_TEST/<NN>-<slug>/` — katalog pokazuje ten sam film inline jako kartę auto-media.

---

## 8b. Jeden build i kontrola integralności (Faza 0 systemu)

Od 2026-12-08 cały site buduje się jedną komendą, a deploy nie ruszy, dopóki
kontrole nie przejdą. To zastępuje pamięć o pięciu osobnych skryptach.

```bash
python3 tools/build_all.py            # media → video → flow → city-reborn → studio → shots → check
python3 tools/build_all.py --publish  # + .pages-out (artefakt Pages, ~1 GiB)
python3 tools/build_all.py --list     # lista kroków
python3 tools/build_all.py --only media,check --dry-run
```

- **`tools/build_all.py`** — wywołuje generatory w tej samej kolejności co
  `.github/workflows/pages.yml`. Krok `studio-thumbs` jest opcjonalny (wymaga
  Pillow, którego nie ma na runnerze CI) — jego brak nie blokuje publikacji.
- **`tools/check_site.py`** — kontrola przed uploadem: każdy `src`/`poster`
  manifestu istnieje na dysku, wpisy `captions.json` wskazują na pliki, allow-lista
  nie ma martwych pozycji, lokalne linki w HTML prowadzą do istniejących plików,
  budżet Pages < 1 GiB, a każda opublikowana strona jest zarejestrowana w
  `assets/data/nav.json` (inaczej jest sierotą). Błędy przerywają deploy,
  ostrzeżenia nie.
- **`assets/data/nav.json`** — kanon modułów site'u (23 strony). Każda nowa
  strona musi tu dostać wpis; inaczej `check_site` zgłosi sierotę.
- **`tools/build_shots.py`** → **`assets/data/shots.json`** — kanon kadrów
  generowany z `project.json#keyframes` (112 wpisów: tytuły PL/EN, opisy, WebP
  i master PNG). Strona `keyframes/` **nie trzyma już listy w HTML** — 63 KB
  markupu zastąpione jednym `fetch()`. Analogicznie `heroes/` czyta
  `assets/data/heroes.json` (5 postaci + cechy PL). Nowy kadr dodany do
  `project.json` pojawia się na stronie po samym `build_all`.

Szum, nie regresja: `build_video_manifest.py` zapisuje znacznik czasu, więc
`assets/data/video-manifest.json` zawsze pojawia się w `git status`. Jeśli poza
timestampem nic się nie zmieniło — `git checkout -- assets/data/video-manifest.json`.

---

## 9. Dziennik paczek (historia generacji)

| Paczka | PR | Kategoria | Zakres | Liczba nowych | Suma w galerii |
|---|---|---|---|---:|---:|
| #1 | #4 | Scenes (dzieci + dorośli) | `scene-28` – `scene-37` | 10 | 128 (+23 extras) |
| #2 | #5 | Keyframes | `keyframe-01` – `keyframe-10` | 10 | 161 |
| #3 | #8 | Keyframes | `keyframe-11` – `keyframe-20` | 10 | 171 |
| #4 | #8 | Keyframes (sekwencja otwarcia / Metro nocą → Scena 01) | `keyframe-21` – `keyframe-25` | 5 | 176 |
| #5 | 2026-12-06 | Auto-media Odc. 1 · Akt I (`ep01-sc01-tram-chase` + `ep01-sc13-kitchen-table`) | `a01-e01-s01-01..05`, `a01-e01-s13-01..05` | 10 | 176 (+27 media aktów/scen) |
| #6 | 2026-12-06 | Auto-media Odc. 2 · Akt I (`ep02-sc02-workshop-discovery` + `ep02-sc14-old-photograph`) | `a01-e02-s02-01..04`, `a01-e02-s14-01..04` | 8 | 176 (+35 media aktów/scen) |
| #7 | #12 | Auto-media Odc. 3 · Akt I (**komplet Aktu I!** `ep03-sc08-scene-08` + `ep03-sc15-record-room`) | `a01-e03-s08-01..05`, `a01-e03-s15-01..04` | 9 | 176 (+44 media aktów/scen = **220** łącznie) |
| #8 | #19 | Auto-media wideo (Test 02) + dokumentacja łańcucha Pages/catalog dla MP4 | `act1-e01-s01-05-the-unmapped-bridge.mp4` (+ poster PNG) + sekcja 8a / krok 8 w `ANIMATION_WORKFLOW.md` | 1 film + 1 poster | 176 + 45 + 1 video = **221** (+1 video) |
| #9 | #20 | Logo serii — Runda 1 (`assets/media/logos/` + `tools/build_logo_boards.py`) | 10 logo (`WARSAW MAP` #01–#05 + `WARSZAWA MAPA` #06–#10) + 4 plansze zbiorcze (`board-01..04`) | 14 (10 gen + 4 plansze) | 176 + 45 + 14 = **235** (+1 video) |
| #10 | #21 | Logo serii — Runda 2 + Mega-plansza (`assets/media/logos/`) | 10 nowych logo (style 06–10: emalia, wycinanka 3D, akwarela, metro, jasny lak; `#11–#20`) + 4 plansze (`board-05..08`, w tym Mega 20) | 14 (10 gen + 4 plansze) | 176 + 45 + 28 = **249** (+1 video = **250** w katalogu) |
| #11 | #22 | Auto-media · **motyw mapy** — 4 lokacje (map room, Rakowiecka, survey archive, construction wall) + 2 plansze (map table, night stop) | `location-map-room-night`, `location-rakowiecka-night`, `location-archive-map-wall`, `location-construction-wall-map`, `background-map-table-plate`, `background-tram-stop-map-night` | 6 | 182 oryginałów + 45 media + 28 logo = **255** (+1 video = **256** w katalogu) |
| #12 | #23 | Wybrany kierunek logo — **Styl #02 bez ramki + prawdziwa przezroczystość RGBA** (`tools/extract_transparent_logos.py`) | 4× ciemne plansze bez ramki (`02b` kompas + `02c` iglica PKiN, EN/PL) + 4× czyste PNG 32-bit RGBA (`*-transparent.png`) + 4× RGBA z halo mapy (`*-map-transparent.png`) + plansza testowa `board-09-style02-frameless-pack.png` | 13 (4 dark + 8 RGBA + 1 board) | 182 + 45 + 41 = **268** (+1 video = **269** w katalogu) |
| #13 | #24 | Auto-media Ścena 01 · Akt I (**„czwórka” 1948**) — wnętrze tramwaju: wspólne ujęcia piątki, perspektywy, nocna Warszawa za oknami (kadry wyłącznie z pierwszej sceny) | `a01-e01-s01-06`, `-08`, `-09`, `-11`, `-13`, `-14`, `-15` (3 kadry odrzucone w QC: `s01-07`, `-10`, `-12` — obcy pasażerowie w tle; regen w kolejnej turze) | 7 | 182 oryginałów + 52 media + 41 logo = **275** (+1 video = **276** w katalogu) |
| #14 | #25 | **Casting postaci — Runda 1** (`assets/media/characters/` + `tools/build_character_boards.py`) | 5 głównych bohaterów (Zosia, Kuba, Mila, Antek, Nina) × 2 spójne style (`v01-painterly-ink` 5/5 PASS + `v02-cinema-3d` 3 czyste 3D PASS, Zosia 2.5D, Kuba `#07` oznaczony do regen.) + 3 plansze porównawcze (`board-char-01..03.jpg`) | 13 (10 PNG + 3 plansze) | 182 + 52 + 41 + 13 = **288** (+1 video = **289** w katalogu) |
| #15 | #26 | Auto-media wideo (**Test 04 — Nocny tramwaj „Czwórka”**, odc. 1, sc. 01) | `a01-e01-s01-90-nocny-tramwaj-czworka.mp4` (slot 90 poza numeracją grafik `01..15`) + poster JPG (f196 z renderu) + `act-1/captions.json` (PL/EN) + odtwarzacz Testu 04 | 1 film + 1 poster | 182 + 53 + 41 + 13 = **289** (+2 video = **291** w katalogu) |
| #16 | #27 | Auto-media Ścena 01 · Akt I — **Train on the Bridge** (klip dostarczony przez użytkownika) × logo `logo-en-02c-spire-map-transparent` (styl #02c, 32-bit RGBA): 3 warianty wideo + stem-postery (prosty overlay, fade in/out, mięcci cień) | `a01-e01-s01-16-train-bridge-bug.mp4` (watermark dolny prawy róg), `a01-e01-s01-17-train-bridge-reveal.mp4` (wyśrodkowany reveal), `a01-e01-s01-18-train-bridge-endcard.mp4` (karta końcowa, fade z czerni) | 3 MP4 + 3 postery | 182 oryginałów + 56 media + 41 logo + 13 character-casting = **292** (+5 MP4 = **297** w katalogu) |
| #17 | #28 | **Casting postaci — Runda 2: Style C i D + wspólne plansze** (`assets/media/characters/` + `tools/build_character_boards.py --round2`) | 5 głównych bohaterów × 2 nowe style (wyłącznie ref `palette-lock.png`, świeże pozy): `v03-arcane-painted` (C — dojrzały olej Fortiche/Arcane, **5/5 PASS ★**) + `v04-anime-europa` (D — cel-shading anime/BD, **4/5 PASS**, Mila `#18` jawnie oznaczona QC: 3. dłoń — do regen.) + 4 plansze (`board-char-04..07.jpg`: R2 5×2, MEGA 5×4 20 portretów, 4 wspólne lineupy drużynowe ze skalą wzrostu i logo Styl #02 RGBA, arkusz 1:1 4 style) | 14 (10 PNG + 4 plansze) | 182 + 56 + 41 + 27 = **306** (+5 MP4 = **311** w katalogu) |
| #18 | #29 | Auto-media Ścena 01 · Akt I — **Train on the Bridge · logo sting** (animacja: intro logo fade/zoom/glow → klip z bugiem → end-card; zero klatek AI) | `a01-e01-s01-19-train-bridge-logo-sting.mp4` (+ stem-poster `a01-e01-s01-19-train-bridge-logo-sting.png`) | 1 MP4 + 1 poster | 182 oryginałów + 57 media + 41 logo + 27 character-casting = **307** (+6 MP4 = **313** w katalogu) |
| #19 | 2026-12-06 | **FINAL LOCK · Wariant „Tusz 3D” (Ink-3D / 2.5D)** — ujednolicenie piątki + Biblia Zosi (`assets/media/characters/ink3d/` + `tools/build_character_boards.py --ink3d`) | Zablokowany shader na bazie Zosi `#06` (aksamitne 3D + cienki kontur espresso): 4 nowe ujednolicone portrety master (`kuba`, `mila`, `antek` [zregenerowany bez cross-hatchingu], `nina` — **5/5 PASS**) + Zosia: `view-profile` (90°), `view-back3q` (tył 3/4), `view-fullbody` (pełna sylwetka), `expr-laugh` (szczery śmiech) + 3 plansze (`board-ink3d-01..03.jpg`: Final Lock Piątki + skala wzrostu, PRZED/PO 5×3, Biblia Zosi #01). *(Slot #10 `zosia-expr-resolve` odrzucony przez filtr treści — przechodzi na slot #1 kolejnej tury.)* | 11 (8 JPG + 3 plansze, `5.2 MB`) | 182 + 57 + 41 + 38 = **318** (+6 MP4 = **324** w katalogu) |
| #20 | #32 | Auto-media wideo (**Test 05 — Warszawa w świetle**, przekrojowy pokaz zoomów i 9 przejść bez fabuły, 28 s, 90 BPM) | `act1-anim05-warszawa-w-swietle.mp4` + poster JPG (f614 z renderu) + nowy klucz PL/EN w `act-1/captions.json` (bez zmiany starych wpisów) + odtwarzacz Testu 05 | 1 film + 1 poster | 182 oryginałów + 58 media + 41 logo + 38 character-casting = **319** (+7 MP4 = **326** w katalogu) |
| #21 | #34 | **Wygląd strony — 8 układów × 8 kolorystyk** (dock bottom-right na index + catalog; `data-theme`/`data-layout` na `<html>`, localStorage `wf-theme`/`wf-layout`, inline head bootstrap, meta theme-color sync; PL/EN) | `assets/css/themes.css`, `assets/js/switcher.js`, inline bootstrap w `index.html`/`catalog.html`, rozszerzone `tests/e2e.mjs` (+14) i `color-mix()` refactor tintów białych → ink-relative | — | 182 + 58 media + 41 logo + 38 casting = **319** (+7 MP4 = **326** w katalogu) — bez zmian liczby assetów |
| #22 | #35 | **Katalog — nowa sekcja „Wideo“** (dedykowany dział filmów na `catalog.html`; siatka plakatów 16:9 z przyciskiem play → lightbox z odtwarzaczem; kolejność chronologiczna produkcji; link w nav; PL/EN; e2e pokrywa sekcję + odtwarzanie) | `catalog.html` (sekcja `#videos` + nav), `assets/js/catalog.js` (`renderVideos`, `videoCardHtml`, `itemsForScope('videos')`, klucze i18n, fix `play().catch` uncaught TypeError), `assets/css/catalog.css` (`.video-*`), `tests/e2e.mjs` (+6 → **154**) | — | 182 + 58 media + 41 logo + 38 casting = **319** (+7 MP4 = **326** w katalogu) — bez zmian liczby assetów || #23 | 2026-12-07 | **Keyframes — motyw mapy i miasta (Akt II/III)** (`assets/img/keyframes/` + `assets/data/project.json`) | `keyframe-26` – `keyframe-35` (The Second Map, The Missing Bridge at Dawn, Five on the Rooftop, Rain Street Tram Lights, Archive Floating Pages, Stadium Gates at First Light, The Courtyard Map Drawn, The River Carries the Bridge, The Station That Shouldn't Be, Walking Toward the Horizon) | 10 | 182 oryginałów + 58 media + 41 logo + 38 casting = **319** (+7 MP4 = **326** w katalogu; keyframeów: **35**) |
| #24 | 2026-12-07 | **Keyframes — postacie (ref char-01…char-05, styl `v02-cinema-3d`)** (`assets/img/keyframes/` + `assets/data/project.json` + `assets/media/characters/char-01..05`) | `keyframe-36` – `keyframe-45` (Zosia Sketches the Bridge, Kuba at the Tram Stop, Mila Counts the Turns, Antek Records at the River, Nina Unfurls the Map, Five on the Night Tram, Zosia & Kuba at the Archive Map Table, Mila & Antek on the Rooftop at Dawn, Nina & Zosia Walk the Map, Five at the Stadium Gates) — 5 solo + 5 grupowe, wszystkie 1600×672, DNA postaci: `v02-cinema-3d` (896×1200) × ratio ref `keyframe-25-the-pencil-moves-alone.png` | 10 | 182 oryginałów + 58 media + 41 logo + 38 casting = **319** (+7 MP4 = **326** w katalogu; keyframeów: **45**) |
| #25 | 2026-12-07 | **Keyframes — postacie, styl Arcane / Fortiche (ref char-01…char-05, `v03-arcane-painted`)** (`assets/img/keyframes/` + `assets/data/project.json` + `assets/media/characters/char-01..05`) | `keyframe-46` – `keyframe-55` (Zosia Draws the Bridge at Dusk, Kuba Waits Under the Streetlamp, Mila Counts the Rooftop Turns, Antek Records the River Night, Nina Unfurls the Map in the Hall, Five in the Courtyard at Dusk, Zosia & Kuba on the Bridge at Dusk, Mila & Antek on the Night Tram, Nina & Zosia on the Dawn Rooftop, Five at the Stadium at Dusk) — 5 solo + 5 grupowe, wszystkie 1600×672, malarski styl Arcane/Fortiche (olej, faktura, gradienty) × DNA postaci `v03-arcane-painted` (896×1200) × ratio ref `keyframe-25-the-pencil-moves-alone.png` | 10 | 182 oryginałów + 58 media + 41 logo + 38 casting = **319** (+7 MP4 = **326** w katalogu; keyframeów: **55**) |
| #26 | 2026-12-07 | **Keyframes — postacie, styl Arcane / Fortiche (druga porcja, ref char-01…char-05, `v03-arcane-painted`)** (`assets/img/keyframes/` + `assets/data/project.json` + `assets/media/characters/char-01..05`) | `keyframe-56` – `keyframe-65` (Zosia Draws the Night Bridge, Kuba Traces the Map at the Crossing, Mila Counts the Stairs of the House, Antek Records the Courtyard Echo, Nina Reads the Map by the Lamp, Five on the Rooftop Under the Stars, Zosia & Mila on the Chalk Street, Kuba & Antek on the Night Bridge, Nina & Antek at the Archive Table, Five on the Night Street Walk) — 5 solo + 5 grupowe, wszystkie 1600×672, malarski styl Arcane/Fortiche × DNA postaci `v03-arcane-painted` (896×1200) × ratio ref `keyframe-25-the-pencil-moves-alone.png` | 10 | 182 oryginałów + 58 media + 41 logo + 38 casting = **319** (+7 MP4 = **326** w katalogu; keyframeów: **65**) |
| #27 | 2026-12-07 | **Keyframes — postacie, styl Arcane / Fortiche (trzecia porcja, ref char-01…char-05, `v03-arcane-painted`)** (`assets/img/keyframes/` + `assets/data/project.json` + `assets/media/characters/char-01..05`) | `keyframe-66` – `keyframe-75` (Zosia Draws the Missing Bridge, Kuba and the Tram Number, Mila Counts the Street Turns, Antek Records the Tram Ride, Nina Pins the Map to the Wall, Five at the Night Tram Stop, Zosia & Antek: The Sketchbook and the Recorder, Kuba & Nina: The Map and the Pins, Mila & Zosia: The Rooftop Count, Five Walking to the Bridge at Night) — 5 solo + 5 grupowe, wszystkie 1600×672, malarski styl Arcane/Fortiche × DNA postaci `v03-arcane-painted` (896×1200) × ratio ref `keyframe-25-the-pencil-moves-alone.png` | 10 | 182 oryginałów + 58 media + 41 logo + 38 casting = **319** (+7 MP4 = **326** w katalogu; keyframeów: **75**) |
| #28 | 2026-12-07 | Auto-media wideo (**Test 06 — Keyframe Cinema**, efekt filmowy z istniejących keyframe'ów postaci: Ken Burns zoom-in/out + pany boczne + wchodzący tekst pisany czcionką Kalam, 47,5 s, 1280×540) | `act1-anim06-keyframe-cinema.mp4` + poster JPG (z renderu) + nowy klucz PL/EN w `act-1/captions.json` + odtwarzacz Testu 06 | 1 film + 1 poster | 182 oryginałów + 58 media + 41 logo + 38 casting = **319** (+8 MP4 = **327** w katalogu) |
| #29 | 2026-12-07 | **FLOW — katalog klipów produkcyjnych** (`flow/` + `flow/index.html`; 10 klipów MP4 1280×720 · 24 fps) | Nowa kategoria `category: "flow"` w `assets/data/video-manifest.json` i `media-manifest.json`; plakaty `<stem>.jpg` w `flow/`; zakładka źródła + deck **FLOW** w `catalog.html`, filtr „Klipy FLOW” w `video.html`; strona `flow/` (PL/EN, odtwarzacz inline, wyszukiwanie, pobieranie); `tools/build_video_manifest.py` — odczyt nazw nie-ASCII (`git ls-files -z`) + tabela `FLOW_CLIPS` | 10 MP4 + 10 plakatów + 1 strona | bez zmian liczby grafik; **+10 MP4** w katalogu |
| #30 | 2026-12-08 | **FLOW — naprawa „pustej strony” + kategoria FLOW CLIPS** (`flow/index.html`, `tools/build_flow_page.py`, `tools/build_flow_manifest.py`) | Katalog renderuje się **statycznie** (kafelki `<a href="…mp4">` w HTML + dane inline w `<script id="flowData">`), a `flow.js` tylko dokłada filtry, układy i lightbox. Komunikat po 2,5 s i `<noscript>`, gdy JS nie wstanie. Nowa kategoria **FLOW CLIPS** (10 klipów z `flow/`) w trailer roomie. Usunięte pozycje `*_silent.mp4`, których artefakt Pages nie publikuje (martwe linki). `tests/flow.mjs` (16 sprawdzeń) + oba buildery w `pages.yml` | bez nowych plików mediów | bez zmian liczby grafik; 28 pozycji w katalogu FLOW (18 filmów + 10 klipów) |
| #31 | 2026-12-08 | **CITY REBORN — system odbudowy miast z fotografii archiwalnej** (`city-reborn/`, `tools/city_reborn.py`, `tools/city_reborn_server.py`, `tests/city-reborn.mjs`) | Zdjęcie archiwalne jako referencja (kadr, oś ulicy, bryły) → 3 warianty (historical / modern / future) przez podłączony model (Gemini / OpenAI / ComfyUI, klucz tylko w env); ingest z pomiarem proporcji, perspektywy i sha256; porównanie ORIGINAL/RESTORED, pobieranie, przypisywanie miasta/dzielnicy; mostek lokalny z API (`/api/ingest`, `/api/generate`, `/api/assign`); bez klucza generowanie wyłączone z instrukcją konfiguracji; `publish` dopisuje PNG-i do `pages-keep-png.txt` | 1 płyta + 3 warianty (4 PNG) | bez zmian liczby grafik WARSAW MAP |

### Moduł wideo

`video.html` prezentuje filmy i wersje alternatywne z manifestu `assets/data/video-manifest.json`. Uruchom `python3 tools/build_media.py`: aktualizuje również manifest wideo, a katalog indeksuje filmy spoza drop-zone przez odniesienia do oryginałów, bez kopiowania MP4. Workflow Pages uruchamia builder przed publikacją.

**FLOW (`flow/`)** — trailer room + katalog klipów produkcyjnych. Każdy `.mp4` w `flow/` z plakatem `<stem>.jpg` trafia do manifestu z `category: "flow"` i jest widoczny w czterech miejscach: jako kategoria **FLOW CLIPS** na stronie `flow/`, jako zakładka źródła i deck **FLOW** w `catalog.html`, jako filtr „Klipy FLOW” w `video.html` oraz jako katalog FLOW w `studio/`. Tytuły i opisy PL/EN kuruje tabela `FLOW_CLIPS` w `tools/build_video_manifest.py`; nowy plik bez wpisu nadal działa (tytuł z nazwy pliku).

Strona `flow/index.html` jest **static-first**: `tools/build_flow_manifest.py` buduje `flow/flow.json`, a `tools/build_flow_page.py` wstawia z niego statyczne kafelki i dane inline do HTML — dlatego katalog widać nawet bez JS i bez `fetch`, a awaria skryptu nie zostawia pustej strony. Pozycje `*_silent.mp4` są pomijane, bo artefakt Pages ich nie publikuje.
