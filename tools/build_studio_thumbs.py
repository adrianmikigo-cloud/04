#!/usr/bin/env python3
"""Generate committed WebP derivatives for the Cinematic Media Library.

For every cataloged image (same mapping as build_studio_index.py):
  assets/img/<sub>          -> reused from assets/thumbs/<sub>.webp / @2x (never regenerated)
  everything else           -> assets/studio/thumbs/<path>.webp        (max 480 px)
                               assets/studio/thumbs/<path>@2x.webp     (max 1500 px)

Originals are never modified, never moved. Outputs are committed so GitHub
Pages serves them directly (the index references these paths, never the
original PNGs, which are not all published).

Requires Pillow (local tooling only — NOT needed by CI, which serves the
committed files and only regenerates the stdlib-only index).

Run:  python3 tools/build_studio_thumbs.py [--force]
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from build_studio_index import IMAGE_EXT, iter_catalog_images, thumb_paths  # noqa: E402

try:
    from PIL import Image, ImageOps
except ImportError:
    print("Pillow is required: pip install pillow", file=sys.stderr)
    raise SystemExit(1)

THUMB_W = 480
BIG_W = 1500
THUMB_Q = 72
BIG_Q = 76


def iter_poster_files():
    """Poster images of cataloged videos also need derivatives (they may not
    belong to any catalog, e.g. ANIMATION_TEST poster jpgs)."""
    import json
    idx = ROOT / "assets" / "studio" / "studio-index.json"
    if not idx.is_file():
        return
    data = json.loads(idx.read_text(encoding="utf-8"))
    for item in data.get("items", []):
        poster = item.get("poster")
        if item.get("kind") == "video" and poster:
            abs_path = ROOT / poster
            if abs_path.is_file() and abs_path.suffix.lower() in IMAGE_EXT:
                yield poster, abs_path


def iter_posterless_videos():
    """Cataloged videos whose mp4 has no poster image: extract a frame
    (requires the optional cv2 dependency — opencv-python-headless)."""
    import json
    idx = ROOT / "assets" / "studio" / "studio-index.json"
    if not idx.is_file():
        return
    data = json.loads(idx.read_text(encoding="utf-8"))
    for item in data.get("items", []):
        if item.get("kind") == "video" and not item.get("poster") and not item.get("thumb"):
            abs_path = ROOT / item["path"]
            if abs_path.is_file():
                yield item["path"], abs_path


def extract_frames() -> int:
    """Frame-grab posterless videos into committed studio derivatives."""
    try:
        import cv2
    except ImportError:
        made = sum(1 for _ in iter_posterless_videos())
        if made:
            print(f"NOTE: {made} posterless video(s) skipped — pip install opencv-python-headless to extract frames")
        return 0
    made = failed = 0
    for rel_path, abs_path in iter_posterless_videos():
        thumb, big = thumb_paths(rel_path)
        try:
            cap = cv2.VideoCapture(str(abs_path))
            if not cap.isOpened():
                raise RuntimeError("cv2 could not open the file")
            fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
            total = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
            seek = max(0, min(total - 1, int(total * 0.12) if total > 20 else int(total / 2)))
            cap.set(cv2.CAP_PROP_POS_FRAMES, seek)
            ok, frame = cap.read()
            if not ok:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, frame = cap.read()
            cap.release()
            if not ok:
                raise RuntimeError("no frame could be decoded")
            import numpy as np  # bundled with opencv
            from PIL import Image
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            im = Image.fromarray(np.ascontiguousarray(rgb))
            for dst_rel, max_w, quality in ((thumb, THUMB_W, THUMB_Q), (big, BIG_W, BIG_Q)):
                dst = ROOT / dst_rel
                out = im if im.width <= max_w else im.resize(
                    (max_w, max(1, round(im.height * max_w / im.width))), Image.LANCZOS)
                dst.parent.mkdir(parents=True, exist_ok=True)
                out.save(dst, "WEBP", quality=quality, method=6)
            made += 1
            print(f"  frame: {rel_path} -> {thumb} (+@2x)")
        except Exception as exc:
            failed += 1
            print(f"  FAIL {rel_path}: {exc}")
    print(f"frames: {made} extracted, {failed} failed")
    return 1 if failed else 0


def main() -> int:
    force = "--force" in sys.argv
    made = skipped = failed = 0
    frame_rc = extract_frames()
    jobs_files = list(iter_catalog_images()) + list(iter_poster_files())
    seen = set()
    for rel_path, abs_path in jobs_files:
        if rel_path in seen:
            continue
        seen.add(rel_path)
        thumb, big = thumb_paths(rel_path)
        jobs = [(pathlib.Path(ROOT / thumb), THUMB_W, THUMB_Q),
                (pathlib.Path(ROOT / big), BIG_W, BIG_Q)]
        # assets/img/** derivatives are owned by tools/build_assets.py
        if rel_path.startswith("assets/img/"):
            for dst, _w, _q in jobs:
                if not dst.is_file():
                    print(f"MISSING committed derivative (run tools/build_assets.py): {dst.relative_to(ROOT)}")
            continue
        for dst, max_w, quality in jobs:
            try:
                if not force and dst.is_file() and dst.stat().st_mtime >= abs_path.stat().st_mtime:
                    skipped += 1
                    continue
                with Image.open(abs_path) as im:
                    im = ImageOps.exif_transpose(im)
                    alpha = im.mode in ("RGBA", "LA", "P")
                    if alpha:
                        im = im.convert("RGBA")
                    else:
                        im = im.convert("RGB")
                    if im.width > max_w:
                        ratio = max_w / im.width
                        im = im.resize((max_w, max(1, round(im.height * ratio))), Image.LANCZOS)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    im.save(dst, "WEBP", quality=quality, method=6)
                    made += 1
            except Exception as exc:  # keep going, report at the end
                failed += 1
                print(f"FAIL {rel_path}: {exc}")
    print(f"thumbs: {made} written, {skipped} up-to-date, {failed} failed")
    return 1 if (failed or frame_rc) else 0


if __name__ == "__main__":
    raise SystemExit(main())
