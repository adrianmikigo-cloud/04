# WARSAW FIVE — Workflow produkcji grafik postaci (`WORKFLOW-PRODUKCJA.md`)

Osobny schemat linii produkcyjnej **rozbudowy grafik bohaterów** (widoki, pozy, ruchy,
emocje, gesty, sekwencje) — generowanie partiami po 10, QC, księgowanie, testy i publikacja
na GitHub Pages. Uzupełnia:

- `WORKFLOW.md` — ogólny schemat generowania i publikacji grafik strony (akty, sceny, keyframes),
- `ANIMATION_WORKFLOW.md` — schemat animacji 2D/2.5D i publikacji wideo.

Stan na **2026-12-07**: PR-y scalone do #63, strona żyje pod
https://adrianmikigo-cloud.github.io/04/ , prezentacja bohaterów:
https://adrianmikigo-cloud.github.io/04/heroes/

---

## 1. Źródła prawdy i dozwolone źródła grafik

- **Jedyny dozwolony katalog źródłowy grafik:** `assets/media/characters/`
  (w tym podkatalog `ink3d/`). Nie używać jako źródeł: `assets/img/characters/`,
  `ANIMATION_TEST/`, `anim/`, `tools/`, `README.md`, scenariuszy ani tego pliku.
- **Kanon tożsamości:** portrety **v01 Painterly Ink** (★) + pomocniczo Ink-3D
  (`ink3d/ink3d-01-zosia-view-fullbody.jpg` itd.). **Nigdy nie używać v02 jako referencji tożsamości.**
