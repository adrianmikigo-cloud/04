# WARSAW FIVE — Schemat generowania i publikacji grafik (`WORKFLOW.md`)

Powtarzalny przewodnik produkcyjny dla kolejnych paczek grafik do portfolio **WARSAW FIVE**.
Trzyma spójny styl wizualny, rozpoznawalność postaci, dokładne formaty plików i pełną synchronizację ze stroną.

> **Preferowany tryb pracy (domyślny):** **paczki 5–9 grafik na turę bez wybierania wariantów** (`offer_options: false`), następnie szybki przegląd jakości (QC) i regeneracja wyłącznie wskazanych kadrów. Limit generatora to **10 wywołań na jedną turę** — przy paczce 10 grafik poprawki QC przesuwają 1–2 ostatnie kadry do kolejnej wiadomości. Jeśli użytkownik poprosi o warianty, przełączamy na 2 kandydatów na kadr.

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
5. **Integracja z repozytorium**
   - Zapisz oryginał PNG w `assets/img/<kategoria>/...` (nigdy nie nadpisuj istniejących plików bez powodu).
   - Dopisz wpisy **EN + `_pl`** do `assets/data/project.json`.
   - Przebuduj pochodne WebP i manifest: `python3 tools/build_assets.py`.
   - Przy nowych mediach w aktach: `python3 tools/build_media.py`.
   - Przy nowych/zmienionych scenach: `python3 tools/build_scenario.py`.
   - Zaktualizuj liczniki w `README.md` (tabela *Contents at a glance*).
   - Podbij cache-bust `?v=YYYYMMDDn` przy `site.css` i `site.js` w `index.html`.
6. **Weryfikacja i publikacja**
   - `node tools/check_assets.mjs` → musi zwrócić `N/N declared images complete` i zero sierot.
   - `node tests/e2e.mjs http://127.0.0.1:8000/` → wszystkie testy zielone.
   - Commit na aktywną gałąź, push i PR do `main` (GitHub Pages deployuje automatycznie po merge).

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
- [ ] **Napisy i szyldy:** brak losowych „krzaczków” AI; polskie napisy poprawne ortograficznie.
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

# 3. Jeśli dodano pliki w assets/media/acts/
python3 tools/build_media.py

# 4. Jeśli dodano/zmieniono sceny w project.json
python3 tools/build_scenario.py

# 5. Podbij ?v=YYYYMMDDn w index.html (site.css + site.js) i liczniki w README.md

# 6. Walidacja kompletności assetów (0 braków, 0 sierot)
node tools/check_assets.mjs

# 7. Testy E2E (wymaga działającego lokalnego serwera HTTP, np. na porcie 8000)
node tests/e2e.mjs http://127.0.0.1:8000/
```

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
| #7 | 2026-12-06 | Auto-media Odc. 3 · Akt I (**komplet Aktu I!** `ep03-sc08-scene-08` + `ep03-sc15-record-room`) | `a01-e03-s08-01..05`, `a01-e03-s15-01..04` | 9 | 176 (+44 media aktów/scen = **220** łącznie) |
