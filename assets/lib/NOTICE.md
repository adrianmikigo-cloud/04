# VENDORED LIBRARIES — SERIAL STUDIO 2D
Źródła zweryfikowane 2026-12-06. Binarki wciągnięte z oficjalnych tarballi npm; nic nie proxy'owane ani nie modyfikowane.

| Plik | Pakiet | Wersja | Rozmiar | Licencja | Zastosowanie |
|---|---|---|---|---|---|
| gsap/gsap.min.js | gsap (gsap.com) | 3.15.1 | 72 KB | GreenSock standard "no charge" (free dla wszystkich zastosowań, komercyjnych też) — https://gsap.com/standard-license | anim/demo/ kamery, cut-iny, caption fade |
| gsap/README.md | gsap | — | tarball readme | attribution | źródło licencji gsap |
| pixi/pixi.min.js | pixi.js | 8.23.0 | 892 KB | MIT (© 2013–2023 Mathew Groves, Chad Engler i kontrybutorzy) — pełny tekst: pixi/LICENSE | gotowy do parallaxu/cząsteczek v8 (w demo nieużywany celowo) |
| pixi/LICENSE | pixi.js | — | 1,1 KB | MIT | wymagane przez licencję |

Źródła: https://registry.npmjs.org/gsap/-/gsap-3.15.1.tgz · https://registry.npmjs.org/pixi.js/-/pixi.js-8.23.0.tgz

## Stack Python (tools/anim_requirements.txt — NIE vendored, instalowany per maszyna w venv)
moviepy 2.1.2 · imageio-ffmpeg 0.8.2 (bundled ffmpeg v9.0.2, **GPL** — wyłącznie internal, nie redystrybuować binarki) · pillow 11.3.0
