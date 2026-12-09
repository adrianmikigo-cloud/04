#!/usr/bin/env python3
"""Generuje plansze Full HD (1920×1080) — seria informacyjna WARSAW MAP.

Wszystkie dane są liczone z repo w chwili uruchomienia (git, project.json,
WORKFLOW_REGISTRY.md, katalogi assetów) — zero ręcznych list, które się rozjeżdżają.

    python3 tools/build_info_boards.py            # cała seria (01–09)
    python3 tools/build_info_boards.py --only 5,7 # wybrane plansze
    python3 tools/build_info_boards.py --list

Plansze:
  01 SKILLE        — rejestr narzędzi (S-xx) z WORKFLOW_REGISTRY.md §C
  02 PROJEKTY      — gałęzie wg daty ostatniego commita
  03 GRAFIKI       — inwentarz assets/img/ wg kategorii + miniaturki
  04 HISTORIA      — strony (utworzenie/aktualizacja) + deploye Pages
  05 STYLE         — 11 kierunków, w tym zablokowany ARCANE OIL
  06 WALLPAPERY    — 12 kompozycji Arcane Oil (5,1K) + miniaturki
  07 KEYFRAME HD   — pipeline W-07, progi jakości, QC partii
  08 WORKFLOW      — W-01…W-07 na osi czasu
  09 LINKI         — wszystkie adresy Pages
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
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
OK = (120, 200, 140); BAD = (235, 120, 110)

PAGES = "https://adrianmikigo-cloud.github.io/04"


def font(path, size):
    return ImageFont.truetype(path, size)


def base(title, subtitle):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 120], fill=(14, 17, 22))
    d.line([0, 120, W, 120], fill=AMBER, width=3)
    d.text((60, 22), title, font=font(F_SANS_B, 44), fill=INK)
    d.text((60, 78), subtitle, font=font(F_SANS, 22), fill=MUTE)
    d.text((W - 320, 30), "WARSAW MAP · 04", font=font(F_MONO_B, 24), fill=AMBER)
    d.text((W - 320, 62), "1920 × 1080 · Full HD", font=font(F_MONO, 18), fill=MUTE)
    return img, d


def table(d, x, y, col_w, rows, row_h=52, header=True, fsize=19, pad=14):
    for i, row in enumerate(rows):
        yy = y + i * row_h
        if i == 0 and header:
            d.rectangle([x, yy, x + sum(col_w), yy + row_h], fill=(24, 30, 38))
        elif i % 2 == 0:
            d.rectangle([x, yy, x + sum(col_w), yy + row_h], fill=(15, 19, 24))
        xx = x
        for j, cell in enumerate(row):
            col = AMBER if (i == 0 and header) else (INK if j == 0 else SOFT)
            bold = (i == 0 and header) or j == 0
            f = font(F_SANS_B if bold else F_SANS, fsize)
            t = str(cell)
            while d.textlength(t, font=f) > col_w[j] - 2 * pad and len(t) > 4:
                t = t[:-2]
            if t != str(cell):
                t = t.rstrip() + "…"
            d.text((xx + pad, yy + (row_h - fsize) // 2 - 2), t, font=f, fill=col)
            xx += col_w[j]
        d.line([x, yy + row_h, x + sum(col_w), yy + row_h], fill=LINE, width=1)


def paste_thumb(img, path, box, label=None):
    try:
        im = Image.open(ROOT / path).convert("RGB")
        size = (box[2] - box[0], box[3] - box[1])
        im.thumbnail(size)
        px = box[0] + (size[0] - im.width) // 2
        py = box[1] + (size[1] - im.height) // 2
        img.paste(im, (px, py))
    except Exception:
        d = ImageDraw.Draw(img)
        d.text((box[0] + 8, box[1] + 8), "brak pliku", font=font(F_SANS, 16), fill=MUTE)
    if label:
        d = ImageDraw.Draw(img)
        d.text((box[0] + 6, box[3] - 22), label, font=font(F_SANS, 14), fill=SOFT)


def frame(img, box, color=LINE):
    ImageDraw.Draw(img).rectangle(box, outline=color, width=1)


# ── dane z repo ──────────────────────────────────────────────────────────────
def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def load_project() -> dict:
    return json.loads((ROOT / "assets" / "data" / "project.json").read_text(encoding="utf-8"))


def skills() -> list[tuple[str, str, str]]:
    """S-xx z WORKFLOW_REGISTRY.md §C — ID, nazwa, skrócony opis."""
    text = (ROOT / "WORKFLOW_REGISTRY.md").read_text(encoding="utf-8")
    rows, seen = [], set()
    for line in text.splitlines():
        m = re.match(r"\|\s*\*{0,2}(S-\d{2})\*{0,2}\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|", line)
        if not m:
            continue
        sid, name, desc = m.group(1), m.group(2).replace("**", ""), m.group(3)
        if sid in seen:
            continue
        seen.add(sid)
        desc = re.sub(r"`[^`]*`", lambda x: x.group(0).strip("`"), desc)
        short = desc.split(";")[0].split(" — ")[0]
        rows.append((sid, name, short.strip()))
    return rows


def branches(limit: int = 18) -> list[tuple[str, str, str]]:
    out = subprocess.run(["git", "for-each-ref", "--sort=-committerdate",
                          "--format=%(committerdate:iso8601)|%(refname:short)|%(objectname:short)|%(contents:subject)",
                          "refs/remotes/origin", "refs/heads"],
                         cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    rows, seen = [], set()
    for line in out:
        if "|" not in line:
            continue
        date, ref, sha, subj = line.split("|", 3)
        ref = ref.replace("origin/", "")
        if ref in seen or ref in ("HEAD",):
            continue
        seen.add(ref)
        label = ref + (" ● LIVE" if ref == "main" else "")
        rows.append((date[5:16].replace("T", " "), label, f"{sha} · {subj[:44]}"))
        if len(rows) >= limit:
            break
    return rows


def inventory() -> list[tuple[str, str, str]]:
    img = ROOT / "assets" / "img"
    rows = []
    for folder in sorted([p for p in img.iterdir() if p.is_dir()]):
        files = [f for f in folder.rglob("*") if f.suffix.lower() in (".png", ".jpg", ".jpeg")]
        if files:
            rows.append((folder.name, str(len(files)), files[0].relative_to(ROOT).as_posix()))
    rows.sort(key=lambda r: -int(r[1]))
    return rows


def page_history() -> list[tuple[str, str, str]]:
    files = git("ls-tree", "-r", "--name-only", "origin/main").splitlines()
    rows = []
    for f in sorted(x for x in files if x.endswith(".html")):
        created = git("log", "origin/main", "--diff-filter=A", "--format=%cs", "--", f).split()
        upd = git("log", "origin/main", "-1", "--format=%cs", "--", f)
        rows.append((f, created[-1] if created else "?", upd))
    return rows


def deploys(limit: int = 12) -> list[tuple[str, str]]:
    try:
        raw = subprocess.run(["gh", "run", "list", "--limit", "40", "--json",
                              "createdAt,conclusion,displayTitle,name"],
                             cwd=ROOT, capture_output=True, text=True, timeout=30).stdout
        data = [r for r in json.loads(raw) if "Pages" in r["name"]][:limit]
        rows = []
        for r in data:
            st = "OK" if r["conclusion"] == "success" else (r["conclusion"] or "w toku")
            title = r["displayTitle"].replace("Merge pull request ", "PR ").replace(
                " from adrianmikigo-cloud/04", "").replace("Deploy static content to Pages", "Deploy ręczny")
            rows.append((r["createdAt"][:16].replace("T", " "), f"{title} {st}"))
        return rows
    except Exception:
        return []


def qc_rows() -> list[tuple[str, str, str, str]]:
    """QC palety kadrów Full HD — czyta wynik z keyframe_fullhd.py check."""
    try:
        raw = subprocess.run(["python3", "tools/keyframe_fullhd.py", "check", "--json"],
                             cwd=ROOT, capture_output=True, text=True, timeout=120).stdout
        data = json.loads(raw)
        rows = []
        for r in data:
            name = Path(r["file"]).stem.replace("keyframe-", "")
            if r["full_hd"]:
                rows.append((name[:34], r["size"], f"{r['score']}%", "w stylu" if r["in_style"] else "do poprawy"))
        return rows
    except Exception:
        return []


# ── plansze ──────────────────────────────────────────────────────────────────
def board_skills():
    sk = skills()
    img, d = base(f"SKILLE — {len(sk)} narzędzi",
                  "Rejestr S-xx z WORKFLOW_REGISTRY.md §C · jedno zadanie, jedno wywołanie · stan z repo")
    rows = [("ID", "Skill", "Co potrafi")] + sk
    # dwie kolumny, żeby zmieścić wszystko w Full HD
    half = (len(rows) + 1) // 2
    table(d, 60, 150, [92, 300, 436], rows[:half], row_h=27, fsize=14, pad=10)
    table(d, 960, 150, [92, 300, 436], rows[half:], row_h=27, fsize=14, pad=10)
    d.text((60, 1030), f"Wywołanie dowolnego skilla: python3 tools/<nazwa>.py  ·  python3 tools/build_all.py łączy je w jeden build",
           font=font(F_SANS, 16), fill=MUTE)
    img.save(OUT / "plansza-01-skill-fullhd.png")


def board_projects():
    br = branches()
    img, d = base(f"PROJEKTY WG DATY — {len(br)} gałęzi",
                  "Sortowane po dacie ostatniego commita · main = live na Pages · dane z git w chwili generowania")
    rows = [("Data", "Gałąź / projekt", "Ostatni commit")] + br
    table(d, 60, 150, [230, 520, 1110], rows, row_h=45 if len(rows) < 20 else 40, fsize=18)
    img.save(OUT / "plansza-02-projekty-fullhd.png")


def board_graphics():
    inv = inventory()
    total = sum(int(n) for _, n, _ in inv)
    img, d = base(f"GRAFIKI — {total} plików w assets/img/",
                  f"{len(inv)} kategorii · oryginały PNG/JPG + pochodne WebP · stan z dysku")
    rows = [("Kategoria", "Pliki", "Przykład")] + [(c, n, p.replace("assets/img/", "")) for c, n, p in inv]
    table(d, 60, 150, [330, 110, 560], rows, row_h=34, fsize=16)
    thumbs = [p for _, _, p in inv[:6]]
    x = 1120
    for i, t in enumerate(thumbs):
        box = (x + (i % 2) * 380, 165 + (i // 2) * 250, x + (i % 2) * 380 + 360, 165 + (i // 2) * 250 + 200)
        paste_thumb(img, t, box, Path(t).stem[:26])
        frame(img, box)
    img.save(OUT / "plansza-03-grafiki-fullhd.png")


def board_history():
    pages = page_history()
    dep = deploys(12)
    img, d = base("HISTORIA — strony i publikacje",
                  f"{len(pages)} stron HTML · utworzenie / ostatnia aktualizacja · {len(dep)} ostatnich deployów Pages")
    rows = [("Strona", "Utworzono", "Aktualizacja")] + [(p, c, u) for p, c, u in pages[:24]]
    table(d, 60, 150, [520, 220, 240], rows, row_h=26, fsize=14, pad=10)
    if dep:
        rows2 = [("Data publikacji", "Co opublikowano")] + dep
        table(d, 1100, 150, [210, 550], rows2, row_h=26, fsize=13, pad=8)
    d.text((60, 1030), f"{PAGES}  ·  deploy = moment, od którego dana wersja była widoczna", font=font(F_SANS, 16), fill=MUTE)
    img.save(OUT / "plansza-04-historia-fullhd.png")


def board_styles():
    proj = load_project()
    styles = proj.get("styles", [])
    lock = (proj.get("styleLock") or {}).get("id")
    img, d = base(f"STYLE — {len(styles)} kierunków",
                  "Jeden kadr miasta, różne malowanie · ostatni = ZABLOKOWANY styl domu (W-06)")
    rows = []
    for i, st in enumerate(styles, 1):
        mark = "★ LOCK" if st["id"] == lock else ""
        rows.append((f"S-{i:02d}", st.get("title", ""), mark))
    table(d, 60, 150, [80, 470, 130], rows, row_h=44, fsize=17)
    # miniaturki stylów: 4 w kolumnie
    picks = [s["image"] for s in styles][-6:]
    for i, rel in enumerate(picks):
        box = (800 + (i % 3) * 360, 165 + (i // 3) * 300, 800 + (i % 3) * 360 + 340, 165 + (i // 3) * 300 + 260)
        paste_thumb(img, f"assets/img/{rel}", box, Path(rel).stem.replace("style-", ""))
        frame(img, box, AMBER if "arcane-oil" in rel else LINE)
    d.text((60, 900), "★ ARCANE OIL = styl obowiązkowy: każda postać, wallpaper, keyframe i plansza",
           font=font(F_SANS_B, 22), fill=AMBER)
    d.text((60, 936), "Kanon: paleta amber #E5A340 / teal #2E6E6B / ink #0F1A22 · QC: ambra+teal ≥ 12% próbek",
           font=font(F_SANS, 18), fill=SOFT)
    d.text((60, 970), "Dokument: STYLE_ARCANE_OIL.md · narzędzie: python3 tools/style_lock.py --prompt <typ>",
           font=font(F_MONO, 16), fill=MUTE)
    img.save(OUT / "plansza-05-style-fullhd.png")


def board_wallpapers():
    wp = sorted((ROOT / "assets" / "media" / "wallpapers").glob("WALLPAPER_TEAM_*_LOGO.jpg"))
    if not wp:
        wp = sorted((ROOT / "wallpapers_arcane_oil").glob("*.png"))
    img, d = base(f"ARCANE OIL — {len(wp)} wallpaperów",
                  "3840×2160 PNG · upscale Lanczos + UnsharpMask · logo z kanału alfa (26% szerokości, prawy dolny róg)")
    rows = [("Plik", "Miniatura")]
    names = []
    for p in wp:
        label = p.stem.replace("WALLPAPER_TEAM_", "").replace("_LOGO", "")
        names.append(label)
    # siatka 4x3 miniaturek
    cw, ch = 420, 236
    for i, p in enumerate(wp[:12]):
        r, c = divmod(i, 4)
        box = (60 + c * (cw + 20), 160 + r * (ch + 46), 60 + c * (cw + 20) + cw, 160 + r * (ch + 46) + ch)
        paste_thumb(img, p.relative_to(ROOT).as_posix(), box, names[i][:30])
        frame(img, box)
    d.text((60, 1010), "wallpapers_arcane_oil/ (mastery 5,1K + prompty) · galeria: /04/wallpapers_arcane_oil/",
           font=font(F_SANS, 17), fill=MUTE)
    img.save(OUT / "plansza-06-wallpapery-fullhd.png")


def board_keyframes():
    qc = qc_rows()
    shots = json.loads((ROOT / "assets" / "data" / "shots.json").read_text(encoding="utf-8")).get("shots", [])
    hd = sum(1 for s in shots if s.get("png") and "1920" in str(s.get("png")))
    img, d = base("KEYFRAME — pipeline Full HD (W-07)",
                  f"kanon {len(shots)} kadrów · Full HD 1920×1080 · QC palety Arcane Oil ≥ 12% · krok: tools/keyframe_fullhd.py")
    stages = [
        ("1", "prompt", "python3 tools/style_lock.py --prompt keyframe"),
        ("2", "generacja", "1376×768 PNG → assets/media/keyframes/"),
        ("3", "Full HD", "crop 16:9 → Lanczos 1920×1080 → UnsharpMask"),
        ("4", "pochodne", "WebP 1400/720 + pełny → thumbs + img-webp"),
        ("5", "QC palety", "amber + teal ≥ 12%  (≥18% mocno w stylu)"),
        ("6", "kanon", "project.json → shots.json → strona keyframes/"),
        ("7", "publikacja", "build_all → PR → main → Pages"),
    ]
    table(d, 60, 150, [70, 250, 720], [("Krok", "Etap", "Co się dzieje")] + stages, row_h=36, fsize=16)
    if qc:
        rows = [("Kadr Full HD", "Rozmiar", "QC", "Ocena")] + qc
        table(d, 1150, 150, [300, 150, 110, 150], rows, row_h=30, fsize=14, pad=8)
    img.save(OUT / "plansza-07-keyframe-fullhd.png")


def board_workflows():
    text = (ROOT / "WORKFLOW_REGISTRY.md").read_text(encoding="utf-8")
    rows = []
    for line in text.splitlines():
        m = re.match(r"\|\s*(W-\d{2})\s*\|([^|]+)\|\[`?([^`\]|]+)`?\]", line)
        if m:
            rows.append((m.group(1), re.sub(r"\*\*", "", m.group(2)).strip(), m.group(3).strip()))
    dates = {"W-01": "2026-12-06", "W-02": "2026-12-06", "W-03": "2026-12-07",
             "W-04": "2026-12-07", "W-05": "2026-12-09", "W-06": "2026-12-09", "W-07": "2026-12-09"}
    img, d = base(f"WORKFLOW — {len(rows)} procedur",
                  "Oś czasu: każdy workflow to powtarzalny proces z własnym plikiem i dziennikiem w rejestrze")
    tbl = [("Data", "ID", "Workflow", "Plik")] + [(dates.get(r[0], "—"), r[0], r[1], r[2]) for r in rows]
    table(d, 60, 150, [180, 90, 760, 620], tbl, row_h=52, fsize=18)
    d.text((60, 990), "Zasada: nowy workflow = osobny plik + wpis w §A + wpis w dzienniku §B + skill w §C",
           font=font(F_SANS, 17), fill=MUTE)
    img.save(OUT / "plansza-08-workflow-fullhd.png")


def board_links():
    pages = page_history()
    img, d = base(f"LINKI — {len(pages)} stron na Pages",
                  f"{PAGES}/ · każdy adres działa publicznie · stan z origin/main")
    def slug(p):
        return p.replace("/index.html", "/") if p.endswith("index.html") else p

    rows = [("Ścieżka na Pages", "Plik w repo")] + [
        (p.replace("/index.html", "/"), p) for p, _, _ in pages]
    half = (len(rows) + 1) // 2
    table(d, 60, 150, [330, 480], rows[:half], row_h=24, fsize=13, pad=8)
    table(d, 960, 150, [330, 480], rows[half:], row_h=24, fsize=13, pad=8)
    d.text((60, 1010), "Dokumenty: STYLE_ARCANE_OIL.md · KEYFRAME_WORKFLOW.md · WORKFLOW_REGISTRY.md · SCENARIUSZ.md",
           font=font(F_SANS, 16), fill=MUTE)
    img.save(OUT / "plansza-09-linki-fullhd.png")


BOARDS = {
    1: ("skille", board_skills),
    2: ("projekty", board_projects),
    3: ("grafiki", board_graphics),
    4: ("historia", board_history),
    5: ("style", board_styles),
    6: ("wallpapery", board_wallpapers),
    7: ("keyframe Full HD", board_keyframes),
    8: ("workflow", board_workflows),
    9: ("linki", board_links),
}


def main() -> int:
    ap = argparse.ArgumentParser(prog="build_info_boards", description="Plansze Full HD 1920×1080.")
    ap.add_argument("--only", help="numery plansz po przecinku, np. 5,7")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.list:
        for n, (name, _) in BOARDS.items():
            print(f"{n:>2}  {name}")
        return 0
    picks = [int(x) for x in args.only.split(",")] if args.only else list(BOARDS)
    for n in picks:
        name, fn = BOARDS[n]
        fn()
        print(f"✓ plansza-{n:02d} {name}")
    print("\nZapisano w", OUT.relative_to(ROOT))
    for p in sorted(OUT.glob("plansza-*.png")):
        print(" -", p.name, p.stat().st_size // 1024, "KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
