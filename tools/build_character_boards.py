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


# ---------------- LOCKED FINAL "TUSZ 3D" (INK-3D / 2.5D) BOARDS ----------------

INK3D_DIR = CHAR_DIR / "ink3d"
INK3D_LOCK = [
    {"id": "zosia", "code": "LOCK #01", "src": CHAR_DIR / "char-01-zosia-v02-cinema-3d.png", "tag": "WZORZEC MASTER (#06) · PASS", "height_cm": "164 cm"},
    {"id": "kuba",  "code": "LOCK #02", "src": INK3D_DIR / "ink3d-02-kuba-portrait.jpg",     "tag": "TUSZ 3D · PASS",             "height_cm": "176 cm"},
    {"id": "mila",  "code": "LOCK #03", "src": INK3D_DIR / "ink3d-03-mila-portrait.jpg",     "tag": "TUSZ 3D · PASS ★",           "height_cm": "166 cm"},
    {"id": "antek", "code": "LOCK #04", "src": INK3D_DIR / "ink3d-04-antek-portrait.jpg",    "tag": "TUSZ 3D · PASS ★",           "height_cm": "151 cm"},
    {"id": "nina",  "code": "LOCK #05", "src": INK3D_DIR / "ink3d-05-nina-portrait.jpg",     "tag": "TUSZ 3D · PASS ★",           "height_cm": "174 cm"},
]


