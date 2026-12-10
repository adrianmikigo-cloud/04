#!/usr/bin/env python3
"""S-37 — graf linków, prawdziwe sieroty (`check_link_graph.py`).

BFS od `index.html` po statycznych `href` na wszystkich stronach HTML.
Każda opublikowana strona musi być osiągalna z `index.html` — inaczej
użytkownik wchodzący na `/04/` nigdy do niej nie dojdzie (tylko wpisem URL-a).

Dlaczego osobne narzędzie, skoro `check_site.py` ma check „sieroty":
ten w `check_site` seeduje listę powiązanych z `assets/data/nav.json`
(rejestr modułów), a nav.json nie jest renderowany przez żadną stronę —
zielony wynik nie znaczy „istnieje ścieżka nawigacji". S-37 liczy
wyłącznie realne linki w HTML i jest surowsze.

Obsługa (zgodna z serwisem na GitHub Pages):
  - prefiks `/04/` (adres projektu) i ścieżki względne,
  - linki katalogowe (`book/` → `book/index.html`),
  - `?query` i `#hash` odcinane,
  - linki zewnętrzne, `mailto:`, `data:`, `#` — pomijane,
  - cele niebędące stronami HTML (PDF, obrazy, JSON) — pomijane.

Użycie:

    python3 tools/check_link_graph.py            # kontrola (kod 1 = strona poza grafem)
    python3 tools/check_link_graph.py --list     # statystyka grafu
    python3 tools/check_link_graph.py --json     # raport maszynowy

Zarejestrowany jako S-37 w WORKFLOW_REGISTRY.md §C; krok CI przed deployem.
"""

import argparse
import json
import os
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", ".pages-out", "node_modules", ".venv", "__pycache__", ".arena"}
START = "index.html"

HREF_RE = re.compile(r"""(?:href)\s*=\s*["']([^"']+)["']""", re.I)


def walk_html():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            if name.endswith(".html"):
                out.append(os.path.relpath(os.path.join(dirpath, name), ROOT)
                           .replace(os.sep, "/"))
    return sorted(out)


def resolve(base_page, href):
    """href → ścieżka pliku w repo albo None (nie jest linkiem do strony)."""
    href = href.strip()
    if not href or href.startswith(("#", "data:", "javascript:", "mailto:", "tel:")):
        return None
    parts = urlsplit(href)
    if parts.scheme or parts.netloc:          # http(s)://, //cdn…
        return None
    path = unquote(parts.path)
    if not path:
        return None
    if path.startswith("/04/"):               # prefiks projektu GitHub Pages
        path = path[4:]
    elif path.startswith("/"):
        path = path[1:]
    base_dir = os.path.dirname(base_page)
    is_dir = path.endswith("/")
    target = os.path.normpath(os.path.join(base_dir, path)).replace(os.sep, "/")
    while target.startswith("./"):
        target = target[2:]
    if target.startswith("../") or target == "..":
        return None                            # wychodzi poza repo — pomijamy
    if is_dir and not target.endswith("/"):
        target += "/"                          # normpath obcina końcowy /
    if target.endswith("/"):
        target += "index.html"
    return target


def main():
    ap = argparse.ArgumentParser(description="S-37 — graf linków stron")
    ap.add_argument("--list", action="store_true", help="statystyka grafu")
    ap.add_argument("--json", action="store_true", help="raport maszynowy")
    ap.add_argument("--quiet", action="store_true", help="tylko problemy")
    args = ap.parse_args()

    pages = set(walk_html())
    if START not in pages:
        print(f"✗ brak strony startowej {START}", file=sys.stderr)
        return 1

    # graf: strona → zbiór stron, do których linkuje (tylko cele istniejące w repo)
    edges = {}
    for page in sorted(pages):
        with open(os.path.join(ROOT, page), encoding="utf-8", errors="replace") as fh:
            html = fh.read()
        targets = set()
        for href in HREF_RE.findall(html):
            t = resolve(page, href)
            if t and t in pages:
                targets.add(t)
        edges[page] = targets

    # BFS od index.html
    seen, stack = set(), [START]
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        stack.extend(edges.get(cur, ()))

    unreachable = sorted(pages - seen)
    # strony bez ani jednego linku wchodzącego (informacyjnie — podzbiór unreachable)
    incoming = {p: 0 for p in pages}
    for src in edges:
        for dst in edges[src]:
            incoming[dst] += 1
    no_incoming = sorted(p for p in pages if incoming[p] == 0 and p != START)

    if args.json:
        print(json.dumps({
            "pages": len(pages),
            "reachable": len(seen),
            "unreachable": unreachable,
            "no_incoming": no_incoming,
            "edges": sum(len(v) for v in edges.values()),
        }, ensure_ascii=False, indent=2))
        return 1 if unreachable else 0

    if args.list:
        print(f"strony {len(pages)}  osiągalne {len(seen)}  "
              f"linki {sum(len(v) for v in edges.values())}")
        print(f"bez linku wchodzącego: {len(no_incoming)}")
        for p in no_incoming:
            print(f"    {p}")
        return 1 if unreachable else 0

    if unreachable:
        if not args.quiet:
            print("S-37 — graf linków\n")
            print(f"  strony {len(pages)}   osiągalne z {START}: {len(seen)}   "
                  f"poza grafem: {len(unreachable)}\n")
        for p in unreachable:
            print(f"  ✗ {p} — brak ścieżki nawigacji z {START}")
        print(f"\n{len(unreachable)} stron poza grafem. Podlinkuj je (np. stopka "
              "index.html), albo — jeśli strona ma być tylko pod direct-URL — "
              "usuń wpis z publikacji i z nav.json.")
        return 1

    if not args.quiet:
        print(f"S-37 — graf linków: {len(pages)}/{len(pages)} stron osiągalnych "
              f"z {START} — OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
