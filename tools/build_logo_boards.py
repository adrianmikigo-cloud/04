#!/usr/bin/env python3
"""Compose high-resolution presentation boards (plansze) from standalone logo PNGs
in assets/media/logos/. Matches the dark archival Warsaw Five visual identity.

Usage:
    python3 tools/build_logo_boards.py          # build all 8 boards (Round 1 + Round 2 + Mega 20)
    python3 tools/build_logo_boards.py --round2 # build only Round 2 + Mega 20 boards (board-05..08)
"""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LOGO_DIR = ROOT / "assets" / "media" / "logos"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
F_SERIF_B = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
F_SANS_B = str(FONT_DIR / "DejaVuSans-Bold.ttf")
F_SANS = str(FONT_DIR / "DejaVuSans.ttf")
F_MONO_B = str(FONT_DIR / "DejaVuSansMono-Bold.ttf")
F_MONO = str(FONT_DIR / "DejaVuSansMono.ttf")

# Exact Warsaw Five design tokens
BG = (10, 12, 15)
CARD_BG = (18, 22, 28)
LINE = (38, 46, 56)
LINE_SOFT = (24, 30, 38)
AMBER = (229, 163, 64)
AMBER_DIM = (165, 118, 48)
TEAL = (78, 157, 149)
TEAL_DIM = (48, 102, 97)
CRIMSON = (176, 48, 44)
INK = (240, 234, 220)
INK_SOFT = (180, 178, 172)
INK_MUTE = (122, 130, 140)

PALETTE_SWATCHES = [
    ("#0D565B", (13, 86, 91)),
    ("#4E9D95", (78, 157, 149)),
    ("#E5A340", (229, 163, 64)),
    ("#C5A24A", (197, 162, 74)),
    ("#9E3F1D", (158, 63, 29)),
    ("#A82026", (168, 32, 38)),
    ("#EFE5CC", (239, 229, 204)),
]

STYLES_R1 = [
    {
        "num": "01",
        "en_num": "01",
        "pl_num": "06",
        "en_file": "logo-en-01-brass-skyline.png",
        "pl_file": "logo-pl-01-brass-skyline.png",
        "name_pl": "Architektoniczny mosiądz i PKiN",
        "name_en": "Architectural Brass & Skyline",
        "short_pl": "Mosiądz 3D · Iglica PKiN",
        "desc_pl": "Kinowe liternictwo 3D ze szczotkowanego mosiądzu, złoty rim light, petrol-teal i grawerowana siatka ulic.",
        "desc_en": "Cinematic beveled brushed brass, golden-hour rim light, petrol-teal shadow & faint street grid.",
        "use_pl": "Czołówka · Zwiastun · Key Art",
        "use_en": "Main Title · Trailer · Key Art",
        "tag_color": AMBER,
    },
    {
        "num": "02",
        "en_num": "02",
        "pl_num": "07",
        "en_file": "logo-en-02-cartography-ink.png",
        "pl_file": "logo-pl-02-cartography-ink.png",
        "name_pl": "Kartografia archiwalna i czerwony tusz",
        "name_en": "Archival Cartography & Red Ink",
        "short_pl": "Plan miasta · Róża wiatrów",
        "desc_pl": "Szeryf jak z dawnego planu Warszawy, mosiężna róża wiatrów i przerywana trasa „wymazanej ulicy” w tuszu.",
        "desc_en": "Engraved cream serif, brass compass rose, and a crimson red-ink dashed erased-street route.",
        "use_pl": "Plansze odcinków · Pitch Deck",
        "use_en": "Episode Cards · Pitch Deck",
        "tag_color": CRIMSON,
    },
    {
        "num": "03",
        "en_num": "03",
        "pl_num": "08",
        "en_file": "logo-en-03-warsaw-neon.png",
        "pl_file": "logo-pl-03-warsaw-neon.png",
        "name_pl": "Warszawski neon o zmierzchu",
        "name_en": "Warsaw Vintage Neon Dusk",
        "short_pl": "Neon PRL · Zakole Wisły",
        "desc_pl": "Modernistyczny neon lat 60./70. na wilgotnym betonie o zmierzchu, bursztynowo-koralowe rurki i linia Wisły.",
        "desc_en": "1960s/70s Warsaw modernist glass neon tubes over moody damp concrete, plus glowing Vistula pin.",
        "use_pl": "Teaser · Social · Outro",
        "use_en": "Teaser · Social · End Card",
        "tag_color": TEAL,
    },
    {
        "num": "04",
        "en_num": "04",
        "pl_num": "09",
        "en_file": "logo-en-04-polish-poster.png",
        "pl_file": "logo-pl-04-polish-poster.png",
        "name_pl": "Polska szkoła plakatu",
        "name_en": "Polish School of Posters",
        "short_pl": "Składana mapa · Most · Gwasz",
        "desc_pl": "Oszczędny, mocny znak z fakturą gwaszu: harmonijkowa mapa w kolorach serii, most Świętokrzyski i igła kompasu.",
        "desc_en": "Bold modernist gouache emblem: folded accordion map ribbon, Świętokrzyski bridge cables & needle.",
        "use_pl": "Plakat · Ikona · Merch · Druk",
        "use_en": "Poster · App Icon · Print",
        "tag_color": (212, 114, 62),
    },
    {
        "num": "05",
        "en_num": "05",
        "pl_num": "10",
        "en_file": "logo-en-05-compass-emblem.png",
        "pl_file": "logo-pl-05-compass-emblem.png",
        "name_pl": "Złoty medalion i zwój mapy 3D",
        "name_en": "Brass Compass & Map Scroll 3D",
        "short_pl": "Pieczęć 3D · Tuba Antka",
        "desc_pl": "Przygodowy emblemat 3D z kutego mosiądzu, szytej skóry i rozłożonego zwoju z żarzącymi się liniami ulic.",
        "desc_en": "Tactile 3D adventure medallion in hammered brass, stitched leather & illuminated parchment map scroll.",
        "use_pl": "Miniatura VOD · Gra · Okładka",
        "use_en": "Streaming Tile · Cover · Badge",
        "tag_color": (197, 162, 74),
    },
]

