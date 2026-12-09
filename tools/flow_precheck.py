#!/usr/bin/env python3
"""WARSAW MAP — pre-flight pary klatek pod Google Flow / Veo (Frames to Video).

Sprawdza, czy dwie grafiki nadają się na klatkę startową i końcową, **zanim**
wydamy je do generatora. Łapie błędy, które w Veo kończą się morphingiem,
błyskiem ekspozycji albo zniekształceniem postaci:

  * różne proporcje klatek (model musi je dopasować → deformacja),
  * skok jasności / koloru między klatkami (przejście „miga”),
  * przepalenia i zalane cienie (tracą detal, którego model nie odzyska),
  * niska rozdzielczość (model dokłada detale znikąd).

    python3 tools/flow_precheck.py A.png B.png
    python3 tools/flow_precheck.py A.png B.png --json

Kod wyjścia: 0 = para nadaje się, 1 = nie nadaje się (różne proporcje),
2 = nadaje się z ostrzeżeniami (np. duży skok jasności).
"""
import argparse
import json
import os
import sys

try:
    from PIL import Image, ImageStat
except ImportError:                                    # pragma: no cover
    print("Wymagany Pillow: pip install pillow")
    sys.exit(3)


def measure(path):
    im = Image.open(path).convert("RGB")
    stat = ImageStat.Stat(im)
    w, h = im.size
    # histogram jasności (0–255) do oceny przepaleń i zalanych cieni
    grey = im.convert("L")
    hist = grey.histogram()
    total = sum(hist) or 1
    clipped_hi = sum(hist[251:]) / total
    clipped_lo = sum(hist[:5]) / total
    # nasycenie: odchylenie standardowe kanałów (proxy)
    sat = sum(stat.stddev) / 3
    return {
        "path": path,
        "width": w,
        "height": h,
        "aspect": round(w / h, 4) if h else 0,
        "megapixels": round(w * h / 1e6, 1),
        "luma": round(sum(stat.mean) / 3, 1),
        "rgb": [round(v, 1) for v in stat.mean],
        "saturation": round(sat, 1),
        "clipped_high_pct": round(clipped_hi * 100, 2),
        "clipped_low_pct": round(clipped_lo * 100, 2),
    }


def rgb_distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def main():
    ap = argparse.ArgumentParser(prog="flow_precheck",
                                 description="Pre-flight pary klatek pod Google Flow.")
    ap.add_argument("first", help="klatka startowa")
    ap.add_argument("second", help="klatka końcowa")
    ap.add_argument("--json", action="store_true", help="raport jako JSON")
    ap.add_argument("--out", help="zapisz raport JSON do tego pliku")
    args = ap.parse_args()

    for p in (args.first, args.second):
        if not os.path.isfile(p):
            print(f"✗ brak pliku: {p}")
            return 1

    a, b = measure(args.first), measure(args.second)
    warnings, errors = [], []

    if abs(a["aspect"] - b["aspect"]) > 0.01:
        errors.append(
            f"różne proporcje: {a['aspect']} vs {b['aspect']} — Veo będzie musiał "
            "dopasować kadry, co kończy się deformacją. Przycięcie: tools/fit_frame.py")
    for m in (a, b):
        if m["width"] < 1280:
            warnings.append(f"{os.path.basename(m['path'])}: szerokość {m['width']} px "
                            "— model będzie dokładał detale")
        if m["clipped_high_pct"] > 3:
            warnings.append(f"{os.path.basename(m['path'])}: {m['clipped_high_pct']}% "
                            "przepalonych pikseli — detal w światłach przepadnie")
        if m["clipped_low_pct"] > 8:
            warnings.append(f"{os.path.basename(m['path'])}: {m['clipped_low_pct']}% "
                            "zalanych cieni — model nie odzyska tekstury")

    d_luma = abs(a["luma"] - b["luma"])
    d_rgb = rgb_distance(a["rgb"], b["rgb"])
    if d_luma > 45:
        warnings.append(f"skok jasności {d_luma:.0f} (45+) — przejście będzie migać; "
                        "dodaj bloom/mgłę w połowie albo wyrównaj ekspozycję")
    elif d_luma > 25:
        warnings.append(f"skok jasności {d_luma:.0f} (25–45) — przejście niesie światło, "
                        "opisz je jako rozświetlenie, nie cięcie")
    if d_rgb > 60:
        warnings.append(f"skok koloru {d_rgb:.0f} (60+) — zmiana grade'u między klatkami; "
                        "opisz przejście jako zmianę światła")

    verdict = "odrzucona" if errors else ("do poprawy" if warnings else "gotowa")

    report = {"pair": [os.path.basename(args.first), os.path.basename(args.second)],
              "first": a, "second": b, "deltaLuma": round(d_luma, 1),
              "deltaRgb": round(d_rgb, 1), "verdict": verdict,
              "warnings": warnings, "errors": errors}
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        print(f"✓ raport: {args.out}")

    if args.json:
        print(json.dumps({"first": a, "second": b, "deltaLuma": round(d_luma, 1),
                          "deltaRgb": round(d_rgb, 1), "verdict": verdict,
                          "warnings": warnings, "errors": errors},
                         ensure_ascii=False, indent=2))
        return 1 if errors else (2 if warnings else 0)

    print("WARSAW MAP — pre-flight pary klatek\n")
    print(f"{'':22}{'klatka startowa':>34}{'klatka końcowa':>34}")
    for label, key, fmt in (
        ("rozmiar", "width", None), ("proporcje", "aspect", None),
        ("megapiksele", "megapixels", None), ("jasność", "luma", None),
        ("RGB", "rgb", None), ("nasycenie", "saturation", None),
        ("przepalenia %", "clipped_high_pct", None), ("zalane cienie %", "clipped_low_pct", None),
    ):
        va, vb = a[key], b[key]
        if key == "width":
            va, vb = f"{a['width']}×{a['height']}", f"{b['width']}×{b['height']}"
        print(f"{label:22}{str(va):>34}{str(vb):>34}")

    print(f"\nΔ jasności: {d_luma:.1f}   Δ koloru: {d_rgb:.1f}")
    print(f"werdykt: {verdict.upper()}")
    for e in errors:
        print(f"  ✗ {e}")
    for w in warnings:
        print(f"  ! {w}")
    if not errors and not warnings:
        print("  ✓ para nadaje się na klatkę startową i końcową")
    return 1 if errors else (2 if warnings else 0)


if __name__ == "__main__":
    sys.exit(main())
