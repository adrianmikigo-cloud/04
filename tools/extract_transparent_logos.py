#!/usr/bin/env python3
"""Extract true 32-bit RGBA transparent PNGs for the frameless Style #02 series logos
(WARSAW MAP / WARSZAWA MAPA) and compose the verification & live-mockup board.

Requires Pillow (PIL).
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LOGO_DIR = ROOT / "assets" / "media" / "logos"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
F_SERIF_B = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
F_SANS_B = str(FONT_DIR / "DejaVuSans-Bold.ttf")
F_SANS = str(FONT_DIR / "DejaVuSans.ttf")
F_MONO_B = str(FONT_DIR / "DejaVuSansMono-Bold.ttf")
F_MONO = str(FONT_DIR / "DejaVuSansMono.ttf")


def median_corner_rgb(im: Image.Image, pad: int = 24) -> tuple[int, int, int]:
    w, h = im.size
    samples: list[tuple[int, int, int]] = []
    px = im.load()
    for bx, by in [(8, 8), (w - pad - 8, 8), (8, h - pad - 8), (w - pad - 8, h - pad - 8)]:
        for y in range(by, by + pad, 3):
            for x in range(bx, bx + pad, 3):
                samples.append(px[x, y][:3])
    rs = sorted(c[0] for c in samples)
    gs = sorted(c[1] for c in samples)
    bs = sorted(c[2] for c in samples)
    m = len(samples) // 2
    return (rs[m], gs[m], bs[m])


def smoothstep(e0: float, e1: float, x: float) -> float:
    if x <= e0:
        return 0.0
    if x >= e1:
        return 1.0
    t = (x - e0) / (e1 - e0)
    return t * t * (3.0 - 2.0 * t)


def extract_clean_black_matte(src: Path, dst: Path) -> dict:
    """Extract crisp straight-alpha RGBA logo from a pure #000000 isolated matte plate."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    br, bg, bb = median_corner_rgb(im)

    data = im.tobytes()
    out = bytearray(w * h * 4)

    opaque_px = 0
    trans_px = 0
    low, high = 7.0, 54.0

    for i in range(w * h):
        j = i * 3
        r, g, b = data[j], data[j + 1], data[j + 2]
        dr = max(0, r - br)
        dg = max(0, g - bg)
        db = max(0, b - bb)
        mx = dr if dr >= dg and dr >= db else (dg if dg >= db else db)
        mn = dr if dr <= dg and dr <= db else (dg if dg <= db else db)
        chroma = mx - mn
        # Boost chromatic pigments (crimson red ink, antique brass) so thin strokes stay rich & solid
        sig = mx + 0.35 * chroma
        if sig <= low:
            k = i * 4
            out[k] = out[k + 1] = out[k + 2] = out[k + 3] = 0
            trans_px += 1
            continue
        if sig >= high:
            k = i * 4
            out[k] = r
            out[k + 1] = g
            out[k + 2] = b
            out[k + 3] = 255
            opaque_px += 1
            continue
        a = smoothstep(low, high, sig)
        a_byte = max(0, min(255, int(round(a * 255.0))))
        if a_byte == 0:
            k = i * 4
            out[k] = out[k + 1] = out[k + 2] = out[k + 3] = 0
            trans_px += 1
            continue
        # Gentle straight-alpha unpremultiplication to eliminate black fringes without blowing out brass shading
        inv = 1.0 / max(a ** 0.72, 0.16)
        ur = min(255, max(0, int(round(dr * inv))))
        ug = min(255, max(0, int(round(dg * inv))))
        ub = min(255, max(0, int(round(db * inv))))
        k = i * 4
        out[k] = ur
        out[k + 1] = ug
        out[k + 2] = ub
        out[k + 3] = a_byte

    rgba = Image.frombytes("RGBA", (w, h), bytes(out))
    rgba.save(dst, format="PNG", optimize=True)
    total = w * h
    return {
        "file": dst.name,
        "size": f"{w}x{h}",
        "bg": (br, bg, bb),
        "transparent_pct": round(100.0 * trans_px / total, 1),
        "opaque_pct": round(100.0 * opaque_px / total, 1),
        "kb": dst.stat().st_size // 1024,
    }


