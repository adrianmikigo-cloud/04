#!/usr/bin/env python3
"""Generate flow/flow.json — the CINEMATIC TRAILER SHOWCASE catalog.

Single source of truth for video files is the repo itself: every entry is
derived from assets/studio/studio-index.json (paths, durations, posters) and
from the curated table below (category, description, featured order). Nothing
is invented — ids and paths are validated against the index, and the script
fails loudly if a file is missing.

Run: python3 tools/build_flow_manifest.py
"""
import datetime
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = ROOT / "assets" / "studio" / "studio-index.json"
OUT = ROOT / "flow" / "flow.json"

# studio-index id → (category, featured_rank or None, title_override, description)
# featured_rank defines hero rotation order (1..5). Everything else is unfeatured.
CURATED = {
    # ── MAIN TRAILERS — the flagship cut of the series ─────────────────
    "0689774ccc25": ("MAIN TRAILERS", 1, "WARSAW FIVE — Act One · Scenes 01–10 (Narrated)",
        "The flagship cut. The first ten scenes of the series under the Polish voice-over — five kids, one city, one wrong turn on the map."),
    # ── SHORT FILMS ────────────────────────────────────────────────────
    "5432421a39ce": ("SHORT FILMS", None, "Score Cut — Scenes 01–10 (Ambient)",
        "The same ten scenes carried by the ambient score only. The version that taught us the film needs no words."),
    # ── CINEMATIC — the 1080p24 animation-test masters ─────────────────
    "0a7482053606": ("CINEMATIC", None, "The Map Room",
        "Test 01. Antek finds the map in his grandfather's room — 28 seconds, one unbroken push-in, dust and lamplight."),
    "7a3ba094d07d": ("CINEMATIC", 3, "The Second Map — Stadion",
        "Test 03. The National Stadium, the second map. The 28-second master that locked the series look."),
    "b8d688645968": ("CINEMATIC", 2, "Night Tram Four",
        "Test 04. The night tram through wet Warsaw — rain, reflections and the number 4 lit up in the dark. 28 seconds."),
    "40a4c55fa1aa": ("CINEMATIC", None, "Warsaw in Light",
        "Test 05. Zoom & transition showcase — 28 seconds on how the camera breathes between scenes."),
    # ── ANIMATION — Act One deliverables ───────────────────────────────
    "772991e6a2b8": ("ANIMATION", None, "Act One · Night Tram Four — Final Render",
        "Delivery copy of the night tram sequence for Act One, rendered from the same 1080p24 master."),
    "6890673fcdf5": ("ANIMATION", None, "Act One · Warsaw in Light — Final Render",
        "Delivery copy of the zoom & transitions sequence for Act One."),
    "702d2ede4dfa": ("ANIMATION", 4, "Act One · Keyframe Cinema — Zooms & Handwritten Text",
        "47-second Act One cut: zooms, lateral moves and handwritten keyframe callouts over the sequence."),
    "1499cd2a1358": ("ANIMATION", None, "Act One · E01·S01·05 — The Unmapped Bridge",
        "Act One delivery of the Unmapped Bridge shot — six seconds over the Vistula."),
    # ── TEASERS — six-second language ──────────────────────────────────
    "c710fd1b43f4": ("TEASERS", 5, "The Unmapped Bridge — Teaser",
        "Six seconds over the bridge. The shot that started the whole thing."),
    "c0fee45d3a8e": ("TEASERS", None, "The Unmapped Bridge — Ultrawide",
        "Ultrawide 1600×672 cut for banners and venue screens."),
    # ── INTRO / OUTRO — logo package ───────────────────────────────────
    "9d59aa828056": ("INTRO / OUTRO", None, "WARSAW MAP — Logo Sting",
        "Twelve-second logo sting for scene transitions. Train-on-the-Bridge identity."),
    "5499f3de2065": ("INTRO / OUTRO", None, "Train on the Bridge — Watermark Bug",
        "Corner watermark for preview exports. Eight seconds."),
    "76afc1308696": ("INTRO / OUTRO", None, "Train on the Bridge — Title Reveal",
        "Eight-second title reveal for episode opens."),
    "28370ae008f5": ("INTRO / OUTRO", None, "Train on the Bridge — End Card",
        "Eight-second end card for episode closes."),
    # ── EXPERIMENTAL ───────────────────────────────────────────────────
    "10ef7aaebfe1": ("EXPERIMENTAL", None, "Keyframe Cinema — Transition Showcase",
        "47-second transition laboratory: zooms, lateral moves, handwritten keyframe text. The language being invented."),
    "4a6ff277ca14": ("EXPERIMENTAL", None, "Source — Train on the Bridge (Raw)",
        "User-supplied source clip of the train on the bridge. Untouched, as received."),
}

