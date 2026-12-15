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
| W-06 | **ARCANE OIL — zablokowany styl domu** | [`STYLE_ARCANE_OIL.md`](STYLE_ARCANE_OIL.md) | aktywny | Jeden kanoniczny styl dla **wszystkich** grafik: postacie, wallpapery, keyframe'y, lokacje, tła, rekwizyty, plakaty. Paleta (amber/teal/ink), kanoniczny blok promptu, przepisy per typ, pipeline upscale + logo, QC palety (`style_lock --audit`). Wzorzec: `assets/img/styles/style-11-arcane-oil.png`, lock w `project.json#styleLock`. |
| W-07 | **Keyframe w Arcane Oil do Full HD** | [`KEYFRAME_WORKFLOW.md`](KEYFRAME_WORKFLOW.md) | aktywny | Ścieżka kadru: prompt wg W-06 → generacja 1376×768 → **1920×1080** (crop 16:9 + Lanczos + UnsharpMask) → pochodne WebP 1400/720 → QC palety ≥ 12% → `shots.json` → siatka kontrolna → Pages. Definicja ukończenia partii w §7. |
| W-08 | CITY REBORN — rekonstrukcja z fotografii archiwalnej | [`city-reborn/README.md`](city-reborn/README.md) · plan: [`city-reborn/ROADMAP.md`](city-reborn/ROADMAP.md) | aktywny | `ingest` (zdjęcie + źródło archiwalne) → `generate` (3 warianty, cache, historia) → `publish` (katalog + podglądy WebP + dossier) → `build_city_pages` (strona miasta) → `check_city_reborn` (bramka: hashe, sygnatura dossier, licencje, historia, powiązania z grą) → mostek lokalny. Testy: `node tests/city-reborn.mjs` (59) + `python3 tests/city-reborn-check.py` (24) + `node tests/cinematic-deeplink.mjs` (10). |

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

### W-06 — ARCANE OIL (styl domu)

| # | Data | Efekt / seria | Zakres | Wynik |
|---|---|---|---|---|
| 1 | 2026-12-09 | Wzorzec stylu `style-11-arcane-oil` + kanon promptu + paleta | 1 plansza 1376×768 wzorcowa | `STYLE_ARCANE_OIL.md`, `project.json#styleLock`, `tools/style_lock.py`, audyt palety 267 plików (69 w stylu / 198 do przegenerowania) |

### W-07 — Keyframe w Arcane Oil do Full HD

| # | Data | Partia | Liczba | Wynik |
|---|---|---|---|---|
| 1 | 2026-12-09 | Mapy odc. 11–12 (`keyframe-106…112`) + `92` | 6 nowych + 1 podniesiony | 7 × 1920×1080, pochodne WebP, QC: 106 = 13,9%, 109 = 14,3%, 111 = 13,0%; siatka kontrolna `assets/media/boards/keyframes-arcane-oil-fullhd.png` |

**Poprawka 2026-12-09:** `shots.json` wskazywał `assets/img-webp/media/keyframes/*.webp` — katalog, którego nie ma (WebP leżą w `assets/img-webp/keyframes/`). Strona `keyframes/` renderowała puste klatki dla 92 i 106–112, a `check_site.py` tego nie widział. Dodano S-31 (`check_shots_media.py`) i kontrolę `kadry webp` w `check_site.py`.

**Stan aktualny (W-07):** 8 kadrów Full HD, 104 kadry 1600×672 czekają na podniesienie. Naprawiono też 8 wpisów `project.json` wskazujących `media/keyframes/` zamiast `keyframes/` (przez co `shots.json` raportował brak masterów).

**Stan aktualny (W-06):** styl zablokowany i obowiązkowy. Nowa grafika bez przejścia `python3 tools/style_lock.py --audit` nie wchodzi do repo. Reguła domu: ambra + teal ≥ 12% próbek palety.

### W-01 — dziennik odtworzony z historii gita

| # | Data | Seria | Liczba | Wynik |
|---|---|---|---|---|
| 1 | 2026-12-06 | Keyframes 11–25 + `fit_frame.py` | 15 | `WORKFLOW.md` powstał, kadry w `project.json` |
| 2 | 2026-12-07 | Keyframes 26–35 (mapa/miasto, akt II/III) | 10 | seria W-01, katalog + biblioteka |
| 3 | 2026-12-07 | Keyframes 36–45 (postacie, DNA cinema-3d) | 10 | seria W-01 |
| 4 | 2026-12-07 | Keyframes 46–55 (postacie, Arcane/Fortiche) | 10 | seria W-01, początek stylu malarskiego |
| 5 | 2026-12-07 | Keyframes 56–65 (postacie, Arcane/Fortiche) | 10 | seria W-01 |
| 6 | 2026-12-07 | Keyframes 66–75 (postacie, Arcane/Fortiche) | 10 | seria W-01 |

