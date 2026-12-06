#!/usr/bin/env python3
"""Compose high-resolution character casting & comparison boards for WARSAW FIVE.

Reads candidate portraits from assets/media/characters/ and original baseline
portraits + palette metadata. Supports `--round1`, `--round2`, or default (all).

Requires Pillow (PIL).
"""
from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CHAR_DIR = ROOT / "assets" / "media" / "characters"
LOGO_DIR = ROOT / "assets" / "media" / "logos"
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
CRIMSON = (196, 84, 72)
GOLD_C = (218, 140, 74)
SKY_D = (112, 178, 198)
MUTED_BAR = (108, 118, 130)
INK = (240, 234, 220)
INK_SOFT = (182, 180, 174)
INK_MUTE = (122, 130, 140)
WARN = (216, 124, 68)
ERR = (214, 72, 68)

CAST = [
    {
        "id": "zosia",
        "num_a": "#01",
        "num_b": "#06",
        "num_c": "#11",
        "num_d": "#16",
        "name": "Zosia Wiśniewska",
        "short": "Zosia",
        "age": "15 lat",
        "height_scale": 0.93,
        "role_pl": "Artystka",
        "role_en": "The Artist",
        "district": "Śródmieście / Powiśle",
        "sig_pl": "Musztardowa czapka · ołówek za uchem · szkicownik · dżins z plamkami farby",
        "orig": "assets/img/characters/portraits/zosia-wisniewska-portrait.png",
        "v1": "char-01-zosia-v01-painterly-ink.png",
        "v2": "char-01-zosia-v02-cinema-3d.png",
        "v3": "char-01-zosia-v03-arcane-painted.png",
        "v4": "char-01-zosia-v04-anime-europa.png",
        "v2_note": "2.5D/3D (lekki kontur)",
        "v3_note": "Arcane olej · PASS",
        "v4_note": "Anime/EU 2D · PASS",
        "palette": ["#E9A03C", "#C4552F", "#2E6E6A", "#F2E3C6"],
    },
    {
        "id": "kuba",
        "num_a": "#02",
        "num_b": "#07",
        "num_c": "#12",
        "num_d": "#17",
        "name": "Kuba Nowak",
        "short": "Kuba",
        "age": "16 lat",
        "height_scale": 1.00,
        "role_pl": "Majsterkowicz",
        "role_en": "The Tinkerer",
        "district": "Praga-Północ",
        "sig_pl": "Gogle na czole · blizna na brwi · oliwkowy bomber · słuchawki · klucz",
        "orig": "assets/img/characters/portraits/kuba-nowak-portrait.png",
        "v1": "char-02-kuba-v01-painterly-ink.png",
        "v2": "char-02-kuba-v02-cinema-3d.png",
        "v3": "char-02-kuba-v03-arcane-painted.png",
        "v4": "char-02-kuba-v04-anime-europa.png",
        "v2_note": "QC: zachował kontur A",
        "v3_note": "Arcane olej · PASS",
        "v4_note": "Anime/EU 2D · PASS",
        "palette": ["#6E7F4B", "#C9A227", "#2B3A42", "#D8CFC0"],
    },
    {
        "id": "mila",
        "num_a": "#03",
        "num_b": "#08",
        "num_c": "#13",
        "num_d": "#18",
        "name": "Mila Kowalczyk",
        "short": "Mila",
        "age": "15 lat",
        "height_scale": 0.94,
        "role_pl": "Biegaczka",
        "role_en": "The Runner",
        "district": "Mokotów",
        "sig_pl": "2 warkocze bokserskie · biało-czerwony dres · gwizdek · rękawiczki · stoper",
        "orig": "assets/img/characters/portraits/mila-kowalczyk-portrait.png",
        "v1": "char-03-mila-v01-painterly-ink.png",
        "v2": "char-03-mila-v02-cinema-3d.png",
        "v3": "char-03-mila-v03-arcane-painted.png",
        "v4": "char-03-mila-v04-anime-europa.png",
        "v2_note": "Czyste 3D · PASS",
        "v3_note": "Arcane olej · PASS",
        "v4_note": "QC: 3. dłoń — do regen.",
        "palette": ["#B3242B", "#EFE7DD", "#1E3B3A", "#7E8C8D"],
    },
    {
        "id": "antek",
        "num_a": "#04",
        "num_b": "#09",
        "num_c": "#14",
        "num_d": "#19",
        "name": "Antek Zieliński",
        "short": "Antek",
        "age": "13 lat",
        "height_scale": 0.85,
        "role_pl": "Kartograf",
        "role_en": "The Cartographer",
        "district": "Żoliborz",
        "sig_pl": "Okrągłe okulary · ołówek · za duża granatowa parka · plecak z tubami map",
        "orig": "assets/img/characters/portraits/antek-zielinski-portrait.png",
        "v1": "char-04-antek-v01-painterly-ink.png",
        "v2": "char-04-antek-v02-cinema-3d.png",
        "v3": "char-04-antek-v03-arcane-painted.png",
        "v4": "char-04-antek-v04-anime-europa.png",
        "v2_note": "Czyste 3D · PASS",
        "v3_note": "Arcane olej · PASS",
        "v4_note": "Anime/EU 2D · PASS",
        "palette": ["#2C4A63", "#8C9E6E", "#D9B26A", "#EAE2D6"],
    },
    {
        "id": "nina",
        "num_a": "#05",
        "num_b": "#10",
        "num_c": "#15",
        "num_d": "#20",
        "name": "Nina Sokołowska",
        "short": "Nina",
        "age": "16 lat",
        "height_scale": 0.99,
        "role_pl": "Opowiadaczka",
        "role_en": "The Storyteller",
        "district": "Wola / Śródmieście",
        "sig_pl": "Afro ze spinkami · płaszcz w panterkę · pomarańczowe słuchawki · magnetofon",
        "orig": "assets/img/characters/portraits/nina-sokolowska-portrait.png",
        "v1": "char-05-nina-v01-painterly-ink.png",
        "v2": "char-05-nina-v02-cinema-3d.png",
        "v3": "char-05-nina-v03-arcane-painted.png",
        "v4": "char-05-nina-v04-anime-europa.png",
        "v2_note": "Czyste 3D · PASS",
        "v3_note": "Arcane olej · PASS",
        "v4_note": "Anime/EU 2D · PASS",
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


def cover_crop(path: Path, tw: int, th: int, ay: float = 0.14) -> Image.Image:
    with Image.open(path) as raw:
        r = raw.convert("RGB")
        sw, sh = r.size
        scale = max(tw / sw, th / sh)
        nw, nh = int(round(sw * scale)), int(round(sh * scale))
        r = r.resize((nw, nh), Image.Resampling.LANCZOS)
        lx = (nw - tw) // 2
        ty = int(round((nh - th) * ay))
        return r.crop((lx, ty, lx + tw, ty + th))


def draw_swatches(d: ImageDraw.ImageDraw, x: int, y: int, colors: list[str], sz: int = 16, gap: int = 5) -> None:
    for i, hx in enumerate(colors):
        sx = x + i * (sz + gap)
        d.rounded_rectangle([sx, y, sx + sz, y + sz], radius=3, fill=hex_to_rgb(hx), outline=(65, 75, 88), width=1)


def save_jpg(im: Image.Image, out: Path, quality: int = 92) -> Path:
    im.save(out, format="JPEG", quality=quality, subsampling=0, optimize=True)
    return out


# ---------------- ROUND 1 BOARDS ----------------

def build_board_01_all_10() -> Path:
    W, H = 3000, 2010
    im, d = init_canvas(W, H)
    mx = 60
    inner = W - mx * 2

    d.text((mx, 44), "WARSAW FIVE  ·  CASTING POSTACI — RUNDA 1  ·  5 GŁÓWNYCH BOHATERÓW × 2 SPÓJNE KIERUNKI STYLU  ·  #01–#10", font=font(F_MONO_B, 17), fill=AMBER)
    d.text((mx, 74), "GŁÓWNA PIĄTKA — WYBÓR OSTATECZNEGO STYLU POSTACI", font=font(F_SERIF_B, 44), fill=INK)
    d.text((mx, 132), "Górny rząd (#01–#05): Wariant A — Malarska animacja 2D/2.5D z tuszem (jak kadry Aktu I).  Dolny rząd (#06–#10): Wariant B — Kinowe rzeźbiarskie 3D bez konturu.", font=font(F_SANS, 19), fill=INK_SOFT)
    d.line([(mx, 172), (W - mx, 172)], fill=LINE, width=2)

    cols, gap, pad, bar_h = 5, 22, 10, 68
    cw = (inner - gap * (cols - 1)) // cols
    iw = cw - pad * 2
    ih = round(iw * 1200 / 896)
    ch = pad + ih + pad + bar_h

    y1_lbl = 192
    d.text((mx, y1_lbl), "WARIANT A  ·  MALARSKI TUSZ 2D / 2.5D (v01-painterly-ink)  —  SPÓJNOŚĆ 5/5 · GOTOWE DO ANIMACJI 2D, KOMIKSU I KADRÓW SERII", font=font(F_MONO_B, 15), fill=AMBER)
    y1 = y1_lbl + 28
    for i, c in enumerate(CAST):
        x = mx + i * (cw + gap)
        d.rounded_rectangle([x, y1, x + cw, y1 + ch], radius=10, fill=CARD, outline=LINE, width=1)
        d.rectangle([x + 12, y1, x + cw - 12, y1 + 3], fill=AMBER)
        with Image.open(CHAR_DIR / c["v1"]) as s:
            im.paste(s.convert("RGB").resize((iw, ih), Image.Resampling.LANCZOS), (x + pad, y1 + pad))
        d.rounded_rectangle([x + pad + 10, y1 + pad + 10, x + pad + 64, y1 + pad + 38], radius=5, fill=(10, 12, 15))
        d.text((x + pad + 20, y1 + pad + 15), c["num_a"], font=font(F_MONO_B, 16), fill=AMBER)
        by = y1 + pad + ih + pad
        d.text((x + 14, by + 10), c["name"], font=font(F_SANS_B, 17), fill=INK)
        d.text((x + 14, by + 36), f"{c['age']} · {c['role_pl']} · v01 tusz 2D", font=font(F_MONO, 12), fill=INK_SOFT)
        draw_swatches(d, x + cw - 14 - (4 * 16 + 3 * 5), by + 12, c["palette"])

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
        d.text((x + 14, by + 10), c["name"], font=font(F_SANS_B, 17), fill=INK)
        d.text((x + 14, by + 36), f"{c['age']} · {c['v2_note']}", font=font(F_MONO, 12), fill=WARN if is_warn else TEAL)
        draw_swatches(d, x + cw - 14 - (4 * 16 + 3 * 5), by + 12, c["palette"])

    fy = H - 56
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), "Wskaż kierunek:  A (Malarski tusz 2D #01–#05)  ·  B (Kinowe 3D #06–#10)  ·  porównaj też z Rundą 2 (Style C & D na planszy 05 MEGA)", font=font(F_MONO, 14), fill=INK_MUTE)
    rt = "CHARACTER CASTING · RUNDA 1 · 896×1200 PNG · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 14)), fy), rt, font=font(F_MONO_B, 14), fill=AMBER_DIM)
    return save_jpg(im, CHAR_DIR / "board-char-01-all-10-lineup.jpg", quality=93)