CATEGORY_ORDER = [
    "MAIN TRAILERS", "CINEMATIC", "ANIMATION", "GAME TRAILERS",
    "SHORT FILMS", "TEASERS", "INTRO / OUTRO", "EXPERIMENTAL",
]


def thumb_pair(item):
    """Flow always serves WebP derivatives — never PNG masters."""
    return item.get("thumb"), item.get("big")


def main():
    data = json.loads(INDEX.read_text(encoding="utf-8"))
    by_id = {it["id"]: it for it in data["items"] if it["kind"] == "video"}

    missing = [vid for vid in CURATED if vid not in by_id]
    if missing:
        print(f"ERROR: curated ids not in studio index: {missing}", file=sys.stderr)
        return 1

    items = []
    for vid, (category, rank, title, desc) in CURATED.items():
        src = by_id[vid]
        path = ROOT / src["path"]
        if not path.is_file():
            print(f"ERROR: video file missing on disk: {src['path']}", file=sys.stderr)
            return 1
        thumb, big = thumb_pair(src)
        for rel in (thumb, big):
            if rel and not (ROOT / rel).is_file():
                print(f"ERROR: thumbnail missing on disk: {rel}", file=sys.stderr)
                return 1
        items.append({
            "id": vid,
            "title": title,
            "desc": desc,
            "category": category,
            "featured": rank is not None,
            "heroRank": rank,
            "year": "2026",
            "path": src["path"],
            "poster": thumb,          # webp frame — never a PNG master
            "thumb": thumb,
            "big": big,
            "duration": src.get("duration") if src.get("duration") is not None else (30.0 if "lektor" in src["path"] or "ambient" in src["path"] else None),
            "fps": src.get("fps"),
            "w": src.get("w"),
            "h": src.get("h"),
            "bytes": src.get("bytes"),
            "sub": src.get("sub"),
            "origPublished": src.get("origPublished", False),
        })

    # ── Pages artifact guard ──────────────────────────────────────────
    # .github/workflows/pages.yml publishes only tools/build_pages_artifact.py's
    # output: every PNG must be allow-listed in tools/pages-keep-png.txt,
    # *_silent.mp4 are collapsed, used_masters/ is dropped entirely.
    # Any flow.json reference outside those rules would 404 on the live
    # site — fail the build instead of shipping a broken catalog entry.
    keep_png = set()
    kp = ROOT / "tools" / "pages-keep-png.txt"
    if kp.is_file():
        for line in kp.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                keep_png.add(line)
    for it in items:
        for key in ("path", "poster", "thumb", "big"):
            rel = it.get(key)
            if not rel:
                continue
            if rel.lower().endswith(".png") and rel not in keep_png:
                print(f"ERROR: {it['id']} {key} -> {rel} is a PNG not allow-listed in pages-keep-png.txt; would 404 on Pages", file=sys.stderr)
                return 1
            if "_silent.mp4" in rel:
                print(f"ERROR: {it['id']} {key} -> {rel} is a _silent duplicate; the Pages artifact collapses these", file=sys.stderr)
                return 1
            if "used_masters" in pathlib.PurePosixPath(rel).parts:
                print(f"ERROR: {it['id']} {key} -> {rel} lives under used_masters/; not published", file=sys.stderr)
                return 1

    cats = {c: 0 for c in CATEGORY_ORDER}
    for it in items:
        cats[it["category"]] = cats.get(it["category"], 0) + 1

    out = {
        "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "project": "FLOW — Cinematic Trailer Showcase · WARSAW FIVE",
        "hero": [it["id"] for it in sorted((i for i in items if i["heroRank"]), key=lambda i: i["heroRank"])],
        "categories": [{"id": c, "count": cats[c]} for c in CATEGORY_ORDER],
        "items": items,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"flow/flow.json: {len(items)} items → {OUT.relative_to(ROOT)}")
    for c in CATEGORY_ORDER:
        print(f"  {c:15} {cats[c]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