### W-02 — dziennik odtworzony z historii gita

| # | Data | Test | Wynik |
|---|---|---|---|
| 1 | 2026-12-06 | Test 01 — Pokój map (28 s, 1080p24) | odtwarzacz + wpis w katalogu |
| 2 | 2026-12-06 | Test 02 — Stadion Narodowy / Druga mapa (28 s) | score + foley, QC, dokumentacja PL |
| 3 | 2026-12-06 | Test 04 — Night Tram Four (28 s) | QC + odtwarzacz PL/EN |
| 4 | 2026-12-06 | Test 05 — Warszawa w świetle (zoom & transitions, 28 s) | showcase przejść |
| 5 | 2026-12-07 | Test 06 — Keyframe Cinema (zoom, ruchy boczne, tekst odręczny) | domknięcie serii testów |

### W-05 — dziennik odtworzony z historii gita

| # | Data | Etap | Wynik |
|---|---|---|---|
| 1 | 2026-12-09 00:52 | Nazwa, marka i wpis rejestrowy FIVE VOICES | `PROJECTS.md` + sekcja A |
| 2 | 2026-12-09 | Silniki gry (story, mission, evidence, save, audio) + graf misji | `cinematic/js/`, testy `node --test` |


**Stan aktualny (W-04):** workflow aktywny, gotowy na serię ujec ze scenariusza. Ujęcia trafiają do `assets/img/scenes/` + `project.json` → biblioteka `#library` i katalog `catalog.html`.

### W-08 — CITY REBORN

| # | Data | Etap | Wynik |
|---|---|---|---|
| 1 | 2026-12-09 | Rdzeń + proweniencja | dossier per płyta, zamrożone prompty, źródło archiwalne, podglądy WebP, batch `--city/--all`, cache generowania; test e2e 28 → 38 |
| 2 | 2026-12-09 | Produkty | wariant ↔ wariant, strony miast z katalogu (`--check` w CI), paczka ZIP per płyta, filtr źródeł; test e2e 38 → 48 |
| 3 | 2026-12-09 | Wiarygodność | ścieżka czasu, sortowanie, paczka per miasto, historia wariantów z archiwum poprzednich PNG, bramka `check_city_reborn.py` (8 sekcji) + testy bramki; test e2e 48 → 56 |
| 4 | 2026-12-09 | Weryfikowalność + most zwrotny | podpis dossier (`signature` = sha256 treści bez podpisu) i `dossierSha256` w katalogu, komenda `verify`, bramka 9 sekcji + `--online` (HEAD do archiwów), link płyta ↔ miejsce w atlasie gry (`storyPlace`), deep-linki `?place=` i `#/plate=`; testy: e2e 59, bramka 17, silniki 59 |
| 5 | 2026-12-09 | Kontrakt publiczny + warstwa w mapie | `data/index.json` (`city-reborn/index@1`, 1,4 KB), `mapPlace` w rdzeniu, `districtKeys` (wspólny słownik dzielnic), sekcja „Tu było, tu jest rekonstrukcja” w karcie miejsca WARSAW MAP, `media.json` z `locationId`/`plateId` z kontraktu, link „Zobacz na mapie miasta” z płyty (tryb testu `CITY_REBORN_ANCHOR`); bramka 11 sekcji; `publish` idempotentny (dwa uruchomienia = czyste drzewo); testy: bramka 24, e2e 60, warsaw-map +5, galeria +4 |
| 6 | 2026-12-09 | Most do gry i mapy | deep-link gra ↔ archiwum w obie strony, wspólny słownik dzielnic, karta mapy z sekcją rekonstrukcji i linkiem zwrotnym; e2e 60 |
| 7 | 2026-12-09 | Strony miejsc + higiena buildu | `warsaw-map/miejsce/<id>/` (47 stron + indeks + sitemap + JSON-LD), idempotentny `build_all` (daty z manifestów, stabilny `generated`, deterministyczne `related`); testy stron 24, test idempotencji |

**Stan aktualny (W-08):** 1 płyta / 3 warianty / 1 miasto; archiwum gotowe na kolekcję,
czeka na rekordy archiwalne (Etap 2).

