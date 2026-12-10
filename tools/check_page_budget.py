#!/usr/bin/env python3
"""S-43 — budżet strony: bajty i requesty per strona (`check_page_budget.py`).

Audyt 2026-12-10 (P7): artifact Pages ma 745 MB z 1 GiB (73%), ale nic nie
mówiło, **która strona ile zjada**. `measure_pages_requests` (S-24) mierzy
requesty w przeglądarce pod kątem allow-listy PNG — ten skil robi statyczny
inwentarz referencji dla WSZYSTKICH stron i pilnuje progu.

Co liczy (statycznie, deterministycznie, bez przeglądarki):
  • sam HTML strony,
  • lokalne zasoby z `href`/`src`/`poster`/`data-src`/`srcset`,
  • pliki CSS, do których strona linkuje — z ich `url()` (fonty, obrazy),
  • skrypty pierwszorzędowe i style inline (`<style>` z `url()`).

Czego NIE liczy (uczciwie zaznaczone): zasoby dokopywane w JS z manifestów
(np. kafelki galerii dopiero po scrollu) — to jest **dolna granica** wagi
pierwszego ekranu, nie pełny ruch. Pełny ruch mierzy S-24 w przeglądarce.

Użycie:

    python3 tools/check_page_budget.py                 # raport + próg
    python3 tools/check_page_budget.py --top 15        # ranking
    python3 tools/check_page_budget.py --check         # kod 1 po przekroczeniu progu
    python3 tools/check_page_budget.py --json          # raport maszynowy

Próg `PAGE_BUDGET` jest sufitem ratchety: podnieść wolno i świadomie
(treść doszła), nigdy „żeby przeszło" — jak w tools/check_repo_weight.mjs.

Zarejestrowany jako S-43 w WORKFLOW_REGISTRY.md §C; krok CI w tests.yml.
"""

import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", ".pages-out", "node_modules", ".venv", "__pycache__", ".arena"}
# Sufit wagi pojedynczej strony (HTML + referowane lokalne zasoby, bez media).
# Zmierzony 2026-12-10: max 11,77 MB (heroes), mediana 0,20 MB — próg daje
# luz na rozwój i łapie wypadki (np. podpięcie masters PNG do strony).
PAGE_BUDGET = 16 * 1024 * 1024

REF_RE = re.compile(r"""(?:href|src|poster|data-src)\s*=\s*["']([^"']+)["']""", re.I)
SRCSET_RE = re.compile(r"""srcset\s*=\s*["']([^"']+)["']""", re.I)
CSS_URL_RE = re.compile(r"""url\(\s*["']?([^"')]+)["']?\s*\)""", re.I)
LINK_CSS_RE = re.compile(r"""<link\b[^>]*rel=["']stylesheet["'][^>]*>""", re.I)


def skip_ref(ref):
    ref = ref.strip()
    if not ref or ref.startswith(("#", "data:", "javascript:", "mailto:", "tel:")):
        return True
    if ref.startswith("%"):        # URL-encoded kotwice w data-URI (np. %23 = #)
        return True
    if ref.startswith("${"):       # szablon JS — nie jest ścieżką
        return True
    if re.match(r"^[a-z]+://", ref, re.I):     # zewnętrzne — poza budżetem strony
        return True
    return False


def resolve(base_file, ref):
    ref = ref.split("#")[0].split("?")[0]
    if not ref:
        return None
    base_dir = os.path.dirname(base_file)
    target = os.path.normpath(os.path.join(base_dir, ref)).replace(os.sep, "/")
    if target.startswith("../") or target == "..":
        return None
    return target


def file_size(rel):
    path = os.path.join(ROOT, rel)
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


MEDIA_EXT = {".mp4", ".webm", ".mov", ".ogv", ".mp3", ".wav", ".m4a",
             ".flac", ".aac", ".opus", ".ogg"}


