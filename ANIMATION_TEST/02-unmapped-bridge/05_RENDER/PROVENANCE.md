# PROVENANCE — Test 02 / „The Unmapped Bridge” (a01-e01-s01-05)

## Źródło mastera (jedyne użycie pikseli spoza repo)

- **Plik:** kadr załącznik od autora projektu (czat 2026-12-06): `a01-e01-s01-05-the-unmapped-bridge.png` — night, tramwaj na moście, panorama Warszawy.
- **Kopia mastera w repo:** `used_masters/the-unmapped-bridge.jpg` (JPEG 1600×672, sRGB) — SHA-256: `af302d6cfe15323f6c0233ac4cb9b4784671fc16b2645c55c3c22cc4ebfb59b5`
- Master **nie pochodzi** z `assets/img/**` ani `assets/media/**` (kadr nie istnieje w repo — autor dostarczył go bezpośrednio). Wszystkie oryginały w `assets/**` pozostały **niezmienione** (`git diff -- assets/img` pusty; jedyne nowe pliki w `assets/media/acts/act-1/` to kopia mastera + finalny MP4 + poster).

## Użycie mastera

- **Płyta tła + sprite tramwaju** — piksele 100% z mastera (brak re-generacji, brak AI img2img, brak nowej grafiki).
- Strefa zasłonięta przez tramwaj (mgła/bark dalszego brzegu/pokład) — **zrekonstruowana syntetycznie** (mirror/lerp/gradient + ziarno) wyłącznie na potrzeby animacji; nie jest to „oryginał" i nie tworzy nowej sceny.
- Kadr 0 filmu jest bitowo zgodny z masterem przed enkodem (max diff 0; po H.264 max 20, 154 px > 12).

## Narzędzia (bezpłatne, lokalne; zero usług zewnętrznych/API/kredytów)

- Python 3.11 + OpenCV (headless 4.12.0.88), NumPy, Pillow, imageio-ffmpeg 8.0.2 (bundled GPL FFmpeg 9.0.2 — użytek wewnętrzny, bez redystrybucji binariów).
- Encode H.264 High, yuv420p, BT.709, faststart; audio: cisza AAC-LC 48 kHz stereo 192 kb/s (film jest celowo niemy — brak ścieżki muzycznej/foley).
- Brak: GPU, modeli I2V, usług w chmurze, płatnych API.

## Pliki i SHA-256

| Plik | SHA-256 |
|---|---|
| `05_RENDER/the-unmapped-bridge_1080p24.mp4` | `31cdaaae131803cc5ecad309a4b76aa58d83cbdbfd975fbb9954723d4594c310` |
| `05_RENDER/the-unmapped-bridge_1080p24_silent.mp4` | `53b73c05be287ed7660f98b36862a3b35887e5a57d7c1484b5cec431923e1e44` |
| `05_RENDER/the-unmapped-bridge_1600x672.mp4` | `97f2a8f430c65199d5573bba9dbf0a7820845e49a1c4e2c2fb975c1f1beba140` |
| `used_masters/the-unmapped-bridge.jpg` | `af302d6cfe15323f6c0233ac4cb9b4784671fc16b2645c55c3c22cc4ebfb59b5` |
| `06_REPORT/qc-original-vs-video.jpg` | `714a99653e4430a160c16af2e7318358997c8ca470f941b2c7629d5b9e1a40e9` |

Kamera: zamrożona. Ruch: wyłącznie tramwaj (transformacja sztywna, easing smootherstep). Tło poza strefą zrekonstruowaną: bitowo zgodne z masterem.
