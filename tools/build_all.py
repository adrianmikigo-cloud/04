#!/usr/bin/env python3
"""WARSAW MAP — jeden build całego site'u.

Uruchamia w jednej komendzie wszystkie generatory manifestów i katalogów, w tej
samej kolejności co `.github/workflows/pages.yml`, żeby lokalny build i deploy
nie mogły się rozjechać. Buduje też `assets/data/shots.json` — kanon kadrów,
który czyta strona `keyframes/` (dane nie siedzą już w HTML).

    python3 tools/build_all.py              # wszystko oprócz artefaktu Pages
    python3 tools/build_all.py --publish    # + zbuduj .pages-out (ciężkie)
    python3 tools/build_all.py --only media,check
    python3 tools/build_all.py --skip studio-thumbs
    python3 tools/build_all.py --list       # pokaż kroki i wyjdź
    python3 tools/build_all.py --dry-run    # pokaż komendy, nic nie wykonuj

Krok `pages-artifact` jest domyślnie pomijany: przepisuje ~1 GiB i służy tylko
do publikacji. W CI odpala się go osobno (`--publish`), bo tam jest potrzebny.

Uwaga: `tools/build_video_manifest.py` zapisuje znacznik czasu generowania, więc
po każdym buildzie `assets/data/video-manifest.json` pokazuje się w `git status`
jako zmieniony. To szum, nie regresja — przed commitem przywróć go
(`git checkout -- assets/data/video-manifest.json`), jeśli nic poza timetampem
się nie zmieniło.
"""
import argparse
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (id, komenda, główny wytwór, opis, opcjonalny)
#
# `opcjonalny` = krok, którego brak nie blokuje publikacji (np. wymaga Pillow,
# którego nie ma na runnerze CI). Niepowodzenie takiego kroku jest ostrzeżeniem.
STEPS = [
    ("media", ["python3", "tools/build_media.py"],
     "assets/data/media-manifest.json", "manifest aktów / odcinków / scen", False),
    ("video", ["python3", "tools/build_video_manifest.py"],
     "assets/data/video-manifest.json", "manifest wszystkich plików wideo", False),
    ("flow-manifest", ["python3", "tools/build_flow_manifest.py"],
     "flow/flow.json", "katalog FLOW", False),
    ("flow-page", ["python3", "tools/build_flow_page.py"],
     "flow/index.html", "statyczna strona FLOW z katalogu", False),
    ("city-reborn", ["python3", "tools/city_reborn.py", "publish"],
     "city-reborn/data/catalog.json", "katalog CITY REBORN + indeks publiczny + allow-lista", False),
    ("studio-index", ["python3", "tools/build_studio_index.py"],
     "studio/studio-index.json", "indeks biblioteki mediów", False),
    ("studio-thumbs", ["python3", "tools/build_studio_thumbs.py"],
     None, "miniatury WebP biblioteki (wymaga Pillow)", True),
    ("shots", ["python3", "tools/build_shots.py"],
     "assets/data/shots.json", "kanon kadrów dla strony keyframes", False),
    ("warsaw-media", ["python3", "tools/build_warsaw_media.py"],
     "warsaw-map/data/media.json", "indeks multimediów galerii warsaw-map", False),
    ("place-pages", ["python3", "tools/build_place_pages.py"],
     "warsaw-map/miejsce/index.html", "stałe strony miejsc + indeks /miejsce/", False),
    ("warsaw-map", ["python3", "tools/check_warsaw_map.py"],
     None, "kontrakt danych i stylów aplikacji warsaw-map", False),
    ("shots-media", ["python3", "tools/check_shots_media.py"],
     None, "każdy kadr z shots.json ma plik webp do wyświetlenia", False),
    ("boards", ["python3", "tools/build_info_boards.py"],
     "assets/media/boards/plansza-01-skill-fullhd.png", "plansze Full HD z danych repo (wymaga Pillow)", True),
    ("gallery", ["python3", "tools/build_gallery_data.py"],
     "podglad-galezi.html", "lista grafik w galerii z dysku + allow-listy", False),
    ("boards-page", ["python3", "tools/build_plansze_page.py"],
     "plansze.html", "galeria plansz (statyczna, z manifestu plansz)", False),
    ("pages-list", ["python3", "tools/build_pages_list.py"],
     "strony.html", "lista wszystkich opublikowanych stron (S-45)", False),
    ("voice-presets", ["python3", "tools/voice_engine.py", "presets", "--export"],
     "assets/audio/voice-lab/presets.json", "presety generatora głosu dla strony", False),
    ("voice-lab", ["python3", "tools/build_voice_lab.py"],
     "glos.html", "Voice Lab: audio z całego repo + próbki głosu na stronę", False),
    ("check", ["python3", "tools/check_site.py"],
     None, "integralność: manifesty, linki, budżet Pages", False),
]

