# MATERIAŁY ŹRÓDŁOWE: referencje do grafik WARSAW MAP (`MATERIALY_ZRODLOWE.md`)

**Styl i kolor:** **Arcane Oil** (`style-11-arcane-oil`). To ostatnio zatwierdzony styl domu, zablokowany **2026-12-09** (W-06, `assets/data/project.json` → `styleLock`).
**Dotyczy** każdej grafiki WARSAW MAP: ilustracji karty miejsca w atlasie, planszy tła, kadru trasy, kadru mapowego, postaci w lokacji, plakatu i wallpapera.
**Ścieżki** są podane względem katalogu głównego repo. Każdą sprawdzono na dysku 2026-12-10 (baza `main@f0dc071`).
**Ten plik niczego nie generuje.** Zbiera źródła, reguły i luki. Prompty i reguły cytuję z repo dosłownie. Moje propozycje mają dopisek „propozycja” i czekają na decyzję (§8). Jeśli ten plik różni się od pliku źródłowego, obowiązuje plik źródłowy.

---

## 0. Blok do wklejenia (wypełniony szablon)

```text
MATERIAŁY ŹRÓDŁOWE

- Karty postaci: assets/data/heroes.json (5 kart: imię, wiek, rola, 5 cech wyglądu, paleta) oraz assets/data/project.json → characters (bio, dzielnica, znaki rozpoznawcze) i supporting (8 postaci drugoplanowych)
- Referencje wyglądu postaci:
    assets/media/characters/char-01-zosia-v03-arcane-painted.png
    assets/media/characters/char-02-kuba-v03-arcane-painted.png
    assets/media/characters/char-03-mila-v03-arcane-painted.png
    assets/media/characters/char-04-antek-v03-arcane-painted.png
    assets/media/characters/char-05-nina-v03-arcane-painted.png
    cała piątka razem, w pełnej sylwetce: assets/img/styles/style-11-arcane-oil.png
- Przewodnik stylu: STYLE_ARCANE_OIL.md (Arcane Oil, zablokowany 2026-12-09) + wzorzec assets/img/styles/style-11-arcane-oil.png
- Paleta kolorów: STYLE_ARCANE_OIL.md §2 — ambra #E5A340, złoto #F2C879, teal #2E6E6B, atrament #0F1A22, błękit powietrza #274A63, kość/papier #EFE7D8, czerwień akcentu #B23A2E; proporcje 60/30/10 — oraz plansza assets/img/concept-art/palette-lock.png
- Scenariusz: SCENARIUSZ.md (PL) · SCENARIO.md (EN)

Użyj tych materiałów jako referencji podczas tworzenia kadru. Zachowaj spójność postaci, stylu i kolorów. Jeśli plików nie da się odczytać lub nie zostały dołączone do generatora, nie zgaduj ich zawartości — poproś o ich udostępnienie.
```

**Jak dołączać pliki.** Sama ścieżka w tekście nie daje generatorowi dostępu do pliku, więc obrazy trzeba załączyć.

| Kadr | Co załączyć | Źródło reguły |
|---|---|---|
| Jedna postać | portret v03 tej postaci + plansza lub zdjęcie miejsca, **dokładnie 2 referencje** | STYLE_ARCANE_OIL.md §4.1 |
| Grupa | portret v03 każdej widocznej postaci | tak powstały `wallpapers_arcane_oil/PROMPT_*.md` (5 referencji) |
| Bez postaci | zdjęcie geometrii miejsca + wzorzec `style-11-arcane-oil.png` | blokada geometrii: STYLE_ARCANE_OIL.md §4.4; wzorzec stylu to propozycja, bo w repo nie ma pustej planszy, która spełnia lock (§8.10) |
| Pliki tekstowe (karty, scenariusz) | wystarczy wkleić potrzebny fragment do promptu | — |

---

## 1. Gdzie co leży (zweryfikowane ścieżki)

### 1.1 Karty postaci

| Plik | Co zawiera | Status |
|---|---|---|
| `assets/data/heroes.json` | 5 kart `char-01-zosia` … `char-05-nina`: imię, wiek, rola, 5 cech wyglądu, paleta 4 × HEX z nazwami. Dane strony `heroes/index.html`. | główne |
| `assets/data/project.json` → `characters` | bio PL/EN, dzielnica, cechy (chce, boi się, wada, znak rozpoznawczy), głos, paleta 4 × HEX | główne |
| `assets/data/project.json` → `supporting` | 8 postaci drugoplanowych: Jadwiga Nowak (78), Halina Wróblewska (54), Wiktor Baran (17), Radosław Kaczmarek (41), Marek Sowa (41), Irena Wolska (51), Tomasz Wróbel (45), Wanda Rutkowska (58) | główne, ale bez portretów w Arcane Oil (§8.1) |
| `assets/media/characters/EXPANSION-INVENTORY.md`, sekcja „Locki tożsamości” | najdokładniejszy opis cech: blizna Kuby na **prawej** brwi, strony ołówków, toreb i plecaka. Zasada: profilu nie robi się lustrzanym odbiciem. | pomocnicze (styl v01 z tego pliku jest historyczny) |
| `assets/media/characters/captions.json` | opisy portretów v01–v04, w tym pięciu v03 | pomocnicze |
| `WORKFLOW.md` §4 | ściągawka postaci i rekwizytów | ⚠ kolumna „Pliki referencyjne” wskazuje portrety w starszym stylu. Wygląd bierz z v03. |