STYLES_R2 = [
    {
        "num": "06",
        "en_num": "11",
        "pl_num": "16",
        "en_file": "logo-en-06-enamel-street-sign.png",
        "pl_file": "logo-pl-06-enamel-street-sign.png",
        "name_pl": "Emaliowana tablica uliczna / tramwaj",
        "name_en": "Warsaw Enamel Street Plaque",
        "short_pl": "Emalia · Barwy tramwaju",
        "desc_pl": "Wypukła emaliowana tablica w stylu warszawskim z nitami, lekką patyną i żółto-czerwonym pasem tramwajowym.",
        "desc_en": "Convex glossy porcelain-enamel street plaque with brass rivets, patina & Warsaw tram stripe.",
        "use_pl": "Czołówka · Merch · Szyld",
        "use_en": "Title Badge · Merch · Sign",
        "tag_color": CRIMSON,
    },
    {
        "num": "07",
        "en_num": "12",
        "pl_num": "17",
        "en_file": "logo-en-07-papercut-relief.png",
        "pl_file": "logo-pl-07-papercut-relief.png",
        "name_pl": "Warstwowa wycinanka 3D / Relief",
        "name_en": "Layered Paper-Cut Relief Map",
        "short_pl": "Diorama · Podświetlane warstwy",
        "desc_pl": "Teatr cieni z grubego papieru: warstwice terenu, podświetlony bursztynowo kanion i wycięta panorama Warszawy.",
        "desc_en": "Backlit stacked archival paper contours, recessed glowing canyon & delicate skyline cutout.",
        "use_pl": "Festiwale · Artbook · Key Art",
        "use_en": "Festival · Artbook · Key Art",
        "tag_color": (212, 114, 62),
    },
    {
        "num": "08",
        "en_num": "13",
        "pl_num": "18",
        "en_file": "logo-en-08-sketchbook-ink.png",
        "pl_file": "logo-pl-08-sketchbook-ink.png",
        "name_pl": "Szkicownik Zosi — tusz i akwarela",
        "name_en": "Zosia's Sketchbook & Watercolor",
        "short_pl": "Piórko · Akwarela · Kredka",
        "desc_pl": "Ręczne liternictwo pędzlem na plamie akwareli (ochra i petrol-teal), szkice kamienic piórkiem i czerwona kreska.",
        "desc_en": "Hand-inked brush lettering over amber-and-teal watercolor bloom, rooftop pen sketches & red underline.",
        "use_pl": "Zwiastun · Artbook · Intro",
        "use_en": "Trailer · Artbook · Intro",
        "tag_color": AMBER,
    },
    {
        "num": "09",
        "en_num": "14",
        "pl_num": "19",
        "en_file": "logo-en-09-transit-nodes.png",
        "pl_file": "logo-pl-09-transit-nodes.png",
        "name_pl": "Schemat metra i brakująca stacja",
        "name_en": "Transit Map & Missing Station",
        "short_pl": "Linie 45° · Świecące węzły",
        "desc_pl": "Minimalistyczne linie metra/tramwaju ze świecącymi węzłami i jednym przerywanym, „wymazanym” przystankiem.",
        "desc_en": "Sleek geometric transit lines with glowing interchange nodes & one hollow dashed missing station.",
        "use_pl": "VOD · WWW · UI · Motion",
        "use_en": "Streaming · Web · Motion",
        "tag_color": TEAL,
    },
    {
        "num": "10",
        "en_num": "15",
        "pl_num": "20",
        "en_file": "logo-en-10-archive-stamp.png",
        "pl_file": "logo-pl-10-archive-stamp.png",
        "name_pl": "Jasna teczka archiwalna i lak",
        "name_en": "Light Archive Stamp & Wax Seal",
        "short_pl": "Wersja jasna · Pieczęć PKiN",
        "desc_pl": "Wariant na jasny papier pergaminowy: stempel drukarski z 1970 r. i karmazynowa pieczęć lakowa z iglicą PKiN.",
        "desc_en": "Light cream-parchment edition: distressed letterpress stamp & crimson wax seal with Palace spire.",
        "use_pl": "Druk · Pitch Bible · Jasne tło",
        "use_en": "Print · Pitch Bible · Light BG",
        "tag_color": (218, 204, 174),
    },
]


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def new_canvas(w: int, h: int) -> Image.Image:
    im = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(im)
    step = 80
    for x in range(step, w, step):
        draw.line([(x, 0), (x, h)], fill=(15, 19, 24), width=1)
    for y in range(step, h, step):
        draw.line([(0, y), (w, y)], fill=(15, 19, 24), width=1)
    m = 22
    draw.rectangle([m, m, w - m, h - m], outline=(32, 39, 48), width=1)
    t = 20
    for cx, cy, dx, dy in [
        (m, m, 1, 1),
        (w - m, m, -1, 1),
        (m, h - m, 1, -1),
        (w - m, h - m, -1, -1),
    ]:
        draw.line([(cx, cy), (cx + dx * t, cy)], fill=AMBER_DIM, width=2)
        draw.line([(cx, cy), (cx, cy + dy * t)], fill=AMBER_DIM, width=2)
    return im