def extract_map_vignette_rgba(src_dark: Path, dst: Path) -> dict:
    """Extract RGBA keeping both foreground logo (opaque) and delicate etched map lines
    with a smooth elliptical fade to full transparency at the edges."""
    im = Image.open(src_dark).convert("RGB")
    w, h = im.size
    br, bg, bb = median_corner_rgb(im)

    data = im.tobytes()
    out = bytearray(w * h * 4)
    cx, cy = w * 0.5, h * 0.50
    rx, ry = w * 0.455, h * 0.445

    low, high = 8.0, 56.0
    trans_px = 0
    opaque_px = 0

    for y in range(h):
        ny = (y - cy) / ry
        ny2 = ny * ny
        row_off = y * w
        for x in range(w):
            i = row_off + x
            j = i * 3
            r, g, b = data[j], data[j + 1], data[j + 2]
            dr = max(0, r - br)
            dg = max(0, g - bg)
            db = max(0, b - bb)
            mx = dr if dr >= dg and dr >= db else (dg if dg >= db else db)
            # Also handle dark-red crimson strokes where R rises above navy while B drops below navy
            dist_red = max(0, r - br) * 1.35 + max(0, bb - b) * 0.65 if r > b + 16 else 0.0
            sig = max(mx + 0.30 * (mx - min(dr, dg, db)), dist_red)
            if sig <= low:
                trans_px += 1
                continue
            a = smoothstep(low, high, sig)
            # Soft elliptical outer vignette fade on delicate map lines (never fades bright central lettering)
            nx = (x - cx) / rx
            rad = math.sqrt(nx * nx + ny2)
            if rad > 0.72 and sig < 110.0:
                vig = 1.0 - smoothstep(0.72, 1.02, rad)
                a *= vig
            a_byte = max(0, min(255, int(round(a * 255.0))))
            if a_byte == 0:
                trans_px += 1
                continue
            k = i * 4
            if a_byte >= 252:
                out[k] = r
                out[k + 1] = g
                out[k + 2] = b
                out[k + 3] = 255
                opaque_px += 1
            else:
                # Recover lifted color cleanly above slate-navy matte
                af = a_byte / 255.0
                inv = 1.0 / max(af ** 0.78, 0.22)
                ur = min(255, max(0, int(round(br + (r - br) * inv))))
                ug = min(255, max(0, int(round(bg + (g - bg) * inv))))
                ub = min(255, max(0, int(round(bb + (b - bb) * inv))))
                out[k] = ur
                out[k + 1] = ug
                out[k + 2] = ub
                out[k + 3] = a_byte

    rgba = Image.frombytes("RGBA", (w, h), bytes(out))
    rgba.save(dst, format="PNG", optimize=True)
    total = w * h
    return {
        "file": dst.name,
        "size": f"{w}x{h}",
        "bg": (br, bg, bb),
        "transparent_pct": round(100.0 * trans_px / total, 1),
        "opaque_pct": round(100.0 * opaque_px / total, 1),
        "kb": dst.stat().st_size // 1024,
    }


def make_checker(w: int, h: int, sq: int = 18, c1=(34, 40, 48), c2=(50, 58, 68)) -> Image.Image:
    im = Image.new("RGB", (w, h), c1)
    d = ImageDraw.Draw(im)
    for y in range(0, h, sq):
        row = (y // sq) % 2
        for x in range(row * sq, w, sq * 2):
            d.rectangle([x, y, min(w, x + sq - 1), min(h, y + sq - 1)], fill=c2)
    return im


def add_subtle_drop_shadow(logo_rgba: Image.Image, radius: int = 10, opacity: float = 0.65) -> Image.Image:
    a = logo_rgba.split()[3]
    sh_a = a.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(v * opacity))
    sh = Image.new("RGBA", logo_rgba.size, (6, 9, 14, 0))
    sh.putalpha(sh_a)
    comp = Image.alpha_composite(sh, logo_rgba)
    return comp


