# Rejestr zapisanych workflow (`WORKFLOW_REGISTRY.md`)

Centralny rejestr powtarzalnych procesów produkcyjnych używanych w portfolio **WARSAW MAP**.
Każdy workflow jest opisany w osobnym pliku i dołączony do niniejszego katalogu.
Nowy workflow dodaje się w **sekcji A** (wykaz workflow) i **sekcji B** (dziennik zmian).

---

## A. Wykaz workflow

| ID | Nazwa | Plik | Status | Opis |
|---|---|---|---|---|
| W-01 | Generowanie i publikacja grafik WARSAW FIVE | [`WORKFLOW.md`](WORKFLOW.md) | aktywny | Paczki grafik (akcje/lokalizacje/kadry), QC, build manifest, testy E2E, deploy Pages. |
| W-02 | Testy animacji 2D/2.5D i publikacja odtwarzacza | [`ANIMATION_WORKFLOW.md`](ANIMATION_WORKFLOW.md) | aktywny | Kamera multiplane, separacja warstw, montaż, dźwięk, walidacja MP4, publikacja wideo. |
| W-03 | Generowanie wallpaper Arcane / Fortiche | [`WALLPAPER_WORKFLOW.md`](WALLPAPER_WORKFLOW.md) | aktywny | Połączenie charactery × scenerie w stylu Arcane/Fortiche, nowe efekty atmosferyczne, upscale 1920px, logo, web-JPEG, galeria `wallpaper.html`, deploy Pages. |
| W-04 | Generowanie ujec ze scenariusza | [`SCENARIO_SCENE_WORKFLOW.md`](SCENARIO_SCENE_WORKFLOW.md) | aktywny | Ujęcia scen z `SCENARIUSZ.md`/`SCENARIO.md` w identitety WARSAW FIVE (cinematic digital realism), rejestr w `project.json`, manifest, biblioteka `#library` i katalog, deploy Pages. |
| W-05 | Gra filmowa FIVE VOICES — produkcja i publikacja | [`cinematic/README.md`](cinematic/README.md) | aktywny | Scenariusz i graf misji w `cinematic/js/data.js`, silniki (`story`, `mission`, `evidence`, `save`, `audio`), walidacja grafu i testy `node --test tests/cinematic.test.mjs`, publikacja pod `/04/cinematic/` (Pages). Nazwa marki i adres: [`PROJECTS.md`](PROJECTS.md). |

---

## B. Dziennik zmian (log)

### W-03 — Wallpaper Arcane / Fortiche

| # | Data | Efekt / seria | Kompozycje | Wynik |
|---|---|---|---|---|
| 1 | 2026-12-07 | Bazowe kompozycje (panorama, ulica, most, noc, rynek, dachy, wprowadzające, szczegół) | 10 | wallpaper.html v1, 40 obrazów (20 kompozycji × czyste+logo) |
| 2 | 2026-12-07 | Różne kompozycje (od tyłu, dachy nocne, contemplative, foreground) | 10 | 40 obrazów (40 kompozycji łącznie) |
| 3 | 2026-12-07 | Efekty atmosferyczne set 1 (god-rays, deszcz, śnieg, złota mżawka, rim-light, blue hour, chmury, eteryczny, aurora, ciepły blask) | 10 | 60 obrazów (50 kompozycji) |
| 4 | 2026-12-07 | Efekty atmosferyczne set 2 (mżawka, żarówka, srebro, listokrzak, gwiazdy, promienie, dym, tęcza, neon, świetliki) | 10 | 80 obrazów (60 kompozycji) |
| 5 | 2026-12-07 | Efekty atmosferyczne set 3 (flare lensowy, błękitna porta, trail gwiazd, bioluminescencja, vintage mosiężny, kosmiczna nebula, podwójna tęcza, burza elektryczna, lampiony, krystaliczny szron) | 10 | 100 obrazów (70 kompozycji) — strona live |

**Stan aktualny (W-03):** 70 kompozycji / 140 obrazów web w galerii `wallpaper.html`
(master-PNG lokalnie w `praga-art/warsaw_map/wallpapers/`, nie w git).

### W-04 — Ujęcia ze scenariusza

| # | Data | Scena / odcinek | Liczba ujec | Wynik |
|---|---|---|---|---|
| 1 | 2026-12-07 | Bazowe ujęcia scen (Nocny tramwaj, Księga, Archiwum, Pięcioro przeciw panoramie, Pierwszy rysunek, Pod podwórkiem, Pokój map, …) | — | workflow utworzony i zarejestrowany; ujęcia generowane zgodnie z SCENARIUSZ.md |

**Stan aktualny (W-04):** workflow aktywny, gotowy na serię ujec ze scenariusza. Ujęcia trafiają do `assets/img/scenes/` + `project.json` → biblioteka `#library` i katalog `catalog.html`.


---

## C. Zasady zarządzania rejestrem
1. Nowy workflow pisze się jako osobny plik `*_WORKFLOW.md` w root repo.
2. Dodajemy wpis w **sekcji A** (wykaz) z ID, linkiem i statusem.
3. Dla workflow generującego serię — wpis w **sekcji B** (dziennik) z datą, serią, liczbą kompozycji i wynikiem.
4. Status: `aktywny` (używany), `zamknięty` (nieużywany), `przerwany` (wstrzymany).
5. Rejestr jest zawsze aktualizowany po każdej zakończonej paczce.