**Test tożsamości: 5 cech** (STYLE_ARCANE_OIL.md §4.1: włosy, okulary lub akcesorium, kurtka, rekwizyt, kolor akcentu). Cechy pochodzą z `heroes.json` → `traits` i z „Locków tożsamości”. Są zgodne z portretami v03.

| Postać | Włosy | Akcesorium | Kurtka / strój | Rekwizyt | Akcent (paleta `heroes.json`) |
|---|---|---|---|---|---|
| **Zosia Wiśniewska**, 15, Powiśle | rude, długie loki | musztardowy beanie, ołówek za uchem, srebrny półksiężyc na szyi, piegi i plamki farby | katana jeansowa z przypinkami (paleta, gwiazdka), koszulka w granatowo-kremowe paski | szkicownik na spirali, torba na ramię | musztarda |
| **Kuba Nowak**, 16, Praga | buzzcut, blizna na prawej brwi | mosiężne gogle na czole, słuchawki na szyi | oliwkowy bomber z brązowym kożuszkiem na grafitowej bluzie z kapturem, ciemne bojówki | stalowy klucz płaski, smar na dłoniach | oliwka |
| **Mila Kowalczyk**, 15, Ochota | dwa warkocze bokserskie z czerwonymi gumkami | srebrny gwizdek na czarnym sznurku, czarne rękawiczki bez palców | kremowo-karmazynowy dres z lampasami i wysokim kołnierzem | vintage stoper | karmazyn |
| **Antek Zieliński**, 13, Śródmieście, **zawsze najniższy** | rozczochrane, piaskowe; żółty ołówek za uchem | okrągłe okulary w cienkiej oprawce | za duża granatowa parka z kożuszkiem, zielony sweter, beżowe spodnie | oliwkowy plecak z rulonami map, stary plan miasta | granat |
| **Nina Sokołowska**, 16, Praga | naturalne afro, srebrne spinki (księżyc, gwiazdka), złote koła w uszach | pomarańczowe słuchawki na szyi, pierścionki | długi płaszcz w panterkę z futrzanym kołnierzem, czarny golf, musztardowe sztruksy | srebrny magnetofon kasetowy na pasku | pomarańcz |

**Deskryptory do promptu (EN).** Kopia 1:1 z `wallpapers_arcane_oil/PROMPT_01_HEROES_UNITED.md`. Pominąłem tylko pozycje w kadrze z tamtej kompozycji.

```text
Zosia (15): mustard ribbed knit beanie, copper-red curly hair, teal paint smudges on cheek, denim jacket with enamel pins, striped shirt, silver crescent-moon necklace, holding a spiral sketchbook, pencil in hand
Kuba (16): dark buzzcut, brass aviator goggles pushed up on forehead, olive shearling-collar bomber jacket over charcoal hoodie, headphones around neck, holding a steel wrench
Mila (15): twin boxer braids, cream-and-crimson track jacket, silver whistle on cord, black fingerless gloves, holding a vintage stopwatch
Antek (13, shortest): tousled sandy hair, round thin-wire glasses, yellow pencil behind ear, oversized navy sherpa parka over green cable-knit sweater, holding a folded antique paper map, backpack with rolled scrolls
Nina (16): voluminous dark afro with small silver crescent and star hair clips, gold hoop earrings, leopard-print faux-fur coat with brown fur collar, black turtleneck, ochre corduroy trousers, orange headphones around neck, silver cassette player
```

### 1.2 Referencje wyglądu postaci

| Plik | Rola | Format |
|---|---|---|
| `assets/media/characters/char-01-zosia-v03-arcane-painted.png`<br>`assets/media/characters/char-02-kuba-v03-arcane-painted.png`<br>`assets/media/characters/char-03-mila-v03-arcane-painted.png`<br>`assets/media/characters/char-04-antek-v03-arcane-painted.png`<br>`assets/media/characters/char-05-nina-v03-arcane-painted.png` | **Jedyne zatwierdzone portrety piątki.** Styl C „Arcane / Fortiche Oil Painted”, QC PASS 5/5 (`wallpapers_arcane_oil/README.md`). Wskazuje je STYLE_ARCANE_OIL.md §4.1 i używa ich atlas (`warsaw-map/js/world.js`, `warsaw-map/data/media.json`). | PNG 896×1200, ok. 2 MB, w repo |
| `assets/img/styles/style-11-arcane-oil.png` | Cała piątka w pełnej sylwetce, w stylu domu (dach w deszczu, iglica PKiN). To jedyne źródło całych postaci z obuwiem w Arcane Oil. | PNG 1376×768 |
| `assets/media/wallpapers/WALLPAPER_TEAM_*.jpg` | 12 kompozycji zespołu, każda w wersji czystej i `_LOGO`. Wzorzec do porównania przy QC, nie do załączania. | JPEG 1920×1080 |
| `assets/media/scenery/*_arcane.jpg` (10 plików) | Postacie w prawdziwych miejscach Warszawy, wersja Arcane z 2026-12-07 (przed lockiem). Dotyczą m.in. miejsc atlasu `rynek` (scenery-11), `bulwary` (scenery-12 i 20) i `zabkowska` (scenery-13). Kierunek stylu się zgadza, ale paleta nie zawsze (audyt 6,6–24,2%). W `captions.json` są uwagi QC: pseudo-napisy, obuwie. | JPEG |
| `warsaw-map/assets/thumbs/char-01-zosia-v03-arcane-painted.webp` (i cztery pozostałe) | Podglądy v03 w atlasie. Do generacji bierz PNG. | WebP |

