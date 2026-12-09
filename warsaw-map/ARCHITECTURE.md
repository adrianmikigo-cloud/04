# WARSAW MAP — architektura

> Mapa jest fundamentem: jedna baza miejsc zasila film, grę, książkę i portfolio.
> Ten dokument opisuje, jak jest to zbudowane i jak to rozwijać.

**Wersja:** 1.1 · **Zakres wdrożony:** Faza 1 (mapa + miejsca), Faza 2 (karty + centrum
multimediów) i Faza 5 w zakresie trasy (CINEMATIC TOUR).

---

## 1. Co to jest

`warsaw-map/` to samodzielna aplikacja statyczna w repozytorium `04`. Nie ma build stepu —
serwuje ją GitHub Pages bezpośrednio z katalogu. Korzysta z istniejących zasobów repo
(kadry, loga, dane produkcji), ale **nie modyfikuje** istniejących stron.

Trzy zasady:

1. **Jedna baza danych.** Miejsce istnieje raz, w `data/locations.json`. Karta, marker,
   trasa, produkcja i galeria czytają ten sam rekord.
2. **Zero udawania.** Jeśli miejsca nie ma zdjęcia, karta pokazuje stan pusty z glifem
   kategorii — nie atrapę i nie cudze zdjęcie. Jeśli kafelki mapy padną, pojawia się
   komunikat i tryb wektorowy (markery i trasy działają nadal).
3. **Dane ≠ kod ≠ styl.** JSON nie zna HTML, HTML nie zna kolorów, CSS nie zna danych.

---

## 2. Struktura

```
warsaw-map/
├─ index.html              aplikacja (jeden DOM, 8 układów)
├─ css/
│  ├─ tokens.css           8 motywów — zmienne CSS, nic więcej
│  └─ app.css              komponenty + 8 układów (grid-areas)
├─ js/
│  ├─ store.js             wczytanie, walidacja, indeks wyszukiwania, preferencje
│  ├─ map.js               Leaflet: kafelki + fallback, markery, klastrowanie, trasy
│  └─ app.js               UI: szukanie, filtry, karta, prezentacja, tour, przełączniki
├─ data/
│  ├─ schema.json          kontrakt danych (JSON Schema draft-07)
│  ├─ locations.json       56 miejsc, 12 kategorii
│  ├─ districts.json       18 dzielnic (środki + obwiednie)
│  └─ routes.json          3 trasy z przystankami i ruchem kamery
└─ assets/vendor/leaflet/  Leaflet 1.9.4 (lokalnie, bez CDN)
```

Zasoby repozytorium używane przez aplikację:

| Zasób | Po co |
|---|---|
| `assets/img-webp/locations/*.webp` | zdjęcia kart miejsc (18 z 56) |
| `assets/img-webp/keyframes/*.webp` | pas kadrów w dolnej części mapy |
| `assets/data/shots.json` | statystyki KPI i pasek kadrów |
| `assets/media/logos/logo-en-02c-spire-transparent.png` | logo w pasku górnym |
| `assets/data/heroes.json` | postacie (Faza 3: powiązania w kartach) |

---

## 2b. Wyjście: zdjęcia miejsc w grze

`locations.json` jest jedynym źródłem zdjęć dla modułu `cinematic/`: gra ładuje ten plik (`js/engines/city-engine.js`), łączy miejsca po `id` kotwicy i pokazuje zdjęcie tylko wtedy, gdy `image` istnieje. Nowe zdjęcie dodane tutaj pojawia się w grze bez zmian w kodzie gry — ale tylko dla miejsc, które mają kotwicę w atlasie (`cinematic/js/data.js` → `atlas.places[].map.id`).

Gra linkuje też do `gallery.html#loc=<id>`: galeria czyta `loc` z hasha, filtruje zbiór i pokazuje plakietkę „Miejsce: …” (z `≈` przy dopasowaniu po tytule). Każda z sześciu kotwic ma w galerii własne media, więc przejście z gry nigdy nie kończy się pustką.

## 2a. Wejście z innych modułów (deep link)

`boot()` czyta `?place=<id>` (lub `#<id>`), waliduje identyfikator przez
`WM.store.byId()` i wywołuje `WM.ui.openLocation(id)` — ta sama ścieżka, której używa
kliknięcie markera. Dzięki temu FIVE VOICES może linkować do konkretnego miejsca
(`cinematic/` → `warsaw-map/?place=…`), a nie tylko do całej mapy.

