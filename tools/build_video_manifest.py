#!/usr/bin/env python3
"""Build assets/data/video-manifest.json — every video file in the repository (stdlib only).

Runs locally and in .github/workflows/pages.yml (via tools/build_media.py) with zero
third-party dependencies. Parses ISO BMFF (MP4/MOV) boxes directly to read real width,
height, duration, fps, H.264 profile/level, MP4 container color flags and audio track info.

- Discovers every tracked *.mp4 / *.webm / *.mov / *.m4v in the branch (git ls-files,
  with os.walk fallback outside git).
- Groups byte-identical copies by SHA-256 (catalog drop-zone copies vs test masters).
- Classifies each file: primary film (10), silent version, alternate resolution, catalog copy,
  or a FLOW clip (every MP4 dropped into flow/ — the production-flow reference reel).
- Attaches posters, bilingual titles/notes, player/report links, loudness from verification.json.
- Emits a branch-wide index of all HTML modules and key documents so every page can link them.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import pathlib
import re
import struct
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/data/video-manifest.json"
VIDEO_EXTS = {".mp4", ".webm", ".mov", ".m4v"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}

CONTAINER_BOXES = {b"moov", b"trak", b"mdia", b"minf", b"stbl", b"edts", b"udta", b"dinf"}
CODEC_NAMES = {
    "avc1": "H.264 / AVC",
    "avc3": "H.264 / AVC",
    "hvc1": "H.265 / HEVC",
    "hev1": "H.265 / HEVC",
    "vp09": "VP9",
    "av01": "AV1",
    "mp4v": "MPEG-4 Visual",
}
PROFILE_NAMES = {66: "Baseline", 77: "Main", 88: "Extended", 100: "High", 110: "High 10", 122: "High 4:2:2", 244: "High 4:4:4"}
COLOR_NAMES = {1: "BT.709", 5: "BT.601 PAL", 6: "BT.601 NTSC", 9: "BT.2020"}

# Canonical animation test metadata (player + report + fallback poster + bilingual copy)
TESTS = [
    {
        "test": 1,
        "id": "test-01-pokoj-map",
        "dir": "ANIMATION_TEST",
        "master": "ANIMATION_TEST/05_RENDER/warsaw_five_pokoj_map_1080p24.mp4",
        "player": "ANIMATION_TEST/",
        "report": "ANIMATION_TEST/06_REPORT/RAPORT_KONCOWY.md",
        "poster": "ANIMATION_TEST/03_STORYBOARD/frames/f0585_S6_map_glint_push_24.38s.jpg",
        "title": "The Map Room — Animation Test 01 (28 s)",
        "title_pl": "Pokój map — Test animacji 01 (28 s)",
        "note": "Rainy courtyard, 3-2-4 knocking under the dead tree, open hatch and the glowing map chamber (Ep. 6–7). Multiplane 2.5D from 6 existing plates with original score & foley.",
        "note_pl": "Deszczowe podwórko, pukanie 3–2–4 spod obumarłego drzewa, otwarty właz i komnata ze świecącą mapą (odc. 6–7). Animacja 2.5D z 6 istniejących plansz z autorską muzyką i foley.",
        "act": None,
        "episode": 6,
        "scene": None,
    },
    {
        "test": 2,
        "id": "test-02-unmapped-bridge",
        "dir": "ANIMATION_TEST/02-unmapped-bridge",
        "master": "ANIMATION_TEST/02-unmapped-bridge/05_RENDER/the-unmapped-bridge_1080p24.mp4",
        "player": "ANIMATION_TEST/02-unmapped-bridge/",
        "report": "ANIMATION_TEST/02-unmapped-bridge/06_REPORT/RAPORT_KONCOWY.md",
        "poster": "assets/media/acts/act-1/act1-e01-s01-05-the-unmapped-bridge.png",
        "title": "The Unmapped Bridge — Animation Test 02 (6 s)",
        "title_pl": "Most, którego nie ma na mapie — Test animacji 02 (6 s)",
        "note": "Single-plate motion study (Ep. 1, Sc. 01): the number 4 tram crosses the unmapped Vistula bridge while the background stays locked. Silent motion study.",
        "note_pl": "Studium ruchu na jednej planszy (odc. 1, sc. 01): „czwórka” przejeżdża przez most nad Wisłą przy zamrożonym tle. Studium ruchu bez ścieżki muzycznej.",
        "act": 1,
        "episode": 1,
        "scene": "tram-chase",
    },
    {
        "test": 3,
        "id": "test-03-stadion-druga-mapa",
        "dir": "ANIMATION_TEST/03-stadion-druga-mapa",
        "master": "ANIMATION_TEST/03-stadion-druga-mapa/05_RENDER/warsaw_five_stadion_druga_mapa_1080p24.mp4",
        "player": "ANIMATION_TEST/03-stadion-druga-mapa/",
        "report": "ANIMATION_TEST/03-stadion-druga-mapa/06_REPORT/RAPORT_KONCOWY.md",
        "poster": "ANIMATION_TEST/03-stadion-druga-mapa/05_RENDER/poster_stadion_druga_mapa.jpg",
        "title": "National Stadium / The Second Map — Animation Test 03 (28 s)",
        "title_pl": "Stadion Narodowy / Druga mapa — Test animacji 03 (28 s)",
        "note": "Aerial stadium bowl, concourse, catwalk above the floodlights and the second map (Ep. 5, 8–10). Multiplane 2.5D with light-motivated transitions and original score.",
        "note_pl": "Misa stadionu z lotu ptaka, przestrzeń pod trybunami, kładka nad reflektorami i druga mapa (odc. 5, 8–10). Animacja 2.5D z przejściami świetlnymi i autorską muzyką.",
        "act": None,
        "episode": 5,
        "scene": None,
    },
    {
        "test": 4,
        "id": "test-04-nocny-tramwaj-czworka",
        "dir": "ANIMATION_TEST/04-nocny-tramwaj-czworka",
        "master": "ANIMATION_TEST/04-nocny-tramwaj-czworka/05_RENDER/warsaw_five_nocny_tramwaj_1080p24.mp4",
        "player": "ANIMATION_TEST/04-nocny-tramwaj-czworka/",
        "report": "ANIMATION_TEST/04-nocny-tramwaj-czworka/06_REPORT/RAPORT_KONCOWY.md",
        "poster": "ANIMATION_TEST/04-nocny-tramwaj-czworka/05_RENDER/poster_nocny_tramwaj.jpg",
        "title": "Night Tram Four — Animation Test 04 (28 s)",
        "title_pl": "Nocny tramwaj „Czwórka” — Test animacji 04 (28 s)",
        "note": "Ep. 1, Sc. 01 in 8 existing plates: rainy Miodowa stop, boarding, glowing map, two cord tugs, three identical turns, Wanda's cab, Vistula bridge and the ghost stop.",
        "note_pl": "Odc. 1, sc. 01 na 8 istniejących planszach: deszczowa Miodowa, wsiadanie, świecąca mapa, dwa szarpnięcia linką, trzy identyczne zakręty, kabina Wandy, most i wiata-widmo.",
        "act": 1,
        "episode": 1,
        "scene": "tram-chase",
    },
    {
        "test": 5,
        "id": "test-05-warszawa-w-swietle",
        "dir": "ANIMATION_TEST/05-warszawa-w-swietle",
        "master": "ANIMATION_TEST/05-warszawa-w-swietle/05_RENDER/warsaw_five_warszawa_w_swietle_1080p24.mp4",
        "player": "ANIMATION_TEST/05-warszawa-w-swietle/",
        "report": "ANIMATION_TEST/05-warszawa-w-swietle/06_REPORT/RAPORT_KONCOWY.md",
        "poster": "ANIMATION_TEST/05-warszawa-w-swietle/05_RENDER/poster_warszawa_w_swietle.jpg",
        "title": "Warsaw in Light — Zoom & Transitions Showcase · Test 05 (28 s)",
        "title_pl": "Warszawa w świetle — pokaz zoomów i przejść · Test 05 (28 s)",
        "note": "Plot-free visual reel from 10 fresh plates (0 repeats from Tests 01–04): smootherstep camera zooms and 9 choreographed transitions locked to an original 90 BPM score.",
        "note_pl": "Przekrojowy pokaz bez fabuły z 10 świeżych plansz (0 powtórzeń z Testów 01–04): zoomy kamery smootherstep i 9 przejść w rytmie autorskiej muzyki 90 BPM.",
        "act": 1,
        "episode": None,
        "scene": None,
    },
]

# FLOW — production-flow reference clips. Every *.mp4 in flow/ is picked up
# automatically (source of truth: the folder itself); this table only supplies
# bilingual copy, an explicit display order and the poster convention.
# Poster: flow/<same-stem>.jpg (generated with any frame grabber, e.g. ffmpeg).
FLOW_CLIPS = {
    "Camera_transition_between_frames_c813f62d": {
        "order": 1,
        "title": "Camera Transition Between Frames",
        "title_pl": "Przejście kamery między klatkami",
        "note": "Flow study: one continuous camera move stitched between two keyframes — reference for shot-to-shot continuity.",
        "note_pl": "Studium flow: jedno ciągłe przejście kamery między dwiema klatkami — referencja ciągłości ujęć.",
    },
    "Cinematic_trailer_camera_transition_201178a5": {
        "order": 2,
        "title": "Cinematic Trailer — Camera Transition",
        "title_pl": "Kinowy trailer — przejście kamery",
        "note": "Trailer-grade camera move cut for the Season 01 promo; six seconds at 24 fps.",
        "note_pl": "Kinowe przejście kamery przygotowane do promocji sezonu 01; sześć sekund przy 24 fps.",
    },
    "Cinematic_trailer_transition_70ef71b0": {
        "order": 3,
        "title": "Cinematic Trailer — Transition",
        "title_pl": "Kinowy trailer — przejście",
        "note": "Light-and-shadow wipe used as a trailer beat between two plates.",
        "note_pl": "Przejście światłem i cieniem użyte jako rytmiczne cięcie trailera między dwiema planszami.",
    },
    "Create_movie_trailer_animation_e5e7849a": {
        "order": 4,
        "title": "Movie Trailer Animation",
        "title_pl": "Animacja trailera filmowego",
        "note": "Ten-second trailer build: title beat, reveal and endcard timing in one continuous animation.",
        "note_pl": "Dziesięciosekundowa animacja trailera: rytm tytułu, reveal i endcard w jednym ciągłym ujęciu.",
    },
    "Creating_cinematic_trailer_trans…_3bab20da": {
        "order": 5,
        "title": "Creating a Cinematic Trailer — Take B",
        "title_pl": "Tworzenie kinowego trailera — wariant B",
        "note": "Alternate ten-second cut of the trailer animation, kept for A/B comparison.",
        "note_pl": "Alternatywne, dziesięciosekundowe cięcie animacji trailera, zachowane do porównania A/B.",
    },
    "Girl_and_boy_riding_tram_27b6c28c": {
        "order": 6,
        "title": "Girl and Boy Riding the Tram — Take A",
        "title_pl": "Dziewczynka i chłopiec w tramwaju — wariant A",
        "note": "Ep. 1 night tram interior: Zosia points out of the rain-streaked window while Antek holds the strap. Take A.",
        "note_pl": "Wnętrze nocnego tramwaju (odc. 1): Zosia wskazuje coś za zaparowanym oknem, Antek trzyma się linki. Wariant A.",
    },
    "Girl_and_boy_riding_tram_be520d11": {
        "order": 7,
        "title": "Girl and Boy Riding the Tram — Take B",
        "title_pl": "Dziewczynka i chłopiec w tramwaju — wariant B",
        "note": "Second take of the night-tram interior beat, with a slightly wider framing and different motion timing.",
        "note_pl": "Drugie podejście do wnętrza nocnego tramwaju — nieco szerszy kadr i inny rytm ruchu.",
    },
    "Trailer_transition_camera_movement_e2980830": {
        "order": 8,
        "title": "Trailer Transition — Camera Movement",
        "title_pl": "Przejście trailera — ruch kamery",
        "note": "Push-in with parallax, tested for the trailer montage.",
        "note_pl": "Najazd z paralaksą testowany pod montaż trailera.",
    },
    "Trailer_transition_camera_movement_Cinematic_trailer_transition_merged": {
        "order": 11,
        "title": "Trailer Transition — Camera Movement + Cinematic Trailer — Transition",
        "title_pl": "Przejście trailera — ruch kamery + Kinowy trailer — przejście",
        "note": "Joined cut: the camera-movement clip followed by the city-road opening of the cinematic transition; cut before the boxing scene. The source clips are unchanged.",
        "note_pl": "Połączony montaż: najpierw klip z ruchem kamery, potem otwarcie z miejską drogą; scena bokserska została wycięta. Oryginały pozostają bez zmian.",
    },
    "Cinematic_trailer_transition_70ef71b0_city_scene_edit": {
        "order": 12,
        "title": "Cinematic Trailer — City Scene (Edit Cut)",
        "title_pl": "Kinowy trailer — scena miejska (do montażu)",
        "note": "Standalone edit copy of the city-road opening, ending before the boxing-scene transition at 3.25 seconds.",
        "note_pl": "Samodzielna kopia do montażu z miejskim otwarciem; kończy się przed przejściem do sali bokserskiej (3,25 s).",
    },
    "Cinematic_trailer_transition_70ef71b0_boxing_scene_edit": {
        "order": 13,
        "title": "Cinematic Trailer — Boxing Scene (Edit Cut)",
        "title_pl": "Kinowy trailer — scena bokserska (do montażu)",
        "note": "Standalone edit copy of the boxing scene, including its transition, starting at 3.25 seconds in the original.",
        "note_pl": "Samodzielna kopia ujęcia bokserskiego wraz z przejściem do sali; zaczyna się w 3,25 s oryginału.",
    },
    "Train_moving_on_bridge_4d0a1deb": {
        "order": 9,
        "title": "Train Moving on the Bridge",
        "title_pl": "Pociąg na moście",
        "note": "The original bridge clip that seeded The Unmapped Bridge scene; also kept at the repository root.",
        "note_pl": "Oryginalny klip mostu, od którego zaczęła się scena „Most, którego nie ma na mapie”; kopia leży też w katalogu głównym.",
    },
    "Vintage_tram_approaches_bridge_b0fee0b2": {
        "order": 10,
        "title": "Vintage Tram Approaches the Bridge",
        "title_pl": "Zabytkowy tramwaj podjeżdża do mostu",
        "note": "Night approach of the number 4 tram toward the Vistula bridge — motion reference for Animation Test 02.",
        "note_pl": "Nocne podjeżdżanie „czwórki” do mostu nad Wisłą — referencja ruchu do Testu animacji 02.",
    },
}

MODULES = [
    {
        "id": "home", "href": "index.html", "icon": "⌂",
        "title": "Main portfolio & full gallery", "title_pl": "Strona główna i pełna galeria",
        "note": "The Five, supporting cast, locations, all 37 scenes, acts, props, style studies, Ink-3D casting & logo boards.",
        "note_pl": "Piątka, postacie drugoplanowe, lokacje, wszystkie 37 scen, akty, rekwizyty, studia stylu, plansze Tusz 3D i logo.",
    },
    {
        "id": "video", "href": "video.html", "icon": "▶",
        "title": "Video cinema — all films & clips", "title_pl": "Kino wideo — wszystkie filmy i klipy",
        "note": "Dedicated video module: every animation test, logo variant, FLOW clip, source upload, silent cut and alt-resolution file.",
        "note_pl": "Osobny moduł wideo: wszystkie testy animacji, warianty z logo, klipy FLOW, surowe klipy, wersje nieme i alternatywne rozdzielczości.",
    },
    {
        "id": "flow", "href": "flow/", "icon": "≈",
        "title": "FLOW — production clip catalog", "title_pl": "FLOW — katalog klipów produkcyjnych",
        "note": "Every MP4 in flow/ with a same-stem poster: camera transitions, trailer cuts and tram/bridge reference motion.",
        "note_pl": "Wszystkie pliki MP4 z flow/ z plakatem o tej samej nazwie: przejścia kamery, cięcia trailera i referencje ruchu tramwaju i mostu.",
    },
    {
        "id": "catalog", "href": "catalog.html", "icon": "▦",
        "title": "Visual catalog & auto-slider", "title_pl": "Katalog wizualny i auto-slider",
        "note": "Auto-synced act media, character casting, logos, keyframes and all films with native aspect ratio.",
        "note_pl": "Automatycznie synchronizowane media aktów, casting postaci, logo, klatki kluczowe i wszystkie filmy w natywnych proporcjach.",
    },
    {
        "id": "book", "href": "book/", "icon": "❖",
        "title": "Interactive illustrated book", "title_pl": "Interaktywna księga ilustrowana",
        "note": "42 spreads / 84 pages with GSAP 3D page flip, PixiJS v8 effects, TOC and lightbox.",
        "note_pl": "42 rozkładówki / 84 strony z przewracaniem kart GSAP 3D, efektami PixiJS v8, spisem treści i lightboksem.",
    },
    {
        "id": "tests", "href": "ANIMATION_TEST/", "icon": "✦",
        "title": "Animation tests hub (01–05)", "title_pl": "Hub testów animacji (01–05)",
        "note": "Five PL/EN chapter players with storyboards, provenance, verification JSON and 8-point reports.",
        "note_pl": "Pięć odtwarzaczy PL/EN z rozdziałami, storyboardami, provenance, wynikami QC i raportami 8-punktowymi.",
    },
    {
        "id": "live-demo", "href": "anim/demo/", "icon": "⚡",
        "title": "Serial Studio 2D — live browser demo", "title_pl": "Serial Studio 2D — demo na żywo w przeglądarce",
        "note": "Interactive GSAP 3.15 + Canvas 2D rain demo on existing plates: Night Tram, Mila cut-in, Zosia expression swap.",
        "note_pl": "Interaktywne demo GSAP 3.15 + deszcz Canvas 2D na istniejących planszach: nocny tramwaj, cut-in Mili, zmiana ekspresji Zosi.",
    },
]

DOCUMENTS = [
    {
        "id": "scenario-pl", "href": "SCENARIUSZ.md", "format": "Markdown · PL",
        "title": "Full Season 01 screenplay (Polish)", "title_pl": "Pełny scenariusz sezonu 01 (polski)",
        "note": "Canonical Polish screenplay for all episodes and scenes.", "note_pl": "Kanoniczny polski scenariusz wszystkich odcinków i scen.",
    },
    {
        "id": "scenario-en", "href": "SCENARIO.md", "format": "Markdown · EN",
        "title": "Scenario & series bible (English)", "title_pl": "Scenariusz i biblia serialu (angielski)",
        "note": "English scenario, world rules and episode breakdown.", "note_pl": "Angielski scenariusz, zasady świata i rozpiska odcinków.",
    },
    {
        "id": "prompts", "href": "PROMPTY.md", "format": "Markdown · PL",
        "title": "Important prompts registry", "title_pl": "Rejestr ważnych promptów (PROMPTY.md)",
        "note": "All chat prompts A1–A9, image/casting templates, Ink-3D shader lock and QC prompt pitfalls.",
        "note_pl": "Wszystkie prompty czatowe A1–A9, szablony graficzne, lock shadera Tusz 3D i pułapki promptowe z QC.",
    },
    {
        "id": "workflow", "href": "WORKFLOW.md", "format": "Markdown · PL",
        "title": "Art & media production workflow", "title_pl": "Workflow grafik i mediów (WORKFLOW.md)",
        "note": "Character DNA, prompt templates, drop-zone rules (§8a) and batch log (§9).",
        "note_pl": "DNA postaci, szablony promptów, zasady publikacji mediów (§8a) i dziennik paczek (§9).",
    },
    {
        "id": "anim-workflow", "href": "ANIMATION_WORKFLOW.md", "format": "Markdown · PL",
        "title": "2D/2.5D animation playbook", "title_pl": "Playbook animacji 2D/2.5D",
        "note": "Reproducible pipeline: source audit, QA frames, render, decode verification, Pages & catalog publishing.",
        "note_pl": "Powtarzalna produkcja: audyt źródeł, klatki QA, render, weryfikacja dekodowania, publikacja na Pages i w katalogu.",
    },
    {
        "id": "audit-pdf", "href": "SERIAL_STUDIO_2D_AUDIT.pdf", "format": "PDF",
        "title": "Serial Studio 2D — technical audit", "title_pl": "Serial Studio 2D — audyt techniczny (PDF)",
        "note": "Tooling and 2D animation pipeline audit for the series.", "note_pl": "Audyt narzędzi i pipeline'u animacji 2D dla serialu.",
    },
    {
        "id": "anim-kit", "href": "anim/README.md", "format": "Markdown · PL",
        "title": "Vendored 2D animation kit notes", "title_pl": "Notatki pakietu animacji 2D (anim/)",
        "note": "GSAP, PixiJS v8, MoviePy/imageio-ffmpeg smoke test and capabilities.", "note_pl": "GSAP, PixiJS v8, smoke test MoviePy/imageio-ffmpeg i możliwości.",
    },
    {
        "id": "readme", "href": "README.md", "format": "Markdown · EN",
        "title": "Repository README & structure", "title_pl": "README repozytorium i struktura",
        "note": "Project map, local tooling, verification and deployment.", "note_pl": "Mapa projektu, narzędzia lokalne, weryfikacja i publikacja.",
    },
]


def rel(p: pathlib.Path) -> str:
    return p.relative_to(ROOT).as_posix()


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def list_tracked_videos() -> list[pathlib.Path]:
    try:
        # -z keeps non-ASCII names raw (git would otherwise quote them as "…\342\200\246…"),
        # so every FLOW clip such as Creating_cinematic_trailer_trans…_3bab20da.mp4 is seen.
        r = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        paths = [ROOT / ln for ln in r.stdout.split("\0") if pathlib.Path(ln).suffix.lower() in VIDEO_EXTS]
        return sorted((p for p in paths if p.is_file()), key=rel)
    except Exception:
        out = []
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in {"node_modules"}]
            for fn in files:
                if pathlib.Path(fn).suffix.lower() in VIDEO_EXTS:
                    out.append(pathlib.Path(base) / fn)
        return sorted(out, key=rel)


def _iter_boxes(buf: bytes, start: int, end: int):
    pos = start
    while pos + 8 <= end:
        size, btype = struct.unpack_from(">I4s", buf, pos)
        hdr = 8
        if size == 1:
            if pos + 16 > end:
                break
            size = struct.unpack_from(">Q", buf, pos + 8)[0]
            hdr = 16
        elif size == 0:
            size = end - pos
        if size < hdr or pos + size > end:
            break
        yield btype, pos + hdr, pos + size, pos
        pos += size


def probe_mp4(path: pathlib.Path) -> dict:
    """Read real stream parameters from ISO BMFF boxes without external binaries."""
    data = path.read_bytes()
    info: dict = {}
    if path.suffix.lower() not in {".mp4", ".mov", ".m4v"} or len(data) < 16:
        return info
    moov = next(((s, e) for t, s, e, _ in _iter_boxes(data, 0, len(data)) if t == b"moov"), None)
    if not moov:
        return info

    def walk(start: int, end: int, path_types: tuple[bytes, ...] = ()):
        for btype, s, e, raw in _iter_boxes(data, start, end):
            yield path_types + (btype,), s, e, raw
            if btype in CONTAINER_BOXES:
                yield from walk(s, e, path_types + (btype,))

    boxes = list(walk(*moov))
    for ptypes, s, e, _ in boxes:
        if ptypes[-1] == b"mvhd":
            ver = data[s]
            if ver == 1:
                ts, dur = struct.unpack_from(">IQ", data, s + 20)
            else:
                ts, dur = struct.unpack_from(">II", data, s + 12)
            if ts:
                info["duration"] = round(dur / ts, 4)

    for ptypes, s, e, _ in boxes:
        if len(ptypes) != 1 or ptypes[0] != b"trak":
            continue
        tstart, tend = s, e
        trak_children = [x for x in boxes if len(x[0]) >= 2 and x[0][0] == b"trak" and x[1] >= tstart and x[2] <= tend]
        handler = None
        width = height = None
        codec = None
        profile = None
        color = None
        channels = None
        sample_rate = None
        m_timescale = None
        stts_val = None
        for tp, ts, te, _ in trak_children:
            leaf = tp[-1]
            if leaf == b"tkhd":
                w_fix, h_fix = struct.unpack_from(">II", data, te - 8)
                width, height = round(w_fix / 65536), round(h_fix / 65536)
            elif leaf == b"hdlr":
                handler = data[ts + 8:ts + 12].decode("latin-1", "replace")
            elif leaf == b"mdhd":
                ver = data[ts]
                m_timescale = struct.unpack_from(">I", data, ts + (20 if ver == 1 else 12))[0]
            elif leaf == b"stts":
                cnt = struct.unpack_from(">I", data, ts + 4)[0]
                samples = 0
                ticks = 0
                off = ts + 8
                for i in range(min(cnt, 65536)):
                    sc, sd = struct.unpack_from(">II", data, off + i * 8)
                    samples += sc
                    ticks += sc * sd
                stts_val = (samples, ticks)
            elif leaf == b"stsd":
                entry_start = ts + 8
                if entry_start + 8 <= te:
                    esize, etype = struct.unpack_from(">I4s", data, entry_start)
                    fourcc = etype.decode("latin-1", "replace")
                    if fourcc in CODEC_NAMES:
                        codec = CODEC_NAMES[fourcc]
                        ew, eh = struct.unpack_from(">HH", data, entry_start + 32)
                        if ew and eh:
                            width, height = ew, eh
                        cpos = entry_start + 86
                        cend = min(te, entry_start + esize)
                        while cpos + 8 <= cend:
                            csz, ctp = struct.unpack_from(">I4s", data, cpos)
                            if csz < 8 or cpos + csz > cend:
                                break
                            if ctp == b"avcC" and csz >= 12:
                                prof_idc = data[cpos + 9]
                                level_idc = data[cpos + 11]
                                pname = PROFILE_NAMES.get(prof_idc, str(prof_idc))
                                profile = f"{pname}@L{level_idc / 10:.1f}"
                            elif ctp == b"colr" and csz >= 19:
                                prim, trc, mat = struct.unpack_from(">HHH", data, cpos + 12)
                                if prim in COLOR_NAMES and prim == trc == mat:
                                    color = COLOR_NAMES[prim]
                            cpos += csz
                    elif fourcc in {"mp4a", "ac-3", "ec-3", "opus", "alaw", "ulaw"}:
                        channels = struct.unpack_from(">H", data, entry_start + 24)[0]
                        sr_fix = struct.unpack_from(">I", data, entry_start + 32)[0]
                        sample_rate = sr_fix >> 16
                        info["audioCodec"] = {"mp4a": "AAC", "ac-3": "AC-3", "ec-3": "E-AC-3", "opus": "Opus"}.get(fourcc, fourcc)

        if handler == "vide":
            info["width"] = width
            info["height"] = height
            info["videoCodec"] = codec or "H.264 / AVC"
            if profile:
                info["profile"] = profile
            if color:
                info["colorSpace"] = color
            if m_timescale and stts_val and stts_val[1]:
                info["fps"] = round(stts_val[0] * m_timescale / stts_val[1], 4)
                info["frames"] = stts_val[0]
        elif handler == "soun":
            info["hasAudioTrack"] = True
            if channels:
                info["audioChannels"] = channels
            if sample_rate:
                info["audioSampleRate"] = sample_rate
    info.setdefault("hasAudioTrack", False)
    return info


_PREV_ADDED_CACHE: dict[str, str] | None = None


def prev_added_map() -> dict[str, str]:
    """`added` stamps already published in video-manifest.json.

    `git_added_iso()` dates a file by its first commit — truthful in a linear
    history, wrong after a squash (every file then shares the squash date).
    The published manifest is the better record, so it wins.
    """
    global _PREV_ADDED_CACHE
    if _PREV_ADDED_CACHE is not None:
        return _PREV_ADDED_CACHE
    out: dict[str, str] = {}
    try:
        prev = json.loads(OUT.read_text(encoding="utf-8"))
    except Exception:
        prev = {}
    for bucket in ("films", "additionalFiles"):
        for it in prev.get(bucket) or []:
            src, added = it.get("src"), it.get("added")
            # keep empty stamps empty: a file with no recorded date must not
            # inherit the squash commit's date just because git only knows that
            if isinstance(src, str) and isinstance(added, str):
                out.setdefault(src, added)
    _PREV_ADDED_CACHE = out
    return out


_GIT_ADDED_CACHE: dict[str, str] | None = None


def git_added_map() -> dict[str, str]:
    """Single batch git log pass -> oldest commit ISO date per video path."""
    global _GIT_ADDED_CACHE
    if _GIT_ADDED_CACHE is not None:
        return _GIT_ADDED_CACHE
    out: dict[str, str] = {}
    try:
        r = subprocess.run(
            ["git", "-c", "core.quotepath=false", "log", "--format=@@%cI", "--name-only", "--", "*.mp4", "*.webm", "*.mov", "*.m4v"],
            cwd=str(ROOT), capture_output=True, text=True, check=True,
        )
        cur = ""
        for ln in r.stdout.splitlines():
            ln = ln.strip()
            if not ln:
                continue
            if ln.startswith("@@"):
                cur = ln[2:].replace("+00:00", "Z")
            elif pathlib.Path(ln).suffix.lower() in VIDEO_EXTS and cur:
                out.setdefault(ln, cur)
    except Exception:
        pass
    _GIT_ADDED_CACHE = out
    return out


def git_added_iso(rel_path: str) -> str:
    return git_added_map().get(rel_path, "")


def parse_ebur(summary: str) -> dict:
    if not summary:
        return {}
    out = {}
    m = re.search(r"I:\s+(-?[\d.]+)\s+LUFS", summary)
    if m:
        val = float(m.group(1))
        if val > -60.0:
            out["integrated_lufs"] = val
    m = re.search(r"Peak:\s+(-?[\d.]+)\s+dBFS", summary)
    if m:
        val = float(m.group(1))
        if val > -60.0:
            out["true_peak_dbtp"] = val
    m = re.search(r"LRA:\s+(-?[\d.]+)\s+LU", summary)
    if m:
        out["lra_lu"] = float(m.group(1))
    return out


def load_verification(dir_rel: str) -> dict:
    p = ROOT / dir_rel / "05_RENDER/verification.json"
    if not p.is_file():
        return {}
    try:
        v = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
    f = v.get("final_mp4") or {}
    loud = dict(f.get("audio_loudness") or {})
    if "integrated_lufs" not in loud:
        loud.update({k: val for k, val in parse_ebur(f.get("audio_ebur128_summary") or "").items() if k not in loud})
    clean_loud = {k: loud[k] for k in ("integrated_lufs", "true_peak_dbtp", "lra_lu") if k in loud}
    if "integrated_lufs" not in clean_loud:
        clean_loud = {}
    streams = " ".join(f.get("ffmpeg_streams") or [])
    bt709 = "bt709" in streams or (f.get("h264_sps_vui_trace_headers") or {}).get("colour_primaries") == 1
    return {
        "verified": bool(v.get("passed", True)),
        "loudness": clean_loud,
        "bt709": bt709,
        "verificationUrl": rel(p),
        "provenanceUrl": rel(ROOT / dir_rel / "05_RENDER/PROVENANCE.md") if (ROOT / dir_rel / "05_RENDER/PROVENANCE.md").is_file() else "",
    }


def load_captions(dir_path: pathlib.Path) -> dict:
    p = dir_path / "captions.json"
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def find_poster(video_rel: str) -> str:
    p = ROOT / video_rel
    for ext in (".jpg", ".png", ".jpeg", ".webp"):
        cand = p.with_suffix(ext)
        if cand.is_file():
            return rel(cand)
    # Same directory image fallback (act drop-zone convention)
    sibs = sorted(q for q in p.parent.iterdir() if q.is_file() and q.suffix.lower() in IMAGE_EXTS) if p.parent.is_dir() else []
    if sibs:
        return rel(sibs[0])
    return ""


def build_manifest() -> dict:
    videos = list_tracked_videos()
    probes: dict[str, dict] = {}
    hashes: dict[str, str] = {}
    for vp in videos:
        rp = rel(vp)
        probes[rp] = probe_mp4(vp)
        probes[rp]["bytes"] = vp.stat().st_size
        hashes[rp] = sha256_file(vp)
        probes[rp]["sha256"] = hashes[rp]

    test_by_master = {t["master"]: t for t in TESTS}
    # Map act-catalog copies back to their test master via SHA-256
    sha_to_master = {hashes[t["master"]]: t for t in TESTS if t["master"] in hashes}
    caps_cache: dict[pathlib.Path, dict] = {}

    films: list[dict] = []
    extras: list[dict] = []
    branch_only: list[dict] = []

    for vp in videos:
        rp = rel(vp)
        pr = probes[rp]
        is_act = rp.startswith("assets/media/")
        is_flow = rp.startswith("flow/")
        test = test_by_master.get(rp) or sha_to_master.get(pr["sha256"])
        if test is None:
            test = next((t for t in TESTS if rp.startswith(t["dir"] + "/05_RENDER/")), None)
        is_master = rp in test_by_master
        stem_low = vp.stem.lower()

        caps = caps_cache.setdefault(vp.parent, load_captions(vp.parent))
        cap = caps.get(vp.name) or caps.get(vp.stem) or {}

        if is_master:
            role = "primary"
            category = "animation-test"
            canonical_of = rp
        elif test and is_act:
            role = "catalog-copy"
            category = "animation-test"
            canonical_of = test["master"]
        elif test and "silent" in stem_low:
            role = "silent"
            category = "animation-test"
            canonical_of = test["master"]
        elif test:
            role = "alt-resolution"
            category = "animation-test"
            canonical_of = test["master"]
        elif is_act:
            role = "primary"
            category = "logo-variant" if ("logo" in stem_low or "train-bridge" in stem_low or "bug" in stem_low or "reveal" in stem_low or "endcard" in stem_low) else "act-clip"
            canonical_of = rp
        elif is_flow:
            role = "primary"
            category = "flow"
            canonical_of = rp
        else:
            role = "primary"
            category = "source-upload"
            canonical_of = rp

        if test:
            title = cap.get("title") or test["title"]
            title_pl = cap.get("title_pl") or test["title_pl"]
            note = cap.get("note") or test["note"]
            note_pl = cap.get("note_pl") or test["note_pl"]
            if role == "silent":
                title += " — Silent cut"
                title_pl += " — wersja niema"
            elif role == "alt-resolution":
                title += f" — Native {pr.get('width', 1600)}×{pr.get('height', 672)}"
                title_pl += f" — natywne {pr.get('width', 1600)}×{pr.get('height', 672)}"
            elif role == "catalog-copy":
                title += " (catalog copy)"
                title_pl += " (kopia katalogowa)"
            poster = test["poster"] if (ROOT / test["poster"]).is_file() else find_poster(rp)
            player_url = test["player"]
            report_url = test["report"] if (ROOT / test["report"]).is_file() else ""
            ver = load_verification(test["dir"])
            act = test["act"]
            episode = test["episode"]
            scene = test["scene"]
        else:
            if category == "source-upload":
                title = cap.get("title") or vp.stem.replace("_", " ")
                title_pl = cap.get("title_pl") or title
                note = cap.get("note") or ("Original user-supplied bridge clip." if rp == "Train_moving_on_bridge_4d0a1deb.mp4" else "Video file in the repository.")
                note_pl = cap.get("note_pl") or ("Oryginalny klip mostu dostarczony przez użytkownika." if rp == "Train_moving_on_bridge_4d0a1deb.mp4" else "Plik wideo w repozytorium.")
                poster = find_poster(rp)
                if not poster and rp == "Train_moving_on_bridge_4d0a1deb.mp4":
                    poster = "assets/media/video-posters/Train_moving_on_bridge_4d0a1deb.jpg"
                player_url = ""
                report_url = ""
                ver = {}
                act, episode, scene = None, None, None
            elif category == "flow":
                meta = FLOW_CLIPS.get(vp.stem, {})
                title = cap.get("title") or meta.get("title") or vp.stem.replace("_", " ")
                title_pl = cap.get("title_pl") or meta.get("title_pl") or title
                note = cap.get("note") or meta.get("note") or "Production-flow reference clip from flow/."
                note_pl = cap.get("note_pl") or meta.get("note_pl") or "Klip referencyjny z folderu flow/."
                poster = find_poster(rp)
                player_url = ""
                report_url = ""
                ver = {}
                act, episode, scene = None, None, None
            else:
                title = cap.get("title") or vp.stem.replace("-", " ").title()
                title_pl = cap.get("title_pl") or title
                note = cap.get("note") or ""
                note_pl = cap.get("note_pl") or note
                poster = find_poster(rp)
                player_url = ""
                report_url = ""
                ver = {}
                act, episode, scene = None, None, None
                # Try linking scene from project.json via filename
                if "s01-" in stem_low or "tram-chase" in rp:
                    act, episode, scene = 1, 1, "tram-chase"

        known = prev_added_map()
        added = cap.get("added") or (known[rp] if rp in known else git_added_iso(rp))
        rec = {
            "id": (
                test["id"] if (test and role == "primary")
                else (f"flow-{vp.stem}" if category == "flow" else pathlib.Path(rp).stem)
            ),
            "src": rp,
            "role": role,
            "category": category,
            "canonicalSrc": canonical_of,
            "test": test["test"] if test else None,
            "poster": poster,
            "title": title,
            "title_pl": title_pl,
            "note": note,
            "note_pl": note_pl,
            "width": pr.get("width"),
            "height": pr.get("height"),
            "fps": pr.get("fps"),
            "frames": pr.get("frames"),
            "duration": pr.get("duration") or 0.0,
            "bytes": pr["bytes"],
            "sha256": pr["sha256"],
            "videoCodec": pr.get("videoCodec") or "H.264 / AVC",
            "profile": pr.get("profile") or "",
            "colorSpace": pr.get("colorSpace") or ("BT.709" if ver.get("bt709") else ""),
            "hasAudioTrack": bool(pr.get("hasAudioTrack")),
            "audioCodec": pr.get("audioCodec") or "",
            "audioChannels": pr.get("audioChannels"),
            "audioSampleRate": pr.get("audioSampleRate"),
            "loudness": ver.get("loudness") or {},
            "verified": ver.get("verified", False),
            "playerUrl": player_url,
            "reportUrl": report_url,
            "verificationUrl": ver.get("verificationUrl") or "",
            "provenanceUrl": ver.get("provenanceUrl") or "",
            "act": act,
            "episode": episode,
            "scene": scene,
            "added": added,
            "inActDropzone": is_act,
        }
        if category == "flow":
            rec["flowOrder"] = FLOW_CLIPS.get(vp.stem, {}).get("order", 99)
            rec["flow"] = True
        if test and test["test"] == 2:
            rec["silentStudy"] = True

        if role == "primary":
            films.append(rec)
            if not is_act:
                branch_only.append(rec)
        else:
            extras.append(rec)

    # Attach related files (silent / alt-res / catalog copies) to each primary film
    for f in films:
        rels = [e for e in extras if e["canonicalSrc"] == f["src"]]
        rels.sort(key=lambda e: ({"silent": 0, "alt-resolution": 1, "catalog-copy": 2}.get(e["role"], 9), e["src"]))
        f["relatedFiles"] = [
            {"role": e["role"], "src": e["src"], "bytes": e["bytes"], "width": e["width"], "height": e["height"]}
            for e in rels
        ]
        f["silentSrc"] = next((e["src"] for e in rels if e["role"] == "silent"), "")
        f["catalogSrc"] = f["src"] if f["inActDropzone"] else next((e["src"] for e in rels if e["role"] == "catalog-copy"), "")

    # Sort primary films: animation tests, logo variants, act clips, FLOW reel (curated order), source uploads
    cat_rank = {"animation-test": 0, "logo-variant": 1, "act-clip": 2, "flow": 3, "source-upload": 4}
    films.sort(key=lambda f: (
        cat_rank.get(f["category"], 9),
        -(f["test"] or 0),
        f.get("flowOrder", 99),
        -(int(f["src"].split("s01-")[-1][:2]) if "s01-" in f["src"] and f["src"].split("s01-")[-1][:2].isdigit() else 0),
    ))

    counts = {
        "totalFiles": len(videos),
        "primaryFilms": len(films),
        "animationTests": sum(1 for f in films if f["category"] == "animation-test"),
        "logoVariants": sum(1 for f in films if f["category"] == "logo-variant"),
        "flowClips": sum(1 for f in films if f["category"] == "flow"),
        "sourceUploads": sum(1 for f in films if f["category"] == "source-upload"),
        "silentVersions": sum(1 for e in extras if e["role"] == "silent"),
        "altResolutions": sum(1 for e in extras if e["role"] == "alt-resolution"),
        "catalogCopies": sum(1 for e in extras if e["role"] == "catalog-copy"),
        "inActDropzonePrimary": sum(1 for f in films if f["inActDropzone"]),
        "branchOnlyPrimary": len(branch_only),
        "totalBytes": sum(probes[rel(v)]["bytes"] for v in videos),
        "uniquePrimaryBytes": sum(f["bytes"] for f in films),
        "modules": len(MODULES),
        "documents": len(DOCUMENTS),
    }

    manifest = {
        "schemaVersion": 1,
        "source": "tools/build_video_manifest.py (stdlib ISO BMFF probe + SHA-256 dedupe over all branch videos)",
        "counts": counts,
        "films": films,
        "additionalFiles": sorted(extras, key=lambda e: (e["test"] or 99, e["role"], e["src"])),
        "modules": MODULES,
        "documents": DOCUMENTS,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    m = build_manifest()
    c = m["counts"]
    print(
        f"video manifest: {c['primaryFilms']} primary films "
        f"({c['animationTests']} tests, {c['logoVariants']} logo variants, {c['flowClips']} FLOW clips, "
        f"{c['sourceUploads']} source upload) "
        f"+ {c['silentVersions']} silent + {c['altResolutions']} alt-res + {c['catalogCopies']} catalog copies "
        f"= {c['totalFiles']} video files ({c['totalBytes'] / 2**20:.2f} MiB)"
    )
    for f in m["films"]:
        print(
            f"  [{f['category']}] {f['width']}x{f['height']} @{f['fps']}fps {f['duration']:.3f}s "
            f"audio={f['hasAudioTrack']} {f['colorSpace'] or '-'} -> {f['src']}"
        )
    print(f"wrote {rel(OUT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
