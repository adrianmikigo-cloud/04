# KEYFRAME WORKFLOW — Arcane Oil do Full HD (`KEYFRAME_WORKFLOW.md`)

**Workflow:** W-07 · **Styl:** [`STYLE_ARCANE_OIL.md`](STYLE_ARCANE_OIL.md) (W-06) · **Narzędzia:** S-29 (`style_lock.py`), S-30 (`keyframe_fullhd.py`)
**Zakres:** każdy kadr z `assets/data/project.json#keyframes` — od pomysłu do publikacji na Pages.

Ten dokument opisuje **jedną powtarzalną ścieżkę**: prompt w stylu domu → generacja → Full HD 1920×1080 → QC palety → pochodne WebP → kanon kadrów → publikacja.

---

## 1. Standard jakości (Full HD) — trzy progi

| Próg | Rozdzielczość | Do czego | Wymagane |
|---|---|---|---|
| **A — publikacja** | **1920×1080** (16:9) | strona `keyframes/`, katalog, biblioteka | zawsze |
| **B — master** | 1376×768 → upscale | źródło do A, trzymane w `assets/media/keyframes/` | zawsze (dowód generacji) |
| **C — pochodne** | 1400 / 720 WebP + pełny WebP | siatki, miniatury, lightbox | zawsze (`build_assets.py` / `keyframe_fullhd.py`) |

Zasady twarde:

1. **Nic poniżej 1920×1080** nie trafia do `assets/img/keyframes/`.
2. Pochodne WebP **muszą** istnieć — PNG bez WebP nie przechodzi `check_site.py` (budżet Pages < 1 GiB).
3. Kadr 16:9; jeśli generator zwrócił inny kadr, `keyframe_fullhd.py` kadruje **równo po bokach** (dla za szerokich) lub **ku górze 45%** (dla za wysokich) — nigdy „na oko”.
4. Każdy plik ma wpis w `project.json#keyframes` → `build_shots.py` buduje `shots.json` → strona `keyframes/` czyta dane, nie HTML.

## 2. QC palety — próg 12%

Styl domu mierzy się liczbami, nie wrażeniem. `palette_score()` próbkuje ~14 400 pikseli i liczy udział barw palety (tolerancja 64 w RGB):

| Wynik `amber + teal` | Ocena | Co robić |
|---|---|---|
| **≥ 18%** | mocno w stylu | publikować |
| **12–18%** | w stylu (próg domu) | publikować |
| **8–12%** | wątpliwy | dopalić graded: więcej światła praktycznego albo tealowego cienia |
| **< 8%** | poza stylem | **przegenerować promptem z §3**, nie „poprawiać” w Photoshopie |

Uwaga praktyczna: kadry dzienne i „suche” mapy mają z natury mniej ambry — próg 12% liczy **ambra + teal razem**, więc chłodny kadr może przejść na samym tealu (np. `keyframe-109` = 0,8% + 13,5% = 14,3%).

## 3. Prompt — szkielet (kopiuj, uzupełnij scenę)

```
Arcane / Fortiche oil-painted animation style: rich oil-paint texture, visible painterly
brushstrokes, thick impasto highlights, deep layered shadows in teal and ink blue,
warm amber light against cool blue environment, strong dramatic volumetric light,
subtle film grain, painterly reflected light on wet surfaces, highly detailed, cinematic composition.
Colour grading: warm amber (#E5A340) accents over deep teal (#2E6E6B) and ink (#0F1A22),
golden rim light, desaturated midtones, never pure black, never flat plastic shading.

<SCENA: 2–4 zdania, jeden punkt uwagi, jedna linia ucieczki, konkretne światło>

No text, no letters, no numbers, no watermark, no logo.
```

Dla kadrów mapowych (typ „full-screen map shot”, serie 98–112) dopisz zawsze:

- `TOP-DOWN FULL-SCREEN MAP SHOT, 16:9` — wymusza kadr z góry,
- materiał: `aged map paper`, `ink street grid`, `painterly impasto`,
- światło: `warm amber line / lamp glow` kontra `deep teal shadow in the paper folds`,
- **bez ludzi** (`no characters`) — mapy to osobny, reużywalny plan.

Generator bloku: `python3 tools/style_lock.py --prompt keyframe`.

## 4. Pipeline — komendy

