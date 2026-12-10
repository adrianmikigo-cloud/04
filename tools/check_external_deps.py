#!/usr/bin/env python3
"""S-42 — audyt zależności zewnętrznych (`check_external_deps.py`).

README deklaruje „no external requests", a serwis ładuje Google Fonts
(10 stron), kafelki ArcGIS/CARTO/OSM i czasem cdn.jsdelivr — audyt
2026-12-10 (P4) nie znalazł niczego, co by tę listę pilnowało. To narzędzie
jest tą pilnowaczką: inwentarz originów per plik + klasa, porównanie z
allow-listą `tools/external-origins.txt`. Nowy origin bez wpisu = błąd.

Zakres (pliki publikowane na Pages):
  • wszystkie `*.html` (tagi ładujące, linki `a href`, JSON-LD, skrypty
    inline poza ld+json, tekst/proza z cytowanymi URL-ami),
  • `*.css` — tylko `url()` i `@import` (komentarze to nie zależności),
  • `*.js`/`*.mjs` pierwszorzędowe — poza `tests/`, `tools/`,
    `assets/lib/`, `vendor/`, `*.min.js` (biblioteki nie są naszym kodem;
    ich linki dokumentacyjne nie są decyzjami projektowymi).

Klasy (widoczne w raporcie):
  load  — faktyczny fetch (script/link/style/media/url())
  js    — konfiguracja w naszym JS (szablony kafelków, fetch-e)
  link  — nawigacja `a href`
  data  — kontekst JSON-LD (schema.org — nie jest pobierany)
  text  — URL w tekście/prozie (cytaty źródeł)

Host własny (`adrianmikigo-cloud.github.io`) jest zawsze dozwolony.

Użycie:

    python3 tools/check_external_deps.py             # kontrola (kod 1 = nowy origin)
    python3 tools/check_external_deps.py --online    # + HEAD do każdego originu (OSTRZEŻENIA)
    python3 tools/check_external_deps.py --json      # raport maszynowy

Zarejestrowany jako S-42 w WORKFLOW_REGISTRY.md §C; krok CI w tests.yml
i pages.yml. Dodanie originu = świadoma decyzja: dopisz do
`tools/external-origins.txt` z komentarzem, po co jest.
"""

import argparse
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://adrianmikigo-cloud.github.io/04/"
SELF = "adrianmikigo-cloud.github.io"
ALLOW = os.path.join(ROOT, "tools", "external-origins.txt")
SKIP_DIRS = {".git", ".pages-out", "node_modules", ".venv", "__pycache__", ".arena"}
# Kod, który nie jest stroną: skrypty testów/narzędzi i biblioteki zewnętrzne.
NON_SITE_PARTS = {"tests", "tools", "lib", "vendor"}

LOAD_LINK_RELS = {"stylesheet", "preconnect", "preload", "prefetch",
                  "prerender", "icon", "manifest", "dns-prefetch"}
MEDIA_TAG_RE = re.compile(
    r"<(?:img|source|video|audio|iframe|embed|input)\b[^>]*?\b(?:src|poster)\s*=\s*[\"'](https?://[^\"']+)",
    re.I)
SCRIPT_SRC_RE = re.compile(r"<script\b[^>]*?\bsrc\s*=\s*[\"'](https?://[^\"']+)", re.I)
LINK_TAG_RE = re.compile(r"<link\b[^>]*>", re.I)
A_HREF_RE = re.compile(r"<a\b[^>]*?\bhref\s*=\s*[\"'](https?://[^\"']+)", re.I)
URL_FUNC_RE = re.compile(r"url\(\s*[\"']?(https?://[^\"')\s]+)", re.I)
IMPORT_RE = re.compile(r"@import\s+[\"'](https?://[^\"']+)", re.I)
SCRIPT_BLOCK_RE = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.I | re.S)
STYLE_BLOCK_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.I | re.S)
TAG_RE = re.compile(r"<[^>]+>")
# `https://{s}.host/…` — placeholdery w szablonach kafelków nie zrywają
# dopasowania, a opcjonalny `\ .?` zjada kropkę po placeholderze.
HOST_RE = re.compile(r"https://(?:\{[^}]*\})?\.?([a-zA-Z0-9.-]+)")


def host_of(url):
    m = HOST_RE.match(url.strip())
    return m.group(1).lstrip(".") if m else None


def is_site_file(rel):
    if any(part in NON_SITE_PARTS for part in rel.split("/")[:-1]):
        return False
    name = rel.split("/")[-1]
    return not name.endswith(".min.js")


def walk(exts):
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            if not name.endswith(tuple(exts)):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), ROOT).replace(os.sep, "/")
            if is_site_file(rel):
                yield rel


