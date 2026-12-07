# WARSAW FIVE — Workflow generacji ujec ze scenariusza (`SCENARIO_SCENE_WORKFLOW.md`)

Powtarzalny przewodnik produkcyjny do generowania **ujec scen ze scenariusza** (`SCENARIUSZ.md` / `SCENARIO.md`)
do portfolio **WARSAW FIVE**. Analogiczny do [`WALLPAPER_WORKFLOW.md`](WALLPAPER_WORKFLOW.md),
ale produkuje ilustracje scen narracyjnych (akty, lokalizacje, kadry) zgodne z zawartością scenariusza.

> **Rejestr zapisanych workflow:** przeglądaj aktualny stan w [`WORKFLOW_REGISTRY.md`](WORKFLOW_REGISTRY.md).
> Każda zakończona seria ujęć dołącza wpis do dziennika W-04.

---

## 1. Cel
Produkcja **spójnych, narracyjnych ujec scen** zgodnych ze scenariuszem — z rozpoznawalnymi postaciami,
lokalizacjami i aktem — w ustalonej identitety wizualnej WARSAW FIVE (cinematic digital realism +
matte painting + arch-viz + atmospheric lighting). Dostaczane do biblioteki scenariusza (`#library`)
i katalogu (`catalog.html`) na GitHub Pages.

## 2. Inputs (stałe, niezmienione)
| Element | Ścieżka | Uwagi |
|---|---|---|
| Scenariusz | `SCENARIUSZ.md` (PL) / `SCENARIO.md` (EN) | 12 odcinków; każda scena: akt, lokalizacja, obsada, streszczenie, beaty, pełny tekst |
| Postacie | `assets/media/characters/` | Rozpoznawalne postaci 5 bohaterów (Zosia, Kuba, Mila, Antek, Nina) — używać odpowiednich wariantów stylu |
| Lokacje | `assets/img/locations/` | Wizualizacje lokalizacji z scenariusza (Śródmieście, Powiśle, dachy, archiwum, …) |
| Styl | `assets/img/styles/` | Ustalona identitet wizualny WARSAW FIVE |
| Baza danych | `assets/data/project.json` | Rejestr scen (`scenes[]`: id, title, act, image, caption, episode, characters, location) |

## 3. Przebieg cyklu (kotlety komandowane)

### 3.1 Wybór i analiza sceny
1. Wybrać **scenę z scenariusza** (np. „Nocny tramwaj”, „Księga”, „Archiwum”) — zgodnie z aktem i odcinkiem.
2. Wypisać metadane: `akt`, `lokalizacja`, `obsada`, `streszczenie`, `beaty sceny`, `pełny tekst sceny`.
3. Ustalil keyframe: pokolor, czas, pogoda, nastroj, perspektywa, który opierają się na beatach sceny.

### 3.2 Generacja (max 10 obrazów na turę)
- Limit generatora: **10 wywołań `generate_image` na jedną turę**. Przekroczenie = brak plików.
- Referencja: **lokalizacja** (`assets/img/locations/*.png`) + opcjonalnie postaci.
- Prompt zawiera: styl WARSAW FIVE (cinematic digital realism), aktualną akcję sceny,
  postacie z obsady w naturalnych pozach, atmosferę z beatów, **„preserve the original architecture,
  perspective and location, no new buildings, no text/watermark”**.
- Nazwa pliku: `scene-<NN>-<slug>.png` w `assets/img/scenes/` (ciągła numeracja `scene-01…`).

### 3.3 Rejestrowanie sceny
1. Dodać wpis do `assets/data/project.json` w sekcji `scenes[]`:
   `id`, `title`/`title_pl`, `act`/`act_pl`, `image`/`file`, `caption`/`caption_pl`,
   `episode`, `location`/`location_pl`, `characters[]`.
2. Dodać caption do `assets/img/scenes/captions.json` (PL/EN dwujęzyczny).
3. Zbudować manifesty: `python3 tools/build_media.py` i `python3 tools/build_assets.py`.
4. Sprawdzić wymiary: `python3 tools/fit_frame.py --check`.

### 3.4 Publiczna strona
- Nowe sceny automatycznie pojawiają się w **`index.html`** (Biblioteka scenariusza `#library`, widok Aktu `#acts`)
  i **`catalog.html`** (Slider, Najnowsze, Katalog) — karmione z `media-manifest.json` / `project.json`.
- Zaktualizować log paczek w `WORKFLOW.md` i liczniki w `README.md`.

### 3.5 Wdrożenie na GitHub Pages
1. `git add assets/img/scenes/ assets/data/project.json assets/img/scenes/captions.json`
2. `git commit` → `git push origin main` (jeśli `main` posunął się: `git fetch && git rebase origin/main` → push).
3. Poczekać na workflow **`Deploy static content to Pages`** → status **`success`**.
4. Sprawdzić stronę z parametrem unieważniającym cache (`?nocache=<ts>`).
5. Podać użytkownikowi linki:
   - Portfolio: `https://adrianmikigo-cloud.github.io/04/`
   - Katalog & slider: `https://adrianmikigo-cloud.github.io/04/catalog.html`

## 4. Zasady jakości (QC)
- **Zgodność z scenariuszem**: scenka musi oddawać akcję, nastroj i beaty z tekstu — bez sprzecznych elementów.
- **Spójność postaci**: postacie rozpoznawalne, w konsekwentnym stylu; nie miksowano landmarków między miastami.
- **Architektura**: zachowana rozpoznawalna, bez zbędnych nowych budynków, bez zniekształceń.
- **Brak** sztucznych tekstów, watermarków, fake logo na scenie.
- Wymiary zgodne z ramką (sprawdzić `fit_frame.py --check`); bez sztucznego powiększania poza model.

## 5. Komunikaty prompt (szablon)
```
Cinematic WARSAW FIVE scene illustration in the established visual identity:
cinematic digital realism with matte-painting depth, atmospheric lighting, realistic
textures and professional color grading. Based on the reference location, depict the
following scenario scene: <akt>, <lokalizacja>, <akcja/beaty>. Include the characters
<obsada> in natural poses. Preserve the original architecture, perspective and location
exactly — no new buildings, no distortion. High resolution, sharp, ultra-detailed.
No text, no watermark, no fake logo.
```
Referencja: `[assets/img/locations/<lokalizacja>.png]` (+ postaci, jeśli potrzeba).

## 6. Różnice wobec WALLPAPER_WORKFLOW.md
- **Cel**: sceny narracyjne (zgodne z tekstem) vs. wallpaper (kompozycje postaci × sceneria, maksymalna rozdzielczość 1920px).
- **Stylistyka**: cinematic digital realism WARSAW FIVE vs. Arcane / Fortiche oil-painted.
- **Output**: `assets/img/scenes/` + `project.json` + manifest vs. `assets/media/wallpapers/` + `wallpaper.html`.
- **Logotyp**: sceny pozostawia się bez nałożonego logo (logo pojawia się w wariancie z logo tylko w gallery, jeśli wymagane).