def draw_swatches(draw: ImageDraw.ImageDraw, right_x: int, top_y: int, label: str = "PALETTE LOCK") -> None:
    sw_w, sw_h, gap = 28, 18, 6
    total_w = len(PALETTE_SWATCHES) * sw_w + (len(PALETTE_SWATCHES) - 1) * gap
    x0 = right_x - total_w
    draw.text((x0, top_y), label, font=font(F_MONO, 13), fill=INK_MUTE)
    sy = top_y + 20
    for i, (_hex, rgb) in enumerate(PALETTE_SWATCHES):
        sx = x0 + i * (sw_w + gap)
        draw.rounded_rectangle([sx, sy, sx + sw_w, sy + sw_h], radius=3, fill=rgb, outline=(65, 74, 86), width=1)


def draw_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fg: tuple[int, int, int],
    bg: tuple[int, int, int],
    border: tuple[int, int, int],
    pad_x: int = 10,
    pad_y: int = 4,
) -> int:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    rw, rh = tw + pad_x * 2, th + pad_y * 2 + 2
    draw.rounded_rectangle([x, y, x + rw, y + rh], radius=rh // 2, fill=bg, outline=border, width=1)
    draw.text((x + pad_x, y + pad_y - bbox[1]), text, font=fnt, fill=fg)
    return rw


def paste_fit(canvas: Image.Image, src_path: Path, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    with Image.open(src_path) as raw:
        canvas.paste(raw.convert("RGB").resize((bw, bh), Image.Resampling.LANCZOS), (x0, y0))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=fnt) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_vertical_badge(im: Image.Image, d: ImageDraw.ImageDraw, mx: int, left_w: int, y_top: int, card_h: int, code: str, title: str, color: tuple[int, int, int]) -> None:
    rx0, rx1 = mx, mx + left_w
    d.rounded_rectangle([rx0, y_top, rx1, y_top + card_h], radius=8, fill=CARD_BG, outline=LINE, width=1)
    d.rectangle([rx0, y_top + 16, rx0 + 4, y_top + card_h - 16], fill=color)
    txt_im = Image.new("RGBA", (card_h, left_w), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt_im)
    lbl = f"{code}  ·  {title}"
    f_v = font(F_MONO_B, 16)
    bb = td.textbbox((0, 0), lbl, font=f_v)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    td.text(((card_h - tw) // 2, (left_w - th) // 2 - bb[1]), lbl, font=f_v, fill=color)
    rot = txt_im.rotate(90, expand=True)
    im.paste(rot, (rx0, y_top), rot)


def draw_5x2_block(im: Image.Image, d: ImageDraw.ImageDraw, styles: list[dict], y_start: int, mx: int = 64, compact: bool = False) -> int:
    """Draw a 5-column × 2-row (EN top, PL bottom) comparison block. Returns bottom y."""
    W = im.size[0]
    inner_w = W - mx * 2
    cols = 5
    gap_x = 24 if compact else 26
    left_label_w = 50 if compact else 54
    grid_x = mx + left_label_w + 18
    grid_w = inner_w - left_label_w - 18
    col_w = (grid_w - gap_x * (cols - 1)) // cols
    pad = 9 if compact else 10
    img_w = col_w - pad * 2
    img_h = round(img_w * 768 / 1376)

    # Style headers
    hdr_y = y_start
    for i, st in enumerate(styles):
        cx = grid_x + i * (col_w + gap_x)
        d.rectangle([cx, hdr_y, cx + col_w, hdr_y + 4], fill=st["tag_color"])
        d.text((cx, hdr_y + 12), f"STYL {st['num']}", font=font(F_MONO_B, 15 if compact else 16), fill=st["tag_color"])
        d.text((cx + 84, hdr_y + 13), st["short_pl"].upper(), font=font(F_MONO, 13 if compact else 14), fill=INK_MUTE)
        d.text((cx, hdr_y + 34), st["name_pl"], font=font(F_SANS_B, 17 if compact else 18), fill=INK)
        if not compact:
            d.text((cx, hdr_y + 60), st["name_en"], font=font(F_SANS, 14), fill=INK_MUTE)

    card_bar_h = 46 if compact else 56
    card_h = pad + img_h + pad + card_bar_h

    # Row 1: EN WARSAW MAP
    y_en = hdr_y + (68 if compact else 104)
    draw_vertical_badge(im, d, mx, left_label_w, y_en, card_h, "EN", "WARSAW MAP", AMBER)
    for i, st in enumerate(styles):
        cx = grid_x + i * (col_w + gap_x)
        d.rounded_rectangle([cx, y_en, cx + col_w, y_en + card_h], radius=10, fill=CARD_BG, outline=LINE, width=1)
        ix0, iy0 = cx + pad, y_en + pad
        paste_fit(im, LOGO_DIR / st["en_file"], (ix0, iy0, ix0 + img_w, iy0 + img_h))
        d.rectangle([ix0, iy0, ix0 + img_w, iy0 + img_h], outline=(42, 50, 62), width=1)
        by = iy0 + img_h + pad
        d.line([(cx + 1, by), (cx + col_w - 1, by)], fill=LINE_SOFT, width=1)
        pw = draw_pill(d, cx + 12, by + (9 if compact else 13), f"#{st['en_num']} EN", font(F_MONO_B, 13 if compact else 14), AMBER, (44, 34, 18), (112, 82, 34))
        d.text((cx + 12 + pw + 9, by + (13 if compact else 17)), "WARSAW MAP", font=font(F_SANS_B, 14 if compact else 15), fill=INK)
        fu = font(F_MONO, 11)
        d.text((cx + col_w - 12 - d.textlength(st["use_en"], font=fu), by + (15 if compact else 20)), st["use_en"], font=fu, fill=INK_MUTE)

    # Row 2: PL WARSZAWA MAPA
    y_pl = y_en + card_h + (18 if compact else 28)
    draw_vertical_badge(im, d, mx, left_label_w, y_pl, card_h, "PL", "WARSZAWA MAPA", TEAL)
    for i, st in enumerate(styles):
        cx = grid_x + i * (col_w + gap_x)
        d.rounded_rectangle([cx, y_pl, cx + col_w, y_pl + card_h], radius=10, fill=CARD_BG, outline=LINE, width=1)
        ix0, iy0 = cx + pad, y_pl + pad
        paste_fit(im, LOGO_DIR / st["pl_file"], (ix0, iy0, ix0 + img_w, iy0 + img_h))
        d.rectangle([ix0, iy0, ix0 + img_w, iy0 + img_h], outline=(42, 50, 62), width=1)
        by = iy0 + img_h + pad
        d.line([(cx + 1, by), (cx + col_w - 1, by)], fill=LINE_SOFT, width=1)
        pw = draw_pill(d, cx + 12, by + (9 if compact else 13), f"#{st['pl_num']} PL", font(F_MONO_B, 13 if compact else 14), TEAL, (18, 38, 37), (48, 102, 97))
        d.text((cx + 12 + pw + 9, by + (13 if compact else 17)), "WARSZAWA MAPA", font=font(F_SANS_B, 14 if compact else 15), fill=INK)
        fu = font(F_MONO, 11)
        d.text((cx + col_w - 12 - d.textlength(st["use_pl"], font=fu), by + (15 if compact else 20)), st["use_pl"], font=fu, fill=INK_MUTE)

    bottom = y_pl + card_h
    if not compact:
        note_y = bottom + 24
        f_note = font(F_SANS, 14)
        for i, st in enumerate(styles):
            cx = grid_x + i * (col_w + gap_x)
            d.rectangle([cx, note_y + 4, cx + 3, note_y + 52], fill=st["tag_color"])
            for li, line in enumerate(wrap_text(d, st["desc_pl"], f_note, col_w - 18)[:3]):
                d.text((cx + 12, note_y + li * 20), line, font=f_note, fill=INK_SOFT)
        bottom = note_y + 66
    return bottom


def build_master_10(styles: list[dict], out_name: str, eyebrow: str, title: str, sub: str, footer_left: str, footer_right: str) -> Path:
    W, H = 3200, 1420
    im = new_canvas(W, H)
    d = ImageDraw.Draw(im)
    mx = 64

    d.text((mx, 54), eyebrow, font=font(F_MONO_B, 17), fill=AMBER)
    d.text((mx, 84), title, font=font(F_SERIF_B, 46), fill=INK)
    d.text((mx, 146), sub, font=font(F_SANS, 20), fill=INK_SOFT)
    draw_swatches(d, W - mx, 88, "SERIA · PALETTE LOCK")
    d.line([(mx, 190), (W - mx, 190)], fill=LINE, width=2)

    draw_5x2_block(im, d, styles, y_start=214, mx=mx, compact=False)

    fy = H - 72
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), footer_left, font=font(F_MONO, 14), fill=INK_MUTE)
    d.text((W - mx - d.textlength(footer_right, font=font(F_MONO_B, 14)), fy), footer_right, font=font(F_MONO_B, 14), fill=AMBER_DIM)

    out = LOGO_DIR / out_name
    im.save(out, format="PNG", optimize=True)
    return out


def build_lang_board(styles: list[dict], lang: str, out_name: str, eyebrow: str, title: str, sub: str, footer_left: str, footer_right: str) -> Path:
    is_pl = lang == "pl"
    W, H = 2560, 1620
    im = new_canvas(W, H)
    d = ImageDraw.Draw(im)
    mx = 68
    inner_w = W - mx * 2
    accent = TEAL if is_pl else AMBER
    accent_bg = (18, 38, 37) if is_pl else (44, 34, 18)
    accent_bd = TEAL_DIM if is_pl else AMBER_DIM

    d.text((mx, 54), eyebrow, font=font(F_MONO_B, 17), fill=accent)
    d.text((mx, 84), title, font=font(F_SERIF_B, 52), fill=INK)
    d.text((mx, 152), sub, font=font(F_SANS, 19), fill=INK_SOFT)
    draw_swatches(d, W - mx, 88, "PALETTE LOCK")
    d.line([(mx, 198), (W - mx, 198)], fill=LINE, width=2)

    def draw_card(x: int, y: int, cw: int, st: dict, featured: bool) -> int:
        pad = 12 if featured else 10
        iw = cw - pad * 2
        ih = round(iw * 768 / 1376)
        bar_h = 92 if featured else 88
        ch = pad + ih + pad + bar_h
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=12, fill=CARD_BG, outline=LINE, width=1)
        d.rectangle([x + 14, y, x + cw - 14, y + 3], fill=st["tag_color"])
        fname = st["pl_file"] if is_pl else st["en_file"]
        paste_fit(im, LOGO_DIR / fname, (x + pad, y + pad, x + pad + iw, y + pad + ih))
        d.rectangle([x + pad, y + pad, x + pad + iw, y + pad + ih], outline=(44, 52, 64), width=1)
        by = y + pad + ih + pad
        d.line([(x + 1, by), (x + cw - 1, by)], fill=LINE_SOFT, width=1)

        code = f"#{st['pl_num']} PL" if is_pl else f"#{st['en_num']} EN"
        pw = draw_pill(d, x + 16, by + 12, code, font(F_MONO_B, 14), accent, accent_bg, accent_bd)
        nm = st["name_pl"] if is_pl else st["name_en"]
        d.text((x + 16 + pw + 12, by + 13), nm, font=font(F_SANS_B, 20 if featured else 17), fill=INK)
        use = st["use_pl"] if is_pl else st["use_en"]
        fu = font(F_MONO, 13 if featured else 12)
        d.text((x + cw - 16 - d.textlength(use, font=fu), by + 18), use, font=fu, fill=st["tag_color"])

        desc = st["desc_pl"] if is_pl else st["desc_en"]
        fd = font(F_SANS, 15 if featured else 13)
        for li, line in enumerate(wrap_text(d, desc, fd, cw - 32)[:2]):
            d.text((x + 16, by + 48 + li * 19), line, font=fd, fill=INK_SOFT)
        return ch

    top_gap = 40
    top_cw = 1090
    top_x0 = (W - (top_cw * 2 + top_gap)) // 2
    y1 = 224
    h1 = draw_card(top_x0, y1, top_cw, styles[0], True)
    draw_card(top_x0 + top_cw + top_gap, y1, top_cw, styles[1], True)

    bot_gap = 32
    bot_cw = (inner_w - bot_gap * 2) // 3
    y2 = y1 + h1 + 30
    for idx in range(3):
        draw_card(mx + idx * (bot_cw + bot_gap), y2, bot_cw, styles[2 + idx], False)

    fy = H - 62
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), footer_left, font=font(F_MONO, 14), fill=INK_MUTE)
    d.text((W - mx - d.textlength(footer_right, font=font(F_MONO_B, 14)), fy), footer_right, font=font(F_MONO_B, 14), fill=accent_bd)

    out = LOGO_DIR / out_name
    im.save(out, format="PNG", optimize=True)
    return out