def scan_html(rel, text, found):
    def add(host, cls):
        if host and host != SELF:
            found.setdefault(host, {}).setdefault(cls, set()).add(rel)

    for url in SCRIPT_SRC_RE.findall(text):
        add(host_of(url), "load")
    for tag in LINK_TAG_RE.findall(text):
        href = re.search(r"href\s*=\s*[\"'](https?://[^\"']+)", tag, re.I)
        if not href:
            continue
        rel_attr = re.search(r"rel\s*=\s*[\"']([^\"']+)", tag, re.I)
        kind = (rel_attr.group(1).lower() if rel_attr else "")
        if kind in LOAD_LINK_RELS:
            add(host_of(href.group(1)), "load")
        elif kind in ("canonical", "alternate"):
            add(host_of(href.group(1)), "link")
        else:
            add(host_of(href.group(1)), "other")
    for url in MEDIA_TAG_RE.findall(text):
        add(host_of(url), "load")
    for url in A_HREF_RE.findall(text):
        add(host_of(url), "link")

    # bloki inline: style i skrypty (JSON-LD osobno — to dane, nie fetch)
    for m in SCRIPT_BLOCK_RE.finditer(text):
        attrs, body = m.group(1), m.group(2)
        cls = "data" if "ld+json" in attrs.lower() else "inlinejs"
        for h in HOST_RE.findall(body):
            add(h, cls)
    for m in STYLE_BLOCK_RE.finditer(text):
        for h in HOST_RE.findall(m.group(1)):
            add(h, "load")

    # reszta: tekst/proza (po usunięciu tagów i bloków)
    leftover = SCRIPT_BLOCK_RE.sub(" ", text)
    leftover = STYLE_BLOCK_RE.sub(" ", leftover)
    leftover = TAG_RE.sub(" ", leftover)
    for h in HOST_RE.findall(leftover):
        add(h, "text")


def load_allow():
    if not os.path.isfile(ALLOW):
        return set()
    out = set()
    for line in open(ALLOW, encoding="utf-8"):
        line = line.split("#", 1)[0].strip()   # komentarz inline też jest komentarzem
        if line:
            out.add(line)
    return out


def main():
    ap = argparse.ArgumentParser(description="S-42 — zależności zewnętrzne")
    ap.add_argument("--online", action="store_true",
                    help="dodatkowo HEAD do każdego originu (ostrzeżenia)")
    ap.add_argument("--json", action="store_true", help="raport maszynowy")
    args = ap.parse_args()

    found = {}  # host -> class -> set(plików)

    for rel in walk((".html",)):
        scan_html(rel, open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read(), found)
    for rel in walk((".css",)):
        text = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
        for url in URL_FUNC_RE.findall(text) + IMPORT_RE.findall(text):
            h = host_of(url)
            if h and h != SELF:
                found[h]["load"].add(rel)
    for rel in walk((".js", ".mjs")):
        text = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
        for h in HOST_RE.findall(text):
            if h != SELF:
                found.setdefault(h, {}).setdefault("js", set()).add(rel)

    allowed = load_allow()
    unknown = sorted(h for h in found if h not in allowed)
    stale = sorted(h for h in allowed if h not in found)

    online = []
    if args.online:
        for h in sorted(found):
            url = f"https://{h}/"
            try:
                req = urllib.request.Request(url, method="HEAD",
                                             headers={"User-Agent": "warsaw-five-audit/1.0"})
                with urllib.request.urlopen(req, timeout=6) as resp:
                    online.append({"host": h, "status": resp.status})
            except Exception as exc:  # noqa: BLE001 — raportujemy każdą odmowę
                online.append({"host": h, "error": str(exc)[:120]})

    if args.json:
        print(json.dumps({
            "origins": {h: {c: sorted(f) for c, f in cls.items()} for h, cls in sorted(found.items())},
            "unknown": unknown,
            "stale_allowlist": stale,
            "online": online,
        }, ensure_ascii=False, indent=2))
        return 1 if unknown else 0

    print(f"S-42 — zależności zewnętrzne: {len(found)} originów, "
          f"allow-lista {len(allowed)}")
    for h in sorted(found):
        classes = ", ".join(f"{c}({len(f)})" for c, f in sorted(found[h].items()))
        flag = "✗" if h in unknown else "✓"
        print(f"  {flag} {h:32s} {classes}")
    if stale:
        for h in stale:
            print(f"  ⚠ allow-lista: {h} nie występuje już w plikach (wpis do usunięcia)")
    for item in online:
        if "error" in item:
            print(f"  ⚠ online {item['host']}: {item['error']}")
        else:
            print(f"  · online {item['host']}: HTTP {item['status']}")
    if unknown:
        print(f"\n{len(unknown)} nowych originów bez wpisu w tools/external-origins.txt:")
        for h in unknown:
            for cls, files in sorted(found[h].items()):
                print(f"    {h} [{cls}] ← {sorted(files)[0]}"
                      + (f" (+{len(files) - 1})" if len(files) > 1 else ""))
        print("\nKażdy z nich to decyzja projektowa — dopisz do "
              "tools/external-origins.txt z komentarzem, albo usuń zależność.")
        return 1
    print("\nwszystkie originy na allow-liście — OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