PUBLISH_STEP = ("pages-artifact", ["python3", "tools/build_pages_artifact.py"],
                ".pages-out", "drzewo publikowane na GitHub Pages", False)


def _run(step, dry_run):
    sid, cmd, _out, desc, optional = step
    print(f"\n▶ {sid:<16} {desc}")
    print(f"  $ {' '.join(cmd)}")
    if dry_run:
        return True, 0.0
    started = time.time()
    proc = subprocess.run(cmd, cwd=ROOT, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    elapsed = time.time() - started
    out = (proc.stdout or "").strip()
    if proc.returncode != 0 and optional:
        print(f"  ⚠ pominięto — krok opcjonalny ({elapsed:.1f}s)")
        for line in out.splitlines()[-2:]:
            print(f"    {line}")
        return True, elapsed
    if proc.returncode != 0:
        print(f"  ✗ FAIL ({elapsed:.1f}s)")
        for line in out.splitlines()[-12:]:
            print(f"    {line}")
        return False, elapsed
    tail = [ln for ln in out.splitlines() if ln.strip()][-2:]
    for line in tail:
        print(f"    {line}")
    print(f"  ✓ ok ({elapsed:.1f}s)")
    return True, elapsed


def main():
    ap = argparse.ArgumentParser(prog="build_all",
                                 description="Jeden build całego site'a WARSAW MAP.")
    ap.add_argument("--only", help="tylko te kroki (po przecinku)")
    ap.add_argument("--skip", help="pomiń te kroki (po przecinku)")
    ap.add_argument("--publish", action="store_true",
                    help="dołóż krok pages-artifact (buduje .pages-out)")
    ap.add_argument("--dry-run", action="store_true", help="pokaż komendy, nie wykonuj")
    ap.add_argument("--list", action="store_true", help="wypisz kroki i wyjdź")
    ap.add_argument("--keep-going", action="store_true",
                    help="nie przerywaj po pierwszym błędzie")
    args = ap.parse_args()

    steps = list(STEPS)
    if args.publish:
        steps.append(PUBLISH_STEP)

    if args.list:
        for sid, cmd, out, desc, _opt in steps:
            mark = " (publish)" if sid == "pages-artifact" else ""
            print(f"{sid:<18}{mark:<11}{desc}")
            print(f"{'':<18}{'':<11}{' '.join(cmd)}  →  {out or '—'}")
        return 0

    only = {s.strip() for s in args.only.split(",")} if args.only else None
    skip = {s.strip() for s in args.skip.split(",")} if args.skip else set()
    if only:
        unknown = only - {s[0] for s in steps}
        if unknown:
            print(f"Nieznany krok: {', '.join(sorted(unknown))}. Dostępne: "
                  f"{', '.join(s[0] for s in steps)}")
            return 2

    todo = [s for s in steps if (not only or s[0] in only) and s[0] not in skip]
    if not todo:
        print("Nic do zrobienia — sprawdź --only / --skip.")
        return 2

    started = time.time()
    failed, timings = [], []
    for step in todo:
        ok, elapsed = _run(step, args.dry_run)
        timings.append((step[0], elapsed))
        if not ok:
            failed.append(step[0])
            if not args.keep_going:
                print(f"\nPrzerwano na kroku `{step[0]}`. Popraw i uruchom ponownie "
                      f"(lub --keep-going).")
                break

    total = time.time() - started
    print("\n" + "─" * 62)
    if failed:
        print(f"✗ FAIL: {', '.join(failed)}   ({total:.1f}s)")
        return 1
    print(f"✓ build OK: {len(todo)} kroków w {total:.1f}s")
    if "pages-artifact" not in {s[0] for s in todo}:
        print("  (bez artefaktu Pages — dodaj --publish, żeby zbudować .pages-out)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
