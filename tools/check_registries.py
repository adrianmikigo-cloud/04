#!/usr/bin/env python3
"""S-40 — spójność rejestrów: nav.json ↔ PROJECTS.md ↔ README.md (`check_registries.py`).

Rejestry żyją w trzech miejscach i dotąd nic ich nie spięwało (audyt
2026-12-10, P7): `assets/data/nav.json` (kanon modułów, 33 wpisy),
`PROJECTS.md` (rejestr marek i adresów) i tabela live w `README.md`.
Nowy moduł dopisany tylko w jednym z nich przechodził wszystkie bramki.

Sprawdzania (błąd = kod 1):

  1. każdy `href` w nav.json wskazuje na istniejący plik;
  2. `id` i `href` w nav.json są unikalne, `baseUrl` zgodne z bazą Pages;
  3. każdy link `github.io/04/…` w PROJECTS.md i README.md resolves do
     istniejącego pliku (po ucięciu `?query`/`#hash`);
  4. każdy taki plik jest zarejestrowany w nav.json (rejestr marki bez
     wpisu modułu = rozjazd).

Ostrzeżenie (nie blokuje): wpisy `legacy` w nav.json — „kandydaci do
scalenia" bez planu; audyt prosi o decyzję (scalić albo usunąć status).

Użycie:

    python3 tools/check_registries.py           # kontrola
    python3 tools/check_registries.py --json    # raport maszynowy

Zarejestrowany jako S-40 w WORKFLOW_REGISTRY.md §C; krok CI w tests.yml.
"""

import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAV = os.path.join(ROOT, "assets", "data", "nav.json")
BASE = "https://adrianmikigo-cloud.github.io/04/"
LINK_RE = re.compile(r"https://adrianmikigo-cloud\.github\.io/04/([^\s)\]>'\"`#]*)")


def resolve(path):
    """Ścieżka z linku Pages → ścieżka pliku w repo (albo None)."""
    path = path.split("?")[0].split("#")[0]
    if path == "":
        return "index.html"
    if path.endswith("/"):
        return path + "index.html"
    return path


def main():
    ap = argparse.ArgumentParser(description="S-40 — spójność rejestrów")
    ap.add_argument("--json", action="store_true", help="raport maszynowy")
    args = ap.parse_args()

    errors, warnings = [], []

    # ── nav.json ────────────────────────────────────────────────────────
    try:
        nav = json.load(open(NAV, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"✗ nav.json nieczytelny: {exc}", file=sys.stderr)
        return 1

    modules = nav.get("modules", [])
    hrefs = [m.get("href", "") for m in modules]
    ids = [m.get("id", "") for m in modules]

    if nav.get("baseUrl") != BASE:
        errors.append(f"nav.json baseUrl != {BASE} (jest: {nav.get('baseUrl')})")

    seen_id, seen_href = set(), set()
    for m in modules:
        mid, href = m.get("id", ""), m.get("href", "")
        if mid in seen_id:
            errors.append(f"nav.json: zdublowane id {mid!r}")
        seen_id.add(mid)
        if href in seen_href:
            errors.append(f"nav.json: zdublowany href {href!r}")
        seen_href.add(href)
        if not os.path.isfile(os.path.join(ROOT, href)):
            errors.append(f"nav.json: {mid} → {href} nie istnieje na dysku")
        if m.get("status") == "legacy":
            warnings.append(f"nav.json: {mid} ({href}) ma status legacy — "
                            "scalić albo zdjąć status")

    nav_set = set(hrefs)

    # ── PROJECTS.md i README.md ─────────────────────────────────────────
    for doc in ("PROJECTS.md", "README.md"):
        text = open(os.path.join(ROOT, doc), encoding="utf-8").read()
        for raw in LINK_RE.findall(text):
            target = resolve(raw)
            if not os.path.isfile(os.path.join(ROOT, target)):
                errors.append(f"{doc}: link …/04/{raw} → {target} nie istnieje")
            elif target not in nav_set:
                errors.append(f"{doc}: {target} nie jest zarejestrowany "
                              "w assets/data/nav.json")

    # ── raport ──────────────────────────────────────────────────────────
    if args.json:
        print(json.dumps({
            "modules": len(modules),
            "errors": errors,
            "warnings": warnings,
        }, ensure_ascii=False, indent=2))
        return 1 if errors else 0

    print(f"S-40 — rejestry: nav.json {len(modules)} modułów, "
          f"PROJECTS.md + README.md sprawdzone")
    for w in warnings:
        print(f"  ⚠ {w}")
    if errors:
        print()
        for e in errors:
            print(f"  ✗ {e}")
        print(f"\n{len(errors)} rozjazdów rejestrów — wpisy są wiążące "
              "(nav.json = kanon, PROJECTS/README muszą na nie wskazywać)")
        return 1
    print(f"  ✓ spójne ({len(warnings)} ostrzeżeń legacy)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