---

## C. Zasady zarządzania rejestrem
1. Nowy workflow pisze się jako osobny plik `*_WORKFLOW.md` w root repo.
2. Dodajemy wpis w **sekcji A** (wykaz) z ID, linkiem i statusem.
3. Dla workflow generującego serię — wpis w **sekcji B** (dziennik) z datą, serią, liczbą kompozycji i wynikiem.
4. Status: `aktywny` (używany), `zamknięty` (nieużywany), `przerwany` (wstrzymany).
5. Rejestr jest zawsze aktualizowany po każdej zakończonej paczce.

---

## C. Rejestr narzędzi (skille)

Spis wszystkich skryptów projektu — jedno zadanie, jedno wywołanie. `build_all` (S-01) łączy je w jeden build, a `check_site` (S-02) pilnuje, żeby nic nie rozjechało się przed publikacją. Dodano 2026-12-08 (Faza 0–1 scalania site'u w jeden system).

| # | Skill | Co robi | Wywołanie |
|---|---|---|---|
| **Build i publikacja** | | | |
| S-01 | Jeden build | manifesty → katalogi → shots → kontrola; `--publish` dokłada artefakt Pages | `python3 tools/build_all.py` |
| S-02 | Kontrola integralności | manifest↔dysk, podpisy, allow-lista, martwe linki, budżet < 1 GiB, strony-sieroty | `python3 tools/check_site.py` |
| S-03 | Kanon kadrów | `assets/data/shots.json` z `project.json#keyframes` (112 kadrów) | `python3 tools/build_shots.py` |
| S-04 | Manifest aktów | `media-manifest.json` ze scen w `assets/media/acts/` | `python3 tools/build_media.py` |
| S-05 | Manifest wideo | `video-manifest.json` — każdy MP4 w repo | `python3 tools/build_video_manifest.py` |
| S-06 | Artefakt Pages | przycina repo do < 1 GiB wg allow-listy | `python3 tools/build_pages_artifact.py` |
| S-07 | Allow-lista | przepisuje `pages-keep-png.txt` z pomiaru realnych requestów | `python3 tools/build_pages_keep_list.py` |
| S-08 | Scenariusz | `SCENARIUSZ.md` + `SCENARIO.md` z `project.json` | `python3 tools/build_scenario.py` |
| **Grafika** | | | |
| S-09 | Normalizacja kadrów | doprowadza PNG/JPG do zablokowanych formatów | `python3 tools/fit_frame.py` |
| S-10 | Pochodne WebP | miniatury 720/1400 + `image-manifest.json` | `python3 tools/build_assets.py` |
| S-11 | Plansze castingowe | hi-res plansze porównawcze postaci | `python3 tools/build_character_boards.py` |
| S-12 | Plansze logo | plansze prezentacyjne z samodzielnych PNG logo | `python3 tools/build_logo_boards.py` |
| S-13 | Logo RGBA | wyciąga prawdziwe 32-bitowe przezroczyste PNG | `python3 tools/extract_transparent_logos.py` |
| **Katalogi modułów** | | | |
| S-14 | FLOW — manifest | `flow/flow.json` z klipów | `python3 tools/build_flow_manifest.py` |
| S-15 | FLOW — strona | statyczne karty wygenerowane z katalogu | `python3 tools/build_flow_page.py` |
| S-16 | Biblioteka mediów | `studio/studio-index.json` | `python3 tools/build_studio_index.py` |
| S-17 | Miniatury biblioteki | WebP (96 szt.) | `python3 tools/build_studio_thumbs.py` |
| S-18 | CITY REBORN | pomiar płyt + katalog + dopisanie do allow-listy | `python3 tools/city_reborn.py publish` |
| **Wideo i audio** | | | |
| S-19 | Film z kadrów | Ken Burns + fade + ambient/lektor → MP4 | `python3 tools/make_keyframe_film.py` |
| S-20 | Smoke test renderera | test ścieżki MP4 (MoviePy) | `python3 tools/anim_smoke_kenburns.py` |
| S-21 | SFX proceduralne | syntetyczne efekty bez zewnętrznych sampli | `python3 tools/synth_sfx.py` |
| S-22 | Audyt PDF | 30-stronicowy audyt możliwości | `python3 tools/build_audit_pdf.py` |
| **QC** | | | |
| S-23 | Kompletność assetów | PNG + WebP ×2 dla każdego wpisu `project.json` | `node tools/check_assets.mjs` |
| S-24 | Pomiar requestów | które PNG-i strona faktycznie pobiera | `node tools/measure_pages_requests.mjs` |
| S-25 | Dodawanie keyframes | skrypty wsadowe dla partii 36–75 | `node tools/add_keyframes_36_45.mjs` |
| S-26 | Pre-flight pary pod Flow | sprawdza proporcje, skok jasności/koloru, przepalenia — zanim wyślesz kadry do Veo | `python3 tools/flow_precheck.py A.png B.png` |
| S-27 | Kontrola aplikacji WARSAW MAP | waliduje kontrakt danych (schema.json), relacje `related`/`locationId`, pliki zdjęć, dzielnice oraz komplet 8 motywów i 8 układów — zatrzymuje deploy przed publikacją pustej mapy | `python3 tools/check_warsaw_map.py` |
| S-28 | Indeks multimediów galerii | skanuje istniejące zasoby repo (kadry, sceny, zdjęcia lokacji, portrety, plakaty, klipy Flow, loga, rekonstrukcje) i generuje `warsaw-map/data/media.json` + miniatury WebP; `--check` pilnuje aktualności w CI | `python3 tools/build_warsaw_media.py` |

| S-29 | **Lock stylu ARCANE OIL** | jedno źródło prawdy o wyglądzie: wypisuje typy grafik i paletę, generuje kanoniczny blok promptu dla typu (postać/wallpaper/keyframe/lokacja/rekwizyt/plakat), audytuje paletę gotowych PNG (ambra+teal ≥ 12%) i sprawdza kompletność locka (`--status`) | `python3 tools/style_lock.py --prompt keyframe` · `--audit` · `--status` |

| S-30 | **Keyframe → Full HD** | crop 16:9 + Lanczos do 1920×1080 + UnsharpMask, pochodne WebP/miniatury, QC palety Arcane Oil (ambra+teal ≥ 12%) i siatka kontrolna partii; `check` pokazuje rozmiar i wynik stylu każdego kadru | `python3 tools/keyframe_fullhd.py render` · `check` |

| S-31 | **Kadry — kompletność webp** | sprawdza, czy każdy kadr z `shots.json` ma plik, który strona `keyframes/` naprawdę ładuje (webp, nie PNG) i czy `hasMaster` nie kłamie; wykrywa też pliki współdzielone przez kilka kadrów | `python3 tools/check_shots_media.py` |

| S-32 | **Plansze informacyjne Full HD** | generuje serię plansz 1920×1080 z danych repo (git, project.json, rejestr, katalogi): skille, projekty, grafiki, historia, style, wallpapery, pipeline keyframe, workflow, linki — zero ręcznych list | `python3 tools/build_info_boards.py` · `--only 5,7` · `--list` |

| S-33 | **Galeria plansz Full HD** | skanuje `assets/media/boards/`, dokłada tytuł/opis/kategorię i generuje statyczną stronę `plansze.html` (filtry, lightbox, pobieranie PNG); `--check` pilnuje aktualności w CI | `python3 tools/build_plansze_page.py` |

| S-34 | **Dane galerii grafik** | czyta `assets/img/` + allow-listę Pages i przepisuje listę `GRAFIKI` w `podglad-galezi.html` (ścieżki webp/thumb, flaga „PNG na Pages”); `--check` pilnuje, żeby galeria nie została w tyle za dyskiem | `python3 tools/build_gallery_data.py` |
| S-35 | **Voice Lab — próbki głosu** | skanuje **całe repo** w poszukiwaniu audio (mp3/wav/ogg/opus/m4a/flac/aac), czyta opisy emocji z `assets/audio/voice-lab/index.json`, liczy czas z nagłówków (bez ffmpeg) i generuje stronę `glos.html`: odsłuch, filtry emocji, sesje syntezy, pobieranie; `--check` pilnuje aktualności w CI | `python3 tools/build_voice_lab.py` · `--check` · `--stats` |
| S-36 | **Generator głosu (DSP)** | bierze nagranie z syntezy mowy i przetwarza je presetem: barwa (formanty), pitch (półtony), ciepło/obecność/powietrze w paśmie, tempo, chrypka, pogłos, kompresja, pasmo telefonu/taśmy, wypoziomowanie do −16 LUFS; 16 presetów (V-01…V-16) + profil bazy (męska/żeńska/neutralna); `matrix` robi macierz wariantów z jednego pliku i dopisuje je do Voice Lab, `presets --export` zapisuje `presets.json` dla strony, `say` daje podgląd barwy bez nagrywania | `python3 tools/voice_engine.py presets` · `render … --preset` · `matrix --source … --presets …` · `say "…"` |

| S-37 | **Graf linków — prawdziwe sieroty** | BFS od `index.html` po statycznych `href` (prefiks `/04/`, linki katalogowe `dir/` → `dir/index.html`); strona poza grafem = błąd. Surowsze od check_site „sieroty", który seeduje listę z `nav.json` (nierenderowanego przez strony) | `python3 tools/check_link_graph.py` · `--list` · `--json` |
| S-38 | **Bramka metadanych stron** | na każdej stronie: `<title>` unikalny (≥ 10 znaków), `meta description` 40–300, `lang`, dokładnie jeden `h1`, `canonical` dokładnie pod bazą Pages, `og:title`; `--fix` dopisuje brakujące canonical/og:* (idempotentne), treść zostawia człowiekowi | `python3 tools/check_meta.py` · `--fix` · `--json` |

| S-39 | **sitemap.xml + robots.txt** | generuje rootowy `sitemap.xml` (każda opublikowana strona HTML poza panelem admin, konwencja adresów jak `canonical` w S-38) i `robots.txt` z linkiem do sitemapu; `--check` pilnuje aktualności | `python3 tools/build_sitemap.py` · `--check` · `--json` |
| S-40 | **Sync rejestrów** | spójność `nav.json` ↔ `PROJECTS.md` ↔ `README.md`: href-y wskazują na istniejące pliki, pliki z linków marek są zarejestrowane w nav.json, id/href unikalne, `baseUrl` zgodne; wpisy `legacy` raportowane jako ostrzeżenie | `python3 tools/check_registries.py` · `--json` |
| S-41 | **Axe na top-strony** | jsdom + axe-core (WCAG 2.1 A/AA, bez przeglądarki) na 19 głównych stronach: portfolio, katalogi, lista stron, mapa, biblioteki, gra — obok `cinematic-axe` (6 stanów gry); kontrola negatywna w zestawie | `node tests/site-axe.mjs` (wchodzi w `tests/run-all.mjs`) |
| S-42 | **Zależności zewnętrzne** | inwentarz originów per plik i klasa (load/js/link/data/text) z plików publikowanych; allow-lista `tools/external-origins.txt` — nowy host bez wpisu = błąd; `--online` (HEAD) opcjonalnie, ostrzeżenia | `python3 tools/check_external_deps.py` · `--online` · `--json` |
| S-43 | **Budżet każdej strony** | statyczna inwentaryzacja referencji każdej `*.html` (HTML+CSS+svg; `<script>` wycięty, bo to szablony) i waga: linked CSS (wg linku), inline `<style>`, referencje do plików; media liczone osobno (na żądanie, nie w sumie); `--check`: suma ≤ 16 MiB (próg podnieść świadomie, nigdy żeby przeszło) i 0 brakujących plików | `python3 tools/check_page_budget.py` · `--check` · `--json` |
| S-44 | **Baseline wizualny (regresja)** | `capture` = zrzuty 10 stron w Chromium (@sparticuz, bootstrap z paczki) bez JS i bez sieci zewnętrznej; `compare` = pixelmatch gałąź ↔ `origin/main` w jednym runie CI (worktree main → dwa `capture` → `compare`), limit 0.10 % pikseli/stronę, diffy PNG jako artefakt przy failure | `node tools/visual_baseline.mjs capture` · `compare` · `--diff` · CI job `visual` |
| S-45 | **Lista stron — wszystkie strony serwisu** | generuje `strony.html`: czytelny indeks wszystkich opublikowanych stron (ten sam zbiór co `sitemap.xml`, S-39; bez panelu admina) z linkiem względnym, opisem, ścieżką w repo i adresem publikacji. Tytuły/opisy z `nav.json` (moduły), `locations.json` (56 miejsc atlasu), a dla stron spoza rejestrów — z `<title>`/`meta description` samej strony. Grupy: Moduły główne, Warsaw Map · Miejsca, Testy animacji, Narzędzia, Dema, Indeks i panele. Strona działa bez JS; skrypt dokłada wyszukiwarkę i filtr grup. `--check` w CI pilnuje aktualności, test `tests/pages-list.py` (35 asercji) | `python3 tools/build_pages_list.py` · `--check` · `--json` · `python3 tests/pages-list.py` |

> Zasada: nowy skrypt w `tools/` bez wpisu w tej tabeli jest nieskończony — dopisz go tutaj, zanim zamykasz PR.
