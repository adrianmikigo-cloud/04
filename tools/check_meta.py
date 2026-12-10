#!/usr/bin/env python3
"""S-38 — bramka metadanych stron (`check_meta.py`).

Sprawdza każdą opublikowaną stronę HTML pod kątem metadanych, których nie
pilnuje żaden inny check:

  1. title      — obecny, ≥ 10 znaków, unikalny w całym serwisie
  2. description— `meta name="description"`, 40–300 znaków
  3. lang       — atrybut `lang` na `<html>`
  4. h1         — dokładnie jeden `<h1>` na stronę (widoczny lub sr-only)
  5. canonical  — obecny, dokładnie pod bazą Pages i ścieżką pliku
                  (`index.html` → katalog z ukośnikiem, reszta jak w repo)
  6. og:title   — obecny, niepusty (social preview)

Użycie:

    python3 tools/check_meta.py            # kontrola (kod wyjścia 1 = błąd)
    python3 tools/check_meta.py --fix      # dopisuje brakujące canonical/og:*
                                           # (idempotentne — drugie uruchomienie
                                           #  nie zmienia plików)
    python3 tools/check_meta.py --json     # raport maszynowy

`--fix` uzupełnia tylko mechaniczne braki (canonical, og:title, og:description).
Treści (description, tytuły, h1) wymagają decyzji człowieka — bramka je zgłasza.

Konwencja canonical (zgodna z istniejącymi stronami):

    https://adrianmikigo-cloud.github.io/04/                     dla index.html
    https://adrianmikigo-cloud.github.io/04/<katalog>/           dla */index.html
    https://adrianmikigo-cloud.github.io/04/<plik>.html          dla plików

Zarejestrowany jako S-38 w WORKFLOW_REGISTRY.md §C; krok CI przed deployem.
"""

import argparse
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://adrianmikigo-cloud.github.io/04/"
SKIP_DIRS = {".git", ".pages-out", "node_modules", ".venv", "__pycache__", ".arena"}
DESC_MIN, DESC_MAX = 40, 300
TITLE_MIN = 10

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
DESC_RE = re.compile(
    r"""<meta[^>]+name=["']description["'][^>]+content=["'](.*?)["']"""
    r"""|<meta[^>]+content=["'](.*?)["'][^>]+name=["']description["']""",
    re.I | re.S,
)
LANG_RE = re.compile(r"""<html[^>]+lang=["']([^"']+)["']""", re.I)
H1_RE = re.compile(r"<h1[\s>]", re.I)
CANON_RE = re.compile(r"""<link[^>]+rel=["']canonical["'][^>]+href=["']([^"']+)["']""", re.I)
OG_TITLE_RE = re.compile(r"""<meta[^>]+property=["']og:title["'][^>]+content=["']([^"']*)["']""", re.I)
OG_DESC_RE = re.compile(r"""<meta[^>]+property=["']og:description["'][^>]+content=["']([^"']*)["']""", re.I)


def walk_html():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            if name.endswith(".html"):
                yield os.path.join(dirpath, name)


def rel(page):
    return os.path.relpath(page, ROOT).replace(os.sep, "/")


def expected_canonical(r):
    """Canonical zgodny z konwencją istniejących stron."""
    if r == "index.html":
        return BASE
    if r.endswith("/index.html"):
        return BASE + r[: -len("index.html")]
    return BASE + r


def check_page(page, r):
    """Zwraca listę błędów (komunikat bez ścieżki) dla jednej strony."""
    with open(page, encoding="utf-8", errors="replace") as fh:
        html = fh.read()
    errors = []

    m = TITLE_RE.search(html)
    title = m.group(1).strip() if m else ""
    if not title:
        errors.append("brak <title>")
    elif len(title) < TITLE_MIN:
        errors.append(f"<title> za krótki ({len(title)} < {TITLE_MIN})")

    m = DESC_RE.search(html)
    desc = (m.group(1) or m.group(2) or "").strip() if m else ""
    if not desc:
        errors.append("brak meta description")
    elif not (DESC_MIN <= len(desc) <= DESC_MAX):
        errors.append(f"meta description poza zakresem {DESC_MIN}–{DESC_MAX} ({len(desc)})")

    if not LANG_RE.search(html):
        errors.append("brak lang na <html>")

    h1s = len(H1_RE.findall(html))
    if h1s == 0:
        errors.append("brak <h1>")
    elif h1s > 1:
        errors.append(f"{h1s} × <h1> (dopuszczalny dokładnie jeden)")

    m = CANON_RE.search(html)
    want = expected_canonical(r)
    if not m:
        errors.append("brak link rel=canonical")
    elif m.group(1) != want:
        errors.append(f"canonical != {want} (jest: {m.group(1)})")

    m = OG_TITLE_RE.search(html)
    if not m:
        errors.append("brak og:title")
    elif not m.group(1).strip():
        errors.append("og:title pusty")

    return errors, title, desc