def build_paired_vertical() -> Path:
    W = 2200
    mx = 64
    inner_w = W - mx * 2
    gap_x = 32
    tile_w = (inner_w - gap_x) // 2
    pad = 10
    img_w = tile_w - pad * 2
    img_h = round(img_w * 768 / 1376)
    row_hdr_h = 54
    row_h = row_hdr_h + pad + img_h + pad + 18
    row_gap = 28
    top_y = 212
    H = top_y + 5 * row_h + 4 * row_gap + 92

    im = new_canvas(W, H)
    d = ImageDraw.Draw(im)

    d.text((mx, 54), "WARSAW FIVE  ·  ARKUSZ PORÓWNAWCZY EN / PL  ·  DUŻY PODGLĄD 1:1", font=font(F_MONO_B, 17), fill=AMBER)
    d.text((mx, 84), "WARSAW MAP  vs  WARSZAWA MAPA", font=font(F_SERIF_B, 44), fill=INK)
    d.text((mx, 144), "Style 01–05 w dużym formacie — wersja angielska (lewa kolumna) obok polskiej (prawa kolumna).", font=font(F_SANS, 19), fill=INK_SOFT)
    draw_swatches(d, W - mx, 88, "PALETTE LOCK")
    d.line([(mx, 188), (W - mx, 188)], fill=LINE, width=2)

    for i, st in enumerate(STYLES_R1):
        ry = top_y + i * (row_h + row_gap)
        d.rectangle([mx, ry + 8, mx + 5, ry + 42], fill=st["tag_color"])
        d.text((mx + 18, ry + 4), f"STYL {st['num']}  ·  {st['name_pl']}  /  {st['name_en']}", font=font(F_SANS_B, 21), fill=INK)
        d.text((mx + 18, ry + 30), st["desc_pl"], font=font(F_SANS, 15), fill=INK_SOFT)
        use_str = f"ZASTOSOWANIE: {st['use_pl']}"
        fu = font(F_MONO_B, 13)
        d.text((W - mx - d.textlength(use_str, font=fu), ry + 16), use_str, font=fu, fill=st["tag_color"])

        cy = ry + row_hdr_h
        ch = pad + img_h + pad
        for side, (code, label, fname, col, cbg, cbd) in enumerate([
            (f"#{st['en_num']} EN", "WARSAW MAP", st["en_file"], AMBER, (44, 34, 18), AMBER_DIM),
            (f"#{st['pl_num']} PL", "WARSZAWA MAPA", st["pl_file"], TEAL, (18, 38, 37), TEAL_DIM),
        ]):
            cx = mx + side * (tile_w + gap_x)
            d.rounded_rectangle([cx, cy, cx + tile_w, cy + ch], radius=10, fill=CARD_BG, outline=LINE, width=1)
            paste_fit(im, LOGO_DIR / fname, (cx + pad, cy + pad, cx + pad + img_w, cy + pad + img_h))
            d.rectangle([cx + pad, cy + pad, cx + pad + img_w, cy + pad + img_h], outline=(44, 52, 64), width=1)
            draw_pill(d, cx + pad + 14, cy + pad + 14, f"{code} · {label}", font(F_MONO_B, 13), col, cbg, cbd)

    fy = H - 56
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), "PEŁNA ROZDZIELCZOŚĆ KAŻDEGO ZNAKU: assets/media/logos/logo-{en,pl}-01..05-*.png (1376×768)", font=font(F_MONO, 14), fill=INK_MUTE)
    rt = "PLANSZA 04  ·  RUNDA 1  ·  2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 14)), fy), rt, font=font(F_MONO_B, 14), fill=AMBER_DIM)

    out = LOGO_DIR / "board-04-paired-comparison.png"
    im.save(out, format="PNG", optimize=True)
    return out