**Tylko do sprawdzenia konstrukcji** (tył, profil, skala). Nie są referencją stylu i nie trafiają do generatora. Wynika to ze STYLE_ARCANE_OIL.md: §4.1 dopuszcza dokładnie 2 referencje, a §7 zakazuje mieszania stylów.
- `assets/media/characters/char-01-zosia/full_body/char-01-zosia_turnaround-4views_board.jpg` (analogicznie `char-02-kuba` … `char-05-nina`): przód, tył i oba profile w stylu v01 Painterly Ink.
- `assets/media/characters/ink3d/board-ink3d-01-main-five-final.jpg`: skala wzrostu piątki 151–176 cm, styl Ink-3D.
- `assets/media/characters/ink3d/board-ink3d-03-zosia-production-bible.jpg`: Zosia w pełnej sylwetce, profil, tył i kostium, styl Ink-3D.

**Nie używać jako referencji wyglądu piątki:**
- `char-0N-<imie>-v01-painterly-ink.png`, `-v02-cinema-3d.png`, `-v04-anime-europa.png` w `assets/media/characters/` to pozostałe warianty castingu.
- `assets/img/characters/` (portrety, full-body, turnaroundy, pozy, arkusze min) to starszy styl sprzed locka. Na przykład `assets/img/characters/portraits/zosia-wisniewska-portrait.png` jest fotorealistycznym renderem 3D. Audyt palety przechodzi 0 z 13 portretów i 0 z 15 arkuszy.

### 1.3 Przewodnik stylu

| Plik | Co zawiera |
|---|---|
| `STYLE_ARCANE_OIL.md` | **Jedno źródło prawdy o wyglądzie:** §1 definicja, §2 paleta, §3 kanoniczny blok promptu, §4 przepisy na typy grafik, §5 pipeline, §6 QC (7 punktów), §7 czego nie robimy |
| `assets/img/styles/style-11-arcane-oil.png` | wzorzec wizualny 1376×768; WebP: `assets/img-webp/styles/style-11-arcane-oil.webp` |
| `tools/style_lock.py` | `--list` (typy i paleta) · `--prompt <typ>` (blok promptu z dopiskami typu) · `--audit [--only folder]` (ambra + teal ≥ 12%) · `--status` |
| `assets/data/project.json` → `styleLock` | `id: style-11-arcane-oil`, `since: 2026-12-09`; obejmuje characters, wallpapers, keyframes, locations, backgrounds, scenes, props, concept-art, poster |
| `KEYFRAME_WORKFLOW.md` (W-07) | kadr do Full HD 1920×1080, progi QC palety (§2), szkielet promptu kadrów mapowych (§3) |
| `wallpapers_arcane_oil/` | seria źródłowa stylu: `PROMPT_01_HEROES_UNITED.md` … `PROMPT_12_FAIRGROUND.md`, `README.md`, `index.html` |
| `assets/img/keyframes/keyframe-106-the-closed-stop.png` … `keyframe-112-the-terrace-map.png` oraz `keyframe-92-the-basement-door.png` | pierwsza partia kadrów Full HD w Arcane Oil (W-07); siatka kontrolna: `assets/media/boards/keyframes-arcane-oil-fullhd.png` |

### 1.4 Paleta kolorów

Paleta domu z `STYLE_ARCANE_OIL.md` §2 obowiązuje w każdym kadrze:

| Rola | HEX | Uwagi |
|---|---|---|
| Ambra / światło | `#E5A340` | lampy, okna, rim-light, akcenty |
| Złoto (highlight) | `#F2C879` | tylko w światłach, max ~5% kadru |
| Teal (cień) | `#2E6E6B` | najważniejsza barwa cienia |
| Atrament | `#0F1A22` | najciemniejszy plan, nie `#000` |
| Błękit powietrza | `#274A63` | tło, dalsze plany |
| Kość / papier | `#EFE7D8` | światła na skórze, papier mapy |
| Czerwień akcentu | `#B23A2E` | tylko rekwizyt lub akcent fabularny |

Zasada proporcji: **60% ciemna baza (teal/atrament) · 30% półton · 10% ambra/akcent.** Kadr bez ambry i bez tealu jest poza stylem. Próg audytu: ambra + teal ≥ 12% próbek (`python3 tools/style_lock.py --audit`). Progi 8 / 12 / 18% opisuje `KEYFRAME_WORKFLOW.md` §2.

