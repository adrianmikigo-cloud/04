# Projekty — rejestr marek i nazewnictwa

Jedno miejsce, w którym ustalamy **jak nazywają się projekty**, gdzie leżą i jak wyglądają ich adresy.
Nowy projekt dopisujemy tutaj **przed** rozpoczęciem pracy (albo w tym samym commicie, w którym
powstaje folder) — dzięki temu nazwy nie rozjeżdżają się między stroną, dokumentacją i URL-ami.

## Zasady nazewnictwa

1. **Marka** — CAPS, jedno lub dwa słowa, po angielsku: `FLOW`, `CITY REBORN`, `FIVE VOICES`.
   Marka jest krótka, bo trafia do logo, nagłówków, kart projektu i `<title>`.
2. **Tytuł dzieła** — po polsku, pełny i literacki: `Ulica Pięciu Głosów`, `Miasto, które wraca`.
   Tytuł żyje w `<h1>`, dokumentacji i materiałach; marka w nawigacji i metadanych.
3. **Folder** — małe litery, myślnik, bez spacji i polskich znaków: `city-reborn/`, `flow/`, `cinematic/`.
4. **Folder nie zmienia się po publikacji.** URL jest kontraktem (linki, zakładki, SEO, testy).
   Rebranding zmienia **markę i tytuł**, nie ścieżkę. Jeśli zmiana ścieżki jest konieczna, stary
   adres zostaje jako przekierowanie (`<meta http-equiv="refresh">` + link).
5. **Adresy modułów** kończą się ukośnikiem (`/04/flow/`, `/04/cinematic/`); pojedyncze strony
   mają rozszerzenie (`catalog.html`, `video.html`).
6. **Pliki projektu**: dane w `<folder>/data/*.json`, buildery w `tools/build_<moduł>.py`,
   testy w `tests/<moduł>.mjs`, dokument projektu w `<folder>/README.md`.
7. **Rejestry**: ten plik (`PROJECTS.md`) = marki i adresy; `WORKFLOW_REGISTRY.md` = powtarzalne
   procesy produkcji; `README.md` = tabela live + drzewo katalogów.

## Rejestr

| Marka | Tytuł PL | Folder | Live | Typ | Status |
|---|---|---|---|---|---|
| **WARSAW FIVE** (portfolio: WARSAW MAP) | *Warszawa, której nie ma na mapie* | `/` | [/04/](https://adrianmikigo-cloud.github.io/04/) | portfolio + visual development | live |
| **FLOW** | *Trailer room* | `flow/` | [/04/flow/](https://adrianmikigo-cloud.github.io/04/flow/) | kino: 28 cięć (18 filmów + 10 klipów `flow/`) | live |
| **CITY REBORN** | *Miasto, które wraca* | `city-reborn/` | [/04/city-reborn/](https://adrianmikigo-cloud.github.io/04/city-reborn/) | AI rekonstrukcja miast (historical / modern / future) | live |
| **FIVE VOICES** | *Ulica Pięciu Głosów* | `cinematic/` | [/04/cinematic/](https://adrianmikigo-cloud.github.io/04/cinematic/) | gra filmowa (interactive film), Sezon 01 | live |
| **WARSAW MAP** | *Atlas miasta* | `warsaw-map/` | [/04/warsaw-map/](https://adrianmikigo-cloud.github.io/04/warsaw-map/) | interaktywny atlas Warszawy (47 miejsc, 18 dzielnic, 3 trasy, deep link `?place=`) | live |
| **LIBRARY** | *Biblioteka* | `library/` | [/04/library/](https://adrianmikigo-cloud.github.io/04/library/) | jedno wejście do kadrów, scen, filmów i logotypów (filtry + wyszukiwanie) | live |
| **FLOW TEST** | *Test Google Flow · kadr 24 → 25* | `flow-test/` | [/04/flow-test/](https://adrianmikigo-cloud.github.io/04/flow-test/) | zestaw testowy Flow/Veo: pre-flight, prompt, lista kontroli | live |
| **STUDIO** | *Cinematic Media Library* | `studio/` | [/04/studio/](https://adrianmikigo-cloud.github.io/04/studio/) | biblioteka mediów (799 pozycji, 11 katalogów) | live |
| **BOOK** | *Księga* | `book/`, `book02/` | [/04/book/](https://adrianmikigo-cloud.github.io/04/book/) | interaktywna książka (42 rozkładówki) | live |
| **CATALOG** | *Katalog i slider* | `catalog.html` | [/04/catalog.html](https://adrianmikigo-cloud.github.io/04/catalog.html) | przegląd grafik i wideo | live |
| **VIDEO** | *Kino wideo* | `video.html` | [/04/video.html](https://adrianmikigo-cloud.github.io/04/video.html) | biblioteka filmów i wariantów | live |
| **WALLPAPER** | *Arcane / Fortiche* | `wallpaper.html` | [/04/wallpaper.html](https://adrianmikigo-cloud.github.io/04/wallpaper.html) | galeria wallpaperów | live |
| **WALLPAPERS ARCANE OIL** | *Cinematic Character Wallpapers* | `wallpapers_arcane_oil/` | [/04/wallpapers_arcane_oil/](https://adrianmikigo-cloud.github.io/04/wallpapers_arcane_oil/) | galeria wallpaperów 16:9 (3840×2160) | live |
| **STORY STUDIO** | *Warsztat opowieści* | `story-studio/` | [/04/story-studio/](https://adrianmikigo-cloud.github.io/04/story-studio/) | narzędzie do budowy scen | live |
| **PAGE LIST** | *Lista stron* | `strony.html` | [/04/strony.html](https://adrianmikigo-cloud.github.io/04/strony.html) | indeks wszystkich opublikowanych stron (ten sam zbiór co `sitemap.xml`, generator S-45) | live |

## Hierarchia marek

```
WARSAW FIVE  (franczyza, świat)
├── WARSAW MAP      atlas miasta — źródło prawdziwych miejsc dla gry, filmu i książki
├── FLOW            kino i trailery
├── FIVE VOICES     gra filmowa — „Ulica Pięciu Głosów” (Sezon 01)
├── LIBRARY         jedno wejście do kadrów, scen i filmów
├── BOOK            interaktywna książka
├── STUDIO          biblioteka mediów
└── CITY REBORN     osobny projekt dokumentacyjny (odbudowa miast) — łączy się z grą przez codex
```

**FIVE VOICES** to nowy projekt: gra filmowa w świecie WARSAW FIVE. Marka jest krótka
i angielska, jak `FLOW` i `CITY REBORN`; tytuł dzieła („Ulica Pięciu Głosów”) pozostaje polski
i literacki, a `cinematic/` zostaje jako stabilny adres (zasada 4).