def build_board_ink3d_01_main_five() -> Path:
    """FINAL LOCKED Main Five Master Board — Unified Tusz 3D (Ink-3D / 2.5D) + age-scaled ensemble lineup."""
    W, H = 3000, 2120
    im, d = init_canvas(W, H)
    mx = 60
    inner = W - mx * 2
    INK3D_DIR.mkdir(parents=True, exist_ok=True)

    # Header pill + title
    d.rounded_rectangle([mx, 38, mx + 290, 68], radius=5, fill=(56, 40, 16), outline=AMBER, width=1)
    d.text((mx + 14, 45), "FINAL LOCK · STYL TUSZ 3D", font=font(F_MONO_B, 14), fill=AMBER)
    d.text((mx + 308, 45), "WARSAW FIVE  ·  UJEDNOLICONA GŁÓWNA PIĄTKA  ·  5/5 PASS  ·  2026-12-06", font=font(F_MONO_B, 15), fill=INK_SOFT)
    d.text((mx, 78), "OSTATECZNA OBSADA — GŁÓWNA PIĄTKA (WARIANT „TUSZ 3D”)", font=font(F_SERIF_B, 44), fill=INK)
    d.text((mx, 136), "Zablokowany shader serii: aksamitny wolumen 3D + mikrofaktury tkanin + ciepła kontra bursztynowa + cienki, organiczny kontur espresso (wzorzec: Zosia #06).", font=font(F_SANS, 19), fill=INK_SOFT)
    d.line([(mx, 176), (W - mx, 176)], fill=AMBER_DIM, width=2)

    # Upper Row: 5 large individual final locked portrait cards
    cols, gap, pad, bar_h = 5, 22, 10, 92
    cw = (inner - gap * (cols - 1)) // cols
    iw = cw - pad * 2
    ih = round(iw * 1200 / 896)
    ch = pad + ih + pad + bar_h
    y1_lbl = 196
    d.text((mx, y1_lbl), "SEKCJA 1  ·  PORTRETY MASTER 3:4 (896×1200)  —  SPÓJNA GRUBOŚĆ KONTURU, ŚWIATŁO I SKÓRA 3D (5/5 PASS)", font=font(F_MONO_B, 15), fill=AMBER)
    y1 = y1_lbl + 28

    cast_by_id = {c["id"]: c for c in CAST}
    lock_by_id = {x["id"]: x for x in INK3D_LOCK}
    for i, c in enumerate(CAST):
        lk = lock_by_id[c["id"]]
        x = mx + i * (cw + gap)
        d.rounded_rectangle([x, y1, x + cw, y1 + ch], radius=10, fill=CARD, outline=AMBER_DIM, width=2 if c["id"] == "zosia" else 1)
        d.rectangle([x + 12, y1, x + cw - 12, y1 + 4], fill=AMBER)
        with Image.open(lk["src"]) as s:
            im.paste(s.convert("RGB").resize((iw, ih), Image.Resampling.LANCZOS), (x + pad, y1 + pad))
        pill_w = 104
        d.rounded_rectangle([x + pad + 10, y1 + pad + 10, x + pad + 10 + pill_w, y1 + pad + 38], radius=5, fill=(10, 12, 15), outline=AMBER, width=1)
        d.text((x + pad + 20, y1 + pad + 16), lk["code"], font=font(F_MONO_B, 14), fill=AMBER)
        by = y1 + pad + ih + pad
        d.text((x + 14, by + 10), c["name"], font=font(F_SANS_B, 18), fill=INK)
        d.text((x + 14, by + 35), f"{c['age']} · {lk['height_cm']} · {c['role_pl']} ({c['district'].split('/')[0].strip()})", font=font(F_SANS, 13), fill=INK_SOFT)
        d.text((x + 14, by + 60), lk["tag"], font=font(F_MONO_B, 12), fill=AMBER if c["id"] == "zosia" else TEAL)
        draw_swatches(d, x + cw - 14 - (4 * 16 + 3 * 5), by + 12, c["palette"])

    # Lower Row: Wide panoramic age-scaled ensemble poster stage
    y2_lbl = y1 + ch + 34
    d.text((mx, y2_lbl), "SEKCJA 2  ·  WSPÓLNA PLANSZA DRUŻYNOWA — REALNA SKALA WZROSTU (13–16 LAT)  ·  LOGO „WARSZAWA MAPA” STYL #02 RGBA", font=font(F_MONO_B, 15), fill=TEAL)
    y2 = y2_lbl + 28
    stage_card_h = H - y2 - 88
    d.rounded_rectangle([mx, y2, mx + inner, y2 + stage_card_h], radius=12, fill=CARD, outline=LINE, width=1)
    d.rectangle([mx + 14, y2, mx + inner - 14, y2 + 4], fill=TEAL)

    sp = 14
    sw = inner - sp * 2
    sh = stage_card_h - sp * 2
    stage = Image.new("RGB", (sw, sh), (16, 34, 40))
    sd = ImageDraw.Draw(stage)
    for yy in range(sh):
        t = yy / max(1, sh - 1)
        rr = int(14 + 20 * (1 - abs(t - 0.56) * 1.45))
        gg = int(38 + 20 * (1 - t * 0.55))
        bb = int(44 + 14 * (1 - t * 0.65))
        sd.line([(0, yy), (sw, yy)], fill=(max(8, rr), max(14, gg), max(18, bb)))

    # Floor horizon line + subtle studio height ruler (cm)
    base_bottom = sh - 62
    max_h = sh - 150
    for cm, pct in [(180, 1.00), (170, 0.944), (160, 0.889), (150, 0.833), (140, 0.778)]:
        ry = base_bottom - int(round(max_h * pct))
        sd.line([(56, ry), (sw - 24, ry)], fill=(38, 66, 72), width=1)
        sd.text((12, ry - 7), f"{cm}", font=font(F_MONO_B, 12), fill=(96, 134, 140))
    sd.line([(56, base_bottom), (sw - 24, base_bottom)], fill=AMBER_DIM, width=2)

    # Order: Kuba (16), Zosia (15), Mila (15), Antek (13), Nina (16)
    order_ids = ["kuba", "zosia", "mila", "antek", "nina"]
    left_margin = 74
    right_margin = 340  # Room on right for vertical studio logo & shader spec box!
    slot_gap = 16
    slot_w = (sw - left_margin - right_margin - slot_gap * 4) // 5
    for k, cid in enumerate(order_ids):
        c = cast_by_id[cid]
        lk = lock_by_id[cid]
        sx = left_margin + k * (slot_w + slot_gap)
        th = int(round(max_h * c["height_scale"]))
        sy = base_bottom - th
        tile = cover_crop(lk["src"], slot_w, th, ay=0.05)
        stage.paste(tile, (sx, sy))
        sd.rectangle([sx, sy, sx + slot_w - 1, sy + th - 1], outline=(58, 86, 92), width=1)
        sd.rectangle([sx, sy, sx + slot_w - 1, sy + 3], fill=AMBER if cid == "zosia" else TEAL)
        nm = f"{c['short'].upper()}  ·  {c['age'].split()[0]} LAT  ·  {lk['height_cm']}"
        tw_txt = sd.textlength(nm, font=font(F_MONO_B, 13))
        sd.text((sx + (slot_w - tw_txt) / 2, base_bottom + 14), nm, font=font(F_MONO_B, 13), fill=INK)
        rl = c["role_pl"].upper()
        tw_rl = sd.textlength(rl, font=font(F_MONO, 11))
        sd.text((sx + (slot_w - tw_rl) / 2, base_bottom + 34), rl, font=font(F_MONO, 11), fill=INK_SOFT)

    # Right sidebar inside panoramic banner: Approved WARSZAWA MAPA RGBA logo + Shader Lock specs
    sb_x = sw - right_margin + 28
    logo_path = LOGO_DIR / "logo-pl-02b-transparent.png"
    if logo_path.is_file():
        logo_rgba = Image.open(logo_path).convert("RGBA")
        lw = 276
        lh = round(lw * logo_rgba.height / logo_rgba.width)
        lr = logo_rgba.resize((lw, lh), Image.Resampling.LANCZOS)
        st_rgba = stage.convert("RGBA")
        st_rgba.alpha_composite(lr, (sb_x + (right_margin - 56 - lw) // 2, 24))
        stage = st_rgba.convert("RGB")
        sd = ImageDraw.Draw(stage)

    spec_y = 260
    sd.rounded_rectangle([sb_x, spec_y, sw - 26, base_bottom], radius=10, fill=(12, 22, 27), outline=(48, 74, 82), width=1)
    sd.rectangle([sb_x + 12, spec_y, sw - 38, spec_y + 3], fill=AMBER)
    sd.text((sb_x + 18, spec_y + 20), "SHADER LOCK: TUSZ 3D", font=font(F_MONO_B, 14), fill=AMBER)
    specs_txt = [
        "• Wolumen: miękkie 3D CGI",
        "• Skóra: subsurface + piegi",
        "• Tkaniny: dzianina / dżins / futro",
        "• Kontur: cienki espresso ink",
        "• Zero cross-hatchingu 2D",
        "• Światło: bursztyn / petrol-teal",
        "• Tło: matowy gradient #12272D",
        "• Status: 5/5 ZABLOKOWANE",
    ]
    sy_t = spec_y + 52
    for ln in specs_txt:
        sd.text((sb_x + 18, sy_t), ln, font=font(F_SANS, 14), fill=INK_SOFT)
        sy_t += 30

    sd.text((left_margin, 20), "LINIA WZROSTU OBSADY (CM)  ·  SEZON 01  ·  WARIANT OSTATECZNY", font=font(F_MONO_B, 14), fill=AMBER)
    im.paste(stage, (mx + sp, y2 + sp))

    fy = H - 52
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), "assets/media/characters/ink3d/  ·  Wzorzec dla kątów, mimiki, pełnych sylwetek i 8 postaci drugoplanowych", font=font(F_MONO, 14), fill=INK_MUTE)
    rt = "TUSZ 3D · PLANSZA 01 · FINAL LOCK · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 14)), fy), rt, font=font(F_MONO_B, 14), fill=AMBER)
    return save_jpg(im, INK3D_DIR / "board-ink3d-01-main-five-final.jpg", quality=91)