def build_mega_20() -> Path:
    """Mega showcase sheet putting ALL 20 proposals (Round 1 #01–#10 + Round 2 #11–#20) on one board."""
    W = 3200
    mx = 64
    H = 2180
    im = new_canvas(W, H)
    d = ImageDraw.Draw(im)

    d.text((mx, 50), "WARSAW FIVE  ·  KOMPLETNA MEGA-PLANSZA LOGO  ·  20 PROPOZYCJI / 10 STYLÓW (RUNDA 1 + RUNDA 2)", font=font(F_MONO_B, 17), fill=AMBER)
    d.text((mx, 80), "WARSAW MAP  /  WARSZAWA MAPA — ALL 20", font=font(F_SERIF_B, 46), fill=INK)
    d.text((mx, 140), "Pełny przegląd 10 kierunków stylistycznych (10× EN + 10× PL) na jednej planszy — od mosiądzu, neonu i plakatu po emalię, wycinankę, akwarelę, metro i pieczęć lakową.", font=font(F_SANS, 19), fill=INK_SOFT)
    draw_swatches(d, W - mx, 84, "SERIA · PALETTE LOCK")
    d.line([(mx, 182), (W - mx, 182)], fill=LINE, width=2)

    # Round 2 band FIRST (newest at the top!)
    d.rounded_rectangle([mx, 204, W - mx, 240], radius=6, fill=(26, 22, 16), outline=(92, 68, 30), width=1)
    d.text((mx + 16, 213), "NOWE  ·  RUNDA 2  ·  STYLE 06–10  (#11–#15 EN  /  #16–#20 PL)  —  EMALIA · WYCINANKA 3D · AKWARELA · METRO · JASNE ARCHIWUM", font=font(F_MONO_B, 15), fill=AMBER)
    b1 = draw_5x2_block(im, d, STYLES_R2, y_start=258, mx=mx, compact=True)

    # Round 1 band BELOW
    sep_y = b1 + 38
    d.rounded_rectangle([mx, sep_y, W - mx, sep_y + 36], radius=6, fill=(16, 24, 26), outline=(44, 84, 80), width=1)
    d.text((mx + 16, sep_y + 9), "RUNDA 1  ·  STYLE 01–05  (#01–#05 EN  /  #06–#10 PL)  —  MOSIĄDZ 3D · KARTOGRAFIA · NEON PRL · PLAKAT · MEDALION", font=font(F_MONO_B, 15), fill=TEAL)
    draw_5x2_block(im, d, STYLES_R1, y_start=sep_y + 54, mx=mx, compact=True)

    fy = H - 62
    d.line([(mx, fy - 14), (W - mx, fy - 14)], fill=LINE, width=1)
    d.text((mx, fy), "20 OSOBNYCH PLIKÓW PNG (1376×768): assets/media/logos/logo-{en,pl}-01..10-*.png  ·  Slider & powiększenie 1:1 w catalog.html?source=logos", font=font(F_MONO, 14), fill=INK_MUTE)
    rt = "MEGA-PLANSZA 20 / 20  ·  2026-12-06"
    d.text((W - mx - d.textlength(rt, font=font(F_MONO_B, 14)), fy), rt, font=font(F_MONO_B, 14), fill=AMBER_DIM)

    out = LOGO_DIR / "board-08-mega-all-20-proposals.png"
    im.save(out, format="PNG", optimize=True)
    return out


