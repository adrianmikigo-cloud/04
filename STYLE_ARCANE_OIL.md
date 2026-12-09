# ARCANE OIL — zablokowany styl domu (`STYLE_ARCANE_OIL.md`)

**Status:** obowiązujący od 2026-12-09 · **ID:** `style-11-arcane-oil` · **Workflow:** W-06 (styl) + W-07 (keyframe do Full HD)
**Wzorzec:** [`assets/img/styles/style-11-arcane-oil.png`](assets/img/styles/style-11-arcane-oil.png)
**Seria źródłowa:** `wallpapers_arcane_oil/` (12 kompozycji 3840×2160 + prompty)

Ten dokument jest **jednym źródłem prawdy o wyglądzie**. Każda generowana grafika w repo —
postać, wallpaper, keyframe, plansza lokacji, rekwizyt, plakat — powstaje w tym stylu.
Odstępstwo jest błędem, nie „wariantem”.

---

## 1. Czym jest Arcane Oil

Malarstwo olejne w duchu studia Fortiche (*Arcane*): obraz wygląda jak namalowany,
nie wyrenderowany. Pędzel jest widoczny, światło jest ciepłe, cień jest morski i głęboki,
materiały są wiarygodne, a twarz nigdy nie jest gładka jak z silnika 3D.

| Warstwa | Reguła |
|---|---|
| Faktura | grube, widoczne pociągnięcia; impasto w światłach; delikatne ziarno filmowe |
| Cień | głęboki, **morski/atramentowy** (teal → ink-blue), nigdy czarny i nigdy szary |
| Światło | ciepła **ambra** (lampy, okna, złoty rim-light), kontra zimny błękit otoczenia |
| Kontrast | wysoki, ale malarski — przejścia pędzla, nie plastikowy gradient |
| Postacie | malarskie twarze, czytelne sylwetki, ubrania z fakturą tkaniny, nie „gladkie 3D” |
| Przestrzeń | warstwowa głębia: plan bliski ciemny, środek oświetlony, tło rozmyte powietrzem |
| Detal | dużo, ale rozpuszczone w plamie barwnej — detal nigdy nie wygrywa z kompozycją |

## 2. Paleta (trzymaj się liczb)

| Rola | Hex | Uwagi |
|---|---|---|
| Ambra / światło | `#E5A340` | lampy, okna, rim-light, akcenty |
| Złoto (highlight) | `#F2C879` | tylko w światłach, max ~5% kadru |
| Teal (cień) | `#2E6E6B` | najważniejsza barwa cienia |
| Atrament | `#0F1A22` | najciemniejszy plan, nie `#000` |
| Błękit powietrza | `#274A63` | tło, dalsze plany |
| Kość / papier | `#EFE7D8` | światła na skórze, papier mapy |
| Czerwień akcentu | `#B23A2E` | tylko rekwizyt/akcent fabularny |

Zasada proporcji: **60% ciemna baza (teal/atrament) · 30% półton · 10% ambra/akcent.**
Kadr bez ambry i bez tealu = kadr poza stylem.

## 3. Kanoniczny blok promptu (kopiuj bez zmian)

```
Arcane / Fortiche oil-painted animation style: rich oil-paint texture, visible painterly
brushstrokes, thick impasto highlights, deep layered shadows in teal and ink blue,
warm amber light against cool blue environment, strong dramatic volumetric light,
subtle film grain, painterly reflected light on faces and wet surfaces,
highly detailed, cinematic 16:9 composition.
Colour grading: warm amber (#E5A340) accents over deep teal (#2E6E6B) and ink (#0F1A22),
golden rim light, desaturated midtones, never pure black, never flat plastic shading.
No text, no letters, no watermark, no logo.
```

Do tego **zawsze** dokładaj:
- `no text, no letters, no watermark, no logo` (logo dokleja się w post-processingu, nigdy z generacji),
- `keep each character's exact identity, face, hairstyle, outfit and signature props — do not mix attributes`,
- rozdzielczość docelową i proporcje (`16:9`, `4:5` dla portretów, `9:16` dla telefonu).

Generator: `python3 tools/style_lock.py --prompt <typ>` wypisuje gotowy blok razem z regułami dla typu.

## 4. Przepisy na typ grafiki

### 4.1 Postać (`assets/img/characters/`, `assets/media/characters/`)
- Referencje: **dokładnie 2** → portret `char-0N-<imie>-v03-arcane-painted.png` + sceneria/klimat.
- Kadr: 4:5 (portret) lub pełna sylwetka na jednolitym malarskim tle.
- Światło: jedna ciepła lampa z boku + zimne wypełnienie z tyłu (klasyczny rim).
- Zakaz: zmienianie stroju, koloru włosów, rekwizytu; „poprawianie” twarzy na ładniejszą.
- Po generacji: portret musi przejść test tożsamości (5 cech: włosy, okulary/akcesorium, kurtka, rekwizyt, kolor akcentu).

