#!/usr/bin/env python3
"""Build responsive derivatives for the WARSAW FIVE portfolio.

Originals in assets/img/** stay untouched (full quality, PNG).
This script writes:
  assets/thumbs/<rel>.webp        -> 720px wide preview
  assets/thumbs/<rel>@2x.webp     -> 1400px wide preview
  assets/img-webp/<rel>.webp      -> full-size webp for the lightbox

It also normalises character portraits/full-body cards to a consistent 4:5
frame (centre crop) so the galleries line up, without touching the originals.

Run:  python3 tools/build_assets.py
"""
from __future__ import annotations

import json
import pathlib
import sys

from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
THUMBS = ROOT / "assets" / "thumbs"
WEBP = ROOT / "assets" / "img-webp"

THUMB_W = 720
THUMB2X_W = 1400
WEBP_QUALITY = 82
THUMB_QUALITY = 74


def rel(path: pathlib.Path) -> pathlib.Path:
    return path.relative_to(IMG)


def build(src: pathlib.Path, crop_ratio: tuple[int, int] | None = None) -> dict:
    r = rel(src)
    im = Image.open(src)
    im = ImageOps.exif_transpose(im).convert("RGB")
    w, h = im.size

    if crop_ratio:
        cw, ch = crop_ratio
        target = cw / ch
        cur = w / h
        if abs(cur - target) > 0.01:
            if cur > target:  # too wide -> crop sides
                nw = int(round(h * target))
                left = (w - nw) // 2
                im = im.crop((left, 0, left + nw, h))
            else:  # too tall -> crop top/bottom, bias to upper part (faces)
                nh = int(round(w / target))
                top = int(round((h - nh) * 0.35))
                im = im.crop((0, top, w, top + nh))
            w, h = im.size

    full_out = WEBP / r.with_suffix(".webp")
    full_out.parent.mkdir(parents=True, exist_ok=True)
    im.save(full_out, "WEBP", quality=WEBP_QUALITY, method=6)

    for suffix, width, q in (("", THUMB_W, THUMB_QUALITY), ("@2x", THUMB2X_W, THUMB_QUALITY)):
        out = THUMBS / r.parent / (r.stem + suffix + ".webp")
        out.parent.mkdir(parents=True, exist_ok=True)
        thumb = im.copy()
        if thumb.width > width:
            thumb = thumb.resize((width, round(thumb.height * width / thumb.width)), Image.LANCZOS)
        # Never crop: the derivative keeps the source aspect ratio exactly, so a
        # preview and the full image show the same frame.
        thumb.save(out, "WEBP", quality=q, method=6)

    return {
        "src": str(pathlib.PurePosixPath("assets/img") / r),
        "thumb": str(pathlib.PurePosixPath("assets/thumbs") / r.parent / (r.stem + ".webp")),
        "thumb2x": str(pathlib.PurePosixPath("assets/thumbs") / r.parent / (r.stem + "@2x.webp")),
        "webp": str(pathlib.PurePosixPath("assets/img-webp") / r.with_suffix(".webp")),
        "width": w,
        "height": h,
    }


def main() -> int:
    if not IMG.exists():
        print("assets/img missing", file=sys.stderr)
        return 1
    manifest: dict[str, dict] = {}
    patterns = ("*.png", "*.jpg", "*.jpeg")
    files = sorted(p for pat in patterns for p in IMG.rglob(pat))
    for src in files:
        key = str(rel(src))
        # Nothing is cropped for the web. Character portraits used to be forced
        # into a 4:5 frame, which cut the background out of wide compositions;
        # every derivative now keeps the source aspect ratio exactly.
        entry = build(src, None)
        manifest[key] = entry
        print(f"{key:62s} {entry['width']}x{entry['height']}")

    out = ROOT / "assets" / "js" / "image-manifest.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"\n{len(files)} images -> thumbs + webp; manifest written to {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