def main() -> None:
    only_r2 = "--round2" in sys.argv[1:]
    outs: list[Path] = []
    if not only_r2:
        outs.extend([
            build_master_10(
                STYLES_R1,
                "board-01-all-10-proposals.png",
                "WARSAW FIVE  ·  IDENTYFIKACJA SERII  ·  PLANSZA ZBIORCZA — RUNDA 1 (#01–#10)",
                "WARSAW MAP  /  WARSZAWA MAPA",
                "Porównanie 5 spójnych kierunków logo dopasowanych do palety i klimatu serialu — rząd górny: EN (WARSAW MAP), rząd dolny: PL (WARSZAWA MAPA).",
                "PLIKI POJEDYNCZE: assets/media/logos/logo-{en,pl}-01..05-*.png  ·  1376×768 PNG  ·  Wszystkie warianty do wyboru w catalog.html",
                "RUNDA 1  ·  2026-12-06  ·  PLANSZA 01",
            ),
            build_lang_board(
                STYLES_R1,
                "en",
                "board-02-warsaw-map-en.png",
                "WARSAW FIVE  ·  ENGLISH TITLE BOARD — ROUND 1  ·  5 LOGO PROPOSALS (#01–#05)",
                "WARSAW MAP",
                "Five distinct typographic directions locked to the series palette (sculpted brass, archival cartography, Warsaw neon, Polish poster, 3D crest).",
                "ENGLISH VERSION: WARSAW MAP (#01–#05)  ·  Originals PNG 1376×768  ·  Side-by-side PL comparison on board-01 & board-04",
                "PLANSZA 02  ·  RUNDA 1  ·  2026-12-06",
            ),
            build_lang_board(
                STYLES_R1,
                "pl",
                "board-03-warszawa-mapa-pl.png",
                "WARSAW FIVE  ·  PLANSZA JĘZYKOWA PL — RUNDA 1  ·  5 PROPOZYCJI LOGO (#06–#10)",
                "WARSZAWA MAPA",
                "Pięć autorskich kierunków typograficznych w palecie serialu (mosiądz, kartografia, warszawski neon, polska szkoła plakatu, medalion 3D).",
                "WERSJA POLSKA: WARSZAWA MAPA (#06–#10)  ·  Oryginały PNG 1376×768  ·  Zestawienie z EN na board-01 i board-04",
                "PLANSZA 03  ·  RUNDA 1  ·  2026-12-06",
            ),
            build_paired_vertical(),
        ])

    outs.extend([
        build_master_10(
            STYLES_R2,
            "board-05-round2-10-proposals.png",
            "WARSAW FIVE  ·  IDENTYFIKACJA SERII  ·  RUNDA 2 — 10 NOWYCH PROPOZYCJI (#11–#20)",
            "WARSAW MAP  /  WARSZAWA MAPA  ·  SERIA II",
            "Pięć zupełnie nowych pomysłów: tablica emaliowana, wycinanka 3D z papieru, szkicownik z akwarelą, schemat metra i jasna karta archiwalna z lakiem.",
            "PLIKI POJEDYNCZE: assets/media/logos/logo-{en,pl}-06..10-*.png  ·  1376×768 PNG  ·  Komplet 20 wariantów na board-08-mega-all-20-proposals.png",
            "RUNDA 2  ·  2026-12-06  ·  PLANSZA 05",
        ),
        build_lang_board(
            STYLES_R2,
            "en",
            "board-06-round2-warsaw-map-en.png",
            "WARSAW FIVE  ·  ENGLISH TITLE BOARD — ROUND 2  ·  5 NEW PROPOSALS (#11–#15)",
            "WARSAW MAP  ·  SERIES II",
            "Five fresh directions: porcelain-enamel street plaque, backlit paper-cut relief, watercolor sketchbook, metro transit diagram & light parchment wax seal.",
            "ENGLISH ROUND 2: WARSAW MAP (#11–#15)  ·  Originals PNG 1376×768  ·  All 20 proposals on board-08-mega-all-20-proposals.png",
            "PLANSZA 06  ·  RUNDA 2  ·  2026-12-06",
        ),
        build_lang_board(
            STYLES_R2,
            "pl",
            "board-07-round2-warszawa-mapa-pl.png",
            "WARSAW FIVE  ·  PLANSZA JĘZYKOWA PL — RUNDA 2  ·  5 NOWYCH PROPOZYCJI (#16–#20)",
            "WARSZAWA MAPA  ·  SERIA II",
            "Pięć nowych kierunków: emaliowana tablica uliczna, wycinanka z papieru 3D, szkicownik z akwarelą, schemat metra i jasna teczka z pieczęcią lakową.",
            "POLSKA RUNDA 2: WARSZAWA MAPA (#16–#20)  ·  Oryginały PNG 1376×768  ·  Wszystkie 20 propozycji na board-08-mega-all-20-proposals.png",
            "PLANSZA 07  ·  RUNDA 2  ·  2026-12-06",
        ),
        build_mega_20(),
    ])

    for p in outs:
        with Image.open(p) as im:
            print(f"wrote {p.relative_to(ROOT)} ({im.size[0]}x{im.size[1]}, {p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
