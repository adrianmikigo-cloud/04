#!/usr/bin/env python3
"""WARSAW MAP — kanon kadrów (`assets/data/shots.json`).

Jedno źródło prawdy o kadrach kluczowych: numer, tytuły PL/EN, opisy i ścieżki
(webp do wyświetlania, png jako master). Strony nie trzymają już danych w HTML —
ładują ten plik, więc nowy kadr dodany do `project.json` pojawia się na stronie
sam, bez ręcznej edycji 800 linii markupu.

    python3 tools/build_shots.py           # zapisz assets/data/shots.json
    python3 tools/build_shots.py --check   # tylko sprawdź, czy plik jest aktualny
    python3 tools/build_shots.py --print   | head   - podgląd JSON na stdout

Źródło: `assets/data/project.json` → `keyframes[]` (112 wpisów).
Master PNG bywa nieobecny (odzieżony z repo, zostaje tylko pochodna WebP), więc
pole `hasMaster` mówi wprost, czy oryginał jest na dysku.
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = os.path.join("assets", "data", "project.json")
OUT = os.path.join("assets", "data", "shots.json")


def _rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def build():
    with open(os.path.join(ROOT, PROJECT), encoding="utf-8") as fh:
        project = json.load(fh)

    shots = []
    for n, k in enumerate(project.get("keyframes", []), start=1):
        png_rel = os.path.join("assets", "img", k["file"]).replace(os.sep, "/")
        webp_rel = os.path.join("assets", "img-webp", k["file"]).replace(os.sep, "/")
        webp_rel = os.path.splitext(webp_rel)[0] + ".webp"
        shots.append({
            "n": n,
            "id": k.get("id", ""),
            "title": k.get("title", ""),
            "title_pl": k.get("title_pl", ""),
            "note": k.get("note", ""),
            "note_pl": k.get("note_pl", ""),
            "webp": webp_rel,
            "png": png_rel if os.path.isfile(os.path.join(ROOT, png_rel)) else None,
            "hasMaster": os.path.isfile(os.path.join(ROOT, png_rel)),
        })

    payload = {
        "schemaVersion": 1,
        "site": "WARSAW MAP",
        "generatedFrom": "assets/data/project.json#keyframes",
        "count": len(shots),
        "note": "Generowane przez tools/build_shots.py — nie edytuj ręcznie.",
        "shots": shots,
    }
    missing = [s["webp"] for s in shots if not os.path.isfile(os.path.join(ROOT, s["webp"]))]
    return payload, missing


def main():
    ap = argparse.ArgumentParser(prog="build_shots",
                                 description="Buduj kanon kadrów WARSAW MAP.")
    ap.add_argument("--check", action="store_true",
                    help="nie zapisuj; wyjdź 1, gdy plik jest nieaktualny")
    ap.add_argument("--print", action="store_true", help="wypisz JSON na stdout")
    args = ap.parse_args()

    payload, missing = build()
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"

    if args.print:
        sys.stdout.write(text)
        return 0

    if missing:
        print(f"✗ {len(missing)} pochodnych WebP nie istnieje na dysku:")
        for item in missing[:5]:
            print(f"    {item}")
        return 1

    current = None
    if os.path.isfile(os.path.join(ROOT, OUT)):
        with open(os.path.join(ROOT, OUT), encoding="utf-8") as fh:
            current = fh.read()

    if current == text:
        print(f"✓ {OUT} aktualny ({payload['count']} kadrów)")
        return 0

    if args.check:
        print(f"✗ {OUT} jest nieaktualny — uruchom python3 tools/build_shots.py")
        return 1

    with open(os.path.join(ROOT, OUT), "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"✓ {OUT}: {payload['count']} kadrów "
          f"({sum(1 for s in payload['shots'] if not s['hasMaster'])} bez mastera PNG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