## 3. Kontrakt danych

`data/schema.json` jest jedynym źródłem prawdy o kształcie rekordów.

### Miejsce (`locations.json`)

```json
{
  "id": "zabkowska",
  "name_pl": "Ulica Ząbkowska",
  "name": "Ząbkowska Street",
  "category": "praga",
  "address_pl": "ul. Ząbkowska, 03-650 Warszawa",
  "district": "Praga-Północ",
  "neighborhood_pl": "Szmulowizna",
  "lat": 52.2478, "lng": 21.0477,
  "precision": "approx",
  "image": "../assets/img-webp/locations/location-praga-rooftops-night.webp",
  "summary_pl": "…",
  "history_pl": ["…"],
  "architecture_pl": "…",
  "production": { "scenes": ["praga-chase"], "characters": ["char-02-kuba"], "shots": [] },
  "related": ["koneser"],
  "sources": ["osm", "wikipedia"]
}
```

**`precision`** — trzy wartości, używane w UI jako etykieta:

| wartość | znaczenie | prezentacja |
|---|---|---|
| `exact` | punkt budynku | brak etykiety |
| `approx` | rejon ulicy/placu | etykieta „rejon” |
| `fiction` | miejsce z uniwersum produkcji | etykieta „fikcja” + przerywana obramowanie markera |

Zasady:

- `image` może być `null` — karta pokazuje glif kategorii. Nie wstawiamy zdjęć „podobnych”.
- `related` musi wskazywać na istniejące `id` (sprawdza `tools/check_warsaw_map.py`).
- `district` musi istnieć w `districts.json` (Powiśle i Muranów to **osiedla**, nie dzielnice —
  dlatego są w `neighborhood_pl`, a `district` ma „Śródmieście”).
- `production` jest opcjonalne i puste w miejscach bez scen — Faza 3 je wypełni.

### Trasa (`routes.json`)

```json
{
  "id": "praga-i-wisla",
  "name_pl": "Praga i Wisła",
  "durationMin": 150,
  "difficulty": "easy",
  "stops": [
    { "order": 1, "locationId": "most-slasko-dabrowski",
      "note_pl": "…", "dwellMin": 15,
      "camera": "Dolly wzdłuż pomostu, 35 mm, rzeka w kadrze." }
  ]
}
```

`camera` to opis ruchu kamery dla CINEMATIC TOUR i — docelowo — materiał wejściowy do promptu Veo.

### Dzielnica (`districts.json`)

`center` (punkt kotwiczenia kamery) + `bbox` (przybliżony zasięg, **nie** granica administracyjna).
`count` nie jest zapisany — aplikacja liczy go z `locations.json`, żeby nie rozjechać się z rzeczywistością.

---

## 4. Osiem układów

Jeden DOM, przełączanych atrybutem `html[data-layout]`. Układ zmienia siatkę CSS
(`grid-template-areas`) i widoczność paneli — nie tylko kolory.

| # | id | nazwa | Charakterystyczny układ |
|---|---|---|---|
| 1 | `map-full` | Cinematic Fullscreen Map | mapa na całą scenę, lista i legenda jako szkło, karta jako wysuwany panel |
| 2 | `atlas` | Dark Editorial Atlas | lewa kolumna edytorialna (masthead + kategorie), mapa po prawej |
| 3 | `explorer` | Interactive City Explorer | trzy kolumny: szyna kategorii · mapa · **karta zawsze widoczna** |
| 4 | `dashboard` | Film Production Dashboard | pasek KPI, mapa + kolejka produkcji, oś czasu na dole |
| 5 | `magazine` | Modern Magazine | pas hero ze zdjęciem, mapa jako moduł, indeks miejsc w siatce |
| 6 | `portfolio` | Minimal Architecture Portfolio | mapa w cienkiej ramce, bez paneli, typografia robiona przez światło |
| 7 | `immersive` | Immersive 3D-inspired | perspektywa i winieta na mapie, szklane karty z poświatą |
| 8 | `control` | Multimedia Control Center | pionowa szyna ikon, mapa, panel z zakładkami Miejsca/Produkcja/Trasy |

Wymagania układów: każdy musi działać z każdego motywu i na mobile (poniżej 860 px układy
 wielokolumnowe zwijają się do jednej kolumny, a karta wraca do trybu wysuwanego).

---

## 5. Osiem motywów

