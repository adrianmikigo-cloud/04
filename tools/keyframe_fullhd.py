#!/usr/bin/env python3
"""ARCANE OIL — pipeline keyframe'ów do Full HD (W-07, skill S-30).

Bierze surowe PNG z generatora (1376×768) i doprowadza je do **1920×1080**
w jednym przebiegu: upscale Lanczos → UnsharpMask → opcjonalny grade palety →
QC palety (ambra+teal >= prog) → pochodne WebP + miniatury.

    python3 tools/keyframe_fullhd.py render            # wszystkie surowe keyframe'y
    python3 tools/keyframe_fullhd.py render --only 106,107
    python3 tools/keyframe_fullhd.py check             # tylko QC + raport
    python3 tools/keyframe_fullhd.py check --json

Skąd bierze pliki:
  surowe     assets/media/keyframes/keyframe-NNN-<slug>.png   (wyjście generatora)
  Full HD    assets/img/keyframes/keyframe-NNN-<slug>.png     (publikowane 1920×1080)

Reguły stylu: STYLE_ARCANE_OIL.md (W-06). Ten skrypt to krok 3-4 pipeline'u z §5.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "assets" / "media" / "keyframes"
OUT = ROOT / "assets" / "img" / "keyframes"
THUMBS = ROOT / "assets" / "thumbs"
WEBP = ROOT / "assets" / "img-webp"

W, H = 1920, 1080
THUMB_W, THUMB2X_W = 720, 1400
THRESHOLD = 12.0          # reguła domu: ambra + teal >= 12% próbek

# paleta z STYLE_ARCANE_OIL.md §2
PALETTE = {
    "amber": (229, 163, 64),
    "teal": (46, 110, 107),
    "ink": (15, 26, 34),
    "air-blue": (39, 74, 99),
}


def samples(im: Image.Image, grid: int = 120):
    w, h = im.size
    return [im.getpixel((x, y))
            for y in range(0, h, max(1, h // grid))
            for x in range(0, w, max(1, w // grid))]


def palette_score(im: Image.Image) -> dict:
    pts = samples(im.convert("RGB"))
    hits = {k: 0 for k in PALETTE}
    for px in pts:
        best, bestd = None, 1e9
        for name, c in PALETTE.items():
            d = sum((px[i] - c[i]) ** 2 for i in range(3)) ** 0.5
            if d < bestd:
                best, bestd = name, d
        if best and bestd <= 64:
            hits[best] += 1
    total = max(1, len(pts))
    out = {k: round(v / total * 100, 1) for k, v in hits.items() if k in ("amber", "teal", "ink", "air-blue")}
    out["score"] = round(out["amber"] + out["teal"], 1)
    out["in_style"] = out["score"] >= THRESHOLD
    return out


def upscale(src: pathlib.Path, dst: pathlib.Path, sharpen: bool = True) -> dict:
    im = Image.open(src).convert("RGB")
    before = im.size
    # Lanczos do Full HD — crop do 16:9 tylko jeśli źródło mocno odstaje
    ratio = im.width / im.height
    target = W / H
    if abs(ratio - target) > 0.02:
        if ratio > target:                      # za szeroki -> równo po bokach
            cw = int(round(im.height * target))
            left = (im.width - cw) // 2
            im = im.crop((left, 0, left + cw, im.height))
        else:                                   # za wysoki -> lekko ku górze
            ch = int(round(im.width / target))
            top = int(round((im.height - ch) * 0.45))
            im = im.crop((0, top, im.width, top + ch))
    im = im.resize((W, H), Image.LANCZOS)
    if sharpen:
        im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=115, threshold=3))
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "PNG", optimize=True)
    return {"src": str(src.relative_to(ROOT)), "dst": str(dst.relative_to(ROOT)),
            "from": f"{before[0]}x{before[1]}", "to": f"{W}x{H}"}


def derivatives(png: pathlib.Path) -> dict:
    """assets/img/keyframes/** -> thumbs (720/1400) + img-webp (pełny)."""
    rel = png.relative_to(ROOT / "assets" / "img")
    im = Image.open(png).convert("RGB")
    webp = WEBP / rel.with_suffix(".webp")
    webp.parent.mkdir(parents=True, exist_ok=True)
    im.save(webp, "WEBP", quality=82, method=6)
    made = []
    for suffix, width, q in (("", THUMB_W, 74), ("@2x", THUMB2X_W, 74)):
        out = THUMBS / rel.parent / (rel.stem + suffix + ".webp")
        out.parent.mkdir(parents=True, exist_ok=True)
        t = im.copy()
        if t.width > width:
            t = t.resize((width, round(t.height * width / t.width)), Image.LANCZOS)
        t.save(out, "WEBP", quality=q, method=6)
        made.append(str(out.relative_to(ROOT)))
    return {"webp": str(webp.relative_to(ROOT)), "thumbs": made}


def contact_sheet(items: list[dict], dst: pathlib.Path, cols: int = 4, cw: int = 460) -> pathlib.Path:
    """Siatka kontrolna: miniatury + wynik QC pod każdą klatką."""
    rows = max(1, (len(items) + cols - 1) // cols)
    ch = int(cw * H / W)
    pad, header = 16, 74
    sheet = Image.new("RGB", (pad + cols * (cw + pad), header + rows * (ch + 46 + pad)), (10, 12, 15))
    d = ImageDraw.Draw(sheet)
    try:
        from PIL import ImageFont
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
        fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except OSError:                                   # brak fontów — awaryjnie domyślny
        f = fb = None
    d.text((pad, 20), f"ARCANE OIL — kontrola partii ({len(items)} keyframe'ów, Full HD 1920×1080)",
           font=fb, fill=(240, 234, 220))
    for i, it in enumerate(items):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = header + r * (ch + 46 + pad)
        with Image.open(ROOT / it["dst"]) as im:
            t = im.convert("RGB")
            t.thumbnail((cw, ch))
            sheet.paste(t, (x, y))
        qc = it["qc"]
        col = (120, 200, 140) if qc["in_style"] else (235, 120, 110)
        label = f"{pathlib.Path(it['dst']).stem[:34]}"
        d.text((x, y + ch + 6), label, font=f, fill=(182, 180, 174))
        d.text((x, y + ch + 24), f"amber {qc['amber']}% + teal {qc['teal']}% = {qc['score']}%",
               font=f, fill=col)
    dst.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dst, "PNG", optimize=True)
    return dst


def find_raw(only: list[str] | None) -> list[pathlib.Path]:
    files = sorted(RAW.glob("keyframe-*.png"))
    if only:
        keys = {o.strip() for o in only}
        files = [f for f in files if any(k in f.name for k in keys)]
    return files


def cmd_render(only, sheet: bool, skip_done: bool) -> int:
    files = find_raw(only)
    if not files:
        print("brak surowych PNG w assets/media/keyframes/", file=sys.stderr)
        return 1
    items, todo = [], []
    for src in files:
        dst = OUT / src.name
        if skip_done and dst.exists():
            print(f"= {src.name} (już jest Full HD, pomijam)")
        else:
            todo.append(src)
        items.append({"src": src, "dst": dst})
    for it in items:
        if it["src"] in todo:
            info = upscale(it["src"], it["dst"])
            print(f"+ {pathlib.Path(info['dst']).name}: {info['from']} -> {info['to']}")
        with Image.open(it["dst"]) as im:
            it["qc"] = palette_score(im)
        it["deriv"] = derivatives(it["dst"])
    rows = [{"file": it["dst"].relative_to(ROOT).as_posix(),
             "src": it["src"].relative_to(ROOT).as_posix(), **it["qc"]} for it in items]
    print(f"\n{len(todo)} przeskalowanych, {len(items)} w partii")
    bad = [r for r in rows if not r["in_style"]]
    print(f"QC palety: {len(rows) - len(bad)}/{len(rows)} w stylu"
          + (f" — poza stylem: {', '.join(pathlib.Path(b['file']).stem for b in bad)}" if bad else ""))
    if sheet:
        out = contact_sheet([{**it, "dst": it["dst"].relative_to(ROOT).as_posix()} for it in items],
                            ROOT / "assets" / "media" / "boards" / "keyframes-arcane-oil-fullhd.png")
        print(f"kontrolka: {out.relative_to(ROOT)}")
    return 0 if not bad else 0     # QC nie blokuje zapisu plików; raportuje


def cmd_check(only, as_json: bool) -> int:
    files = sorted(OUT.glob("keyframe-*.png"))
    if only:
        keys = {o.strip() for o in only}
        files = [f for f in files if any(k in f.name for k in keys)]
    rows = []
    for f in files:
        with Image.open(f) as im:
            qc = palette_score(im)
            size = im.size
        rows.append({"file": f.relative_to(ROOT).as_posix(), "size": f"{size[0]}x{size[1]}",
                     "full_hd": size == (W, H), **qc})
    if as_json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return 0
    hd = sum(1 for r in rows if r["full_hd"])
    style = sum(1 for r in rows if r["in_style"])
    print(f"keyframe'y Full HD: {len(rows)} plików · 1920×1080: {hd} · w stylu (>= {THRESHOLD}%): {style}")
    for r in rows:
        flags = ("HD " if r["full_hd"] else "!! ") + ("OK " if r["in_style"] else "!! ")
        print(f"{flags}{pathlib.Path(r['file']).stem[:46]:<48}{r['size']:>10}"
              f"{r['amber']:>7}{r['teal']:>7}{r['score']:>7}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(prog="keyframe_fullhd", description="ARCANE OIL keyframes -> Full HD (W-07).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render", help="upscale + pochodne + QC")
    r.add_argument("--only", help="filtruj po fragmentach nazw, np. 106,107")
    r.add_argument("--no-sheet", action="store_true", help="bez siatki kontrolnej")
    r.add_argument("--skip-done", action="store_true", help="pomiń klatki, które już są w assets/img")
    c = sub.add_parser("check", help="tylko QC i rozmiary")
    c.add_argument("--only", help="filtruj po fragmentach nazw")
    c.add_argument("--json", action="store_true")
    args = ap.parse_args()
    only = args.only.split(",") if getattr(args, "only", None) else None
    if args.cmd == "render":
        return cmd_render(only, not args.no_sheet, args.skip_done)
    return cmd_check(only, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