### 4.2 Wallpaper (`wallpapers_arcane_oil/`, `assets/media/wallpapers/`)
- Kompozycja zespołowa: **wszystkie pięć postaci widoczne i rozpoznawalne**, nikt nie zasłonięty.
- Pipeline (obowiązkowy, z `PROMPT_*.md`): generacja 1376×768 → **upscale Lanczos 3840×2160 + UnsharpMask** → logo `assets/media/logos/logo-en-02c-spire-transparent.png` z alfy (26% szerokości, prawy dolny róg, miękki cień).
- Wersja web: JPEG `WALLPAPER_TEAM_NN_*_LOGO.jpg` w `assets/media/wallpapers/` (para: z logo i bez).

### 4.3 Keyframe (`assets/img/keyframes/`)
- Nazwa: `keyframe-NN-<slug>.png`, wpis w `assets/data/project.json#keyframes` + `shots.json` (przez `tools/build_shots.py`).
- Kompozycja czytelna w 1 sekundę: jeden punkt uwagi, jedna linia ucieczki, światło prowadzące wzrok.
- Tło zawsze malarskie — żadnych zdjęciowych niebios wklejonych pod pędzel.
- Każdy nowy keyframe musi mieć `style: "arcane-oil"` w opisie serii (konwencja: pole w commicie i w nocie wpisu).

### 4.4 Lokacja / tło (`locations/`, `backgrounds/`)
- Najpierw blokada geometrii (`style-09-architectural-concept-art`), potem malowanie w Arcane Oil.
- Tło dostaje **mniej kontrastu i więcej powietrza** niż plan bliski (perspektywa atmosferyczna).
- Bez postaci, jeśli plates mają być reużywalne.

### 4.5 Rekwizyt / plakat (`props/`, `poster/`, `concept-art/`)
- Rekwizyt na ciemnym, malarskim tle, jedno źródło światła, czytelny kontur.
- Plakat: kompozycja trójkątna, tytuł **nie** jest częścią generacji (typografia dokładana ręcznie).

## 5. Pipeline i publikacja

```
1. wybierz typ            python3 tools/style_lock.py --prompt keyframe
2. wygeneruj              1376×768 (lub docelowe 4:5 / 9:16)
3. upscale                Lanczos do 1920/3840 + UnsharpMask
4. pochodne               python3 tools/build_assets.py        # thumbs + webp + image-manifest.json
5. wpis w danych          project.json (styles/keyframes/...) + build_shots / build_media
6. kontrola               python3 tools/style_lock.py --audit && python3 tools/check_site.py
7. build + deploy         python3 tools/build_all.py  → PR → main → Pages
```

## 6. QC — lista kontrolna (7 punktów)

1. Czy w kadrze jest **ambra** i **teal**? (audyt palety: `tools/style_lock.py --audit`)
2. Czy widać pędzel (faktura) — nie gładki render?
3. Czy cień jest morski/atramentowy, nie czarny i nie szary?
4. Czy postacie zachowały **tożsamość** (5 cech) i nikt nie zniknął?
5. Czy detal nie zagłusza kompozycji (jeden punkt uwagi)?
6. Czy nie ma tekstu/logo/znaku wodnego z generacji?
7. Czy plik jest w rejestrze (`project.json` / `flow.json` / `wallpapers_arcane_oil/index.html`) i ma miniatury?

## 7. Czego nie robimy

- Nie mieszamy stylów: `style-01`…`style-10` to **referencje porównawcze**, nie licencja na produkcję.
- Nie dodajemy nowego „stylu domu” bez wpisu w `WORKFLOW_REGISTRY.md` (W-06) i podmiany `styleLock` w `project.json`.
- Nie publikujemy PNG bez pochodnych WebP (Pages ma budżet < 1 GiB).
- Nie wrzucamy do repo masterów > 10 MB bez potrzeby — patrz `tools/pages-keep-png.txt`.

---

**Powiązania:** [`WALLPAPER_WORKFLOW.md`](WALLPAPER_WORKFLOW.md) (W-03) · [`WORKFLOW.md`](WORKFLOW.md) (W-01) ·
[`ANIMATION_WORKFLOW.md`](ANIMATION_WORKFLOW.md) (W-02) · [`SCENARIO_SCENE_WORKFLOW.md`](SCENARIO_SCENE_WORKFLOW.md) (W-04) ·
[`cinematic/README.md`](cinematic/README.md) (W-05) · [`KEYFRAME_WORKFLOW.md`](KEYFRAME_WORKFLOW.md) (W-07) · [`WORKFLOW_REGISTRY.md`](WORKFLOW_REGISTRY.md) (rejestr)
