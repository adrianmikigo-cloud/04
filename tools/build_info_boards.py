#!/usr/bin/env python3
"""Generuje plansze Full HD (1920x1080) z tabelami: skille, projekty, grafiki, historia.
Styl: ciemne tło archiwalne WARSAW MAP (jak build_logo_boards.py)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "media" / "boards"
OUT.mkdir(parents=True, exist_ok=True)
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
F_SANS_B = str(FONT_DIR / "DejaVuSans-Bold.ttf")
F_SANS = str(FONT_DIR / "DejaVuSans.ttf")
F_MONO = str(FONT_DIR / "DejaVuSansMono.ttf")
F_MONO_B = str(FONT_DIR / "DejaVuSansMono-Bold.ttf")

W, H = 1920, 1080
BG = (10, 12, 15); CARD = (18, 22, 28); LINE = (38, 46, 56)
AMBER = (229, 163, 64); TEAL = (78, 157, 149)
INK = (240, 234, 220); SOFT = (182, 180, 174); MUTE = (122, 130, 140)

def font(path, size): return ImageFont.truetype(path, size)
def base(title, subtitle):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 120], fill=(14, 17, 22))
    d.line([0, 120, W, 120], fill=AMBER, width=3)
    d.text((60, 22), title, font=font(F_SANS_B, 44), fill=INK)
    d.text((60, 78), subtitle, font=font(F_SANS, 22), fill=MUTE)
    d.text((W-320, 30), "WARSAW MAP · 04", font=font(F_MONO_B, 24), fill=AMBER)
    d.text((W-320, 62), "1920 × 1080 · Full HD", font=font(F_MONO, 18), fill=MUTE)
    return img, d

def table(d, x, y, col_w, rows, row_h=52, header=True, fsize=19):
    for i, row in enumerate(rows):
        yy = y + i * row_h
        if i == 0 and header:
            d.rectangle([x, yy, x+sum(col_w), yy+row_h], fill=(24, 30, 38))
        elif i % 2 == 0:
            d.rectangle([x, yy, x+sum(col_w), yy+row_h], fill=(15, 19, 24))
        xx = x
        for j, cell in enumerate(row):
            col = AMBER if (i == 0 and header) else (INK if j == 0 else SOFT)
            f = font(F_SANS_B if (i == 0 and header) or j == 0 else F_SANS, fsize)
            # przytnij tekst do szerokości kolumny
            t = str(cell)
            while d.textlength(t, font=f) > col_w[j]-16 and len(t) > 4:
                t = t[:-2]
            if t != str(cell): t = t.rstrip() + "…"
            d.text((xx+8, yy+14), t, font=f, fill=col)
            xx += col_w[j]
        d.line([x, yy+row_h, x+sum(col_w), yy+row_h], fill=LINE, width=1)

def paste_thumb(img, path, box):
    try:
        im = Image.open(ROOT / path).convert("RGB")
        im.thumbnail((box[2]-box[0], box[3]-box[1]))
        img.paste(im, (box[0]+(box[2]-box[0]-im.width)//2, box[1]+(box[3]-box[1]-im.height)//2))
    except Exception as e:
        d = ImageDraw.Draw(img)
        d.text((box[0]+10, box[1]+10), "brak pliku", font=font(F_SANS, 18), fill=MUTE)

# ---------- 1. SKILLE ----------
img, d = base("SKILLE — 27 narzędzi", "Build i publikacja · Grafika · Katalogi · Wideo i audio · QC  —  jedno zadanie, jedno wywołanie")
skills = [
    ("S-01", "Jeden build", "manifesty → katalogi → shots → kontrola; --publish = artefakt Pages"),
    ("S-02", "Kontrola integralności", "manifest↔dysk, podpisy, allow-lista, martwe linki, budżet <1 GiB"),
    ("S-03", "Kanon kadrów", "shots.json (112 kadrów) z project.json#keyframes"),
    ("S-04", "Manifest aktów", "media-manifest.json ze scen w assets/media/acts/"),
    ("S-05", "Manifest wideo", "video-manifest.json — każdy MP4 w repo"),
    ("S-06", "Artefakt Pages", "przycina repo do <1 GiB wg allow-listy"),
    ("S-07", "Allow-lista", "pages-keep-png.txt z pomiaru realnych requestów"),
    ("S-08", "Scenariusz", "SCENARIUSZ.md + SCENARIO.md z project.json"),
    ("S-09", "Normalizacja kadrów", "PNG/JPG do zablokowanych formatów"),
    ("S-10", "Pochodne WebP", "miniatury 720/1400 + image-manifest.json"),
    ("S-11", "Plansze castingowe", "hi-res plansze porównawcze postaci"),
    ("S-12", "Plansze logo", "plansze prezentacyjne z PNG logo"),
    ("S-13", "Logo RGBA", "prawdziwe 32-bitowe przezroczyste PNG"),
    ("S-14", "FLOW — manifest", "flow/flow.json z klipów"),
    ("S-15", "FLOW — strona", "statyczne karty z katalogu (działa bez JS)"),
    ("S-16", "Biblioteka mediów", "studio/studio-index.json"),
    ("S-17", "Miniatury biblioteki", "WebP (96 szt.)"),
    ("S-18", "CITY REBORN", "pomiar płyt + katalog + allow-lista"),
    ("S-19", "Film z kadrów", "Ken Burns + fade + ambient/lektor → MP4"),
    ("S-20", "Smoke test renderera", "test ścieżki MP4 (MoviePy)"),
    ("S-21", "SFX proceduralne", "syntetyczne efekty bez sampli"),
    ("S-22", "Audyt PDF", "30-stronicowy audyt możliwości"),
    ("S-23", "Kompletność assetów", "PNG + WebP ×2 dla każdego wpisu project.json"),
    ("S-24", "Pomiar requestów", "które PNG-i strona faktycznie pobiera"),
    ("S-25", "Dodawanie keyframes", "wsadowe partie 36–75"),
    ("S-26", "Pre-flight pod Flow", "proporcje, skok jasności/koloru, przepalenia"),
    ("S-27", "Kontrola WARSAW MAP", "schema, relacje, zdjęcia, 8 motywów × 8 układów"),
]
rows = [("ID", "Skill", "Co potrafi")] + skills
table(d, 60, 150, [110, 340, 1350], rows, row_h=32, fsize=17)
img.save(OUT / "plansza-01-skill-fullhd.png")

# ---------- 2. PROJEKTY WG DAT ----------
img, d = base("PROJEKTY WG DATY — gałęzie", "Posortowane po dacie ostatniej aktualizacji · main = live na Pages · stan 2026-12-09")
proj = [
    ("2026-12-09 03:27", "main ● LIVE", "13ebae5 · Merge PR #147"),
    ("2026-12-09 03:26", "arena/77069c45-04", "0e4c801 · Phase 2: media centre"),
    ("2026-12-09 03:15", "arena/4a96d97d-04", "096f9ea · FIVE VOICES: two-layer score"),
    ("2026-12-08 23:52", "arena/13e8762c-04", "7859c88 · Shareable links to FLOW"),
    ("2026-12-08 01:14", "arena/2681baaa-04 · PR #126", "f603447 · Drop silent cuts FLOW"),
    ("2026-12-07 23:51", "arena/17073d3d-04", "f66e9e9 · Start narration"),
    ("2026-12-07 21:09", "arena/70052dbf-04 · PR #116", "466c1c2 · Fix broken media"),
    ("2026-12-07 20:05", "arena/bcb6080c-04", "1923a42 · Test 06 Keyframe Cinema"),
    ("2026-12-07 18:57", "arena/dbd2ea50-04", "5ebca35 · Publish only what site serves"),
    ("2026-12-07 18:52", "arena/ac0bbd9a-04", "d0e2693 · Strona demo/"),
    ("2026-12-06 21:21", "arena/c677cc3b-04", "c16a996 · Rebrand Warsaw Map"),
    ("2026-12-06 20:49", "arena/3094a42e-04", "395cb29 · W1: Nowe postacie"),
    ("2026-12-06 18:27", "arena/47fbe256-04", "59da247 · WORKFLOW link videos"),
    ("2026-12-06 17:06", "arena/ba882fcf-04", "ba7fdd9 · Interactive book book/"),
    ("2026-12-06 02:25", "arena/e98a7cfd-04", "d79a834 · Scene dossier viewer"),
    ("2026-12-06 00:39", "arena/b82d1286-04", "0dc20f3 · Merge main PR #4"),
    ("2026-12-05 22:49", "arena/87b033fe-04", "d17a245 · feat(scenes) 10 kadrów"),
]
rows = [("Data aktualizacji", "Gałąź / projekt", "Ostatni commit")] + proj
table(d, 60, 150, [300, 560, 940], rows, row_h=48, fsize=19)
img.save(OUT / "plansza-02-projekty-fullhd.png")

# ---------- 3. GRAFIKI ----------
img, d = base("GRAFIKI — 266 oryginałów PNG", "assets/img/ · publikacja 2026-12-09 · kategorie i przykłady (miniaturki z assets/thumbs/)")
cats = [
    ("keyframes", "104", "assets/img/keyframes/keyframe-01-the-depot-at-dawn.png"),
    ("characters", "66", "assets/img/characters/portraits/zosia-wisniewska-portrait.png"),
    ("scenes", "37", "assets/img/scenes/scene-01-the-night-tram.png"),
    ("locations", "24", "assets/img/locations/location-archive-map-wall.png"),
    ("styles", "10", "assets/img/styles/style-01-japanese-anime.png"),
    ("props", "7", "assets/img/props/prop-zosia-sketchbook.png"),
    ("backgrounds", "5", "assets/img/backgrounds/background-workshop-interior-plate.png"),
    ("concept-art", "3", "assets/img/concept-art/concept-stadium-skyline-dusk.png"),
    ("reference", "3", "assets/img/reference/reference-stadium-facade-study.png"),
    ("vehicles", "3", "assets/img/vehicles/vehicle-warsaw-tram-1948.png"),
    ("behind-the-scenes", "2", "assets/img/behind-the-scenes/process-board.png"),
    ("cover", "1", "assets/img/cover/key-art-warsaw-dusk.png"),
    ("poster", "1", "assets/img/poster/poster-warsaw-five-vertical.png"),
]
rows = [("Kategoria", "Liczba", "Przykład")] + [(c, n, p.replace("assets/img/", "")) for c, n, p in cats]
table(d, 60, 150, [340, 140, 1320], rows, row_h=52, fsize=19)
# miniaturki przykładów po prawej? wstawiamy 6 miniatur w dolnym pasku
thumbs = [c[2] for c in cats[:6]]
x = 60
for t in thumbs:
    paste_thumb(img, t, (x, 880, x+280, 1030))
    x += 300
img.save(OUT / "plansza-03-grafiki-fullhd.png")

# ---------- 4. HISTORIA ----------
img, d = base("HISTORIA — strony i publikacje", "Utworzenie / aktualizacja stron + oś czasu deployów na Pages (ostatnie 12, stan 2026-12-09 05:21 UTC+1)")
pages = [
    ("index.html", "2026-12-05", "2026-12-09"),
    ("catalog.html", "2026-12-09", "2026-12-09"),
    ("video.html", "2026-12-09", "2026-12-09"),
    ("wallpaper.html", "2026-12-09", "2026-12-09"),
    ("book/", "2026-12-09", "2026-12-09"),
    ("flow/", "2026-12-09", "2026-12-09"),
    ("city-reborn/", "2026-12-09", "2026-12-09"),
    ("cinematic/ (FIVE VOICES)", "2026-12-09", "2026-12-09"),
    ("warsaw-map/", "2026-12-09", "2026-12-09"),
    ("ANIMATION_TEST/", "2026-12-09", "2026-12-09"),
    ("demo/", "2026-12-09", "2026-12-09"),
    ("library/", "2026-12-09", "2026-12-09"),
]
rows = [("Strona", "Utworzono", "Ostatnia aktualizacja")] + pages
table(d, 60, 150, [700, 400, 700], rows, row_h=40, fsize=17)
deploys = [
    ("2026-12-09 05:21", "PR #161 · 4a96d97d OK"),
    ("2026-12-09 05:19", "PR #160 · 37f18a23 OK"),
    ("2026-12-09 05:18", "PR #159 · 77069c45 OK"),
    ("2026-12-09 05:06", "PR #158 · 4a96d97d OK"),
    ("2026-12-09 05:05", "PR #157 · 77069c45 OK"),
    ("2026-12-09 04:56", "PR #156 · 4a96d97d OK"),
    ("2026-12-09 04:44", "PR #155 · 4a96d97d OK"),
    ("2026-12-09 04:39", "PR #154 · 77069c45 OK"),
    ("2026-12-09 04:32", "PR #153 · 4a96d97d OK"),
    ("2026-12-09 04:24", "PR #152 · 77069c45 OK"),
    ("2026-12-09 03:58", "PR #151 · 77069c45 OK"),
    ("2026-12-09 03:52", "PR #150 · 4a96d97d OK"),
]
rows2 = [("Data publikacji", "Co opublikowano")] + deploys
table(d, 60, 690, [400, 1400], rows2, row_h=26, fsize=14)
img.save(OUT / "plansza-04-historia-fullhd.png")

print("Zapisano:")
for p in sorted(OUT.glob("plansza-*.png")):
    print(" -", p.name, p.stat().st_size // 1024, "KB")