def build_board_02_before_after() -> Path:
    W, H = 2640, 2120
    im, d = init_canvas(W, H)
    mx = 56
    inner = W - mx * 2
    d.text((mx, 40), "WARSAW FIVE  ·  PORÓWNANIE SPÓJNOŚCI OBSADY  ·  BYŁO (BAZA)  vs  WARIANT A (TUSZ 2D)  vs  WARIANT B (KINOWE 3D)", font=font(F_MONO_B, 16), fill=AMBER)
    d.text((mx, 68), "PRZED I PO UJEDNOLICENIU STYLU — 5×3", font=font(F_SERIF_B, 38), fill=INK)
    d.text((mx, 118), "W portretach bazowych Mila była fotorealistyczna, a Nina silnie Pixarowa. Nowe warianty sprowadzają całą piątkę do jednego wspólnego świata wizualnego.", font=font(F_SANS, 17), fill=INK_SOFT)
    d.line([(mx, 152), (W - mx, 152)], fill=LINE, width=2)

    cols, gap, pad, ih, bar_h = 5, 20, 8, 510, 44
    cw = (inner - gap * (cols - 1)) // cols
    iw = cw - pad * 2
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
            im.paste(cover_crop(src, iw, ih, ay=0.12 if key != "orig" else 0.16), (x + pad, y + pad))
            by = y + pad + ih + pad
            tag = "BAZA" if key == "orig" else (c["num_a"] if key == "v1" else c["num_b"])
            d.text((x + 12, by + 11), f"{tag} · {c['name']}", font=font(F_SANS_B, 15), fill=INK)
        y += ch + 26

    fy = H - 50
    d.line([(mx, fy - 12), (W - mx, fy - 12)], fill=LINE, width=1)
    d.text((mx, fy), "assets/media/characters/  ·  każdy kandydat dostępny osobno jako pełny portret 896×1200 PNG", font=font(F_MONO, 13), fill=INK_MUTE)
    rt = "PLANSZA 02 · PRZED / PO · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 13)), fy), rt, font=font(F_MONO_B, 13), fill=AMBER_DIM)
    return save_jpg(im, CHAR_DIR / "board-char-02-before-after-3row.jpg", quality=93)


