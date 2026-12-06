# SERIAL STUDIO 2D — pakiet produkcyjny (vendored)

Zestaw bibliotek dobrany do WARSAW FIVE: 100% istniejąca grafika, zero generowania pikseli,
deterministyczny render. Zainstalowano/vendored zgodnie z decyzją „wgraj rekomendację” (2026-12-06).

## Co jest w pakiecie

| Warstwa | Co | Gdzie | Instalacja |
|---|---|---|---|
| Browser player | **GSAP 3.15.1** (kamera, cut-iny, captions) | `assets/lib/gsap/gsap.min.js` | vendored, 0 zależności |
| Browser sprite/particles | **PixiJS 8.23.0** (MIT, v8) — gotowy do parallax/deszczu WebGL | `assets/lib/pixi/pixi.min.js` | vendored |
| Live demo na istniejących grafikach | 3 sceny interaktywne | `anim/demo/index.html` | otwórz w przeglądarce (działa też z `file://`) |
| Renderer MP4 (opcja B) | **MoviePy 2.1.2 + imageio-ffmpeg** (bundled ffmpeg v9.0.2, GPL — internal) + **Pillow 11.3.0** | `tools/anim_requirements.txt` | venv per maszyna, **nie** system pip |
| Smoke test MP4 | 2 s Ken Burns + caption → h264 1600×672@24 | `tools/anim_smoke_kenburns.py` | `pip install -r tools/anim_requirements.txt` |

## Uruchomienie

```bash
# 1) Demo w przeglądarce (nic nie instalujesz)
open anim/demo/index.html        # macOS / xdg-open / start — albo po prostu dwuklik
# po merge do main: https://adrianmikigo-cloud.github.io/04/anim/demo/

# 2) Render MP4 (venv — Debian PEP 668 nie puszcza pip systemowego)
python3 -m venv .venv && .venv/bin/pip install -r tools/anim_requirements.txt
.venv/bin/python tools/anim_smoke_kenburns.py /tmp/test.mp4
```

Wynik smoke testu (2026-12-06): `/tmp/warsaw-five-smoke.mp4` — 331 KB, 2,35 s @ 24 fps, 1600×672, h264.

## Jakie to daje możliwości (w skrócie, na naszych assetach)

- **Motion-comics**: push-in/pull-out/pan po 182 plate’ach (crop ≤12%, deterministyczny seed)
- **Pseudo-parallax 2 plany**: płyta scene/location + cząsteczki (deszcz Canvas/Pixi) + vignette/flicker
- **Cut-iny anime**: ujęcia akcji Mili (sprint/hurdle/vault — `extras/mila-kowalczyk/`) jako 0,5–0,9 s „genga”
- **Expression swap**: 5 twarzy × crossfade 80–120 ms (neutral ↔ determination/fear/laughter/exhaustion/resolve)
- **Caption lower-thirds** + przyszłe `.vtt` (EN+PL) z SCENARIO.md; QC `check_episode.mjs` (do zrobienia w P0)
- **MP4 h264** z tej samej specyfikacji co preview (MoviePy teraz; Remotion po decyzji D1)
- **Batch**: pętla po `episode.json` → 12 odcinków tym samym kodem (P3)

## Czego ten pakiet NIE daje (i co wymaga osobnej pracy)

- Szkielet/rigging/walk cycles/lip-sync — grafiki są płaskie i nieprzezroczyste; potrzebna segmentacja (Krita) — patrz R1/R2 w audycie
- Głosu finalnego — Arena speech = scratch (audycja G3); Piper OSS lokalnie jako darmowa alternatywa
- Komercji Remotion bez kwalifikacji Free License (D1) — dlatego opcja B (MoviePy) jest domyślna

## Status względem audytu (AUDIT-01, s. 28)

Ten pakiet = realizacja "rekomendacji minimalnej" — **nie startuje P0**. Otwarte decyzje:
**D1** Remotion vs MoviePy · **D2** instalacje npm (remotion) · **D3** głos · **D4** sufit motion-comics · **D5** zakres E1 · **D6** e2e fix.
Dopóki nie odpowiesz, demo stoi na obecnej formie; nic nie trafia na Pages bez Twojej zgody (demo zadziała pod Pages dopiero po merge do `main`).