```bash
# 1. prompt
python3 tools/style_lock.py --prompt keyframe

# 2. generacja (surowy PNG 1376×768) -> assets/media/keyframes/
#    nazwa: keyframe-NNN-<slug>.png  (NNN = numer z project.json)

# 3. Full HD + pochodne + QC
python3 tools/keyframe_fullhd.py render            # cała partia
python3 tools/keyframe_fullhd.py render --only 106,107

# 4. tylko kontrola (bez zapisu)
python3 tools/keyframe_fullhd.py check
python3 tools/style_lock.py --audit --only keyframes

# 5. dane + publikacja
python3 tools/build_shots.py && python3 tools/check_site.py
python3 tools/build_all.py            # potem PR -> main -> Pages
```

`keyframe_fullhd.py render` robi pięć rzeczy naraz: crop do 16:9 → Lanczos do 1920×1080 → UnsharpMask (r 2.2 / 115% / próg 3) → WebP 1400/720 + pełny → QC palety i siatkę kontrolną `assets/media/boards/keyframes-arcane-oil-fullhd.png`.

## 5. Siatka kontrolna (contact sheet)

Po każdej partii powstaje plansza kontrolna: miniatury w siatce 4 kolumny, pod każdą wynik `amber + teal = score` z kolorem (zielony = w stylu, czerwony = poza). To **jedyny akceptowany dowód QC** w PR — wklej link do `assets/media/boards/keyframes-arcane-oil-fullhd.png`.

## 6. Kolejność i numeracja

- Numery 01–112 = kanon sezonu, kolejność fabularna (Episode 1 → 12). Nowy kadr dostaje **kolejny wolny numer**, nigdy „w środku”.
- Slug z `project.json` = slug pliku. Zmiana slugu = zmiana pliku + wpisu + `shots.json`.
- Partie produkujemy po **5–10 kadrów**, zawsze z jednym motywem (np. „mapy odc. 11–12”), żeby styl nie rozjechał się w trakcie serii.

## 6a. Publikacja na Pages — allow-lista (pułapka)

Artefakt Pages **pomija każdy PNG**, którego nie ma w `tools/pages-keep-png.txt`. Plik może leżeć w repo i być w manifestach, a mimo to dać 404 na stronie. Nowy kadr, plansza albo wzorzec stylu dopisujemy do allow-listy **w tym samym PR-ze**, w którym wchodzi grafika:

```bash
grep -c "assets/img/keyframes" tools/pages-keep-png.txt   # co jest publikowane
python3 tools/build_pages_artifact.py                     # sprawdź drzewo publikacji
du -sh .pages-out                                          # budżet < 1 GiB
```

## 7. Definicja ukończenia (DoD) partii

- [ ] każdy plik 1920×1080 w `assets/img/keyframes/`
- [ ] każdy plik ma wpis w `project.json#keyframes` i `png` ≠ null w `shots.json`
- [ ] WebP + 2 miniatury na dysku
- [ ] `keyframe_fullhd.py check` → wszystkie „HD OK”
- [ ] siatka kontrolna wygenerowana i podlinkowana w PR
- [ ] `check_site.py` → 0 błędów
- [ ] plik dopisany do `tools/pages-keep-png.txt` (inaczej 404 na Pages)
- [ ] PR scalony do `main`, deploy Pages `success`

## 8. Stan na 2026-12-09 (po partii 106–112)

| Metryka | Wartość |
|---|---|
| Keyframe'y w kanonie | 112 |
| Pliki Full HD 1920×1080 | **8** (92, 106–112) |
| Kadry 1600×672 (do podniesienia) | 104 |
| Nowe kadry w Arcane Oil (partia mapowa) | 6 × 1920×1080 |
| QC partii | 106 = 13,9% · 109 = 14,3% · 111 = 13,0% (w stylu); 107/108/110/112 wątpliwe (6,5–9,4%) |
| Kolejny krok | przegenerowanie 107/108/110/112 z mocniejszą ambra ORAZ podniesienie 104 kadrów 1600×672 do 1920×1080 |

---

**Powiązania:** [`STYLE_ARCANE_OIL.md`](STYLE_ARCANE_OIL.md) (W-06) · [`WORKFLOW.md`](WORKFLOW.md) (W-01) ·
[`ANIMATION_WORKFLOW.md`](ANIMATION_WORKFLOW.md) (W-02) · [`WORKFLOW_REGISTRY.md`](WORKFLOW_REGISTRY.md)