- `assets/img/concept-art/palette-lock.png` (1600×672; WebP: `assets/img-webp/concept-art/palette-lock.webp`) to plansza z pięcioma pasami barw postaci i gradientem teal → ambra.
- Palety kostiumów postaci są w repo na dwóch listach, **z różnymi wartościami HEX** (§8.4):

| Postać | `project.json` → `characters[].palette` | `heroes.json` → `palette` |
|---|---|---|
| Zosia | `#E9A03C` `#C4552F` `#2E6E6A` `#F2E3C6` | `#C98A2B` musztarda · `#9C4A22` rudość · `#3E5C76` denim · `#E8DCC3` krem |
| Kuba | `#6E7F4B` `#C9A227` `#2B3A42` `#D8CFC0` | `#6B7048` oliwka · `#2B2F33` grafit · `#8A5A33` kożuszek · `#4A4238` cargo |
| Mila | `#B3242B` `#EFE7DD` `#1E3B3A` `#7E8C8D` | `#EFE6D2` krem · `#A31621` karmazyn · `#5C3A21` warkocze · `#FFFFFF` sport |
| Antek | `#2C4A63` `#8C9E6E` `#D9B26A` `#EAE2D6` | `#22384F` granat · `#2E6B46` zieleń · `#C9B18A` beż · `#E8C33C` ołówek |
| Nina | `#C9932F` `#3A2A22` `#7A2E36` `#E6D6BE` | `#C68B4E` panterka · `#D9A441` musztarda · `#1B1B1B` czerń · `#E8710A` pomarańcz |

**To nie są palety grafik**, tylko kolory interfejsu atlasu:
- `warsaw-map/css/tokens.css`: 8 motywów UI;
- kolory kategorii i dzielnic w `warsaw-map/data/locations.json` i `warsaw-map/data/districts.json`;
- filtry kafelków w `warsaw-map/css/app.css`: podkłady Arcane, Oil, Oil Kreskówka, Retro, Relief i sześć jego wariantów.

Nazwy „Arcane” i „Oil” w przełączniku mapy oznaczają filtry CSS na kafelkach Esri/CARTO. Nie są stylem domu.

### 1.5 Scenariusz

| Plik | Co zawiera |
|---|---|
| `SCENARIUSZ.md` | Pełny scenariusz po polsku: postacie (5 + 8), 3 akty, 12 odcinków. Każda scena ma akt, lokację, obsadę, zajawkę, streszczenie, beaty i pełny tekst. Plik jest generowany z `project.json` przez `tools/build_scenario.py`, więc nie edytuj go ręcznie. |
| `SCENARIO.md` | to samo po angielsku |
| `SCENARIO_SCENE_WORKFLOW.md` (W-04) | proces ujęć ze scenariusza; jego styl „cinematic digital realism” zastąpił W-06 |
| `warsaw-map/data/locations.json` → `production` | sceny, postacie i kadry przypisane do każdego z 56 miejsc |
| `warsaw-map/data/routes.json` | 5 tras, 30 przystanków; pole `camera` podaje kierunek kamery dla kadru przystanku |
| `assets/data/shots.json` | 112 kadrów (KEYFRAME) z `project.json` → `keyframes` |
| `warsaw-map/data/world.json` | migawka miejsc gry FIVE VOICES z kotwicami w atlasie |

---

## 2. Co obowiązuje, a co jest historyczne

| Źródło | Data | Status |
|---|---|---|
| `STYLE_ARCANE_OIL.md` + `style-11-arcane-oil.png` + `styleLock` | 2026-12-09 | **obowiązuje**: styl i paleta |
| portrety `char-0N-<imie>-v03-arcane-painted.png` | casting, runda 2 (2026-12-06); potwierdzone w STYLE_ARCANE_OIL.md §4.1 (2026-12-09) | **obowiązuje**: wygląd postaci |
| `PROMPTY.md` B2: „Tusz 3D” (Ink-3D), PR #30 | 2026-12-06 | historyczne, zastąpione przez Arcane Oil |
| `assets/media/characters/EXPANSION-INVENTORY.md`: „v01 Painterly Ink 2D ★” jako kanon nowych ujęć | 2026-12-06/07 | styl historyczny; locki tożsamości nadal przydatne |
| `WORKFLOW.md` §3 (DNA „semi-realistic stylized 3D”) i §5 (szablony A–D) | 2026-12-06 | styl historyczny |
| `SCENARIO_SCENE_WORKFLOW.md`: „cinematic digital realism” | 2026-12-07 | styl zastąpiony przez W-06 |
| `style-01` … `style-10` w `assets/img/styles/` | — | tylko referencje porównawcze (STYLE_ARCANE_OIL.md §7) |

Propozycja kolejności przy sprzeczności: `STYLE_ARCANE_OIL.md` → portret v03 → karty postaci (`heroes.json`, `project.json`) → pozostałe źródła. Wynika z tego, że STYLE_ARCANE_OIL.md nazywa siebie „jednym źródłem prawdy o wyglądzie”.

---

## 3. Kanoniczny blok promptu

Kopia z `STYLE_ARCANE_OIL.md` §3 („kopiuj bez zmian”):

