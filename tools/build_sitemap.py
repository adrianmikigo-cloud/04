#!/usr/bin/env python3
"""S-39 — sitemap.xml i robots.txt dla całego serwisu (`build_sitemap.py`).

Do tej pory jedyny sitemap w repo to `warsaw-map/miejsce/sitemap.xml`
(47 stron miejsc) — 94-stronicowy serwis był dla robotów w dużej mierze
niewidoczny, a `robots.txt` nie istniał w ogóle (audyt 2026-12-10, P3).

Narzędzie generuje w root repo:

  sitemap.xml   — każda opublikowana strona HTML (ten sam zbiór, który
                  pilnuje S-37 `check_link_graph.py`), z konwencją adresów
                  zgodną z `canonical` w S-38:
                    index.html        → …/04/
                    <katalog>/index   → …/04/<katalog>/
                    <plik>.html       → …/04/<plik>.html
  robots.txt    — Allow: / + link do sitemapu

Wyłączenia: `warsaw-map/admin.html` (panel administracyjny — nie jest
materiałem do indeksowania). Świadomie bez `lastmod`: generator nie ma
prawdziwej daty modyfikacji strony, a zmyślona jest gorsza od braku
(ta sama zasada co w `build_place_pages.sitemap`).

Użycie:

    python3 tools/build_sitemap.py           # zapisz sitemap.xml + robots.txt
    python3 tools/build_sitemap.py --check   # czy pliki na dysku są aktualne
    python3 tools/build_sitemap.py --json    # raport maszynowy

Zarejestrowany jako S-39 w WORKFLOW_REGISTRY.md §C; kroki CI w tests.yml
(--check) i pages.yml (build + --check).
"""

import argparse
import json
import os
import sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://adrianmikigo-cloud.github.io/04/"
SKIP_DIRS = {".git", ".pages-out", "node_modules", ".venv", "__pycache__", ".arena"}
EXCLUDE = {"warsaw-map/admin.html"}          # panel administracyjny
SITEMAP = os.path.join(ROOT, "sitemap.xml")
ROBOTS = os.path.join(ROOT, "robots.txt")


def walk_html():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            if name.endswith(".html"):
                rel = os.path.relpath(os.path.join(dirpath, name), ROOT).replace(os.sep, "/")
                if rel not in EXCLUDE:
                    out.append(rel)
    return sorted(out)


def page_url(rel):
    """Konwencja canonical S-38 (index → katalog z ukośnikiem)."""
    if rel == "index.html":
        return BASE
    if rel.endswith("/index.html"):
        return BASE + rel[: -len("index.html")]
    return BASE + rel


def esc(url):
    # ścieżki w repo są ASCII, ale % na wszelki wypadek dla spacji i znaków rezerwowych
    return quote(url, safe=":/?&=#%+")


def build_sitemap(pages):
    urls = "".join(
        f"  <url><loc>{esc(page_url(rel))}</loc></url>\n" for rel in pages
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls +
        "</urlset>\n"
    )


def build_robots():
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {BASE}sitemap.xml\n"
    )


def main():
    ap = argparse.ArgumentParser(description="S-39 — sitemap.xml + robots.txt")
    ap.add_argument("--check", action="store_true",
                    help="nie zapisuj; sprawdź aktualność plików na dysku")
    ap.add_argument("--json", action="store_true", help="raport maszynowy")
    args = ap.parse_args()

    pages = [p for p in walk_html()]
    sitemap = build_sitemap(pages)
    robots = build_robots()

    stale = []
    if not os.path.isfile(SITEMAP) or open(SITEMAP, encoding="utf-8").read() != sitemap:
        stale.append("sitemap.xml")
    if not os.path.isfile(ROBOTS) or open(ROBOTS, encoding="utf-8").read() != robots:
        stale.append("robots.txt")

    if args.json:
        print(json.dumps({
            "pages": len(pages),
            "excluded": sorted(EXCLUDE),
            "stale": stale,
        }, ensure_ascii=False, indent=2))
        return 1 if (args.check and stale) else 0

    if args.check:
        if stale:
            print(f"sitemap/robots nieaktualne: {', '.join(stale)} — "
                  "uruchom tools/build_sitemap.py")
            return 1
        print(f"sitemap.xml i robots.txt aktualne ({len(pages)} stron, "
              f"wyłączone: {', '.join(sorted(EXCLUDE)) or '—'})")
        return 0

    with open(SITEMAP, "w", encoding="utf-8") as fh:
        fh.write(sitemap)
    with open(ROBOTS, "w", encoding="utf-8") as fh:
        fh.write(robots)
    print(f"✓ sitemap.xml ({len(pages)} URL-i) + robots.txt — wyłączone: "
          f"{', '.join(sorted(EXCLUDE)) or '—'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
