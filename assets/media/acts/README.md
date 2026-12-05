# Multimedia aktów — jak dodać grafikę lub wideo

Wrzuć pliki do folderu aktu, do którego mają trafić:

- `act-1/` — Akt I (odcinki 1–3)
- `act-2/` — Akt II (odcinki 4–9)
- `act-3/` — Akt III (odcinki 10–12)

Podfoldery są dozwolone. Po wrzuceniu i wypchnięciu zmian na `main` pliki
same pojawią się w galerii aktu na stronie — manifest
(`assets/data/media-manifest.json`) regeneruje workflow Pages przy każdym
wdrożeniu. Lokalnie manifest odświeżysz poleceniem:

```
python3 tools/build_media.py
```

Obsługiwane formaty:

- grafiki: PNG, JPG, WebP, GIF, AVIF, SVG
- wideo: MP4, WebM, MOV, M4V, OGV

Tytuł klipu/grafiki powstaje z nazwy pliku (`nocny-tram-teaser.mp4` →
„Nocny tram teaser”). Plakat wideo możesz ustawić, dokładając obrazek o tej
samej nazwie obok klipu (np. `teaser.mp4` + `teaser.jpg`); bez niego użyty
zostanie pierwszy obraz z tego samego folderu.