def collect_page(rel, html):
    """Zwraca (waga, media, brakujące referencji) w bajtach/plikach.

    `waga` = HTML + CSS + JS + obrazy + fonty (to, co przeglądarka pobiera
    przy wczytywaniu). `media` = wideo/audio liczone osobno — to payload
    na żądanie (preload=none), nie waga pierwszego ekranu.
    """
    assets, media, missing = {}, {}, []
    stack = [(rel, html)]
    seen = set()

    while stack:
        page, text = stack.pop()
        # Skrypty pomijamy przy ekstrakcji referencji — szablony `${…}` w JS
        # to nie są ścieżki, które strona ładuje statycznie.
        static = re.sub(r"<script\b[^>]*>.*?</script>", " ", text, flags=re.I | re.S)
        refs = set(REF_RE.findall(static))
        for srcset in SRCSET_RE.findall(static):
            for part in srcset.split(","):
                cand = part.strip().split(" ")[0]
                if cand:
                    refs.add(cand)
        # CSS linkowany z <link rel=stylesheet>
        for tag in LINK_CSS_RE.findall(static):
            m = re.search(r"""href\s*=\s*["']([^"']+)["']""", tag, re.I)
            if m:
                refs.add(m.group(1))
        # style inline: <style>…url()…</style>
        for block in re.findall(r"<style\b[^>]*>(.*?)</style>", text, re.I | re.S):
            for u in CSS_URL_RE.findall(block):
                refs.add(u)

        for ref in refs:
            if skip_ref(ref):
                continue
            target = resolve(page, ref)
            if not target or target in seen:
                continue
            seen.add(target)
            size = file_size(target)
            if size == 0:
                missing.append(target)
                continue
            ext = os.path.splitext(target)[1].lower()
            if ext in MEDIA_EXT:
                media[target] = size
                continue
            assets[target] = size
            if target.endswith(".css"):
                try:
                    css = open(os.path.join(ROOT, target), encoding="utf-8", errors="replace").read()
                except OSError:
                    continue
                for u in CSS_URL_RE.findall(css):
                    if skip_ref(u):
                        continue
                    inner = resolve(target, u)
                    if inner and inner not in seen:
                        inner_size = file_size(inner)
                        if inner_size:
                            seen.add(inner)
                            if os.path.splitext(inner)[1].lower() in MEDIA_EXT:
                                media[inner] = inner_size
                            else:
                                assets[inner] = inner_size
    return assets, media, sorted(set(missing))


def walk_html():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            if name.endswith(".html"):
                out.append(os.path.relpath(os.path.join(dirpath, name), ROOT).replace(os.sep, "/"))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser(description="S-43 — budżet strony")
    ap.add_argument("--top", type=int, default=10, help="ile stron w rankingu")
    ap.add_argument("--check", action="store_true",
                    help=f"kod 1 jeśli strona przekracza {PAGE_BUDGET // 1048576} MB")
    ap.add_argument("--json", action="store_true", help="raport maszynowy")
    args = ap.parse_args()

    rows = []
    for rel in walk_html():
        html = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
        assets, media, missing = collect_page(rel, html)
        weight = file_size(rel) + sum(assets.values())
        rows.append({
            "page": rel,
            "bytes": weight,
            "media": sum(media.values()),
            "refs": len(assets) + 1,
            "missing": missing,
        })

    rows.sort(key=lambda r: -r["bytes"])
    over = [r for r in rows if r["bytes"] > PAGE_BUDGET]

    if args.json:
        print(json.dumps({
            "budget": PAGE_BUDGET,
            "pages": len(rows),
            "over_budget": [r["page"] for r in over],
            "rows": rows,
        }, ensure_ascii=False, indent=2))
        return 1 if (args.check and over) else 0

    mb = lambda b: f"{b / 1048576:.2f} MB"
    total_all = sum(r["bytes"] for r in rows)
    total_media = sum(r["media"] for r in rows)
    print(f"S-43 — budżet strony: {len(rows)} stron, próg {mb(PAGE_BUDGET)}/strona, "
          f"suma wag {mb(total_all)}, media na żądanie {mb(total_media)}")
    print(f"\nranking wagi pierwszego ekranu (top {args.top}):")
    for r in rows[:args.top]:
        flag = "✗" if r["bytes"] > PAGE_BUDGET else " "
        media_s = f"  + media {mb(r['media'])}" if r["media"] else ""
        print(f"  {flag} {mb(r['bytes']):>9}  {r['refs']:>4} plików{media_s}  {r['page']}")
    if args.top < len(rows):
        rest = rows[args.top:]
        print(f"  … {len(rest)} dalszych, mediana {mb(sorted(x['bytes'] for x in rows)[len(rows) // 2])}")

    broken = [(r["page"], m) for r in rows for m in r["missing"]]
    if broken:
        print(f"\n  ⚠ {len(broken)} referencji wskazuje na nieistniejące pliki:")
        for page, m in broken[:10]:
            print(f"      {page} → {m}")

    if args.check and over:
        print(f"\n{len(over)} stron powyżej progu {mb(PAGE_BUDGET)}:")
        for r in over:
            print(f"    {r['page']}: {mb(r['bytes'])}")
        print("Próg to ratchet — podnieś świadomie (nowa treść), nigdy żeby przeszło.")
        return 1
    print(f"\nOK — wszystkie strony w budżecie ({mb(PAGE_BUDGET)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