def build_showcase_board() -> Path:
    """Compose a 3200x1920 high-res board showing:
    Row 1: 4 frameless dark title cards (02b & 02c, EN & PL)
    Row 2: 4 TRUE RGBA transparent emblems rendered over live transparency checkerboards
    Row 3: 3 real-world composites (transparent PNG dropped directly on key art & poster!)
    """
    BG = (10, 12, 15)
    CARD = (18, 22, 28)
    LINE = (38, 46, 56)
    AMBER = (229, 163, 64)
    AMBER_DIM = (165, 118, 48)
    TEAL = (78, 157, 149)
    INK = (240, 234, 220)
    INK_SOFT = (180, 178, 172)
    INK_MUTE = (122, 130, 140)

    W, H = 3200, 1920
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for x in range(80, W, 80):
        d.line([(x, 0), (x, H)], fill=(15, 19, 24), width=1)
    for y in range(80, H, 80):
        d.line([(0, y), (W, y)], fill=(15, 19, 24), width=1)
    m = 22
    d.rectangle([m, m, W - m, H - m], outline=(32, 39, 48), width=1)
    for cx, cy, dx, dy in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        d.line([(cx, cy), (cx + dx * 20, cy)], fill=AMBER_DIM, width=2)
        d.line([(cx, cy), (cx, cy + dy * 20)], fill=AMBER_DIM, width=2)

    mx = 64
    inner_w = W - mx * 2
    f = lambda p, s: ImageFont.truetype(p, s)

    d.text((mx, 48), "WARSAW FIVE  ·  WYBRANY KIERUNEK (STYL #02)  ·  BEZ RAMKI  ·  EN & PL  ·  PRAWDZIWE TŁO PRZEZROCZYSTE (32-BIT RGBA)", font=f(F_MONO_B, 17), fill=AMBER)
    d.text((mx, 78), "WARSAW MAP  /  WARSZAWA MAPA — PAKIET BEZ RAMKI + ALPHA", font=f(F_SERIF_B, 44), fill=INK)
    d.text((mx, 136), "Dwa warianty (02b klasyczna róża wiatrów · 02c róża wiatrów z iglicą PKiN) w obu językach — na ciemnej mapie, na prawdziwej przezroczystości PNG RGBA oraz w podglądzie na kadrach z serialu.", font=f(F_SANS, 19), fill=INK_SOFT)
    d.line([(mx, 178), (W - mx, 178)], fill=LINE, width=2)

    # Row 1: 4 frameless dark title cards
    d.text((mx, 198), "01  ·  PLANSZE TYTUŁOWE BEZ RAMKI (CIEMNY GRANAT + GRAWEROWANA MAPA WARSZAWY · 1376×768 PNG)", font=f(F_MONO_B, 15), fill=AMBER)
    cols = 4
    gap = 26
    cw = (inner_w - gap * (cols - 1)) // cols
    pad = 10
    iw = cw - pad * 2
    ih = round(iw * 768 / 1376)
    y1 = 226
    r1_specs = [
        ("EN · 02b Klasyczny", "logo-en-02b-frameless-dark.png", AMBER),
        ("PL · 02b Klasyczny", "logo-pl-02b-frameless-dark.png", TEAL),
        ("EN · 02c Z iglicą PKiN", "logo-en-02c-spire-dark.png", AMBER),
        ("PL · 02c Z iglicą PKiN", "logo-pl-02c-spire-dark.png", TEAL),
    ]
    bar_h = 44
    ch = pad + ih + pad + bar_h
    for i, (lbl, fname, col) in enumerate(r1_specs):
        x = mx + i * (cw + gap)
        d.rounded_rectangle([x, y1, x + cw, y1 + ch], radius=10, fill=CARD, outline=LINE, width=1)
        d.rectangle([x + 12, y1, x + cw - 12, y1 + 3], fill=col)
        with Image.open(LOGO_DIR / fname) as s:
            im.paste(s.convert("RGB").resize((iw, ih), Image.Resampling.LANCZOS), (x + pad, y1 + pad))
        by = y1 + pad + ih + pad
        d.text((x + 14, by + 11), lbl, font=f(F_SANS_B, 16), fill=INK)
        d.text((x + cw - 14 - d.textlength(fname, font=f(F_MONO, 11)), by + 15), fname, font=f(F_MONO, 11), fill=INK_MUTE)

    # Row 2: 4 TRUE RGBA transparent PNGs over live checkerboard
    y2_lbl = y1 + ch + 30
    d.text((mx, y2_lbl), "02  ·  CZYSTE LOGO NA PRZEZROCZYSTYM TLE (32-BIT RGBA ALPHA — SZACHOWNICA POKAZUJE PRZEZROCZYSTOŚĆ · DOSTĘPNE TEŻ WERSJE *-map-transparent.png Z HALO MAPY)", font=f(F_MONO_B, 15), fill=TEAL)
    y2 = y2_lbl + 28
    r2_specs = [
        ("EN · 02b ALPHA RGBA", "logo-en-02b-transparent.png", AMBER),
        ("PL · 02b ALPHA RGBA", "logo-pl-02b-transparent.png", TEAL),
        ("EN · 02c PKiN ALPHA RGBA", "logo-en-02c-spire-transparent.png", AMBER),
        ("PL · 02c PKiN ALPHA RGBA", "logo-pl-02c-spire-transparent.png", TEAL),
    ]
    checker = make_checker(iw, ih, sq=16, c1=(36, 42, 50), c2=(54, 62, 74)).convert("RGBA")
    for i, (lbl, fname, col) in enumerate(r2_specs):
        x = mx + i * (cw + gap)
        d.rounded_rectangle([x, y2, x + cw, y2 + ch], radius=10, fill=CARD, outline=LINE, width=1)
        d.rectangle([x + 12, y2, x + cw - 12, y2 + 3], fill=col)
        with Image.open(LOGO_DIR / fname) as s:
            lr = s.convert("RGBA").resize((iw, ih), Image.Resampling.LANCZOS)
            comp = Image.alpha_composite(checker.copy(), lr).convert("RGB")
            im.paste(comp, (x + pad, y2 + pad))
        by = y2 + pad + ih + pad
        d.text((x + 14, by + 11), lbl, font=f(F_SANS_B, 16), fill=INK)
        d.text((x + cw - 14 - d.textlength(fname, font=f(F_MONO, 11)), by + 15), fname, font=f(F_MONO, 11), fill=INK_MUTE)

    # Row 3: 3 real-world composites proving halo-free alpha overlay on actual series artwork!
    y3_lbl = y2 + ch + 30
    d.text((mx, y3_lbl), "03  ·  TEST NA ŻYWO — NAŁOŻENIE PRZEZROCZYSTYCH PLIKÓW RGBA BEZPOŚREDNIO NA KEY ART, PLAKAT I WERSJĘ Z HALO MAPY", font=f(F_MONO_B, 15), fill=AMBER)
    y3 = y3_lbl + 28
    m_gap = 28
    mcw = (inner_w - m_gap * 2) // 3
    miw = mcw - pad * 2
    mih = 468
    mch = pad + mih + pad + 48

    def cover_crop(path: Path, tw: int, th: int, ay: float = 0.5) -> Image.Image:
        with Image.open(path) as raw:
            r = raw.convert("RGB")
            sw, sh = r.size
            scale = max(tw / sw, th / sh)
            nw, nh = int(round(sw * scale)), int(round(sh * scale))
            r = r.resize((nw, nh), Image.Resampling.LANCZOS)
            lx = (nw - tw) // 2
            ty = int(round((nh - th) * ay))
            return r.crop((lx, ty, lx + tw, ty + th))

    # Mockup 1: EN 02c transparent on key-art-warsaw-dusk.png
    bg1 = cover_crop(ROOT / "assets/img/cover/key-art-warsaw-dusk.png", miw, mih, 0.35).convert("RGBA")
    ov1 = Image.new("RGBA", (miw, mih), (8, 12, 18, 92))
    bg1 = Image.alpha_composite(bg1, ov1)
    with Image.open(LOGO_DIR / "logo-en-02c-spire-transparent.png") as l1:
        lw = int(miw * 0.86)
        lh = round(lw * 768 / 1376)
        l1r = add_subtle_drop_shadow(l1.convert("RGBA").resize((lw, lh), Image.Resampling.LANCZOS), 12, 0.72)
        bg1.alpha_composite(l1r, ((miw - lw) // 2, (mih - lh) // 2 - 22))

    # Mockup 2: PL 02b transparent on poster sky
    bg2 = cover_crop(ROOT / "assets/img/poster/poster-warsaw-five-vertical.png", miw, mih, 0.14).convert("RGBA")
    ov2 = Image.new("RGBA", (miw, mih), (8, 12, 18, 52))
    bg2 = Image.alpha_composite(bg2, ov2)
    with Image.open(LOGO_DIR / "logo-pl-02b-transparent.png") as l2:
        lw = int(miw * 0.86)
        lh = round(lw * 768 / 1376)
        l2r = add_subtle_drop_shadow(l2.convert("RGBA").resize((lw, lh), Image.Resampling.LANCZOS), 12, 0.76)
        bg2.alpha_composite(l2r, ((miw - lw) // 2, 10))

    # Mockup 3: PL 02c MAP-TRANSPARENT (with soft etched map halo!) on custom dark teal gradient
    bg3 = Image.new("RGBA", (miw, mih), (14, 42, 48, 255))
    gd = ImageDraw.Draw(bg3)
    for yy in range(mih):
        t = yy / max(1, mih - 1)
        rr = int(12 + 24 * t)
        gg = int(52 - 22 * t)
        bb = int(58 - 26 * t)
        gd.line([(0, yy), (miw, yy)], fill=(rr, gg, bb, 255))
    with Image.open(LOGO_DIR / "logo-pl-02c-spire-map-transparent.png") as l3:
        lw = int(miw * 0.96)
        lh = round(lw * 768 / 1376)
        l3r = l3.convert("RGBA").resize((lw, lh), Image.Resampling.LANCZOS)
        bg3.alpha_composite(l3r, ((miw - lw) // 2, (mih - lh) // 2))

    mockups = [
        (bg1.convert("RGB"), "TEST 1 · logo-en-02c-spire-transparent.png na key-art-warsaw-dusk.png", AMBER),
        (bg2.convert("RGB"), "TEST 2 · logo-pl-02b-transparent.png na plakacie sezonu 01", TEAL),
        (bg3.convert("RGB"), "TEST 3 · logo-pl-02c-spire-map-transparent.png (z halo mapy) na gradiencie petrol-teal", AMBER),
    ]
    for i, (mimg, cap, col) in enumerate(mockups):
        x = mx + i * (mcw + m_gap)
        d.rounded_rectangle([x, y3, x + mcw, y3 + mch], radius=10, fill=CARD, outline=LINE, width=1)
        d.rectangle([x + 12, y3, x + mcw - 12, y3 + 3], fill=col)
        im.paste(mimg, (x + pad, y3 + pad))
        d.text((x + 14, y3 + pad + mih + pad + 13), cap, font=f(F_SANS_B, 14), fill=INK)

    fy = H - 58
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), "12 PLIKÓW W PACZCE: 4× ciemne tło (*-dark.png)  +  4× czyste logo RGBA (*-transparent.png)  +  4× logo z halo mapy RGBA (*-map-transparent.png)  ·  assets/media/logos/", font=f(F_MONO, 14), fill=INK_MUTE)
    rt = "PAKIET STYL #02 BEZ RAMKI  ·  2026-12-06  ·  PLANSZA 09"
    d.text((W - mx - d.textlength(rt, font=f(F_MONO_B, 14)), fy), rt, font=f(F_MONO_B, 14), fill=AMBER_DIM)

    out = LOGO_DIR / "board-09-style02-frameless-pack.png"
    im.save(out, format="PNG", optimize=True)
    return out


def main() -> None:
    clean_jobs = [
        ("_matte-en-02b.png", "logo-en-02b-transparent.png"),
        ("_matte-pl-02b.png", "logo-pl-02b-transparent.png"),
        ("_matte-en-02c.png", "logo-en-02c-spire-transparent.png"),
        ("_matte-pl-02c.png", "logo-pl-02c-spire-transparent.png"),
    ]
    print("=== Clean isolated RGBA extraction ===")
    for s, dname in clean_jobs:
        info = extract_clean_black_matte(LOGO_DIR / s, LOGO_DIR / dname)
        print(info)

    map_jobs = [
        ("logo-en-02b-frameless-dark.png", "logo-en-02b-map-transparent.png"),
        ("logo-pl-02b-frameless-dark.png", "logo-pl-02b-map-transparent.png"),
        ("logo-en-02c-spire-dark.png", "logo-en-02c-spire-map-transparent.png"),
        ("logo-pl-02c-spire-dark.png", "logo-pl-02c-spire-map-transparent.png"),
    ]
    print("=== Etched-map vignette RGBA extraction ===")
    for s, dname in map_jobs:
        info = extract_map_vignette_rgba(LOGO_DIR / s, LOGO_DIR / dname)
        print(info)

    board = build_showcase_board()
    with Image.open(board) as bim:
        print(f"wrote {board.relative_to(ROOT)} ({bim.size[0]}x{bim.size[1]}, {board.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