```text
Arcane / Fortiche oil-painted animation style: rich oil-paint texture, visible painterly
brushstrokes, thick impasto highlights, deep layered shadows in teal and ink blue,
warm amber light against cool blue environment, strong dramatic volumetric light,
subtle film grain, painterly reflected light on faces and wet surfaces,
highly detailed, cinematic 16:9 composition.
Colour grading: warm amber (#E5A340) accents over deep teal (#2E6E6B) and ink (#0F1A22),
golden rim light, desaturated midtones, never pure black, never flat plastic shading.
No text, no letters, no watermark, no logo.
```

Według STYLE_ARCANE_OIL.md §3 zawsze dokładasz:
- `no text, no letters, no watermark, no logo` (logo dokleja się w post-processingu, nigdy z generacji),
- `keep each character's exact identity, face, hairstyle, outfit and signature props — do not mix attributes`,
- rozdzielczość docelową i proporcje (`16:9`, `4:5` dla portretów, `9:16` dla telefonu).

Polecenie `python3 tools/style_lock.py --prompt <typ>` wypisuje ten sam blok razem z dopiskami dla danego typu. Jedyna różnica: w piątej linii nie ma „16:9”, bo proporcje podaje osobna linia `Target:`.

---

## 4. Przepisy na grafiki WARSAW MAP

### 4.1 Ilustracja karty miejsca (atlas)
- **Typ:** `location`, prompt: `python3 tools/style_lock.py --prompt location`.
- **Kadr:** 16:9. Karta pokazuje obraz w ramce 16:10 z `object-fit: cover` (`.detail-hero` w `warsaw-map/css/app.css`). Na liście wyników obraz jest kwadratem 38×38 px. Motyw główny trzymaj więc w środku kadru. Ten sam plik trafia do `og:image` strony `warsaw-map/miejsce/<id>/`.
- **Referencje:**
  - zdjęcie lub plan geometrii **tego** miejsca. STYLE_ARCANE_OIL.md §4.4 każe najpierw zablokować geometrię w duchu `assets/img/styles/style-09-architectural-concept-art.png`, a potem malować;
  - propozycja: wzorzec stylu `assets/img/styles/style-11-arcane-oil.png`. Wzorzec ma postacie, więc w prompcie zostaje `No characters` (§8.10).
- **Zdjęcia geometrii w repo:** są tylko trzy: `assets/img/reference/drone-srodmiescie.png`, `assets/img/reference/reference-national-stadium-aerial.jpg` i `assets/img/reference/reference-stadium-facade-study.png`. Przy innych miejscach poproś o zdjęcie (§7).
- **Dopiski typu** z `style_lock.py`: `No characters — reusable painted plate.` · `Atmospheric perspective: less contrast and more air than the foreground.`
- **Miejsce prawdziwe** (`precision: exact` lub `approx`): architektura i geografia muszą być rozpoznawalne. Linia z promptu karty: `Respect the recognizable architecture and geography of the location.`
- **Miejsce fikcyjne** (`precision: fiction`): wygląd bierzesz ze sceny w `SCENARIUSZ.md`. Linia z promptu karty: `Fictional location in the WARSAW FIVE universe; not a documentary reconstruction.`
- **Zapis:**
  1. master: `assets/img/locations/location-<slug>.png`;
  2. `python3 tools/build_assets.py` tworzy `assets/img-webp/locations/location-<slug>.webp`;
  3. w `warsaw-map/data/locations.json` ustaw `"image": "../assets/img-webp/locations/location-<slug>.webp"` (ścieżka względem `warsaw-map/`).
- **Zasada atlasu** (`warsaw-map/ARCHITECTURE.md` §3): obraz przedstawia to konkretne miejsce („Nie wstawiamy zdjęć „podobnych””). Gdy obrazu brak, pole ma wartość `null`, a karta pokazuje glif kategorii.
- **Kolejka:** 38 miejsc bez ilustracji (§8.7).

### 4.2 Plansza tła (plate do dialogów)
- **Typ:** `background`, kadr 16:9, bez postaci.
- **Dopisek:** `Painted interior/exterior plate without characters, built for staging dialogue.`
- **Zapis:** `assets/img/backgrounds/`, wpis w `project.json` → `backgrounds`.

### 4.3 Kadr przystanku trasy (Cinematic Tour)
- **Typ:** `keyframe` (W-07), 16:9, docelowo **1920×1080**.
- **Dopiski:** `One clear focal point, one leading line, light leading the eye.` · `Readable in one second — a film still, not an illustration.`
- **Kamera:** pole `camera` przystanku w `warsaw-map/data/routes.json`. Przykład: `Dolly wzdłuż pomostu, 35 mm, rzeka w kadrze.` (trasa `praga-i-wisla`, przystanek `most-slasko-dabrowski`).
- **Referencje:** ilustracja karty tego miejsca (4.1) + `style-11-arcane-oil.png`. Kadr z postacią opisuje 4.5.
- **Zapis:**
  1. surowy PNG 1376×768: `assets/media/keyframes/keyframe-NNN-<slug>.png`;
  2. `python3 tools/keyframe_fullhd.py render --only NNN` zapisuje Full HD do `assets/img/keyframes/` i robi WebP oraz QC;
  3. wpis w `project.json` → `keyframes`, potem `python3 tools/build_shots.py`;
  4. powiązanie z miejscem: pole `production.shots` w `locations.json` albo przypisanie w `warsaw-map/production.html`.