def add_before_head_end(html, snippet):
    """Wstawia tuż przed </head>; idempotentne — jeśli fragment już jest, nic nie robi."""
    if snippet in html:
        return html, False
    m = re.search(r"</head\s*>", html, re.I)
    if not m:
        return html, False
    indent = "\n" if "\n" in html[max(0, m.start() - 200):m.start()] else ""
    return html[: m.start()] + snippet + indent + html[m.start():], True


def og_escape(s):
    return s.replace("&", "&amp;").replace('"', "&quot;")


def fix_page(page, r, title, desc):
    """Dopuszcza canonical i og:*, jeśli brakuje. Zwraca listę dodanych rzeczy."""
    with open(page, encoding="utf-8", errors="replace") as fh:
        html = fh.read()
    added = []

    if not CANON_RE.search(html):
        html, ok = add_before_head_end(
            html, f'<link rel="canonical" href="{expected_canonical(r)}">')
        if ok:
            added.append("canonical")

    if title and not OG_TITLE_RE.search(html):
        html, ok = add_before_head_end(
            html, f'<meta property="og:title" content="{og_escape(title)}">')
        if ok:
            added.append("og:title")

    if desc and not OG_DESC_RE.search(html):
        html, ok = add_before_head_end(
            html, f'<meta property="og:description" content="{og_escape(desc)}">')
        if ok:
            added.append("og:description")

    if added:
        with open(page, "w", encoding="utf-8") as fh:
            fh.write(html)
    return added


def main():
    ap = argparse.ArgumentParser(description="S-38 — bramka metadanych stron")
    ap.add_argument("--fix", action="store_true",
                    help="dopisuje brakujące canonical/og:* (idempotentne)")
    ap.add_argument("--json", action="store_true", help="raport maszynowy")
    ap.add_argument("--quiet", action="store_true", help="tylko problemy")
    args = ap.parse_args()

    pages = sorted(walk_html())
    results = {}
    titles = {}
    fixed = {}

    for page in pages:
        r = rel(page)
        errors, title, desc = check_page(page, r)
        if title:
            titles.setdefault(title, []).append(r)
        if args.fix and errors:
            added = fix_page(page, r, title, desc)
            if added:
                fixed[r] = added
                errors, title, desc = check_page(page, r)  # ponownie po fixie
        results[r] = errors

    # duplikaty tytułów — zawsze błąd, niezależnie od strony
    for title, where in titles.items():
        if len(where) > 1:
            for r in where:
                results[r].append(f"zdublowany <title>: {title!r} ({', '.join(where)})")

    bad = {r: e for r, e in results.items() if e}

    if args.json:
        print(json.dumps({
            "pages": len(pages),
            "errors": len(bad),
            "fixed": fixed,
            "details": bad,
        }, ensure_ascii=False, indent=2))
        return 1 if bad else 0

    if not args.quiet:
        print("S-38 — bramka metadanych stron\n")
        if fixed:
            for r, added in fixed.items():
                print(f"  ~ {r}: dopisano {', '.join(added)}")
        print(f"  strony {len(pages)}   błędy {len(bad)}")

    for r in sorted(bad):
        print(f"  ✗ {r}")
        for e in bad[r]:
            print(f"      - {e}")

    if bad:
        print(f"\n{len(bad)} stron z błędami metadanych — "
              "treści napraw ręcznie, braki mechaniczne: --fix")
        return 1
    if not args.quiet:
        print("\nwszystkie metadane OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