`css/tokens.css` definiuje ten sam zestaw ~16 zmiennych dla każdego motywu
(`--bg`, `--panel`, `--ink`, `--accent`, `--line`, `--glass`, `--map-bg`…).
Komponenty nie znają nazw motywów — tylko zmienne.

| # | id | paleta | jasny/ciemny |
|---|---|---|---|
| 1 | `midnight` | Midnight Black & Gold | ciemny |
| 2 | `sunset` | Warsaw Sunset | ciemny |
| 3 | `cinema` | Cinematic Dark | ciemny |
| 4 | `warm` | Warm Architecture | jasny |
| 5 | `steel` | Steel Blue | ciemny |
| 6 | `burgundy` | Burgundy & Copper | ciemny |
| 7 | `ivory` | Ivory & Charcoal | jasny |
| 8 | `neon` | Neon City | ciemny |

Przy motywach jasnych zmienia się tylko tryb `color-scheme` i kolory wektorów, żeby
natywne kontrolki nie świeciły na biało — podkład mapy zawsze wybiera użytkownik.

Wybór układu i motywu jest zapisywany w `localStorage` (`warsaw-map.prefs.v1`).

---

## 5a. Centrum multimediów

`gallery.html` czyta `data/media.json`, który **nie jest redagowany ręcznie** — generuje go
`tools/build_warsaw_media.py` z zasobów, które już istnieją w repo:

| kategoria | źródło | plików |
|---|---|---|
| `photo` | zdjęcia miejsc (`assets/img-webp/locations`) | 18 |
| `keyframes` | `assets/data/shots.json` | 112 |
| `shots` | sceny z `project.json` (z mapowaniem na miejsca) | 37 |
| `characters` | portrety v03 (`assets/media/characters`) | 5 |
| `video` | `video-manifest.json` (plakaty + mp4) | 27 |
| `trailer` | klipy `flow/*.mp4` | 13 |
| `reconstruction` | `city-reborn/restored` (jawnie: rekonstrukcja AI) | 3 |
| `logos` | `assets/media/logos` | 3 |

Zasady:

- **Brak duplikacji** — galeria wskazuje istniejące pliki; nowe miniatury powstają tylko
  dla PNG/JPG (postacie, loga, rekonstrukcje) w `assets/thumbs/`.
- **Dopasowania miejsc mają trzy poziomy pewności** — `exact` (zdjęcie miejsca),
  `scene` (scena produkcji z mapowaniem na miejsce) i `title` (miejsce wynika z tytułu
  kadru; 58 ze 112 kadrów). Lightbox oznacza dopasowanie `title` jako „wg tytułu”
  i dopisuje, że wymaga potwierdzenia — nie udaje pewności, której dane nie dają.
- **Linkowanie zwrotne** — elementy z `locationId` mają w lightboxie przycisk
  „Otwórz miejsce na mapie”; karta miejsca ma link „Galeria” do `gallery.html#loc=<id>`.
- **Osiem trybów** to różne sposoby czytania tego samego zbioru: masonry, siatka,
  4 kolumny, 5 kolumn, taśma filmowa, suwak, magazyn edytorialny, portfolio filmowe.
  Lightbox (pełny ekran) obsługuje zdjęcia i wideo, klawisze `←` `→` `Esc`.
- **Kategorie puste są pomijane** — galeria nie pokazuje filtrów bez plików
  (dlatego nie ma „Book illustrations”, bo `book/` nie ma obrazów).

## 6. Mapa

- **Leaflet 1.9.4** vendored w `assets/vendor/leaflet/` — brak zależności od CDN w runtime.
- **Podkład domyślny — zdjęcia lotnicze:** Esri World Imagery
  (`server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer`), publiczne
  kafelki bez klucza API, atrybucja Esri / Maxar / Earthstar w rogu mapy. To odpowiednik
  „Google Maps z lotu ptaka” bez naruszania licencji Google — Google nie udostępnia
  kafelków satelitarnych bez klucza ani poza własnym API.
- **Przeróbka kinowa:** zdjęcia dostają winietę i redukcję nasycenia (pane `wm-grade`,
  `z-index: 350` — nad kafelkami, pod wektorami i znacznikami), a kontury dzielnic mają
  ciemną obwódkę pod złotą linią, dzięki czemu są czytelne na zdjęciach. Przycisk ◐
  w narzędziach mapy wyłącza kolor kinowy (`html[data-grade]`).