def build_board_ink3d_02_before_after_unify() -> Path:
    """5x3 unification proof: Round 1 Style A (2D ink) vs Style B (uneven 3D) vs FINAL LOCK Tusz 3D."""
    W, H = 2800, 2140
    im, d = init_canvas(W, H)
    mx = 58
    inner = W - mx * 2

    d.text((mx, 40), "WARSAW FIVE  ·  DOWÓD UJEDNOLICENIA STYLU  ·  STYL A (TUSZ 2D)  vs  STYL B (NIERÓWNE 3D)  vs  FINAL TUSZ 3D", font=font(F_MONO_B, 16), fill=AMBER)
    d.text((mx, 68), "PRZED I PO UJEDNOLICENIU — FINALNY „TUSZ 3D” (5×3)", font=font(F_SERIF_B, 40), fill=INK)
    d.text((mx, 120), "Górne rzędy to Runda 1 (płaski tusz 2D oraz nierówne 3D, gdzie Mila, Antek i Nina nie miały konturu). Dolny rząd łączy oba światy w jeden spójny styl serii.", font=font(F_SANS, 18), fill=INK_SOFT)
    d.line([(mx, 156), (W - mx, 156)], fill=LINE, width=2)

    cols, gap, pad, ih, bar_h = 5, 20, 8, 515, 44
    cw = (inner - gap * (cols - 1)) // cols
    iw = cw - pad * 2
    ch = pad + ih + pad + bar_h
    lock_by_id = {x["id"]: x for x in INK3D_LOCK}

    rows = [
        ("RZĄD 1 (BYŁO)  ·  RUNDA 1: STYL A — PŁASKI TUSZ 2D (v01-painterly-ink)", MUTED_BAR, "v1"),
        ("RZĄD 2 (BYŁO)  ·  RUNDA 1: STYL B — NIERÓWNE 3D (Mila/Antek/Nina bez konturu; Zosia #06 = inspiracja Tusz 3D)", TEAL, "v2"),
        ("RZĄD 3 (FINAL LOCK ★)  ·  UJEDNOLICONY „TUSZ 3D” — MIĘKKIE 3D + CIENKI KONTUR ESPRESSO (5/5 PASS)", AMBER, "ink3d"),
    ]
    y = 176
    for rtitle, rcol, key in rows:
        d.text((mx, y), rtitle, font=font(F_MONO_B, 14), fill=rcol)
        y += 24
        for i, c in enumerate(CAST):
            x = mx + i * (cw + gap)
            is_final = key == "ink3d"
            d.rounded_rectangle([x, y, x + cw, y + ch], radius=8, fill=CARD, outline=AMBER if is_final else LINE, width=2 if is_final else 1)
            d.rectangle([x + 10, y, x + cw - 10, y + (4 if is_final else 3)], fill=rcol)
            src = lock_by_id[c["id"]]["src"] if is_final else (CHAR_DIR / c[key])
            im.paste(cover_crop(src, iw, ih, ay=0.10), (x + pad, y + pad))
            by = y + pad + ih + pad
            tag = lock_by_id[c["id"]]["code"] if is_final else (c["num_a"] if key == "v1" else c["num_b"])
            d.text((x + 12, by + 11), f"{tag} · {c['name']}", font=font(F_SANS_B, 15), fill=INK)
            st = "LOCK ★" if is_final else ("2D" if key == "v1" else ("2.5D" if c["id"] == "zosia" else ("kontur" if c["id"] == "kuba" else "brak tuszu")))
            d.text((x + cw - 12 - d.textlength(st, font=font(F_MONO_B, 12)), by + 13), st, font=font(F_MONO_B, 12), fill=AMBER if is_final else INK_MUTE)
        y += ch + 26

    fy = H - 50
    d.line([(mx, fy - 12), (W - mx, fy - 12)], fill=LINE, width=1)
    d.text((mx, fy), "Antek #04 zregenerowany bez cross-hatchingu · Mila #03 i Nina #05 z pełnym subtelnym tuszem 3D · Kuba #02 spójny z Zosią #06", font=font(F_MONO, 13), fill=INK_MUTE)
    rt = "TUSZ 3D · PLANSZA 02 · PRZED / PO · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 13)), fy), rt, font=font(F_MONO_B, 13), fill=AMBER_DIM)
    return save_jpg(im, INK3D_DIR / "board-ink3d-02-before-after-unify.jpg", quality=91)


