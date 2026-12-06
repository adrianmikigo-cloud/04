#!/usr/bin/env python3
"""Compose high-resolution character casting & comparison boards for WARSAW FIVE.

Reads candidate portraits from assets/media/characters/ and original baseline
portraits + palette metadata from assets/data/project.json.

Requires Pillow (PIL).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CHAR_DIR = ROOT / "assets" / "media" / "characters"
PROJECT_JSON = ROOT / "assets" / "data" / "project.json"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
F_SERIF_B = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
F_SANS_B = str(FONT_DIR / "DejaVuSans-Bold.ttf")
F_SANS = str(FONT_DIR / "DejaVuSans.ttf")
F_MONO_B = str(FONT_DIR / "DejaVuSansMono-Bold.ttf")
F_MONO = str(FONT_DIR / "DejaVuSansMono.ttf")

BG = (10, 12, 15)
GRID = (15, 19, 24)
CARD = (18, 22, 28)
LINE = (38, 46, 56)
AMBER = (229, 163, 64)
AMBER_DIM = (165, 118, 48)
TEAL = (78, 157, 149)
MUTED_BAR = (108, 118, 130)
INK = (240, 234, 220)
INK_SOFT = (182, 180, 174)
INK_MUTE = (122, 130, 140)
WARN = (212, 132, 74)

CAST = [
    {
        "id": "zosia",
        "num_a": "#01",
        "num_b": "#06",
        "name": "Zosia Wiśniewska",
        "age": "15 lat",
        "role_pl": "Artystka",
        "role_en": "The Artist",
        "district": "Śródmieście / Powiśle",
        "sig_pl": "Musztardowa czapka · ołówek za uchem · szkicownik · dżins z plamkami farby",
        "orig": "assets/img/characters/portraits/zosia-wisniewska-portrait.png",
        "v1": "char-01-zosia-v01-painterly-ink.png",
        "v2": "char-01-zosia-v02-cinema-3d.png",
        "v2_note": "2.5D/3D (lekki kontur)",
        "palette": ["#E9A03C", "#C4552F", "#2E6E6A", "#F2E3C6"],
    },
    {
        "id": "kuba",
        "num_a": "#02",
        "num_b": "#07",
        "name": "Kuba Nowak",
        "age": "16 lat",
        "role_pl": "Majsterkowicz",
        "role_en": "The Tinkerer",
        "district": "Praga-Północ",
        "sig_pl": "Gogle na czole · blizna na brwi · oliwkowy bomber · słuchawki · klucz",
        "orig": "assets/img/characters/portraits/kuba-nowak-portrait.png",
        "v1": "char-02-kuba-v01-painterly-ink.png",
        "v2": "char-02-kuba-v02-cinema-3d.png",
        "v2_note": "QC: zachował kontur A",
        "palette": ["#6E7F4B", "#C9A227", "#2B3A42", "#D8CFC0"],
    },
    {
        "id": "mila",
        "num_a": "#03",
        "num_b": "#08",
        "name": "Mila Kowalczyk",
        "age": "15 lat",
        "role_pl": "Biegaczka",
        "role_en": "The Runner",
        "district": "Mokotów",
        "sig_pl": "2 warkocze bokserskie · biało-czerwony dres · gwizdek · rękawiczki · stoper",
        "orig": "assets/img/characters/portraits/mila-kowalczyk-portrait.png",
        "v1": "char-03-mila-v01-painterly-ink.png",
        "v2": "char-03-mila-v02-cinema-3d.png",
        "v2_note": "Czyste 3D · PASS",
        "palette": ["#B3242B", "#EFE7DD", "#1E3B3A", "#7E8C8D"],
    },
    {
        "id": "antek",
        "num_a": "#04",
        "num_b": "#09",
        "name": "Antek Zieliński",
        "age": "13 lat",
        "role_pl": "Kartograf",
        "role_en": "The Cartographer",
        "district": "Żoliborz",
        "sig_pl": "Okrągłe okulary · ołówek · za duża granatowa parka · plecak z tubami map",
        "orig": "assets/img/characters/portraits/antek-zielinski-portrait.png",
        "v1": "char-04-antek-v01-painterly-ink.png",
        "v2": "char-04-antek-v02-cinema-3d.png",
        "v2_note": "Czyste 3D · PASS",
        "palette": ["#2C4A63", "#8C9E6E", "#D9B26A", "#EAE2D6"],
    },
    {
        "id": "nina",
        "num_a": "#05",
        "num_b": "#10",
        "name": "Nina Sokołowska",
        "age": "16 lat",
        "role_pl": "Opowiadaczka",
        "role_en": "The Storyteller",
        "district": "Wola / Śródmieście",
        "sig_pl": "Afro ze spinkami · płaszcz w panterkę · pomarańczowe słuchawki · magnetofon",
        "orig": "assets/img/characters/portraits/nina-sokolowska-portrait.png",
        "v1": "char-05-nina-v01-painterly-ink.png",
        "v2": "char-05-nina-v02-cinema-3d.png",
        "v2_note": "Czyste 3D · PASS",
        "palette": ["#C9932F", "#3A2A22", "#7A2E36", "#E6D6BE"],
    },
]


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def init_canvas(w: int, h: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(im)
    for x in range(80, w, 80):
        d.line([(x, 0), (x, h)], fill=GRID, width=1)
    for y in range(80, h, 80):
        d.line([(0, y), (w, y)], fill=GRID, width=1)
    m = 22
    d.rectangle([m, m, w - m, h - m], outline=(32, 39, 48), width=1)
    for cx, cy, dx, dy in [(m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        d.line([(cx, cy), (cx + dx * 22, cy)], fill=AMBER_DIM, width=2)
        d.line([(cx, cy), (cx, cy + dy * 22)], fill=AMBER_DIM, width=2)
    return im, d


def cover_crop(path: Path, tw: int, th: int, ay: float = 0.16) -> Image.Image:
    with Image.open(path) as raw:
        r = raw.convert("RGB")
        sw, sh = r.size
        scale = max(tw / sw, th / sh)
        nw, nh = int(round(sw * scale)), int(round(sh * scale))
        r = r.resize((nw, nh), Image.Resampling.LANCZOS)
        lx = (nw - tw) // 2
        ty = int(round((nh - th) * ay))
        return r.crop((lx, ty, lx + tw, ty + th))


def draw_swatches(d: ImageDraw.ImageDraw, x: int, y: int, colors: list[str], sz: int = 16, gap: int = 6) -> None:
    for i, hx in enumerate(colors):
        sx = x + i * (sz + gap)
        d.rounded_rectangle([sx, y, sx + sz, y + sz], radius=3, fill=hex_to_rgb(hx), outline=(65, 75, 88), width=1)


def build_board_01_all_10() -> Path:
    """5x2 master lineup comparing Wariant A (Painterly Ink 2D) vs Wariant B (Cinema 3D)."""
    W, H = 3000, 2010
    im, d = init_canvas(W, H)
    mx = 60
    inner = W - mx * 2

    d.text((mx, 44), "WARSAW FIVE  ·  CASTING POSTACI — RUNDA 1  ·  5 GŁÓWNYCH BOHATERÓW × 2 SPÓJNE KIERUNKI STYLU  ·  #01–#10", font=font(F_MONO_B, 17), fill=AMBER)
    d.text((mx, 74), "GŁÓWNA PIĄTKA — WYBÓR OSTATECZNEGO STYLU POSTACI", font=font(F_SERIF_B, 44), fill=INK)
    d.text((mx, 132), "Górny rząd (#01–#05): Wariant A — Malarska animacja 2D/2.5D z tuszem (jak kadry Aktu I).  Dolny rząd (#06–#10): Wariant B — Kinowe rzeźbiarskie 3D bez konturu.", font=font(F_SANS, 19), fill=INK_SOFT)
    d.line([(mx, 172), (W - mx, 172)], fill=LINE, width=2)

    cols = 5
    gap = 22
    cw = (inner - gap * (cols - 1)) // cols
    pad = 10
    iw = cw - pad * 2
    ih = round(iw * 1200 / 896)  # ~724 px
    bar_h = 68
    ch = pad + ih + pad + bar_h

    # Row 1: Wariant A
    y1_lbl = 192
    d.text((mx, y1_lbl), "WARIANT A  ·  MALARSKI TUSZ 2D / 2.5D (v01-painterly-ink)  —  SPÓJNOŚĆ 5/5 · GOTOWE DO ANIMACJI 2D, KOMIKSU I KADRÓW SERII", font=font(F_MONO_B, 15), fill=AMBER)
    y1 = y1_lbl + 28
    for i, c in enumerate(CAST):
        x = mx + i * (cw + gap)
        d.rounded_rectangle([x, y1, x + cw, y1 + ch], radius=10, fill=CARD, outline=LINE, width=1)
        d.rectangle([x + 12, y1, x + cw - 12, y1 + 3], fill=AMBER)
        with Image.open(CHAR_DIR / c["v1"]) as s:
            im.paste(s.convert("RGB").resize((iw, ih), Image.Resampling.LANCZOS), (x + pad, y1 + pad))
        # Corner number pill
        d.rounded_rectangle([x + pad + 10, y1 + pad + 10, x + pad + 64, y1 + pad + 38], radius=5, fill=(10, 12, 15))
        d.text((x + pad + 20, y1 + pad + 15), c["num_a"], font=font(F_MONO_B, 16), fill=AMBER)
        by = y1 + pad + ih + pad
        d.text((x + 14, by + 10), f"{c['name']}", font=font(F_SANS_B, 17), fill=INK)
        d.text((x + 14, by + 36), f"{c['age']} · {c['role_pl']} · v01 tusz 2D", font=font(F_MONO, 12), fill=INK_SOFT)
        draw_swatches(d, x + cw - 14 - (4 * 16 + 3 * 5), by + 12, c["palette"], sz=16, gap=5)

    # Row 2: Wariant B
    y2_lbl = y1 + ch + 30
    d.text((mx, y2_lbl), "WARIANT B  ·  KINOWE 3D PAINTERLY (v02-cinema-3d)  —  RZEŹBIARSKIE 3D (MILA, ANTEK, NINA: CZYSTE 3D · KUBA #07 DO REGEN. W RUNDZIE 2)", font=font(F_MONO_B, 15), fill=TEAL)
    y2 = y2_lbl + 28
    for i, c in enumerate(CAST):
        x = mx + i * (cw + gap)
        is_warn = "QC:" in c["v2_note"]
        bar_col = WARN if is_warn else TEAL
        d.rounded_rectangle([x, y2, x + cw, y2 + ch], radius=10, fill=CARD, outline=LINE, width=1)
        d.rectangle([x + 12, y2, x + cw - 12, y2 + 3], fill=bar_col)
        with Image.open(CHAR_DIR / c["v2"]) as s:
            im.paste(s.convert("RGB").resize((iw, ih), Image.Resampling.LANCZOS), (x + pad, y2 + pad))
        d.rounded_rectangle([x + pad + 10, y2 + pad + 10, x + pad + 64, y2 + pad + 38], radius=5, fill=(10, 12, 15))
        d.text((x + pad + 20, y2 + pad + 15), c["num_b"], font=font(F_MONO_B, 16), fill=bar_col)
        by = y2 + pad + ih + pad
        d.text((x + 14, by + 10), f"{c['name']}", font=font(F_SANS_B, 17), fill=INK)
        d.text((x + 14, by + 36), f"{c['age']} · {c['v2_note']}", font=font(F_MONO, 12), fill=WARN if is_warn else TEAL)
        draw_swatches(d, x + cw - 14 - (4 * 16 + 3 * 5), by + 12, c["palette"], sz=16, gap=5)

    fy = H - 56
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), "Wskaż kierunek:  A (Malarski tusz 2D #01–#05)  ·  B (Kinowe 3D #06–#10)  ·  albo miks / Runda 2 (nowy styl C + poprawka Kuby #07 + 8 postaci drugoplanowych)", font=font(F_MONO, 14), fill=INK_MUTE)
    rt = "CHARACTER CASTING · RUNDA 1 · 896×1200 PNG · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 14)), fy), rt, font=font(F_MONO_B, 14), fill=AMBER_DIM)

    out = CHAR_DIR / "board-char-01-all-10-lineup.jpg"
    im.save(out, format="JPEG", quality=93, subsampling=0, optimize=True)
    return out


def build_board_02_before_after() -> Path:
    """5x3 board: Original mixed portraits vs Wariant A (2D ink) vs Wariant B (Cinema 3D)."""
    W, H = 2640, 2120
    im, d = init_canvas(W, H)
    mx = 56
    inner = W - mx * 2

    d.text((mx, 40), "WARSAW FIVE  ·  PORÓWNANIE SPÓJNOŚCI OBSADY  ·  BYŁO (BAZA)  vs  WARIANT A (TUSZ 2D)  vs  WARIANT B (KINOWE 3D)", font=font(F_MONO_B, 16), fill=AMBER)
    d.text((mx, 68), "PRZED I PO UJEDNOLICENIU STYLU — 5×3", font=font(F_SERIF_B, 38), fill=INK)
    d.text((mx, 118), "W portretach bazowych Mila była fotorealistyczna, a Nina silnie Pixarowa. Nowe warianty sprowadzają całą piątkę do jednego wspólnego świata wizualnego.", font=font(F_SANS, 17), fill=INK_SOFT)
    d.line([(mx, 152), (W - mx, 152)], fill=LINE, width=2)

    cols = 5
    gap = 20
    cw = (inner - gap * (cols - 1)) // cols
    pad = 8
    iw = cw - pad * 2
    ih = 510
    bar_h = 44
    ch = pad + ih + pad + bar_h

    rows = [
        ("RZĄD 1  ·  DOTYCHCZASOWE PORTRETY BAZOWE (assets/img/characters/portraits/ — różne stopnie stylizacji)", MUTED_BAR, "orig"),
        ("RZĄD 2  ·  NOWY WARIANT A — MALARSKI TUSZ 2D/2.5D (#01–#05 · v01-painterly-ink)", AMBER, "v1"),
        ("RZĄD 3  ·  NOWY WARIANT B — KINOWE 3D PAINTERLY (#06–#10 · v02-cinema-3d)", TEAL, "v2"),
    ]
    y = 172
    for rtitle, rcol, key in rows:
        d.text((mx, y), rtitle, font=font(F_MONO_B, 14), fill=rcol)
        y += 24
        for i, c in enumerate(CAST):
            x = mx + i * (cw + gap)
            col = WARN if (key == "v2" and "QC:" in c["v2_note"]) else rcol
            d.rounded_rectangle([x, y, x + cw, y + ch], radius=8, fill=CARD, outline=LINE, width=1)
            d.rectangle([x + 10, y, x + cw - 10, y + 3], fill=col)
            src = (ROOT / c["orig"]) if key == "orig" else (CHAR_DIR / c[key])
            tile = cover_crop(src, iw, ih, ay=0.12 if key != "orig" else 0.16)
            im.paste(tile, (x + pad, y + pad))
            by = y + pad + ih + pad
            tag = "BAZA" if key == "orig" else (c["num_a"] if key == "v1" else c["num_b"])
            d.text((x + 12, by + 11), f"{tag} · {c['name']}", font=font(F_SANS_B, 15), fill=INK)
        y += ch + 26

    fy = H - 50
    d.line([(mx, fy - 12), (W - mx, fy - 12)], fill=LINE, width=1)
    d.text((mx, fy), "assets/media/characters/  ·  każdy kandydat dostępny osobno jako pełny portret 896×1200 PNG", font=font(F_MONO, 13), fill=INK_MUTE)
    rt = "PLANSZA 02 · PRZED / PO · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 13)), fy), rt, font=font(F_MONO_B, 13), fill=AMBER_DIM)

    out = CHAR_DIR / "board-char-02-before-after-3row.jpg"
    im.save(out, format="JPEG", quality=93, subsampling=0, optimize=True)
    return out


def build_board_03_pairs() -> Path:
    """Vertical detailed review sheet: one row per character (A + B large + bio/palette card)."""
    W, H = 2000, 3140
    im, d = init_canvas(W, H)
    mx = 54
    inner = W - mx * 2

    d.text((mx, 38), "WARSAW FIVE  ·  KARTY CASTINGOWE 1:1  ·  ZBLIŻENIE TWARZY, KOSTIUMÓW I PALETY", font=font(F_MONO_B, 16), fill=AMBER)
    d.text((mx, 66), "ARKUSZ PORÓWNAWCZY — POSTAĆ PO POSTACI", font=font(F_SERIF_B, 38), fill=INK)
    d.line([(mx, 120), (W - mx, 120)], fill=LINE, width=2)

    row_h = 562
    gap_y = 22
    y = 144
    pw = 400
    ph = 536

    for c in CAST:
        d.rounded_rectangle([mx, y, mx + inner, y + row_h], radius=10, fill=CARD, outline=LINE, width=1)
        # Left info column
        ix = mx + 26
        iy = y + 26
        info_w = inner - (pw * 3 + 16 * 2 + 58)
        d.text((ix, iy), f"{c['age'].upper()}  ·  {c['district'].upper()}", font=font(F_MONO_B, 14), fill=AMBER)
        d.text((ix, iy + 26), c["name"], font=font(F_SERIF_B, 31), fill=INK)
        d.text((ix, iy + 68), f"{c['role_pl']}  /  {c['role_en']}", font=font(F_SANS_B, 18), fill=TEAL)
        d.line([(ix, iy + 104), (ix + info_w - 14, iy + 104)], fill=LINE, width=1)

        d.text((ix, iy + 124), "CECHY ROZPOZNAWCZE (LOCK):", font=font(F_MONO_B, 13), fill=INK_MUTE)
        parts = [p.strip() for p in c["sig_pl"].split("·")]
        py = iy + 150
        for part in parts:
            d.text((ix, py), f"•  {part}", font=font(F_SANS, 16), fill=INK_SOFT)
            py += 26

        d.text((ix, iy + 318), "PALETA KOLORÓW:", font=font(F_MONO_B, 13), fill=INK_MUTE)
        for k, hx in enumerate(c["palette"]):
            sy = iy + 344 + k * 30
            d.rounded_rectangle([ix, sy, ix + 44, sy + 22], radius=4, fill=hex_to_rgb(hx), outline=(70, 80, 94), width=1)
            d.text((ix + 56, sy + 3), hx, font=font(F_MONO, 14), fill=INK_SOFT)

        d.text((ix, y + row_h - 42), f"A: {c['num_a']} tusz 2D   |   B: {c['num_b']} ({c['v2_note']})", font=font(F_MONO_B, 13), fill=WARN if "QC:" in c["v2_note"] else INK_MUTE)

        # 3 portraits on the right: Baza, Wariant A, Wariant B
        px0 = mx + inner - 14 - (pw * 3 + 16 * 2)
        specs = [
            (ROOT / c["orig"], "BAZA (dotychczas)", MUTED_BAR),
            (CHAR_DIR / c["v1"], f"{c['num_a']} · WARIANT A (tusz 2D)", AMBER),
            (CHAR_DIR / c["v2"], f"{c['num_b']} · WARIANT B (3D)", WARN if "QC:" in c["v2_note"] else TEAL),
        ]
        for k, (src, lbl, col) in enumerate(specs):
            px = px0 + k * (pw + 16)
            tile = cover_crop(src, pw, ph, ay=0.14)
            im.paste(tile, (px, y + 13))
            d.rectangle([px, y + 13, px + pw, y + 16], fill=col)
            d.rectangle([px, y + 13 + ph - 32, px + pw, y + 13 + ph], fill=(10, 12, 15))
            d.text((px + 10, y + 13 + ph - 24), lbl, font=font(F_MONO_B, 13), fill=col)

        y += row_h + gap_y

    fy = H - 48
    d.line([(mx, fy - 12), (W - mx, fy - 12)], fill=LINE, width=1)
    d.text((mx, fy), "WARSAW FIVE  ·  ARKUSZ CASTINGOWY 1:1 (5 POSTACI × BAZA / A / B)  ·  assets/media/characters/", font=font(F_MONO, 13), fill=INK_MUTE)
    rt = "PLANSZA 03 · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 13)), fy), rt, font=font(F_MONO_B, 13), fill=AMBER_DIM)

    out = CHAR_DIR / "board-char-03-side-by-side-pairs.jpg"
    im.save(out, format="JPEG", quality=93, subsampling=0, optimize=True)
    return out


def main() -> None:
    for fn in (build_board_01_all_10, build_board_02_before_after, build_board_03_pairs):
        p = fn()
        with Image.open(p) as im:
            print(f"wrote {p.relative_to(ROOT)} ({im.size[0]}x{im.size[1]}, {p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