- **Podkład wektorowy (offline):** granice 18 dzielnic z `data/warszawa-dzielnice.geojson`
  plus bieg Wisły z `data/wisla.geojson` (Natural Earth 10m, domena publiczna, przycięty
  do obwiedni miasta). Dzielnice mają naprzemienne wypełnienie, etykiety i podpowiedzi
  po najechaniu; klik na dzielnicy przybliża jej obrys. (79 KB, współrzędne zaokrąglone
  do 5 miejsc, źródło: społecznościowy zbiór `andilabs/warszawa-dzielnice-geojson`).
  Rysuje się natychmiast, bez sieci i bez klucza.
- **Fallback podkładu:** 6 błędów kafelków → następny z listy
  `satellite → night → osm → vector`; wektor nie potrzebuje sieci. Komunikat w
  `.map-note` opisuje każde przełączenie. **Żadne źródło nie wymaga klucza API.**
- **Przełącznik podkładu** `#baseSwitch` (Satelita / Wektor / Noc) zapamiętuje wybór
  w `localStorage` (`wm.base`) i działa też na mapie CINEMATIC TOUR.
- **Klastrowanie** własne, w JS: poniżej zoom 15 markery w promieniu ~54 px łączą się
  w licznik; klik przybliża o 2 poziomy. Bez wtyczki, bez zależności.
- **Markery** to `divIcon` z glifem kategorii; miejsca fikcyjne mają przerywaną obwódkę.
- **Atrybucja** OSM/CARTO jest widoczna w rogu — wymóg licencji.

---

## 7. Wydajność i odporność

| Zagadnienie | Rozwiązanie |
|---|---|
| rozmiar strony | Leaflet ~145 KB + app.css ~20 KB; brak frameworka |
| zdjęcia kart | webp 1600 px z istniejącego pipeline'u repo |
| podgląd kadrów | 14 elementów, `loading="lazy"` |
| błąd danych | komunikat w liście + log do konsoli; strona nie jest pusta |
| błąd kafelków | fallback `satellite → night → osm → vector` → granice dzielnic (offline) z komunikatem |
| błąd `shots.json` | pasek kadrów pokazuje „niedostępne”, KPI pomija kategorię |
| `localStorage` zablokowany | preferencje po prostu nie są pamiętane |
| zmiana układu | `map.invalidateSize()` po 60 ms (Leaflet musi przeliczyć rozmiar) |
| ruch | `prefers-reduced-motion` wyłącza przejścia |

---

## 8. Fazy

| Faza | Zakres | Status |
|---|---|---|
| 1 | interaktywna mapa, kategorie, wyszukiwarka, klastrowanie, kafelki + fallback | **gotowe** |
| 2 | karty miejsc, prezentacja pełnoekranowa, **centrum multimediów** (218 plików, 8 trybów) | **gotowe** |
| 3 | system KEYFRAME / SHOT / ACTION powiązany z miejscami | **gotowe**: `production.html` — 112 kadrów, 29 scen, 5 postaci, przypisywanie miejsc |
| 4 | Google Flow: prompt, klip, status generowania | karta miejsca tworzy szkic promptu z opcjonalnym opisem kamery wybranej trasy; kopiowanie i generowanie klipu ręczne, bez statusu generacji |
| 5 | trasy i CINEMATIC TOUR | **działa**: 3 trasy, przystanki, ruch kamery, auto-odtwarzanie |
| 6 | Game World i Book | **gotowe**: `world.html` — 5 misji, 6 miejsc w atlasie, 42 rozkładówki |
| 7 | panel administracyjny | **gotowe**: `admin.html` — edycja, walidacja, eksport/import JSON |
| 8 | optymalizacja, portfolio, publikacja | publikacja i panel admina działają; pełna galeria — dalej |

### Panel produkcji (Faza 3 — gotowe)

`warsaw-map/production.html` + `js/production.js` + `css/production.css`. Trzy zakładki:

- **KADRY (112)** — siatka kadrów z `assets/data/shots.json` (KEYFRAME), z obrazem,
  numerem, tytułem PL/EN i badge'ami: `master` / `bez mastera`, miejsce (dokładne,
  „wg tytułu” albo ręczne). Filtry: wszystkie / z miejscem / bez miejsca / bez mastera,
  plus wyszukiwarka po tytule, miejscu i notatce.
- **SCENY (29)** — sceny z pól `production.scenes` miejsc, z obrazem `sc-*` z `media.json`
  i linkami do miejsc w atlasie.