def build_board_03_pairs() -> Path:
    W, H = 2000, 3140
    im, d = init_canvas(W, H)
    mx = 54
    inner = W - mx * 2
    d.text((mx, 38), "WARSAW FIVE  ·  KARTY CASTINGOWE 1:1  ·  ZBLIŻENIE TWARZY, KOSTIUMÓW I PALETY", font=font(F_MONO_B, 16), fill=AMBER)
    d.text((mx, 66), "ARKUSZ PORÓWNAWCZY — POSTAĆ PO POSTACI (RUNDA 1)", font=font(F_SERIF_B, 38), fill=INK)
    d.line([(mx, 120), (W - mx, 120)], fill=LINE, width=2)

    row_h, gap_y, pw, ph = 562, 22, 400, 536
    y = 144
    for c in CAST:
        d.rounded_rectangle([mx, y, mx + inner, y + row_h], radius=10, fill=CARD, outline=LINE, width=1)
        ix, iy = mx + 26, y + 26
        info_w = inner - (pw * 3 + 16 * 2 + 58)
        d.text((ix, iy), f"{c['age'].upper()}  ·  {c['district'].upper()}", font=font(F_MONO_B, 14), fill=AMBER)
        d.text((ix, iy + 26), c["name"], font=font(F_SERIF_B, 31), fill=INK)
        d.text((ix, iy + 68), f"{c['role_pl']}  /  {c['role_en']}", font=font(F_SANS_B, 18), fill=TEAL)
        d.line([(ix, iy + 104), (ix + info_w - 14, iy + 104)], fill=LINE, width=1)
        d.text((ix, iy + 124), "CECHY ROZPOZNAWCZE (LOCK):", font=font(F_MONO_B, 13), fill=INK_MUTE)
        py = iy + 150
        for part in [p.strip() for p in c["sig_pl"].split("·")]:
            d.text((ix, py), f"•  {part}", font=font(F_SANS, 16), fill=INK_SOFT)
            py += 26
        d.text((ix, iy + 318), "PALETA KOLORÓW:", font=font(F_MONO_B, 13), fill=INK_MUTE)
        for k, hx in enumerate(c["palette"]):
            sy = iy + 344 + k * 30
            d.rounded_rectangle([ix, sy, ix + 44, sy + 22], radius=4, fill=hex_to_rgb(hx), outline=(70, 80, 94), width=1)
            d.text((ix + 56, sy + 3), hx, font=font(F_MONO, 14), fill=INK_SOFT)
        d.text((ix, y + row_h - 42), f"A: {c['num_a']} tusz 2D   |   B: {c['num_b']} ({c['v2_note']})", font=font(F_MONO_B, 13), fill=WARN if "QC:" in c["v2_note"] else INK_MUTE)

        px0 = mx + inner - 14 - (pw * 3 + 16 * 2)
        specs = [
            (ROOT / c["orig"], "BAZA (dotychczas)", MUTED_BAR),
            (CHAR_DIR / c["v1"], f"{c['num_a']} · WARIANT A (tusz 2D)", AMBER),
            (CHAR_DIR / c["v2"], f"{c['num_b']} · WARIANT B (3D)", WARN if "QC:" in c["v2_note"] else TEAL),
        ]
        for k, (src, lbl, col) in enumerate(specs):
            px = px0 + k * (pw + 16)
            im.paste(cover_crop(src, pw, ph, ay=0.14), (px, y + 13))
            d.rectangle([px, y + 13, px + pw, y + 16], fill=col)
            d.rectangle([px, y + 13 + ph - 32, px + pw, y + 13 + ph], fill=(10, 12, 15))
            d.text((px + 10, y + 13 + ph - 24), lbl, font=font(F_MONO_B, 13), fill=col)
        y += row_h + gap_y

    fy = H - 48
    d.line([(mx, fy - 12), (W - mx, fy - 12)], fill=LINE, width=1)
    d.text((mx, fy), "WARSAW FIVE  ·  ARKUSZ CASTINGOWY 1:1 (5 POSTACI × BAZA / A / B)  ·  assets/media/characters/", font=font(F_MONO, 13), fill=INK_MUTE)
    rt = "PLANSZA 03 · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 13)), fy), rt, font=font(F_MONO_B, 13), fill=AMBER_DIM)
    return save_jpg(im, CHAR_DIR / "board-char-03-side-by-side-pairs.jpg", quality=93)


