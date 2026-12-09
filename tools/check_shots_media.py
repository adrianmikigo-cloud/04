#!/usr/bin/env python3
"""Weryfikacja, czy strona keyframes/ ma czym wyświetlić każdy kadr.

Strona `keyframes/index.html` czyta `assets/data/shots.json` i ładuje **`webp`**
każdego wpisu (nie PNG). Wpis z `png` ≠ null, ale z `webp` wskazującym na plik,
którego nie ma, renderuje pustą klatkę — a `check_site.py` tego nie widzi,
bo pilnuje tylko strony dysk↔manifest dla `media-manifest.json`.

    python3 tools/check_shots_media.py            # raport
    python3 tools/check_shots_media.py --json

Kod wyjścia 1 = brakuje plików dla co najmniej jednego kadru.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load() -> dict:
    with open(os.path.join(ROOT, "assets", "data", "shots.json"), encoding="utf-8") as fh:
        return json.load(fh)


def main() -> int:
    data = load()
    shots = data.get("shots", [])
    missing_webp, missing_png, dup = [], [], {}
    for s in shots:
        webp = s.get("webp") or ""
        if not webp or not os.path.isfile(os.path.join(ROOT, webp)):
            missing_webp.append((s.get("n"), s.get("id"), webp))
        if s.get("hasMaster") and not os.path.isfile(os.path.join(ROOT, s.get("png") or "")):
            missing_png.append((s.get("n"), s.get("id")))
        key = webp
        dup.setdefault(key, []).append(s.get("n"))

    as_json = "--json" in sys.argv
    if as_json:
        print(json.dumps({"count": len(shots), "missingWebp": missing_webp,
                          "missingPng": missing_png,
                          "duplicates": {k: v for k, v in dup.items() if len(v) > 1}},
                         ensure_ascii=False, indent=2))
        return 1 if (missing_webp or missing_png) else 0

    print(f"kanon kadrów: {len(shots)}")
    if missing_webp:
        print(f"  ✗ brak pliku webp dla {len(missing_webp)} kadrów:")
        for n, i, w in missing_webp[:12]:
            print(f"      {n:>3}  {i:<28} {w or '—'}")
    else:
        print("  ✓ webp: każdy kadr ma plik do wyświetlenia")
    if missing_png:
        print(f"  ✗ hasMaster=true, ale brak PNG: {len(missing_png)}")
    shared = {k: v for k, v in dup.items() if len(v) > 1}
    if shared:
        print(f"  ! {len(shared)} plików webp współdzielonych przez kilka kadrów:")
        for k, v in list(shared.items())[:6]:
            print(f"      {k} ← kadry {v}")
    return 1 if (missing_webp or missing_png) else 0


if __name__ == "__main__":
    raise SystemExit(main())