### 4.4 Kadr mapowy z góry
- **Typ:** `keyframe`, 16:9, **bez postaci**.
- **Dopiski** z `KEYFRAME_WORKFLOW.md` §3: `TOP-DOWN FULL-SCREEN MAP SHOT, 16:9`.
  - materiał: `aged map paper`, `ink street grid`, `painterly impasto`;
  - światło: `warm amber line / lamp glow` kontra `deep teal shadow in the paper folds`;
  - `no characters`.
- **Wzorce w stylu domu:** `assets/img/keyframes/keyframe-106-the-closed-stop.png` … `assets/img/keyframes/keyframe-112-the-terrace-map.png`.
- Nie naśladuj podkładów atlasu (Satelita, Arcane, Oil, Retro, Relief). To filtry kafelków, nie malarstwo.

### 4.5 Postać lub grupa w lokacji
- **Typ:** `scene` (folder `assets/img/scenes/`, wpis `project.json` → `scenes`) albo `keyframe`, jeśli kadr należy do serii.
- **Dopisek typu:** `A story beat: staged characters inside a painted set, cinematic light.`
- **Linia tożsamości** z `style_lock.py`: `Keep each character's exact identity, face, hairstyle, outfit and signature props — do not mix attributes between characters, do not omit anyone.`
- **Referencje:**
  - jedna postać: dokładnie 2, czyli portret v03 i plansza miejsca;
  - grupa: portret v03 każdej widocznej postaci plus deskryptory EN z §1.1.
- **Obsada miejsca:** pole `production.characters` w `warsaw-map/data/locations.json`. Na przykład miejsce `pkin` ma przypisane `char-01-zosia` i `char-02-kuba`.
- **Pułapki wykryte w QC** (`PROMPTY.md` B3):
  - opisuj osobno lewą i prawą dłoń, nigdy pozy „A or B” (taka poza dała trzy dłonie);
  - Antek jest zawsze najniższy;
  - we wnętrzu tramwaju: `only the named five kids visible, no background passengers, no strangers outside the windows`;
  - spokojne emocje opisuj neutralnie: `calm determined expression, steady gaze, relaxed shoulders`;
  - zamiast `zero brand text` pisz `blank unadorned surface, plain embossed pattern, no letters`.
- **Postać drugoplanowa:** nie ma referencji w Arcane Oil, więc zapytaj (§7, §8.1).

### 4.6 Plakat / key art WARSAW MAP
- **Typ:** `poster`, kadr 2:3 lub 9:16.
- **Dopiski:** `Triangular poster composition, empty space reserved for typography.` · `Typography is NEVER part of the generation — added by hand.`
- **Logo:** wyłącznie w post-processingu, z kanału alfa. Zatwierdzone: `assets/media/logos/logo-en-02c-spire-transparent.png`; wersja PL: `assets/media/logos/logo-pl-02c-spire-transparent.png`.
- **Zapis:** `assets/img/poster/`, wpis w `project.json` → `poster`.
- **Zrzut mapy z atlasu** (przycisk eksportu PNG) to kafelki Esri/CARTO, a nie grafika Arcane Oil. Atlas pokazuje atrybucję dostawcy w rogu mapy. Jeśli zrzut trafia na plakat, zachowaj ją także tam.

### 4.7 Wallpaper zespołu
- Reguły: STYLE_ARCANE_OIL.md §4.2 i `WALLPAPER_WORKFLOW.md` (W-03). Wszystkie pięć postaci jest widoczne.
- Pipeline:
  1. generacja 1376×768;
  2. upscale Lanczos do 3840×2160 + UnsharpMask;
  3. logo `assets/media/logos/logo-en-02c-spire-transparent.png` z alfy: 26% szerokości, prawy dolny róg, miękki cień.
- Wersje web: `assets/media/wallpapers/WALLPAPER_TEAM_NN_*_LOGO.jpg`, w parze z logo i bez.
- Wzór promptu: `wallpapers_arcane_oil/PROMPT_01_HEROES_UNITED.md`.

---

## 5. Pipeline od promptu do atlasu

```bash
python3 tools/style_lock.py --prompt location          # 1. blok promptu dla typu
# 2. generacja 1376×768 poza repo, z załączonymi referencjami (§0)
# 3. upscale: keyframe → python3 tools/keyframe_fullhd.py render --only NNN
#             pozostałe → Lanczos do 1920×1080 + UnsharpMask (STYLE_ARCANE_OIL.md §5, krok 3)
python3 tools/build_assets.py                          # 4. WebP + miniatury + image-manifest.json
python3 tools/style_lock.py --audit --only locations   # 5. QC palety (ambra + teal ≥ 12%)
# 6. dane: warsaw-map/data/locations.json → image; project.json → keyframes / scenes / backgrounds / poster
python3 tools/build_all.py                             # 7. shots, media.json, strony miejsc, check_warsaw_map, galeria, check_site
git add -f assets/img/locations/location-<slug>.png    # 8. .gitignore ignoruje NOWE pliki w assets/img/ (istniejące 275 są śledzone)
```