# ---------------- ROUND 2 BOARDS (STYLES C & D + MEGA 20 + TEAM LINEUPS) ----------------

def build_board_04_round2_cd() -> Path:
    """5x2 lineup for Round 2: Style C (Arcane Painted) vs Style D (Anime / Europa 2D)."""
    W, H = 3000, 2010
    im, d = init_canvas(W, H)
    mx = 60
    inner = W - mx * 2

    d.text((mx, 44), "WARSAW FIVE  ·  CASTING POSTACI — RUNDA 2  ·  NOWE KIERUNKI: STYL C (ARCANE) & STYL D (ANIME / EUROPA)  ·  #11–#20", font=font(F_MONO_B, 17), fill=GOLD_C)
    d.text((mx, 74), "GŁÓWNA PIĄTKA — NOWE STYLE C i D (ŚWIEŻE POZY)", font=font(F_SERIF_B, 44), fill=INK)
    d.text((mx, 132), "Górny rząd (#11–#15): Styl C — Dojrzałe malarstwo olejne (Arcane / Fortiche, bez konturu, 5/5 PASS).  Dolny rząd (#16–#20): Styl D — Kinowe Anime / Bande Dessinée 2D (cel-shading).", font=font(F_SANS, 19), fill=INK_SOFT)
    d.line([(mx, 172), (W - mx, 172)], fill=LINE, width=2)

    cols, gap, pad, bar_h = 5, 22, 10, 68
    cw = (inner - gap * (cols - 1)) // cols
    iw = cw - pad * 2
    ih = round(iw * 1200 / 896)
    ch = pad + ih + pad + bar_h

    # Row 1: Style C
    y1_lbl = 192
    d.text((mx, y1_lbl), "STYL C  ·  DOJRZAŁE MALARSTWO OLEJNE / ARCANE–FORTICHE (v03-arcane-painted)  —  SPÓJNOŚĆ 5/5 PASS · ZERO KONTURU KOMIKSOWEGO", font=font(F_MONO_B, 15), fill=GOLD_C)
    y1 = y1_lbl + 28
    for i, c in enumerate(CAST):
        x = mx + i * (cw + gap)
        d.rounded_rectangle([x, y1, x + cw, y1 + ch], radius=10, fill=CARD, outline=LINE, width=1)
        d.rectangle([x + 12, y1, x + cw - 12, y1 + 3], fill=GOLD_C)
        with Image.open(CHAR_DIR / c["v3"]) as s:
            im.paste(s.convert("RGB").resize((iw, ih), Image.Resampling.LANCZOS), (x + pad, y1 + pad))
        d.rounded_rectangle([x + pad + 10, y1 + pad + 10, x + pad + 66, y1 + pad + 38], radius=5, fill=(10, 12, 15))
        d.text((x + pad + 20, y1 + pad + 15), c["num_c"], font=font(F_MONO_B, 16), fill=GOLD_C)
        by = y1 + pad + ih + pad
        d.text((x + 14, by + 10), c["name"], font=font(F_SANS_B, 17), fill=INK)
        d.text((x + 14, by + 36), f"{c['age']} · {c['role_pl']} · {c['v3_note']}", font=font(F_MONO, 12), fill=GOLD_C)
        draw_swatches(d, x + cw - 14 - (4 * 16 + 3 * 5), by + 12, c["palette"])

    # Row 2: Style D
    y2_lbl = y1 + ch + 30
    d.text((mx, y2_lbl), "STYL D  ·  KINOWE ANIME / BANDE DESSINÉE 2D (v04-anime-europa)  —  4/5 PASS · UWAGA QC: MILA #18 MA 3. DŁOŃ (DO REGENERACJI)", font=font(F_MONO_B, 15), fill=SKY_D)
    y2 = y2_lbl + 28
    for i, c in enumerate(CAST):
        x = mx + i * (cw + gap)
        is_err = "QC:" in c["v4_note"]
        bar_col = ERR if is_err else SKY_D
        d.rounded_rectangle([x, y2, x + cw, y2 + ch], radius=10, fill=CARD, outline=ERR if is_err else LINE, width=2 if is_err else 1)
        d.rectangle([x + 12, y2, x + cw - 12, y2 + 3], fill=bar_col)
        with Image.open(CHAR_DIR / c["v4"]) as s:
            im.paste(s.convert("RGB").resize((iw, ih), Image.Resampling.LANCZOS), (x + pad, y2 + pad))
        d.rounded_rectangle([x + pad + 10, y2 + pad + 10, x + pad + 66, y2 + pad + 38], radius=5, fill=(10, 12, 15))
        d.text((x + pad + 20, y2 + pad + 15), c["num_d"], font=font(F_MONO_B, 16), fill=bar_col)
        if is_err:
            d.rounded_rectangle([x + pad + 74, y2 + pad + 10, x + pad + 292, y2 + pad + 38], radius=5, fill=(118, 28, 26))
            d.text((x + pad + 84, y2 + pad + 16), "QC: 3. DŁOŃ · DO REGEN.", font=font(F_MONO_B, 13), fill=(255, 232, 224))
        by = y2 + pad + ih + pad
        d.text((x + 14, by + 10), c["name"], font=font(F_SANS_B, 17), fill=INK)
        d.text((x + 14, by + 36), f"{c['age']} · {c['v4_note']}", font=font(F_MONO, 12), fill=ERR if is_err else SKY_D)
        draw_swatches(d, x + cw - 14 - (4 * 16 + 3 * 5), by + 12, c["palette"])

    fy = H - 54
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), "Wszystkie 4 style razem (A · B · C · D = 20 portretów) zobaczysz na MEGA-planszy board-char-05-mega-all-20-matrix.jpg", font=font(F_MONO, 14), fill=INK_MUTE)
    rt = "CHARACTER CASTING · RUNDA 2 · #11–#20 · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 14)), fy), rt, font=font(F_MONO_B, 14), fill=AMBER_DIM)
    return save_jpg(im, CHAR_DIR / "board-char-04-round2-cd-lineup.jpg", quality=92)