- **POSTACIE (5)** — obsada z `assets/data/heroes.json` (zatwierdzone portrety
  `char-0N-*-v03-arcane-painted.png`), rola i miejsca występów.

Przypisanie kadru do miejsca zapisuje się w tej samej nakładce
`warsaw-map.edits.v1.shotLocations` co panel admina — bez backendu; eksport JSON z panelu
administracyjnego zabiera je ze sobą. Drawer kadru prowadzi też do atlasu, galerii i modułu
kadrów. Test: `node tests/warsaw-map-production.mjs`.

### Świat gry i księga (Faza 6 — gotowe)

`warsaw-map/world.html` + `js/world.js` + `css/world.css` + `data/world.json`.

- **GAME WORLD** — migawka z `cinematic/js/data.js` (FIVE VOICES · Sezon 01): 5 misji
  (numer, tytuł, rozdział, lokalizacja, opis, obsada) i 6 miejsc gry. Każde miejsce ma
  `map.id` wskazujące na miejsce w atlasie — link prowadzi do `index.html?place=<id>`,
  a przy miejscu widać precyzję (`exact` / `approx` / `fiction`). Dzięki temu gra i atlas
  mówią o tej samej Warszawie.
- **OBSADA** — 6 postaci; piątka głównych używa wyłącznie zatwierdzonych portretów
  `char-0N-*-v03-arcane-painted.png`, Halina (postać drugoplanowa) — portret z modułu gry.
- **BOOK/COMIC** — 42 rozkładówki z `book/js/chapters.js` (`window.BOOK_SPREADS`),
  pogrupowane wg akt, z linkami `../book/index.html#s=<index>`.
- Test: `node tests/warsaw-map-world.mjs`; spójność `map.id` z `locations.json` sprawdza
  `check_world` w `tools/check_warsaw_map.py`.

### Panel administracyjny (Faza 7 — gotowe)

`warsaw-map/admin.html` + `js/admin.js` + `css/admin.css`. Bez backendu: edycja zapisuje
się w `localStorage` jako **nakładka** na `locations.json` (`warsaw-map.edits.v1`), a atlas
stosuje ją przy każdym starcie (`WM.store.applyEdits`). Dzięki temu:

- zmiany działają na GitHub Pages (nie ma serwera) i widać je od razu na mapie,
- pliki w repo pozostają źródłem prawdy,
- `check_warsaw_map.py` można uruchomić na wyeksportowanym pliku przed commitem.

Struktura nakładki: `{ "locations": { "<id>": { …nadpisane pola… } }, "order": ["…"] }`.

Funkcje: lista 56 miejsc z wyszukiwarką i filtrami (wszystkie / zmienione / fikcja),
kolejność ▲ ▼, edytor pól kontraktu, walidacja tym samym `validateLocation` co atlas
(złe współrzędne blokują zapis), cofnięcie pojedynczego miejsca, eksport JSON
(`warsaw-map.edits.v1.json`), import z walidacją i reset nakładki. Test:
`node tests/warsaw-map-admin.mjs`.

---

## 9. Decyzje i kompromisy

- **Zero frameworka.** 56 miejsc i ~700 linii CSS nie potrzebują Reacta. Mniej zależności
  = mniej rzeczy do zepsucia na Pages i łatwiejszy audyt.
- **Klastrowanie własne zamiast wtyczki.** 40 linii zamiast 12 KB zależności.
- **Jeden DOM zamiast osiem osobnych stron.** Układy różnią się siatką, ale dane i logika
  są wspólne — naprawa w jednym miejscu działa wszędzie.
- **Zdjęcia tylko tam, gdzie są.** Stan pusty z glifem jest uczciwszy niż losowy obraz.
- **Współrzędne publiczne.** OSM/Wikipedia; `precision` mówi, jak dokładny jest punkt.
- **Fikcja oznaczona.** 8 miejsc z kategorii `fiction` ma jawną etykietę — nie udaje zabytku.

---

## 10. Jak dodać miejsce

1. Dopisz rekord do `data/locations.json` (wymagane pola: `schema.json`).
2. Jeśli dodajesz zdjęcie — webp do `assets/img-webp/locations/`, ścieżka względna `../…`.
3. `python3 tools/check_warsaw_map.py` — musi zwrócić 0 błędów.
4. Otwórz `warsaw-map/index.html` i sprawdź kartę w układzie `explorer`.
