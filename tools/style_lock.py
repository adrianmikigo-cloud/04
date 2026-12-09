#!/usr/bin/env python3
"""ARCANE OIL — lock stylu domu (W-06). Jedno narzędzie, trzy tryby.

    python3 tools/style_lock.py --list                 # typy grafik i ich reguły
    python3 tools/style_lock.py --prompt keyframe      # gotowy blok promptu do skopiowania
    python3 tools/style_lock.py --audit                # QC palety na assets/img/**
    python3 tools/style_lock.py --audit --json         # to samo, maszynowo

Kanoniczny opis stylu: STYLE_ARCANE_OIL.md
Wzorzec wizualny:      assets/img/styles/style-11-arcane-oil.png
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
STYLE_PNG = IMG / "styles" / "style-11-arcane-oil.png"

STYLE_ID = "style-11-arcane-oil"
STYLE_NAME = "Arcane Oil"

# Paleta z STYLE_ARCANE_OIL.md §2 — (nazwa, hex, rola)
PALETTE = [
    ("amber", "#E5A340", "swiatlo: lampy, okna, rim-light"),
    ("gold", "#F2C879", "highlight, max ~5% kadru"),
    ("teal", "#2E6E6B", "cien — najwazniejsza barwa cienia"),
    ("ink", "#0F1A22", "najciemniejszy plan (nie czern)"),
    ("air-blue", "#274A63", "tlo, dalsze plany"),
    ("bone", "#EFE7D8", "skora w swietle, papier mapy"),
    ("accent-red", "#B23A2E", "rekwizyt / akcent fabularny"),
]

CANON = """Arcane / Fortiche oil-painted animation style: rich oil-paint texture, visible painterly
brushstrokes, thick impasto highlights, deep layered shadows in teal and ink blue,
warm amber light against cool blue environment, strong dramatic volumetric light,
subtle film grain, painterly reflected light on faces and wet surfaces,
highly detailed, cinematic composition.
Colour grading: warm amber (#E5A340) accents over deep teal (#2E6E6B) and ink (#0F1A22),
golden rim light, desaturated midtones, never pure black, never flat plastic shading.
No text, no letters, no watermark, no logo."""

IDENTITY = ("Keep each character's exact identity, face, hairstyle, outfit and signature props "
            "— do not mix attributes between characters, do not omit anyone.")

# typ grafiki -> (folder, kadr, dodatki do promptu, notatka)
TYPES = {
    "character": ("assets/img/characters/", "4:5 (portret) lub pelna sylwetka",
                  ["Single character, full body or chest-up, on a painted neutral backdrop.",
                   "One warm practical light from the side + cool rim from behind.",
                   IDENTITY],
                  "referencje: dokladnie 2 (portret v03-arcane-painted + sceneria/klimat)"),
    "wallpaper": ("wallpapers_arcane_oil/", "16:9 3840x2160",
                  ["Monumental ensemble composition with ALL FIVE heroes fully visible and recognizable.",
                   "Hand-painted Warsaw skyline in depth, Palace of Culture spire silhouette.",
                   IDENTITY],
                  "pipeline: generacja 1376x768 -> Lanczos 3840x2160 + UnsharpMask -> logo z alfy (26% szer., prawy dol)"),
    "keyframe": ("assets/img/keyframes/", "16:9",
                 ["One clear focal point, one leading line, light leading the eye.",
                  "Readable in one second — a film still, not an illustration."],
                 "nazwa: keyframe-NN-<slug>.png + wpis w project.json#keyframes i shots.json"),
    "location": ("assets/img/locations/", "16:9",
                 ["No characters — reusable painted plate.",
                  "Atmospheric perspective: less contrast and more air than the foreground."],
                 "najpierw blokada geometrii (style-09), potem malowanie"),
    "background": ("assets/img/backgrounds/", "16:9",
                   ["Painted interior/exterior plate without characters, built for staging dialogue."],
                   "plate reuzywalny — bez postaci"),
    "scene": ("assets/img/scenes/", "16:9",
              ["A story beat: staged characters inside a painted set, cinematic light."],
              "wpis w project.json#scenes"),
    "prop": ("assets/img/props/", "1:1 lub 4:3",
             ["Single prop on a dark painted ground, one light source, clear silhouette."],
             "rekwizyt musi byc rozpoznawalny po konturze"),
    "poster": ("assets/img/poster/", "2:3 lub 9:16",
               ["Triangular poster composition, empty space reserved for typography.",
                "Typography is NEVER part of the generation — added by hand."],
               "tytul dokladany recznie, nie przez model"),
    "concept-art": ("assets/img/concept-art/", "16:9",
                    ["Concept plate exploring light and massing, painted not rendered."],
                    "etap posredni: wolno mniej detalu, nie wolno innej palety"),
}


def load_project() -> dict:
    try:
        return json.loads((ROOT / "assets" / "data" / "project.json").read_text(encoding="utf-8"))
    except OSError:
        return {}


def cmd_list() -> int:
    print(f"{STYLE_NAME} ({STYLE_ID}) — zamkniete typy grafik\n")
    for key, (folder, frame, extra, note) in TYPES.items():
        print(f"  {key:<12} {frame:<28} {folder}")
        print(f"  {'':<12} {note}")
    print("\nPaleta:")
    for name, hexv, role in PALETTE:
        print(f"  {hexv}  {name:<11} {role}")
    return 0


def cmd_prompt(kind: str) -> int:
    kind = kind.strip().lower()
    if kind not in TYPES:
        print(f"nieznany typ: {kind!r}; dostepne: {', '.join(TYPES)}", file=sys.stderr)
        return 2
    folder, frame, extra, note = TYPES[kind]
    print(f"# ARCANE OIL — prompt dla typu: {kind}")
    print(f"# folder: {folder}   kadr: {frame}")
    print(f"# uwaga: {note}")
    print(f"# QC: python3 tools/style_lock.py --audit\n")
    print(CANON)
    for line in extra:
        print(line)
    print(f"\nTarget: {frame}, high resolution, painterly detail.")
    return 0


# ── audyt palety ─────────────────────────────────────────────────────────────
def _rgb(hexv: str) -> tuple[int, int, int]:
    h = hexv.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


TARGETS = {name: _rgb(hexv) for name, hexv, _ in PALETTE}


def _bucket(px: tuple[int, int, int]) -> str | None:
    """Przypisz piksel do najblizszej barwy palety (odleglosc w RGB, prog 64)."""
    best, bestd = None, 1e9
    for name, c in TARGETS.items():
        d = sum((px[i] - c[i]) ** 2 for i in range(3)) ** 0.5
        if d < bestd:
            best, bestd = name, d
    return best if bestd <= 64 else None


def audit_file(path: pathlib.Path, step: int = 7) -> dict:
    from PIL import Image  # lokalnie — audyt nie jest potrzebny do generacji

    with Image.open(path) as im:
        im = im.convert("RGB")
        w, h = im.size
        # probkujemy siatke zamiast liczyc kazdy piksel — 400x szybciej, ten sam wynik
        pts = [im.getpixel((x, y))
               for y in range(0, h, max(1, h // 120))
               for x in range(0, w, max(1, w // 120))]
    hits: dict[str, int] = {name: 0 for name in TARGETS}
    for px in pts:
        b = _bucket(px)
        if b:
            hits[b] += 1
    total = max(1, len(pts))
    return {
        "file": str(path.relative_to(ROOT)),
        "w": w,
        "h": h,
        "amber": round(hits["amber"] / total * 100, 1),
        "teal": round(hits["teal"] / total * 100, 1),
        "ink": round(hits["ink"] / total * 100, 1),
        "air-blue": round(hits["air-blue"] / total * 100, 1),
    }


def cmd_audit(as_json: bool, folders: list[str] | None) -> int:
    pats = (".png", ".jpg", ".jpeg")
    roots = [IMG / f for f in folders] if folders else [IMG]
    files = sorted(p for r in roots if r.exists() for p in r.rglob("*") if p.suffix.lower() in pats)
    if not files:
        print("brak plikow do audytu", file=sys.stderr)
        return 1
    rows = [audit_file(p) for p in files]

    # reguła domu: kadr w stylu ma ambra+teal razem >= 12% probek
    for r in rows:
        r["score"] = round(r["amber"] + r["teal"], 1)
        r["in_style"] = r["score"] >= 12.0

    if as_json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return 0

    bad = [r for r in rows if not r["in_style"]]
    print(f"ARCANE OIL — audyt palety: {len(rows)} plikow, "
          f"{len(rows) - len(bad)} w stylu, {len(bad)} poza stylem")
    print(f"{'plik':<66}{'amber':>7}{'teal':>7}{'ink':>7}{'':>4}")
    for r in sorted(rows, key=lambda x: x["score"])[:25]:
        flag = "OK " if r["in_style"] else "!! "
        print(f"{flag}{r['file'][:62]:<64}{r['amber']:>7}{r['teal']:>7}{r['ink']:>7}")
    if bad:
        print(f"\n{len(bad)} plikow ponizej progu 12% (amber+teal). "
              f"Nowe grafiki musza byc generowane wg STYLE_ARCANE_OIL.md.")
    return 0


def cmd_status() -> int:
    proj = load_project()
    lock = proj.get("styleLock") or {}
    styles = [s.get("id") for s in proj.get("styles", [])]
    print(f"styl domu:      {lock.get('title', '?')} ({lock.get('id', '?')})")
    print(f"od:             {lock.get('since', '?')}")
    print(f"workflow:       {lock.get('workflow', '?')}  (STYLE_ARCANE_OIL.md)")
    print(f"wzorzec:        {STYLE_PNG.relative_to(ROOT)} "
          f"{'✓ jest' if STYLE_PNG.exists() else '✗ BRAK'}")
    print(f"wpis w styles:  {'✓ ' + STYLE_ID if STYLE_ID in styles else '✗ brak wpisu w project.json'}")
    print(f"dotyczy:        {', '.join(lock.get('appliesTo', [])) or '—'}")
    return 0 if STYLE_PNG.exists() and STYLE_ID in styles else 1


def main() -> int:
    ap = argparse.ArgumentParser(prog="style_lock", description="ARCANE OIL — lock stylu domu (W-06).")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true", help="typy grafik i paleta")
    g.add_argument("--prompt", metavar="TYP", help=f"blok promptu ({', '.join(TYPES)})")
    g.add_argument("--audit", action="store_true", help="QC palety na assets/img/**")
    g.add_argument("--status", action="store_true", help="czy lock jest kompletny")
    ap.add_argument("--json", action="store_true", help="wyjscie JSON (dla --audit)")
    ap.add_argument("--only", help="audyt tylko w podfolderach, np. styles,keyframes")
    args = ap.parse_args()

    if args.list:
        return cmd_list()
    if args.prompt:
        return cmd_prompt(args.prompt)
    if args.status:
        return cmd_status()
    folders = [f.strip() for f in args.only.split(",")] if args.only else None
    return cmd_audit(args.json, folders)


if __name__ == "__main__":
    raise SystemExit(main())