def build_board_05_mega_20() -> Path:
    """MEGA 5x4 matrix comparing ALL 20 character candidates across A, B, C, and D!"""
    W, H = 3000, 2940
    im, d = init_canvas(W, H)
    mx = 58
    inner = W - mx * 2

    d.text((mx, 42), "WARSAW FIVE  ·  MEGA-PLANSZA CASTINGOWA  ·  WSZYSTKIE 20 WERSJI (5 BOHATERÓW × 4 STYLE: A · B · C · D)", font=font(F_MONO_B, 18), fill=AMBER)
    d.text((mx, 72), "GŁÓWNA PIĄTKA — KOMPLETNA MATRYCA 4 STYLÓW (#01–#20)", font=font(F_SERIF_B, 46), fill=INK)
    d.text((mx, 132), "Porównaj całą obsadę wiersz po wierszu:  A — Malarski tusz 2D   ·   B — Kinowe 3D   ·   C — Dojrzały olej (Arcane/Fortiche)   ·   D — Kinowe Anime / Europa 2D", font=font(F_SANS, 19), fill=INK_SOFT)
    d.line([(mx, 174), (W - mx, 174)], fill=LINE, width=2)

    left_lbl_w = 228
    grid_w = inner - left_lbl_w - 20
    cols, gap, pad = 5, 18, 7
    cw = (grid_w - gap * (cols - 1)) // cols
    iw = cw - pad * 2
    ih = 580
    bar_h = 40
    ch = pad + ih + pad + bar_h
    row_gap = 22

    # Column hero headers
    hx0 = mx + left_lbl_w + 20
    for i, c in enumerate(CAST):
        x = hx0 + i * (cw + gap)
        d.text((x + 6, 188), c["name"].upper(), font=font(F_SANS_B, 18), fill=INK)
        d.text((x + 6, 212), f"{c['age']} · {c['role_pl']}", font=font(F_MONO, 13), fill=INK_MUTE)
        draw_swatches(d, x + cw - (4 * 14 + 3 * 4) - 4, 194, c["palette"], sz=14, gap=4)

    rows = [
        ("STYL A", "Malarski tusz 2D", "v01-painterly-ink", "5/5 PASS", "Kadry Aktu I,\nkomiks, animacja 2D", AMBER, "v1", "num_a"),
        ("STYL B", "Kinowe 3D", "v02-cinema-3d", "3/5 czyste 3D", "Pixar / Sony look\n(#07 Kuba do regen.)", TEAL, "v2", "num_b"),
        ("STYL C", "Arcane / Olej ★", "v03-arcane-painted", "5/5 PASS ★", "Fortiche / Leyendecker,\nbez konturu, dojrzały", GOLD_C, "v3", "num_c"),
        ("STYL D", "Anime / Europa", "v04-anime-europa", "4/5 PASS", "Shinkai / Ghibli 2D\n(#18 Mila do regen.)", SKY_D, "v4", "num_d"),
    ]

    y = 242
    for code, title, slug, status, desc, col, key, num_key in rows:
        # Left style badge card
        d.rounded_rectangle([mx, y, mx + left_lbl_w, y + ch], radius=10, fill=CARD, outline=LINE, width=1)
        d.rectangle([mx, y + 14, mx + 5, y + ch - 14], fill=col)
        d.text((mx + 20, y + 36), code, font=font(F_SERIF_B, 34), fill=col)
        d.text((mx + 20, y + 84), title, font=font(F_SANS_B, 19), fill=INK)
        d.text((mx + 20, y + 114), slug, font=font(F_MONO, 11), fill=INK_MUTE)
        d.line([(mx + 20, y + 144), (mx + left_lbl_w - 20, y + 144)], fill=LINE, width=1)
        d.rounded_rectangle([mx + 20, y + 164, mx + left_lbl_w - 24, y + 198], radius=5, fill=(24, 30, 38), outline=col, width=1)
        d.text((mx + 30, y + 173), status, font=font(F_MONO_B, 13), fill=col)
        dy = y + 228
        for ln in desc.splitlines():
            d.text((mx + 20, dy), ln, font=font(F_SANS, 14), fill=INK_SOFT)
            dy += 22

        # Swatch bar representing mood
        d.text((mx + 20, y + ch - 78), "CECHY:", font=font(F_MONO_B, 11), fill=INK_MUTE)
        tag_map = {
            "v1": "kontur + gwasz",
            "v2": "miękkie 3D CGI",
            "v3": "płaski pędzel olej",
            "v4": "cel-shading 2D",
        }
        d.text((mx + 20, y + ch - 56), tag_map[key], font=font(F_MONO, 12), fill=INK_SOFT)

        for i, c in enumerate(CAST):
            x = hx0 + i * (cw + gap)
            note = c.get(f"{key}_note", "PASS")
            is_err = (key == "v4" and "QC:" in note)
            is_warn = (key == "v2" and "QC:" in note)
            bcol = ERR if is_err else (WARN if is_warn else col)
            d.rounded_rectangle([x, y, x + cw, y + ch], radius=8, fill=CARD, outline=bcol if (is_err or is_warn) else LINE, width=2 if is_err else 1)
            d.rectangle([x + 10, y, x + cw - 10, y + 3], fill=bcol)
            im.paste(cover_crop(CHAR_DIR / c[key], iw, ih, ay=0.10), (x + pad, y + pad))
            d.rounded_rectangle([x + pad + 8, y + pad + 8, x + pad + 58, y + pad + 33], radius=4, fill=(10, 12, 15))
            d.text((x + pad + 15, y + pad + 13), c[num_key], font=font(F_MONO_B, 14), fill=bcol)
            if is_err:
                d.rounded_rectangle([x + pad + 64, y + pad + 8, x + pad + 216, y + pad + 33], radius=4, fill=(118, 28, 26))
                d.text((x + pad + 72, y + pad + 13), "QC: 3. DŁOŃ", font=font(F_MONO_B, 12), fill=(255, 234, 226))
            elif is_warn:
                d.rounded_rectangle([x + pad + 64, y + pad + 8, x + pad + 210, y + pad + 33], radius=4, fill=(92, 56, 24))
                d.text((x + pad + 72, y + pad + 13), "QC: KONTUR", font=font(F_MONO_B, 12), fill=(255, 232, 204))
            by = y + pad + ih + pad
            lbl_r = f"{c[num_key]} · {c['short']} ({code[-1]})"
            d.text((x + 12, by + 11), lbl_r, font=font(F_SANS_B, 14), fill=INK)
            st = "REGEN" if (is_err or is_warn) else ("2.5D" if (key == "v2" and c["id"] == "zosia") else "OK")
            scol = ERR if is_err else (WARN if is_warn else col)
            d.text((x + cw - 12 - d.textlength(st, font=font(F_MONO_B, 12)), by + 13), st, font=font(F_MONO_B, 12), fill=scol)

        y += ch + row_gap

    fy = H - 52
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), "Wybierz literę stylu (A / B / C / D) — w kolejnej turze zregeneruję ew. flagi QC (#07 Kuba B / #18 Mila D) i dorobię 8 postaci drugoplanowych + pełne turnaroundy.", font=font(F_MONO, 14), fill=INK_MUTE)
    rt = "MEGA-PLANSZA 05 · 20 PORTRETÓW (5×4) · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 14)), fy), rt, font=font(F_MONO_B, 14), fill=AMBER_DIM)
    return save_jpg(im, CHAR_DIR / "board-char-05-mega-all-20-matrix.jpg", quality=90)


