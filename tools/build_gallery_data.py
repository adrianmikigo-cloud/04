#!/usr/bin/env python3
"""Odświeża listę grafik w galerii `podglad-galezi.html` (S-34).

Galeria była kiedyś zaszytą na sztywno listą 266 pozycji — po dodaniu nowych
grafik została w tyle i obrazki „nie wczytywały się”, bo wpisy pokazywały
ścieżki do plików, których na Pages nie ma.

Ten skrypt czyta **dysk** (assets/img/) + allow-listę Pages i przepisuje blok
`const GRAFIKI = [...]` w stronie. Uruchamiaj po każdej nowej grafice:

    python3 tools/build_gallery_data.py            # przepisz dane
    python3 tools/build_gallery_data.py --check    # CI: czy aktualne
    python3 tools/build_gallery_data.py --stats    # tylko liczby
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
PAGE = ROOT / "podglad-galezi.html"
KEEP = ROOT / "tools" / "pages-keep-png.txt"
EXTS = {".png", ".jpg", ".jpeg"}


def published() -> set[str]:
    return {l.strip() for l in KEEP.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")}


def rows() -> list[dict]:
    keep = published()
    out = []
    for p in sorted(IMG.rglob("*")):
        if p.suffix.lower() not in EXTS:
            continue
        rel = p.relative_to(IMG).as_posix()
        stem = rel.rsplit(".", 1)[0]
        relrepo = p.relative_to(ROOT).as_posix()
        out.append({
            "f": relrepo,
            "rel": rel,
            "cat": rel.split("/")[0] if "/" in rel else "root",
            "name": p.name,
            "thumb": f"assets/thumbs/{stem}.webp",
            "webp": f"assets/img-webp/{stem}.webp",
            "page": relrepo in keep,
            "date": "2026-12-09",
            "style": "arcane-oil" if ("style-11" in rel or "arcane" in rel) else "",
        })
    return out


def block(data: list[dict]) -> str:
    return "const GRAFIKI = " + json.dumps(data, ensure_ascii=False, separators=(", ", ": ")) + ";\n"


def main() -> int:
    ap = argparse.ArgumentParser(prog="build_gallery_data", description="Dane galerii grafik (S-34).")
    ap.add_argument("--check", action="store_true", help="nie zapisuj; sprawdź aktualność")
    ap.add_argument("--stats", action="store_true", help="tylko liczby")
    args = ap.parse_args()

    data = rows()
    missing = [r["webp"] for r in data if not (ROOT / r["webp"]).exists()]
    stats = {
        "obrazów": len(data),
        "kategorie": len({r["cat"] for r in data}),
        "PNG na Pages": sum(1 for r in data if r["page"]),
        "bez WebP": len(missing),
    }
    if args.stats:
        print(json.dumps(stats, ensure_ascii=False, indent=2))
        for m in missing[:10]:
            print("  brak:", m)
        return 0

    html = PAGE.read_text(encoding="utf-8")
    new_block = block(data)
    m = re.search(r"const GRAFIKI = \[.*?\];\n", html, re.S)
    if not m:
        print("nie znalazłem bloku `const GRAFIKI = [...]` w podglad-galezi.html", file=sys.stderr)
        return 1

    fresh = html[:m.start()] + new_block + html[m.end():]
    # licznik w selektorze kategorii
    fresh = re.sub(r'<option value="">Wszystkie \(\d+\)</option>',
                   f'<option value="">Wszystkie ({len(data)})</option>', fresh)

    if args.check:
        ok = fresh == html
        print(f"galeria: {stats['obrazów']} grafik, {stats['kategorie']} kategorii, "
              f"{stats['PNG na Pages']} PNG na Pages")
        if not ok:
            print("podglad-galezi.html nieaktualny — uruchom tools/build_gallery_data.py")
        return 0 if ok else 1

    PAGE.write_text(fresh, encoding="utf-8")
    print(f"✓ galeria odświeżona: {stats['obrazów']} grafik, {stats['kategorie']} kategorii, "
          f"{stats['PNG na Pages']} PNG na Pages, brak WebP: {stats['bez WebP']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
