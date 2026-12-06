#!/usr/bin/env python3
"""Normalise generated raw PNG/JPG artwork to locked WARSAW FIVE frame sizes.

Presets match the established pixel dimensions in assets/js/image-manifest.json:
  wide      1600x672   (2.39:1)  keyframes, scenes, locations, backgrounds, concept-art, cover
  sheet     1408x768   (~16:9)   props, vehicles, turnarounds, pose & expression sheets
  portrait  768x1376   (9:16)    character portraits, full-body designs, vertical expressions
  poster    848x1264   (~2:3)    vertical season one-sheet

Examples:
  # Crop & resize one file in place to 2.39:1 (1600x672)
  python3 tools/fit_frame.py wide assets/img/keyframes/keyframe-11-example.png

  # Bias vertical crop slightly upward (keep heads/skyline)
  python3 tools/fit_frame.py wide --anchor 0.38 assets/img/keyframes/keyframe-11-*.png

  # Write to a separate output file
  python3 tools/fit_frame.py portrait raw.png --out assets/img/characters/full-body/wiktor-full-body.png

  # Check whether files already match target size (non-zero exit if any differ)
  python3 tools/fit_frame.py wide --check assets/img/keyframes/*.png
"""
from __future__ import annotations

import argparse
import pathlib
import sys

from PIL import Image, ImageOps

PRESETS: dict[str, tuple[int, int]] = {
    "wide": (1600, 672),
    "sheet": (1408, 768),
    "portrait": (768, 1376),
    "poster": (848, 1264),
}

ANCHOR_WORDS: dict[str, float] = {
    "top": 0.0,
    "left": 0.0,
    "upper": 0.35,
    "center": 0.5,
    "centre": 0.5,
    "lower": 0.65,
    "bottom": 1.0,
    "right": 1.0,
}


def parse_size(spec: str) -> tuple[int, int]:
    if spec in PRESETS:
        return PRESETS[spec]
    if "x" in spec.lower():
        parts = spec.lower().split("x", 1)
        try:
            w, h = int(parts[0]), int(parts[1])
            if w > 0 and h > 0:
                return (w, h)
        except ValueError:
            pass
    valid = ", ".join(f"{k}={w}x{h}" for k, (w, h) in PRESETS.items())
    raise argparse.ArgumentTypeError(f"Unknown preset/size '{spec}'. Use {valid} or WxH.")


def parse_anchor(spec: str) -> float:
    key = spec.strip().lower()
    if key in ANCHOR_WORDS:
        return ANCHOR_WORDS[key]
    try:
        val = float(key)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"Invalid anchor '{spec}'. Use 0.0..1.0 or one of: {', '.join(ANCHOR_WORDS)}."
        ) from exc
    if not 0.0 <= val <= 1.0:
        raise argparse.ArgumentTypeError("Anchor must be between 0.0 and 1.0.")
    return val


def fit_cover(im: Image.Image, target_w: int, target_h: int, anchor: float) -> Image.Image:
    im = ImageOps.exif_transpose(im).convert("RGB")
    w, h = im.size
    if w == target_w and h == target_h:
        return im

    target_ratio = target_w / target_h
    cur_ratio = w / h

    if abs(cur_ratio - target_ratio) > 1e-4:
        if cur_ratio > target_ratio:
            # Source is wider than target -> crop left/right
            crop_w = max(1, int(round(h * target_ratio)))
            left = int(round((w - crop_w) * anchor))
            left = max(0, min(w - crop_w, left))
            im = im.crop((left, 0, left + crop_w, h))
        else:
            # Source is taller than target -> crop top/bottom
            crop_h = max(1, int(round(w / target_ratio)))
            top = int(round((h - crop_h) * anchor))
            top = max(0, min(h - crop_h, top))
            im = im.crop((0, top, w, top + crop_h))

    if im.size != (target_w, target_h):
        im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
    return im


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Crop and resize generated WARSAW FIVE artwork to locked portfolio dimensions."
    )
    parser.add_argument(
        "preset",
        type=parse_size,
        help="Preset (wide, sheet, portrait, poster) or explicit WxH (e.g. 1600x672).",
    )
    parser.add_argument(
        "files",
        nargs="+",
        type=pathlib.Path,
        help="Input image file(s).",
    )
    parser.add_argument(
        "--anchor",
        type=parse_anchor,
        default=0.5,
        help="Crop bias along the trimmed axis: 0.0 (top/left) .. 0.5 (center) .. 1.0 (bottom/right), or word (upper=0.35, lower=0.65).",
    )
    parser.add_argument(
        "--out",
        type=pathlib.Path,
        default=None,
        help="Output file path (only allowed with a single input file). Defaults to overwriting in place.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify dimensions without modifying files; exit 1 if any file differs.",
    )
    args = parser.parse_args(argv)

    if args.out is not None and len(args.files) != 1:
        parser.error("--out can only be used with a single input file.")

    tw, th = args.preset
    mismatches = 0

    for src in args.files:
        if not src.exists():
            print(f"MISSING  {src}", file=sys.stderr)
            mismatches += 1
            continue
        with Image.open(src) as opened:
            opened_t = ImageOps.exif_transpose(opened)
            sw, sh = opened_t.size
            if args.check:
                status = "OK  " if (sw, sh) == (tw, th) else "DIFF"
                if status == "DIFF":
                    mismatches += 1
                print(f"{status}  {sw:4d}x{sh:<4d} -> {tw}x{th}  {src}")
                continue
            fitted = fit_cover(opened, tw, th, args.anchor)

        dst = args.out if args.out is not None else src
        dst.parent.mkdir(parents=True, exist_ok=True)
        suffix = dst.suffix.lower()
        if suffix in (".jpg", ".jpeg"):
            fitted.save(dst, "JPEG", quality=94, subsampling=0)
        elif suffix == ".webp":
            fitted.save(dst, "WEBP", quality=88, method=6)
        else:
            fitted.save(dst, "PNG", optimize=True)
        tag = "KEPT" if (sw, sh) == (tw, th) and dst == src else "FIT "
        print(f"{tag}  {sw:4d}x{sh:<4d} -> {tw}x{th}  (anchor={args.anchor:.2f})  {dst}")

    return 1 if mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