def build_board_ink3d_03_zosia_bible() -> Path:
    """Studio Production Bible #01: Zosia Wiśniewska — Full-Body, Multi-Angle Turnaround & Emotions (Tusz 3D)."""
    W, H = 3000, 2060
    im, d = init_canvas(W, H)
    mx = 58
    inner = W - mx * 2

    # Header
    d.rounded_rectangle([mx, 38, mx + 318, 68], radius=5, fill=(56, 40, 16), outline=AMBER, width=1)
    d.text((mx + 14, 45), "BIBLIA POSTACI #01 · TUSZ 3D", font=font(F_MONO_B, 14), fill=AMBER)
    d.text((mx + 336, 45), "WARSAW FIVE  ·  KARTA PRODUKCYJNA (KĄTY + PEŁNA SYLWETKA + MIMIKA)", font=font(F_MONO_B, 15), fill=INK_SOFT)
    d.text((mx, 78), "ZOSIA WIŚNIEWSKA — 15 LAT · ARTYSTKA / THE ARTIST", font=font(F_SERIF_B, 44), fill=INK)
    d.text((mx, 136), "Śródmieście / Powiśle · 164 cm · Złoty wzorzec stylu „Tusz 3D” (miękkie 3D + cienki kontur espresso + dzianina + plamki farby). Wszystkie ujęcia wygenerowane w jednym shaderze.", font=font(F_SANS, 18), fill=INK_SOFT)
    d.line([(mx, 174), (W - mx, 174)], fill=AMBER_DIM, width=2)

    # Left column: Full-Body + Dossier Card
    lx = mx
    lw = 740
    ly = 198
    d.text((lx, ly), "PEŁNA SYLWETKA · OD STÓP DO GŁÓW", font=font(F_MONO_B, 14), fill=AMBER)
    fb_y = ly + 24
    fb_pad = 10
    fb_iw = lw - fb_pad * 2
    fb_ih = round(fb_iw * 1200 / 896)  # 720 * 1.339 = 964
    fb_h = fb_pad * 2 + fb_ih + 42
    d.rounded_rectangle([lx, fb_y, lx + lw, fb_y + fb_h], radius=10, fill=CARD, outline=AMBER_DIM, width=1)
    d.rectangle([lx + 12, fb_y, lx + lw - 12, fb_y + 4], fill=AMBER)
    with Image.open(INK3D_DIR / "ink3d-01-zosia-view-fullbody.jpg") as s:
        im.paste(s.convert("RGB").resize((fb_iw, fb_ih), Image.Resampling.LANCZOS), (lx + fb_pad, fb_y + fb_pad))
    d.rounded_rectangle([lx + fb_pad + 10, fb_y + fb_pad + 10, lx + fb_pad + 146, fb_y + fb_pad + 38], radius=5, fill=(10, 12, 15), outline=AMBER, width=1)
    d.text((lx + fb_pad + 20, fb_y + fb_pad + 16), "FULL BODY ★", font=font(F_MONO_B, 14), fill=AMBER)
    d.text((lx + 16, fb_y + fb_pad + fb_ih + 14), "Pełny kostium: podwinięte dżinsy z farbą + skórzane trapery", font=font(F_MONO, 13), fill=INK_SOFT)

    # Bio / Lock Dossier card below full body
    bio_y = fb_y + fb_h + 20
    bio_h = H - bio_y - 78
    d.rounded_rectangle([lx, bio_y, lx + lw, bio_y + bio_h], radius=10, fill=CARD, outline=LINE, width=1)
    d.rectangle([lx, bio_y + 14, lx + 5, bio_y + bio_h - 14], fill=TEAL)
    bx, by = lx + 24, bio_y + 20
    d.text((bx, by), "CECHY STAŁE (COSTUME & PROP LOCK)", font=font(F_MONO_B, 14), fill=TEAL)
    bullets = [
        "• Gruba dziana musztardowa czapka z wywinięciem (3D knit)",
        "• Żółty ołówek wsunięty za prawe ucho + mały srebrny kolczyk",
        "• Rude loki do łopatek · piegi · plamki turkusowej i czerwonej farby",
        "• Srebrny naszyjnik półksiężyc · koszulka w granatowo-kremowe paski",
        "• Katana dżinsowa: przypinka paleta, okrągła kremowa, gwiazdka",
        "• Brązowa torba płócienna na skos · szkicownik na spirali (kraft)",
        "• Podwinięte ciemne dżinsy z farbą · brązowe wiązane botki",
    ]
    ty = by + 32
    for b in bullets:
        d.text((bx, ty), b, font=font(F_SANS, 16), fill=INK_SOFT)
        ty += 31

    d.line([(bx, ty + 12), (lx + lw - 24, ty + 12)], fill=LINE, width=1)
    d.text((bx, ty + 28), "PALETA KOLORÓW (HEX LOCK):", font=font(F_MONO_B, 13), fill=INK_MUTE)
    pal = [("#E9A03C", "Musztarda"), ("#C4552F", "Miedź / włosy"), ("#2E6E6A", "Dżins / teal"), ("#F2E3C6", "Krem / paski")]
    sw_w = (lw - 48 - 3 * 12) // 4
    for k, (hx, nm) in enumerate(pal):
        sx = bx + k * (sw_w + 12)
        sy = ty + 54
        d.rounded_rectangle([sx, sy, sx + sw_w, sy + 42], radius=5, fill=hex_to_rgb(hx), outline=(72, 84, 98), width=1)
        d.text((sx + 4, sy + 50), hx, font=font(F_MONO_B, 13), fill=INK)
        d.text((sx + 4, sy + 70), nm, font=font(F_SANS, 12), fill=INK_MUTE)

    # Bottom status line
    d.text((bx, bio_y + bio_h - 38), "ROLA W SERII: Jedyna osoba, która widzi i szkicuje pełną mapę Warszawy.", font=font(F_SANS_B, 14), fill=AMBER)

    # Right column: Upper Multi-Angle Rotation Strip (3 big views) + Lower Emotions Strip (3 big close-ups + Queue Card)
    rx = lx + lw + 28
    rw = W - mx - rx

    # Upper strip: 3 rotation views
    d.text((rx, ly), "UJĘCIA Z RÓŻNYCH STRON — OBROTÓWKA MODELOWA (PRZÓD 3/4  ·  PROFIL 90°  ·  TYŁ 3/4)", font=font(F_MONO_B, 14), fill=AMBER)
    v_gap = 20
    v_cw = (rw - v_gap * 2) // 3
    v_pad = 9
    v_iw = v_cw - v_pad * 2
    v_ih = round(v_iw * 1200 / 896)  # ~680 * 1.339 = 911
    v_ch = v_pad * 2 + v_ih + 48
    vy = ly + 24

    views = [
        (CHAR_DIR / "char-01-zosia-v02-cinema-3d.png", "PRZÓD 3/4 · MASTER (#06)", "Złoty wzorzec twarzy i stroju", AMBER),
        (INK3D_DIR / "ink3d-01-zosia-view-profile.jpg", "PROFIL 90° · PRAWY ★", "Nos, piegi, ołówek, profil czapki", TEAL),
        (INK3D_DIR / "ink3d-01-zosia-view-back3q.jpg", "TYŁ 3/4 · REWERS ★", "Tył czapki, loki, szwy katany, torba", TEAL),
    ]
    for i, (src, lbl, sub, col) in enumerate(views):
        vx = rx + i * (v_cw + v_gap)
        d.rounded_rectangle([vx, vy, vx + v_cw, vy + v_ch], radius=10, fill=CARD, outline=LINE, width=1)
        d.rectangle([vx + 12, vy, vx + v_cw - 12, vy + 4], fill=col)
        with Image.open(src) as s:
            im.paste(s.convert("RGB").resize((v_iw, v_ih), Image.Resampling.LANCZOS), (vx + v_pad, vy + v_pad))
        d.rounded_rectangle([vx + v_pad + 10, vy + v_pad + 10, vx + v_pad + 275, vy + v_pad + 38], radius=5, fill=(10, 12, 15), outline=col, width=1)
        d.text((vx + v_pad + 20, vy + v_pad + 16), lbl, font=font(F_MONO_B, 13), fill=col)
        d.text((vx + 14, vy + v_pad + v_ih + 16), sub, font=font(F_SANS, 14), fill=INK_SOFT)

    # Lower strip: Mimika i emocje (3 lush tight head close-ups + Next-Batch Queue Card)
    ey_lbl = vy + v_ch + 28
    d.text((rx, ey_lbl), "MIMIKA I EMOCJE — ZBLIŻENIA TWARZY W STYLU „TUSZ 3D”  (KOLEJNE EMOCJE W TURZE #2)", font=font(F_MONO_B, 14), fill=GOLD_C)
    ey = ey_lbl + 24
    eh_total = H - ey - 78
    e_gap = 18
    e_cw = (rw - e_gap * 3) // 4
    e_pad = 9
    e_iw = e_cw - e_pad * 2
    e_ih = eh_total - e_pad * 2 - 58

    def tight_face(path: Path, box_norm: tuple[float, float, float, float]) -> Image.Image:
        with Image.open(path) as raw:
            r = raw.convert("RGB")
            sw, sh = r.size
            x0, y0, x1, y1 = [int(round(v)) for v in (box_norm[0]*sw, box_norm[1]*sh, box_norm[2]*sw, box_norm[3]*sh)]
            crop = r.crop((x0, y0, x1, y1))
            cw2, ch2 = crop.size
            sc = max(e_iw / cw2, e_ih / ch2)
            nw, nh = int(round(cw2 * sc)), int(round(ch2 * sc))
            crop = crop.resize((nw, nh), Image.Resampling.LANCZOS)
            lx2 = (nw - e_iw) // 2
            ty2 = (nh - e_ih) // 2
            return crop.crop((lx2, ty2, lx2 + e_iw, ty2 + e_ih))

    exprs = [
        (CHAR_DIR / "char-01-zosia-v02-cinema-3d.png", (0.14, 0.04, 0.86, 0.62), "01 · NEUTRALNA", "Ciepły, uważny półuśmiech", AMBER),
        (INK3D_DIR / "ink3d-01-zosia-expr-laugh.jpg",  (0.02, 0.00, 0.98, 0.92), "02 · RADOŚĆ / ŚMIECH ★", "Nowy render — szczery śmiech", GOLD_C),
        (INK3D_DIR / "ink3d-01-zosia-view-profile.jpg", (0.12, 0.04, 0.88, 0.60), "03 · ZAMYŚLENIE", "Spokojny profil 90°", TEAL),
    ]
    for i, (src, bn, lbl, sub, col) in enumerate(exprs):
        ex = rx + i * (e_cw + e_gap)
        d.rounded_rectangle([ex, ey, ex + e_cw, ey + eh_total], radius=10, fill=CARD, outline=GOLD_C if i == 1 else LINE, width=2 if i == 1 else 1)
        d.rectangle([ex + 12, ey, ex + e_cw - 12, ey + 4], fill=col)
        im.paste(tight_face(src, bn), (ex + e_pad, ey + e_pad))
        d.text((ex + 14, ey + e_pad + e_ih + 12), lbl, font=font(F_MONO_B, 14), fill=col)
        d.text((ex + 14, ey + e_pad + e_ih + 34), sub, font=font(F_SANS, 13), fill=INK_SOFT)

    # 4th card: Studio Queue Roadmap for next batch
    qx = rx + 3 * (e_cw + e_gap)
    d.rounded_rectangle([qx, ey, qx + e_cw, ey + eh_total], radius=10, fill=(14, 18, 24), outline=(54, 68, 82), width=2)
    d.rectangle([qx + 12, ey, qx + e_cw - 12, ey + 4], fill=INK_MUTE)
    d.text((qx + 22, ey + 34), "KOLEJNA PACZKA", font=font(F_MONO_B, 14), fill=AMBER)
    d.text((qx + 22, ey + 60), "Tusz 3D — w kolejce", font=font(F_SERIF_B, 26), fill=INK)
    d.line([(qx + 22, ey + 102), (qx + e_cw - 22, ey + 102)], fill=LINE, width=1)
    q_items = [
        ("ZOSIA — EMOCJE CD.", "Determinacja · Zaskoczenie\n(blask mapy) · Niepokój\n· Złość / skupienie"),
        ("RESZTA PIĄTKI", "Kuba · Mila · Antek · Nina\n— pełne obrotówki (profil,\ntył, full body) + mimika"),
        ("DRUGOPLANOWI (8 OS.)", "Jadwiga (78) · Halina (54)\nWiktor (17) · Radosław (41)\nMarek (41) · Irena (51)\nTomasz (45) · Wanda (58)"),
    ]
    qy = ey + 126
    for hd, body in q_items:
        d.text((qx + 22, qy), f"▸ {hd}", font=font(F_MONO_B, 13), fill=TEAL)
        qy += 24
        for ln in body.splitlines():
            d.text((qx + 34, qy), ln, font=font(F_SANS, 14), fill=INK_SOFT)
            qy += 22
        qy += 20

    d.rounded_rectangle([qx + 22, ey + eh_total - 86, qx + e_cw - 22, ey + eh_total - 24], radius=6, fill=(24, 32, 40), outline=AMBER_DIM, width=1)
    d.text((qx + 34, ey + eh_total - 72), "Slot #10 (Determinacja)", font=font(F_MONO_B, 12), fill=AMBER)
    d.text((qx + 34, ey + eh_total - 50), "wstrzymany przez filtr —", font=font(F_SANS, 12), fill=INK_SOFT)
    d.text((qx + 34, ey + eh_total - 34), "wraca jako slot #1 next!", font=font(F_SANS, 12), fill=INK_SOFT)

    fy = H - 48
    d.line([(mx, fy - 12), (W - mx, fy - 12)], fill=LINE, width=1)
    d.text((mx, fy), "WARSAW FIVE  ·  BIBLIA PRODUKCYJNA #01: ZOSIA WIŚNIEWSKA (15)  ·  STYL ZABLOKOWANY: TUSZ 3D  ·  assets/media/characters/ink3d/", font=font(F_MONO, 13), fill=INK_MUTE)
    rt = "TUSZ 3D · PLANSZA 03 · ZOSIA BIBLE · 2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 13)), fy), rt, font=font(F_MONO_B, 13), fill=AMBER)
    return save_jpg(im, INK3D_DIR / "board-ink3d-03-zosia-production-bible.jpg", quality=91)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--round1", action="store_true", help="Build only Round 1 boards (01–03)")
    ap.add_argument("--round2", action="store_true", help="Build only Round 2 + Mega + Team boards (04–07)")
    ap.add_argument("--ink3d", action="store_true", help="Build only locked final Tusz 3D boards (ink3d/board-ink3d-01..03)")
    args = ap.parse_args()

    any_flag = args.round1 or args.round2 or args.ink3d
    jobs = []
    if args.round1 or not any_flag:
        jobs.extend([build_board_01_all_10, build_board_02_before_after, build_board_03_pairs])
    if args.round2 or not any_flag:
        jobs.extend([build_board_04_round2_cd, build_board_05_mega_20, build_board_06_team_lineups, build_board_07_hero_4styles])
    if args.ink3d or not any_flag:
        jobs.extend([build_board_ink3d_01_main_five, build_board_ink3d_02_before_after_unify, build_board_ink3d_03_zosia_bible])

    for fn in jobs:
        p = fn()
        with Image.open(p) as im:
            print(f"wrote {p.relative_to(ROOT)} ({im.size[0]}x{im.size[1]}, {p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
