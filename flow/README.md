# FLOW — klipy produkcyjne / production clips

Ten folder jest **źródłem prawdy** dla katalogu **FLOW**: wszystkie klipy MP4
z produkcji, które nie należą do drop-zone aktów (`assets/media/acts/`).

This folder is the **source of truth** for the **FLOW** catalog: production
MP4 clips that do not belong to the act drop-zone.

## Konwencja / Convention

```
flow/<dowolna-nazwa>.mp4     # clip — 1280×720 · 24 fps · H.264 + AAC
flow/<ta-sama-nazwa>.jpg     # poster: jedna klatka (np. 30% długości klipu)
```

- Nazwa może być dowolna — manifest bierze ją bez zmian (obsługiwane są też
  znaki nie-ASCII, np. `…`).
- Plakat musi mieć **ten sam stem** co MP4, inaczej karta pozostanie bez obrazu.
- Oryginałów nie ruszamy: żadne narzędzie nie nadpisuje ani nie przenosi MP4.

## Co się dzieje po wrzuceniu pliku / What happens on drop

1. `tools/build_video_manifest.py` znajduje każdy `.mp4` przez `git ls-files`
   (z `-z`, więc nazwy nie-ASCII też przechodzą), odczytuje realne parametry
   strumienia i nadaje `category: "flow"`.
2. `python3 tools/build_media.py` dopisuje klip do `media-manifest.json`
   (`branchVideos`), a `python3 tools/build_studio_index.py` — do katalogu
   **FLOW** w `assets/studio/studio-index.json`.
3. Klip pojawia się w czterech miejscach:
   - strona [`flow/`](index.html) — katalog z odtwarzaczem inline, PL/EN, szukaniem,
   - `catalog.html` — zakładka źródła **FLOW** + deck slidera,
   - `video.html` — filtr „Klipy FLOW”,
   - `studio/` — katalog **FLOW** (KATALOG · 08).

## Tytuły i opisy PL/EN

Kuratorowana tabela `FLOW_CLIPS` w `tools/build_video_manifest.py` (klucz = stem
pliku) dostarcza dwujęzyczny tytuł i notkę. Nowy plik bez wpisu nadal działa —
tytuł powstaje z nazwy pliku.

## Odświeżenie lokalne / Regenerate

```bash
python3 tools/build_video_manifest.py   # manifest wideo (kategoria flow)
python3 tools/build_media.py            # manifest mediów + katalog
python3 tools/build_studio_index.py     # indeks studio (FLOW)
# opcjonalnie, jeśli doszły nowe plakaty:
python3 tools/build_studio_thumbs.py    # wymaga Pillow
```