---

## 6. QC: lista kontrolna

Punkty 1–7 to STYLE_ARCANE_OIL.md §6:
1. Czy w kadrze jest **ambra** i **teal**? (audyt palety: `tools/style_lock.py --audit`)
2. Czy widać pędzel (fakturę), a nie gładki render?
3. Czy cień jest morski lub atramentowy, a nie czarny ani szary?
4. Czy postacie zachowały **tożsamość** (5 cech z §1.1) i nikt nie zniknął?
5. Czy detal nie zagłusza kompozycji (jeden punkt uwagi)?
6. Czy generator nie dodał tekstu, logo ani znaku wodnego? Dotyczy to też pseudo-napisów na szyldach i tablicach, na które zwracały uwagę QC w `assets/media/scenery/captions.json`.
7. Czy plik jest w rejestrze (`project.json` / `flow.json` / `wallpapers_arcane_oil/index.html`) i ma miniatury?

Dodatkowo dla WARSAW MAP:

8. Czy ilustracja przedstawia dokładnie to miejsce, a fikcja nie udaje dokumentu?
9. Czy motyw jest czytelny po przycięciu do 16:10 i w kwadracie 38×38 px?
10. Czy `python3 tools/check_warsaw_map.py` przechodzi (każde `image` istnieje na dysku)?
11. Czy prompty wideo (Flow/Veo) nie zawierają słów, które przywołują napisy: coordinates, location markers, map labels, signage (`PROMPTY.md` B5)?

Audyt mierzy kolor, nie pędzel, więc sprawdzaj zarówno punkt 1, jak i punkt 2. Przykład z repo: `assets/img/keyframes/keyframe-110-the-track-at-six.png` (Arcane Oil) ma w audycie 9,0%. Tymczasem `assets/img/locations/location-palace-of-culture-dusk.png` (sprzed locka, nie Arcane Oil) ma 25,0%.

---

## 7. Brak lub nieczytelny materiał: zapytaj, nie zgaduj

**Przerwij i zapytaj, gdy:**
- plik z §0 nie został dołączony do generatora albo się nie otwiera;
- w kadrze ma być postać drugoplanowa (nie ma jej portretu w Arcane Oil);
- prawdziwe miejsce nie ma w repo zdjęcia geometrii;
- potrzebny jest tył, profil, dół stroju albo obuwie postaci w Arcane Oil;
- kadr dotyczy którejś sprzeczności z §8 (HEX postaci, obuwie, format).

**Czego nie robić:**
- nie odtwarzaj wyglądu z pamięci ani z samego opisu, gdy portret miał być załączony;
- nie podmieniaj plików na starsze (v01/v02/v04, Ink-3D, `assets/img/characters/`);
- nie zastępuj miejsca „podobnym”.

**Gotowa wiadomość:**

```text
Nie mogę odczytać pliku (albo nie został dołączony): <ścieżka>.
Bez niego nie odtworzę <tożsamości postaci / geometrii miejsca / palety>.
Udostępnij plik albo napisz, czy mam pracować tylko na opisie z <plik tekstowy>.
```

---

## 8. Luki i rozbieżności (stan na 2026-12-10)

1. **Postacie drugoplanowe nie mają portretów w Arcane Oil.** Osiem portretów w `assets/img/characters/portraits/` (np. `halina-wroblewska-portrait.png`) jest w starszym stylu; audyt palety daje im 1,9–10,0%. Do kadru z nimi potrzebny jest portret w stylu domu albo decyzja, że stary wystarczy jako referencja tożsamości.
2. **W Arcane Oil nie ma widoku z tyłu ani z profilu.** Portrety v03 są kadrowane do ud. Całe sylwetki w stylu domu są tylko na `style-11-arcane-oil.png` i tylko od przodu.
3. **Dół stroju i obuwie nie mają kanonu.** Źródła się różnią:

   | Postać | `WORKFLOW.md` §4 | `heroes.json` / `EXPANSION-INVENTORY.md` | `style-11-arcane-oil.png` (2026-12-09) |
   |---|---|---|---|
   | Zosia | kremowe trampki | brązowe buty sznurowane | brązowe sznurowane trzewiki |
   | Kuba | brązowe buty robocze | ciemne buty robocze | czarne buty robocze |
   | Mila | białe wysokie sneakersy | biało-czerwone buty sportowe | czerwone trampki z białą podeszwą |
   | Antek | brązowe trzewiki | przewidziano brązowe buty | oliwkowe trampki |
   | Nina | ciemne mokasyny | przewidziano ciemne botki | czarne botki |

   Spodnie Mili też się różnią: kremowe z czerwonym paskiem (`EXPANSION-INVENTORY.md`), karmazynowe (uwaga QC do scenery-12 w wersji Arcane w `assets/media/scenery/captions.json`), ciemne na `style-11`. Propozycja: przyjąć wersję ze `style-11` jako najnowszego zatwierdzonego pliku. Wymaga potwierdzenia.