def build_board_06_team_lineups() -> Path:
    """2x2 cinematic ensemble cards showing all 5 characters lined up together
    with authentic age-scaled heights in Style A, B, C, and D + approved logo badge!"""
    W, H = 3000, 1940
    im, d = init_canvas(W, H)
    mx = 58
    inner = W - mx * 2

    d.text((mx, 42), "WARSAW FIVE  ·  WSPÓLNE PLANSZE DRUŻYNOWE („EKIPA RAZEM”)  ·  SKALA WZROSTU WG WIEKU (13–16 LAT)  ·  LOGO STYL #02", font=font(F_MONO_B, 17), fill=AMBER)
    d.text((mx, 72), "WSPÓLNE ZESTAWIENIE ZESPOŁU — 4 STYLE × CAŁA PIĄTKA", font=font(F_SERIF_B, 44), fill=INK)
    d.text((mx, 130), "Każdy kafel pokazuje całą piątkę obok siebie w proporcjach wzrostu (Antek 13 lat niższy, Zosia i Mila 15, Nina i Kuba 16) z wybranym logo WARSZAWA MAPA (Styl #02 RGBA).", font=font(F_SANS, 18), fill=INK_SOFT)
    d.line([(mx, 170), (W - mx, 170)], fill=LINE, width=2)

    logo_path = LOGO_DIR / "logo-pl-02b-transparent.png"
    logo_rgba = Image.open(logo_path).convert("RGBA") if logo_path.is_file() else None

    gap_x, gap_y = 28, 28
    cw = (inner - gap_x) // 2
    ch = 800
    stage_pad = 12
    sw = cw - stage_pad * 2
    sh = 708

    # Natural cinematic ensemble order: Kuba (16, left anchor), Zosia (15), Mila (15), Antek (13, shorter), Nina (16, right anchor)
    order = [CAST[1], CAST[0], CAST[2], CAST[3], CAST[4]]

    panels = [
        ("STYL A  ·  MALARSKI TUSZ 2D / 2.5D  (5/5 PASS)", "v1", AMBER, "Najbliżej kadrów Aktu I i europejskiej powieści graficznej"),
        ("STYL B  ·  KINOWE RZEŹBIARSKIE 3D  (Kuba #07 do regen.)", "v2", TEAL, "Pełnometrażowy look 3D (Mila, Antek i Nina w czystym 3D)"),
        ("STYL C  ·  DOJRZAŁE MALARSTWO OLEJNE / ARCANE ★  (5/5 PASS)", "v3", GOLD_C, "Prestiżowy styl Fortiche / Leyendecker — śmiały pędzel bez konturu"),
        ("STYL D  ·  KINOWE ANIME / EUROPA 2D  (Mila #18 do regen.)", "v4", SKY_D, "Lśniący cel-shading Shinkai / Ghibli — świetny do animacji 2D"),
    ]

    for idx, (ptitle, key, col, sub) in enumerate(panels):
        col_i = idx % 2
        row_i = idx // 2
        x = mx + col_i * (cw + gap_x)
        y = 194 + row_i * (ch + gap_y)

        d.rounded_rectangle([x, y, x + cw, y + ch], radius=12, fill=CARD, outline=LINE, width=1)
        d.rectangle([x + 14, y, x + cw - 14, y + 4], fill=col)

        # Build ensemble stage canvas with deep petrol-slate vertical gradient & soft amber horizon glow
        stage = Image.new("RGB", (sw, sh), (18, 36, 42))
        sd = ImageDraw.Draw(stage)
        for yy in range(sh):
            t = yy / max(1, sh - 1)
            rr = int(16 + 18 * (1 - abs(t - 0.58) * 1.4))
            gg = int(38 + 20 * (1 - t * 0.6))
            bb = int(44 + 14 * (1 - t * 0.7))
            sd.line([(0, yy), (sw, yy)], fill=(max(8, rr), max(14, gg), max(18, bb)))

        # Subtle reference height chart lines (studio lineup ruler!)
        for pct, hlbl in [(0.18, "178"), (0.28, "168"), (0.38, "158"), (0.50, "145")]:
            ry = int(sh * pct)
            sd.line([(0, ry), (sw, ry)], fill=(34, 58, 64), width=1)
            sd.text((8, ry - 13), f"{hlbl}", font=font(F_MONO, 10), fill=(86, 118, 124))

        # Place 5 vertically age-scaled character panels edge-to-edge seamlessly with soft top/side framing
        slot_gap = 6
        left_pad = 38
        right_pad = 18
        slot_w = (sw - left_pad - right_pad - slot_gap * 4) // 5
        base_bottom = sh - 44
        max_h = 554
        for k, c in enumerate(order):
            sx = left_pad + k * (slot_w + slot_gap)
            th = int(round(max_h * c["height_scale"]))
            sy = base_bottom - th
            tile = cover_crop(CHAR_DIR / c[key], slot_w, th, ay=0.06)
            stage.paste(tile, (sx, sy))
            sd.rectangle([sx, sy, sx + slot_w - 1, sy + th - 1], outline=(48, 72, 78), width=1)
            sd.rectangle([sx, sy, sx + slot_w - 1, sy + 2], fill=col)
            # Small name plate underneath each hero on floor line
            nm = f"{c['short'].upper()} · {c['age'].split()[0]}"
            tw_txt = sd.textlength(nm, font=font(F_MONO_B, 12))
            sd.text((sx + (slot_w - tw_txt) / 2, base_bottom + 10), nm, font=font(F_MONO_B, 12), fill=INK)
            note = c.get(f"{key}_note", "")
            if "QC:" in note:
                sd.rounded_rectangle([sx + 6, sy + 8, sx + 54, sy + 26], radius=3, fill=(118, 28, 26))
                sd.text((sx + 11, sy + 11), "QC!", font=font(F_MONO_B, 11), fill=(255, 232, 224))

        # Subtle approved logo badge in upper right header band
        if logo_rgba is not None:
            lw = 216
            lh = round(lw * logo_rgba.height / logo_rgba.width)
            lr = logo_rgba.resize((lw, lh), Image.Resampling.LANCZOS)
            st_rgba = stage.convert("RGBA")
            st_rgba.alpha_composite(lr, (sw - lw - 16, -2))
            stage = st_rgba.convert("RGB")
            sd = ImageDraw.Draw(stage)

        sd.text((left_pad, 18), f"LINEUP · {ptitle.split('·')[0].strip()}  ·  SKALA WZROSTU (13–16 LAT)", font=font(F_MONO_B, 13), fill=col)
        im.paste(stage, (x + stage_pad, y + stage_pad))

        by = y + stage_pad + sh + 14
        d.text((x + 18, by), ptitle, font=font(F_SANS_B, 19), fill=INK)
        d.text((x + 18, by + 28), sub, font=font(F_SANS, 14), fill=INK_SOFT)

    fy = H - 52
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), "Wspólne plansze obsadowe z realną skalą wieku (Kuba 16 · Zosia 15 · Mila 15 · Antek 13 · Nina 16) + wybrane logo Styl #02 RGBA", font=font(F_MONO, 14), fill=INK_MUTE)
    rt = "PLANSZA 06 · EKIPA RAZEM (4 STYLE) · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 14)), fy), rt, font=font(F_MONO_B, 14), fill=AMBER_DIM)
    return save_jpg(im, CHAR_DIR / "board-char-06-team-lineups-4styles.jpg", quality=92)