- **Wyjątek — wersje Arcane:** generowane z portretów `*-v03-arcane-painted.png`
  (styl Arcane/Fortiche Oil Painted, jak „#12 Kuba Nowak — Style C").
- **Jedno źródło prawdy o produkcji:** `assets/media/characters/EXPANSION-INVENTORY.md`
  (inwentarz PL, tabele QC) + `assets/media/characters/expansion-backlog.json`
  (locki, szablon promptu, kolejka `pending_batches_10`, sekcje `generated_*`).
- Manifest `assets/data/media-manifest.json` jest **generowany** przez `tools/build_media.py` —
  nie edytować ręcznie (workflow Pages i tak go regeneruje przy deployu).

## 2. Bohaterowie i locki tożsamości (1:1)

| ID | Postać | Wiek | Locki (musi być 1:1 na każdej grafice) |
|---|---|---|---|
| char-01 | **Zosia Wiśniewska** | 15 | Rude loki, musztardowy beanie, ołówek za uchem, piegi i plamki farby, naszyjnik półksiężyc, pasiasty T-shirt, katana jeansowa z przypinkami i farbą, szkicownik, jeansy z farbą, brązowe buty |
| char-02 | **Kuba Nowak** | 16 | Buzzcut, blizna prawej brwi, gogle na czole, słuchawki na szyi, bomber z kożuszkiem, bluza z kapturem, smar na dłoni, klucz płaski przy pasie, cargo, ciemne buty robocze |
| char-03 | **Mila Kowalczyk** | 15 | Warkocze bokserskie z czerwonymi gumkami, kremowo-karmazynowy dres z paskami, gwizdek, rękawiczki bez palców, stoper, biało-czerwone sportowe |
| char-04 | **Antek Zieliński** | 13 | Żółty ołówek za uchem, okrągłe okulary, granatowa parka z kożuszkiem, zielony sweter, plecak z tubami map, plan miasta, beżowe spodnie, proporcje 13-latka, brązowe buty |
| char-05 | **Nina Sokołowska** | 16 | Afro ze srebrnymi spinkami, złote kółka, pomarańczowe słuchawki, czarny golf, długi płaszcz w panterkę z futrzanym kołnierzem, musztardowe sztruksy, magnetofon kasetowy na pasku, ciemne botki |

Uzupełnienia zachowawcze (źródła źródłowe ucinają poniżej kolan — stałe): Kuba ciemne buty
robocze; Mila biało-czerwone sportowe; Antek brązowe buty; Nina ciemne botki.
Zosia — obuwie potwierdzone Ink-3D. Tło kanoniczne: ciemny teal + ciepła poświata po prawej.

Style portretów: **v01/A Painterly Ink ★kanon**, v02/B Cinema 3D, v03/C Arcane ★, v04/D Anime/Europa.

## 3. Decyzje produkcyjne (2026-12-07)

- Style produkowane: **tylko tusz 2D, kinowe 3D, arcane/olej** (anime v04 nieprodukowane).
- Produkcja **sekwencyjna**: najpierw wszystkie kategorie w tuszu 2D, potem v02 (kinowe 3D),
  potem v03 (arcane/olej) — w tym retroaktywnie wersje 3D/arcane dla `full_body` (+80 plików).
- **Równa liczba poz dla każdego bohatera.** Metoda „catchup first”: najpierw dogonić
  postać z najmniejszą liczbą, potem rotacja **2 pozy × 5 postaci = partia 10**.
- Arcane dodawane jako **kolejna wersja równoległa** obok tuszu (nazwa z sufiksem `_arcane`),
  w tej samej kolejności poz co tusz. **Arcane poses: KOMPLET 110/110 ✅**
- Partie po **10 grafik na turę** (limit generacji obrazów na turę; odrzuty też zużywają limit).

Kolejność poz (22): `neutral-standing, hands-on-hips, arms-crossed, hands-in-pockets,
hands-raised, hands-behind-head, sitting-chair, sitting-floor, crouching, kneeling,
bending-over, leaning-forward, turning-around, looking-over-shoulder, leaning-wall,
lying-down, propped-on-hands, arm-extended, pointing-direction, holding-object,
lifting-object, asymmetrical-pose`.

## 4. Konwencje plików

Katalogi: `assets/media/characters/char-0{1..5}-<slug>/{full_body,poses,motion,emotions,gestures}/`
(`motion/emotions/gestures` na razie puste — `.gitkeep`).

- Pozy: `<char-id>_pose-<slug>.jpg`, wersja Arcane: `<char-id>_pose-<slug>_arcane.jpg`
- Widoki: `<char-id>_view-{front,back,left,right}-profile_fullbody.jpg`,
  dodatkowe: `view-{3q-left,3q-right,top-slight,bottom-slight}_fullbody.jpg`
- Plansze (montaż PIL): `<char-id>_turnaround-4views_board.jpg`,
  `<char-id>_extraviews-4_board.jpg` (wysokość 1000, tło 24,38,44)
- Standard wymiarów: **896×1200** (wyjątki udokumentowane w inwentarzu).
- **Konwencja profili:** `view-left-profile` = twarz do **LEWEJ** krawędzi kadru;
  `view-right-profile` = do **PRAWEJ**. Nie odbijać lustrzanie (asymetrie postaci).
  ⚠️ Pliki profili Niny L/R prawdopodobnie mają zamienione nazwy — niezweryfikowane.

## 5. Szablon promptu generacji

Z backlogu (`prompt_template_en`), zawsze z dopiskiem o pełnej sylwetce w kadrze:

> One single standalone full-body illustration, {VIEW_OR_ACTION}, of exactly the same
> character as in the reference images: {LOCK}. Painterly ink 2D gouache style, thin dark
> contour, same dark teal studio background as reference. Complete silhouette from head top
> to shoe soles fully inside frame with margins, correct anatomy, exactly two arms and two
> legs, five fingers per hand, no text, no other people, no extra accessories.
> Emotion/action must read in face AND whole body (posture, shoulders, hands, head).

Obowiązkowo: „ONE single figure only, centered”, dokładny opis pozy/kąta,
„Complete full body in frame … nothing cropped” (zapobiega panoramom i triptykom).

## 6. Proces partii (batch) — krok po kroku

1. **Wybór partii:** `pending_batches_10[0]` z `expansion-backlog.json`
   (przy catchupie skład partii modyfikowany ręcznie, np. Kuba ×8 + Mila ×2).
2. **Generacja:** 10 wywołań `generate_image` równolegle. Źródła: portret v01
   (+ Ink-3D fullbody dla Zosi); dla Arcane portret v03. Ścieżki wg §4.
3. **QC:** odczyt **każdej** grafiki (`read_file`). Kryteria: locki 1:1, pełna sylwetka
   w kadrze, anatomia (2 ręce/2 nogi, 5 palców), czytelność pozy w całej sylwetce,
   brak tekstu/znaków wodnych/obcych postaci. Wynik: `PASS` albo `PASS WITH NOTE`
   (drobiazgi — bez regeneracji). Odrzut filtra treści → przeformułować prompt
   i ponowić w następnej turze (limit 10/turę).
4. **Captions:** dopisać wpisy do `poses/captions.json` każdej postaci (słownik po nazwie pliku):
   `title`, `title_pl`, `note`, `note_pl` (PL bez znaków diakrytycznych), `group: expansion-poses`,
   `variant: expansion`, `character: <slug>`. Notatka zawiera wynik QC i numer batcha.
5. **Backlog:** dodać sekcję `generated_2026-12-07_batchN_*` (lista `{path, qc}`),
   notatkę ze stanami liczbowymi, `pending_count -= 10`, zaktualizować `pending_batches_10[0]`
   na następną partię.
6. **Inwentarz:** dopisać sekcję `#### Batch N` do `EXPANSION-INVENTORY.md`
   (tabela Plik/QC + linia stanu i następnej partii) — po poprzednim batchu, przed `---`.
7. **Manifest:** `python3 tools/build_media.py`, potem przywrócić znaczniki czasu filmów
   (nadpisywane regeneracją: test-03 `""`, test-01 `2026-12-06T10:14:00Z`,
   Train `2026-12-06T15:30:26+01:00` — dopasowanie dokładną nazwą pliku!) oraz
   `git checkout -- assets/data/video-manifest.json`; usunąć `tools/__pycache__/`.
8. **Testy:**
   - `node tools/check_assets.mjs` — oczekiwane `182/182` (oryginał PNG + miniatury WebP + wpis manifestu).
   - `node tests/e2e.mjs http://127.0.0.1:5312/` — oczekiwane `153/153`. Uwagi praktyczne:
     jsdom przez symlink `/home/user/01/IMAGE-STUDIO/node_modules/jsdom` → `/tmp/wftest/node_modules/jsdom`
     (gdy `/tmp` zniknie: `npm install jsdom` w `/tmp/wftest` i odtworzyć symlink);
     serwer na 5312 = lekki Node static (media: same nagłówki — test sprawdza tylko status;
     tekst/JS/JSON: pełna treść); **test trwa ~6 min** (pętla po triggerach galerii śpi
     260 ms + 240 ms na każdy) — to **nie** zawieszenie, nie zabijać przedwcześnie.
9. **Publikacja:** commit → `git push origin arena/ac0bbd9a-04` →
   `gh pr create --base main` → `gh pr merge <nr> --merge` → obserwacja Pages
   (`gh run list/view --branch main`). Workflow `.github/workflows/pages.yml`
   (push na `main` → `build_media.py` → deploy) publikuje automatycznie (~2–8 min).
   Konflikt w `media-manifest.json`/`expansion-backlog.json` przy równoległym PR:
   scalić `origin/main`, dla backlogu wziąć własną wersję (nadzbiór sekcji batchy),
   manifest zregenerować z połączonego drzewa.
10. **Strona bohaterów** (`heroes/index.html`): po zmianie liczby poz tuszu zaktualizować
    statystyki `inkPoses` w tablicy `CHARS`. Galeria: strzałki ‹ ›, wymuszony fullscreen,
    `object-fit: contain` (nigdy nie przycinać), licznik, klawiatura/gesty.

## 7. Stan produkcji (2026-12-07)

| Linia | Stan |
|---|---|
| full_body podstawowe + plansze turnaround | 20/20 ✅ |
| full_body dodatkowe + plansze extraviews-4 | 20/20 ✅ |
| poses **Arcane** | **110/110 ✅** (22/22 × 5) |
| poses **tusz 2D** | **64/110** (Zosia 13, Kuba 13, Mila 13, Antek 13, Nina 12) |
| motion / emotions / gestures / sekwencje (tusz) | 0 — w kolejce |
| pending (tusz, wszystkie kategorie) | **626** |

Następna partia (batch 22): turning-around Antek+Nina + looking-over-shoulder ×5 +
leaning-wall ×3. Potem: leaning-wall Antek+Nina + lying-down ×5 + propped-on-hands ×3 itd.,
aż tusz poses = 110; dalej motion 110 → emotions 130 → gestures 95 → sekwencje 245;
potem style v02, potem v03 dla wszystkiego (w tym retroaktywne +80 dla `full_body`).

## 8. Pułapki i znane problemy

- **Limit 10 generacji/turę** — także odrzuty i nieudane próby go zużywają; nowej tury
  nie da się odpalić automatycznie (tylko wiadomość użytkownika).
- **Filtry treści** odrzucały m.in.: Nina `pose-hands-on-hips` tusz (batch 6 → retry batch 7 PASS),
  Antek `pose-bending-over_arcane` (batch 13 → przeformułowany prompt batch 14 PASS),
  Antek `pose-lying-down_arcane` (batch 15 → prompt „resting on a blanket…” batch 16 PASS).
- **Pillow:** zawsze `pip install -q --break-system-packages pillow` (PEP 668);
  w świeżych turach moduł może brakować — doinstalować przed operacjami PIL.
- **Artefakt Pages** przekroczył zalecany 1 GB („Deployment might fail”) — deploye na razie
  przechodzą; przy okazji rozważyć odchudzenie dużych plików źródłowych.
- Sandbox nie ma sieci do `github.io` — publikację weryfikować przez `gh run`/`gh api`
  i lokalny serwer podglądu.

## 9. Linia SCENERIE (pomysł użytkownika, 2026-12-07; realizowana od 2026-12-07)

Nowa linia „ostatnia wersja scenerii": **ładne i efektowne ujęcia kamienic Warszawy
i Pragi z bohaterami** — uwzględnić **Pragę** w pomysłach; nowe pomysły mile widziane.
Koncepcje startowe (do dopracowania przy wznowieniu):
ulica Pragi-Północ o złotej godzinie (kamienice, bruk, tory tramwajowe); piątka bohaterów
na tle kamienic; Zosia szkicująca fasadę przy Brzeskiej; Kuba przy tramwaju na tle kamienic;
Mila trenująca na podwórku między kamienicami; Antek z planem miasta pod ozdobnym portalem;
Nina z magnetofonem o zmierzchu przy neonach Pragi; nocna scena — mokry bruk, świecące okna,
piątka idąca przy przejeżdżającym tramwaju; dachy kamienic o zachodzie (Zosia+Kuba);
praskie podwórko z praniem i muralami (Nina+Antek).
Pierwsza partia (10 ujęć) wyprodukowana 2026-12-07 — katalog `assets/media/scenery/`, sekcja „Scenerie 1” w inwentarzu oraz galeria na stronie bohaterów (`heroes/index.html`, kotwica `#scenery`). Partia 2 (10 ujęć) wyprodukowana 2026-12-07 (Stare Miasto o świcie, bulwary wiślane, Ząbkowska, warsztat Kuby, klatka schodowa, Dworzec Wschodni, mural Chopina, bazar Różyckiego, mural Zosi, bieg Mili nad Wisłą); łącznie 20 ujęć scenerii. Wersje Arcane/Fortiche partii 2 (te same ujęcia 11–20, sufiks `_arcane`, źródła v03) wyprodukowane 2026-12-07; łącznie 30 plików scenerii.

## 10. Linia KEYFRAME'Y SCENARIUSZOWE (pomysł użytkownika, 2026-12-07)

Osobna linia keyframe'ów do konkretnych scen wg `SCENARIUSZ.md` (37 scen, 12 odcinków) — obok 25 pierwotnych klatek strony `keyframes/`. Pliki `assets/img/keyframes/keyframe-NN-<slug-en>.png` 1600×672 (2,39:1), styl malarski kinowy jak klatki 01–25; postacie z referencji v01 (Painterly Ink). Metadane (EN/PL) w `assets/data/project.json` → `keyframes[]`; pochodne webp/thumbs + wpisy w `assets/js/image-manifest.json`; strona `keyframes/index.html` ma twardo zakodowane `DATA` — przy każdej partii dopisywać wpisy i aktualizować liczniki (meta, nagłówek, `FEATURED`).

- Partia 1 (2026-12-07): keyframe-76…85 = sceny 1–10 (odc. 1–5): Nocny tramwaj, Stół w kuchni, Księga, Stara fotografia, Archiwum, Sala akt, Pięcioro przeciw panoramie, Deszczowy przystanek, Pierwszy rysunek, Brama stadionu. QC 10/10 PASS (numery 76–85, bo równoległa linia produkcyjna zajęła 26–75 na `main`; uwagi QC: 80 napisy na segregatorach; 83 światła przejeżdżającego tramwaju; 84 pseudo-teksty plakatów).
- Partia 2 (2026-12-07): keyframe-86–91, 93–95 = sceny 11–20 (odc. 5–9), kadry z naciskiem na PRZEDMIOTY (łapy treningowe, drzwi pod podwórkiem, prasa drukarska, warstwy map, domofon, magnetofon, pudełko po butach, plan 1944, szkicownik). QC 9/9 PASS (uwagi: 88/89/94 drobny pseudo-tekst na arkuszach; 95 jedna sylwetka więcej niż w obsadzie). kf-92 (scena 17 „Drzwi w piwnicy”) zablokowany przez moderację — retry na początku partii 3.
- Partia 3 (2026-12-07): keyframe-96–105 = sceny 21–30 (odc. 9–11), NOWE UJĘCIE: mapa na cały ekran, spójny styl kartografii jak w grze (referencje: `background-map-table-plate.png`, `scene-12-the-second-map.png` — kremowy papier, tuszowe ulice, musztardowe kwartały, szaro-morska Wisła; bez postaci, mapa czytelna na całej grafice). QC 10/10 PASS (drobne pseudo-napisy jak w referencjach).
- Partia 4 (2026-12-07): retry kf-92 (scena 17, ujęcie przedmiotowe) + kf-106–112 = sceny 31–37 jako mapy pełnoekranowe (Ep. 11–12, finał). NOWY DOM plików: `assets/media/keyframes/` (oryginały PNG + `captions.json` jak scenerie; `media-manifest.json` celowo bez keyframes — jak scenerie); pochodne w `assets/img-webp/media/keyframes/` i `assets/thumbs/media/keyframes/`; `check_assets.mjs` obsługuje klucze `media/…` (oryginał spod `assets/`, nie `assets/img/`). Klatki 01–91 i 93–105 zostają w `assets/img/keyframes/`. Przy okazji wygenerowano ponownie kf-95 (poprzednio 6 sylwetek, teraz dokładnie 5). QC 9/9 PASS.
- Stan: wszystkie 37 scen pokryte klatkami. Dalej wg potrzeb (np. migracja starszych klatek do `assets/media/`).

## 11. Pipeline audio/wideo (2026-12-07)

Pakiety z PyPI: `numpy`, `scipy`, `moviepy`, `imageio-ffmpeg` (binarka ffmpeg bez systemowego). Głos lektora: audycja `add_voice` (PL, narration) -> `voice-00`; nagrania przez `generate_speech` (tylko mowa, bez muzyki/spiewu).

**Voice Lab (S-35, od 2026-12-09).** Wszystkie próbki głosu i całe audio projektu leżą w jednym miejscu i mają jedną stronę:
`assets/audio/voice-lab/*.mp3` (próbki emocji) + opisy w `assets/audio/voice-lab/index.json`, strona `glos.html`.

- Nagrywanie: `add_voice` (PL, narration) → `voice_id`, potem `generate_speech` do `assets/audio/voice-lab/NN-<emocja>.mp3`
  (10 klipów na turę; krótkie kwestie 3–8 s, żeby porównywać rejestr i emocje, nie czytać całych scen).
- Opis próbki (emocja, kwestia, zastosowanie, sesja i `voice_id`) dopisujemy w `index.json`; bez wpisu plik
  i tak trafi na stronę, ale z plakietką „bez opisu”.
- Strona: `python3 tools/build_voice_lab.py` — skanuje **całe repo** (także `book02/audio/`,
  `story-studio/assets/audio/`, `assets/audio/narration/`), liczy czas z nagłówków plików (bez ffmpeg),
  grupuje na Voice Lab / audio projektu i generuje odsłuch z filtrami emocji. `--check` pilnuje aktualności w CI,
  `--stats` pokazuje same liczby. Strona nie wymaga Pillow — działa na runnerze.
- Nowa partia próbek: nagraj → dopisz opisy → `build_voice_lab.py` → commit (deploy sam opublikuje audio).

**Generator głosu (S-36).** Jedno nagranie → wiele barw i ustawień bez ponownej syntezy.
`tools/voice_engine.py` przetwarza plik łańcuchem: formanty (`asetrate` + `rubberband`) → EQ (ciepło 220 Hz,
obecność 3,2 kHz, powietrze 9,5 kHz) → tempo → kompresja → pogłos → pasmo (telefon 300–3400 Hz, taśma) → `loudnorm`
(−16 LUFS). Presety (V-01…V-16) leżą w jednym słowniku `PRESETS`; `--export` zapisuje
`assets/audio/voice-lab/presets.json`, który czyta strona (krzywe pasma, karty presetów, przełącznik bazy).

- Macierz z jednego pliku: `python3 tools/voice_engine.py matrix --source 01-narracja-neutralna.mp3 --presets narrator-low,trailer-score --gender male --register`
  (warianty `NN-slug__preset.mp3` w voice-lab, wpisy dopisane do `index.json` z ustawieniami).
- Podgląd barwy bez nagrywania: `python3 tools/voice_engine.py say "Ulica Pięciu Głosów" --preset antagonist-cold`
  (syntetyczny trzon mowy przez ten sam łańcuch — pokazuje rejestr, nie zastępuje syntezy).
- QC: `voice_engine.py presets` wypisuje rozstrzygnięte wartości (pitch/formant/tempo/…) po profilu bazy;
  `build_voice_lab.py --check` pilnuje, żeby `presets.json` i `glos.html` odpowiadały silnikowi.
- Uwaga: `rubberband` jest w buildzie ffmpeg z pakietu `imageio-ffmpeg`; przy braku filtr wraca do samego
  EQ (skrypt wykrywa to i nie przerywa rendera).

- `tools/synth_sfx.py` — syntetyczne SFX WAV (mono 22050 Hz) do `assets/audio/sfx/`: `rain`, `tram-bell`, `knocking`, `lamp-buzz`, `city-night` (proceduralnie numpy/scipy; jakosc podstawowa).
- `tools/make_keyframe_film.py` — montaz MP4 z klatek (Ken Burns push/pull 24 fps, fade in/out) przez pipe do ffmpeg; opcjonalnie petla ambient (np. `book02/audio/*.mp3`, glosnosc regulowana) + lektor WAV z opoznieniem; miks AAC.
- Demo: `assets/media/films/keyframes-scenes-01-10-lektor.mp4` (strona prezentacji: `demo/index.html` — filmy + lektor + SFX + ambienty gry/Story Studio, filtry kategorii, odtwarzanie w przegladarce) (30 s, sceny 1-10 = kf-76..85, ambient `game-intro` + lektor PL `assets/audio/narration/scenes-01-10-lektor.wav`). Wersje robocze w `demo/` (niecommitowane).
- Brak: generatora muzyki, bibliotek SFX (siec tylko github/npm/pypi), systemowego ffmpeg/sox (zastepuje je imageio-ffmpeg), DaVinci/Audacity/Blender.