4. **Dwie listy HEX postaci** (`project.json` i `heroes.json`, tabela w §1.4). Propozycja do potwierdzenia: o kolorze kostiumu decyduje portret v03, a listy HEX traktujemy jako opis.
5. **Portrety v03 nie przechodzą audytu palety:** mają 1,2–4,6% przy progu 12%. Domyślny audyt ich nie obejmuje, bo leżą w `assets/media/`, a `--audit` skanuje `assets/img/`. Do decyzji: czy próg ma dotyczyć także portretów referencyjnych.
6. **18 ilustracji kart miejsc powstało przed lockiem** (2026-12-05 i 2026-12-06). To półrealistyczne rendery i matte painting, nie Arcane Oil. Audyt palety przechodzi 6 z 18: `pkin` 25,0 · `rynek` 31,7 · `lazienki` 24,4 · `metro-centrum` 17,3 · `bulwary` 19,9 · `sciana-map` 18,1. Pozostałe mają 1,1–11,2. Nie są wzorcem stylu, a nowe ilustracje w Arcane Oil będą od nich odstawać. Do decyzji: przemalować te 18 czy zostawić.
7. **38 miejsc nie ma ilustracji** (karta pokazuje glif). Repo nie zawiera też zdjęć geometrii tych miejsc.

   | Kategoria | Liczba | Miejsca (`id`) |
   |---|---|---|
   | Pałace i zabytki | 3 | `belweder`, `wilanow`, `natolin` |
   | Kamienice i architektura | 4 | `teatr-wielki`, `filharmonia`, `hala-koszyki`, `elektrownia-powisle` |
   | Stare Miasto | 2 | `zamek-krolewski`, `barbakan` |
   | Praga | 1 | `koneser` |
   | Ulice i podwórka | 4 | `krakowskie-przedmiescie`*, `nowy-swiat`*, `plac-zbawiciela`, `plac-grzybowski` |
   | Parki i ogrody | 6 | `ogrod-saski`, `las-kabacki`*, `zoo`, `las-bielanski`*, `brodno-park`*, `park-czechowicki`* |
   | Mosty i Wisła | 3 | `most-poniatowskiego`, `most-slasko-dabrowski`, `most-sklodowskiej-curie`* |
   | Muzea i galerie | 4 | `zamek-ujazdowski`, `muzeum-powstania`, `polin`, `muzeum-narodowe` |
   | Dworce i transport | 4 | `dworzec-centralny`, `lotnisko-chopina`, `stacja-falenica`*, `wesola-stacja`* |
   | Miejsca historyczne | 7 | `kolumna-zygmunta`, `katedra-sw-jana`, `powazki`, `cytadela`, `akademia-sztuki-wojennej`*, `fort-bema`*, `filtry-lindleya`* |

   \* `precision: approx`, czyli rejon zamiast konkretnego budynku.
8. **Format kadru jest niespójny.** `WORKFLOW.md` §2 i `tools/fit_frame.py` używają `wide` 1600×672 (2,39:1). Lock (`style_lock.py`) wymaga 16:9. Keyframe'y przeszły na 1920×1080 (W-07), plansze lokacji zostały w 2,39:1, a karta atlasu tnie do 16:10. Propozycja: 16:9. Wymaga potwierdzenia.
9. **Prompt Flow/Veo z karty miejsca nie ma stylu Arcane Oil.** W `warsaw-map/js/app.js` opisuje `cinematic natural light`. Przy klipach podmień akapit światła na wariant „Arcane oil” z `PROMPTY.md` B5. Kodu nie zmieniałem.
10. **Brak wzorca lokacji bez postaci, który spełnia lock.** Wzorzec `style-11` i wallpapery mają postacie. Kadry 106–112 to mapy z góry. Pusta plansza `assets/media/scenery/scenery-11-stare-miasto-dawn_arcane.jpg` ma różowe niebo i 7,5% w audycie.
11. **Wzrost:** znany jest tylko zakres 151–176 cm i wzrost Kuby, 176 cm (`assets/media/characters/ink3d/captions.json`). Wiadomo też, że Antek jest najniższy. Wzrostu pozostałych postaci nie ma, więc nie zgaduj.
12. **Logo poza wallpaperami:** zasada położenia istnieje tylko dla wallpaperów (26% szerokości, prawy dolny róg). Przy plakacie zapytaj.
13. **Mastery wallpaperów 3840×2160** (`wallpapers_arcane_oil/*.png`) nie ma w checkoucie: wyklucza je `.gitignore`, leżą w Release `wallpapers-v1`. Lokalnie są tylko JPG 1920×1080 w `assets/media/wallpapers/`.

---

**Powiązania:** [`STYLE_ARCANE_OIL.md`](STYLE_ARCANE_OIL.md) (W-06) · [`KEYFRAME_WORKFLOW.md`](KEYFRAME_WORKFLOW.md) (W-07) ·
[`WALLPAPER_WORKFLOW.md`](WALLPAPER_WORKFLOW.md) (W-03) · [`PROMPTY.md`](PROMPTY.md) · [`WORKFLOW_REGISTRY.md`](WORKFLOW_REGISTRY.md) ·
[`warsaw-map/ARCHITECTURE.md`](warsaw-map/ARCHITECTURE.md) · [`SCENARIUSZ.md`](SCENARIUSZ.md) · [`SCENARIO.md`](SCENARIO.md)