def build_board_07_hero_4styles() -> Path:
    """Vertical 1:1 close-up sheet: each hero row shows Style A, B, C, and D large side by side!"""
    W, H = 2420, 3140
    im, d = init_canvas(W, H)
    mx = 54
    inner = W - mx * 2

    d.text((mx, 38), "WARSAW FIVE  ·  PEŁNY ARKUSZ CASTINGOWY 1:1  ·  WSZYSTKIE 4 STYLE (A · B · C · D) OBOK SIEBIE DLA KAŻDEJ POSTACI", font=font(F_MONO_B, 16), fill=AMBER)
    d.text((mx, 66), "POSTAĆ PO POSTACI — ZBLIŻENIE 4 STYLÓW (#01–#20)", font=font(F_SERIF_B, 40), fill=INK)
    d.line([(mx, 120), (W - mx, 120)], fill=LINE, width=2)

    row_h, gap_y = 562, 22
    pw, ph = 420, 536
    y = 144

    for c in CAST:
        d.rounded_rectangle([mx, y, mx + inner, y + row_h], radius=10, fill=CARD, outline=LINE, width=1)
        ix, iy = mx + 26, y + 26
        info_w = inner - (pw * 4 + 14 * 3 + 56)
        d.text((ix, iy), f"{c['age'].upper()}  ·  {c['district'].upper()}", font=font(F_MONO_B, 14), fill=AMBER)
        d.text((ix, iy + 26), c["name"], font=font(F_SERIF_B, 31), fill=INK)
        d.text((ix, iy + 68), f"{c['role_pl']}  /  {c['role_en']}", font=font(F_SANS_B, 18), fill=TEAL)
        d.line([(ix, iy + 104), (ix + info_w - 14, iy + 104)], fill=LINE, width=1)

        d.text((ix, iy + 122), "CECHY ROZPOZNAWCZE:", font=font(F_MONO_B, 13), fill=INK_MUTE)
        py = iy + 148
        for part in [p.strip() for p in c["sig_pl"].split("·")]:
            d.text((ix, py), f"•  {part}", font=font(F_SANS, 16), fill=INK_SOFT)
            py += 26

        d.text((ix, iy + 306), "PALETA KOLORÓW (HEX):", font=font(F_MONO_B, 13), fill=INK_MUTE)
        for k, hx in enumerate(c["palette"]):
            sy = iy + 332 + k * 30
            d.rounded_rectangle([ix, sy, ix + 44, sy + 22], radius=4, fill=hex_to_rgb(hx), outline=(70, 80, 94), width=1)
            d.text((ix + 56, sy + 3), hx, font=font(F_MONO, 14), fill=INK_SOFT)

        d.text((ix, y + row_h - 60), f"A: {c['num_a']}   B: {c['num_b']}   C: {c['num_c']}   D: {c['num_d']}", font=font(F_MONO_B, 13), fill=INK_SOFT)
        if "QC:" in c["v2_note"]:
            clean_note = c["v2_note"].replace("QC: ", "").replace("QC:", "").strip()
            d.text((ix, y + row_h - 36), f"QC Styl B: {clean_note}", font=font(F_MONO, 12), fill=WARN)
        elif "QC:" in c["v4_note"]:
            clean_note = c["v4_note"].replace("QC: ", "").replace("QC:", "").strip()
            d.text((ix, y + row_h - 36), f"QC Styl D: {clean_note}", font=font(F_MONO, 12), fill=ERR)
        else:
            d.text((ix, y + row_h - 36), "Wszystkie 4 warianty PASS", font=font(F_MONO, 12), fill=TEAL)

        px0 = mx + inner - 14 - (pw * 4 + 14 * 3)
        specs = [
            (c["v1"], f"{c['num_a']} · A: TUSZ 2D", AMBER),
            (c["v2"], f"{c['num_b']} · B: 3D" + (" [QC]" if "QC:" in c["v2_note"] else ""), WARN if "QC:" in c["v2_note"] else TEAL),
            (c["v3"], f"{c['num_c']} · C: ARCANE OLEJ", GOLD_C),
            (c["v4"], f"{c['num_d']} · D: ANIME" + (" [QC:3DŁ]" if "QC:" in c["v4_note"] else ""), ERR if "QC:" in c["v4_note"] else SKY_D),
        ]
        for k, (fn, lbl, col) in enumerate(specs):
            px = px0 + k * (pw + 14)
            im.paste(cover_crop(CHAR_DIR / fn, pw, ph, ay=0.10), (px, y + 13))
            d.rectangle([px, y + 13, px + pw, y + 16], fill=col)
            d.rectangle([px, y + 13 + ph - 32, px + pw, y + 13 + ph], fill=(10, 12, 15))
            d.text((px + 10, y + 13 + ph - 24), lbl, font=font(F_MONO_B, 13), fill=col)

        y += row_h + gap_y

    fy = H - 48
    d.line([(mx, fy - 12), (W - mx, fy - 12)], fill=LINE, width=1)
    d.text((mx, fy), "WARSAW FIVE  ·  PEŁNE KARTY 1:1 (5 POSTACI × 4 STYLE: A / B / C / D)  ·  assets/media/characters/", font=font(F_MONO, 13), fill=INK_MUTE)
    rt = "PLANSZA 07 · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 13)), fy), rt, font=font(F_MONO_B, 13), fill=AMBER_DIM)
    return save_jpg(im, CHAR_DIR / "board-char-07-closeups-by-hero.jpg", quality=91)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--round1", action="store_true", help="Build only Round 1 boards (01–03)")
    ap.add_argument("--round2", action="store_true", help="Build only Round 2 + Mega + Team boards (04–07)")
    args = ap.parse_args()

    jobs = []
    if args.round1 or not args.round2:
        jobs.extend([build_board_01_all_10, build_board_02_before_after, build_board_03_pairs])
    if args.round2 or not args.round1:
        jobs.extend([build_board_04_round2_cd, build_board_05_mega_20, build_board_06_team_lineups, build_board_07_hero_4styles])

    for fn in jobs:
        p = fn()
        with Image.open(p) as im:
            print(f"wrote {p.relative_to(ROOT)} ({im.size[0]}x{im.size[1]}, {p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
