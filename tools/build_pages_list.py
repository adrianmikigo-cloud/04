#!/usr/bin/env python3
"""S-45 — lista wszystkich opublikowanych stron (`build_pages_list.py`).

Serwis ma ~94 strony HTML, ale nigdzie nie było jednego miejsca, które mówi
„to jest cała lista": stopka `index.html` prowadzi do ~20 z nich, `sitemap.xml`
jest dla robotów, a `nav.json` nie renderuje żadna strona (audyt 2026-12-10).
Ten generator pisze `strony.html` — czytelny dla człowieka indeks stron:

  • zbiór stron = dokładnie ten sam co `sitemap.xml` (S-39: wszystkie `*.html`
    poza `warsaw-map/admin.html`, noindex); strona dodaje do zbioru samą siebie,
    żeby pierwszy build i kolejne dawały identyczny wynik;
  • tytuły i opisy: `assets/data/nav.json` (moduły), `warsaw-map/data/locations.json`
    (miejsca atlasu), a dla stron spoza rejestrów — `<title>` i `meta description`
    z samej strony;
  • każdy wpis ma link względny (działa lokalnie i na Pages), ścieżkę w repo
    i adres publikacji (`/04/…`);
  • grupy: Moduły główne, Warsaw Map · Miejsca, Testy animacji, Narzędzia,
    Dema, Indeks i panele;
  • strona działa bez JS (pełna lista jest w HTML) — skrypt dokłada tylko
    wyszukiwarkę i filtr grup.

    python3 tools/build_pages_list.py            # zapisz strony.html
    python3 tools/build_pages_list.py --check    # kod 1, gdy strona nieaktualna (CI)
    python3 tools/build_pages_list.py --json     # raport maszynowy

Zarejestrowany jako S-45 w WORKFLOW_REGISTRY.md §C; krok CI w tests.yml
i pages.yml.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import unicodedata

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
if TOOLS not in sys.path:                    # S-39: ten sam zbiór stron i adresy
    sys.path.insert(0, TOOLS)
import build_sitemap  # noqa: E402

OUT = os.path.join(ROOT, "strony.html")
SELF = "strony.html"
NAV = os.path.join(ROOT, "assets", "data", "nav.json")
LOCATIONS = os.path.join(ROOT, "warsaw-map", "data", "locations.json")
BASE = build_sitemap.BASE
SITE_PREFIX = BASE.rstrip("/")               # …/04

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
META_TAG_RE = re.compile(r"<meta\b[^>]*>", re.I)
ATTR_RE = re.compile(r"""([a-zA-Z-]+)\s*=\s*["']([^"']*)["']""")

# Kolejność sekcji na stronie + krótki opis każdej.
GROUPS = [
    ("core", "Moduły główne", "Portfolio, katalogi, biblioteki, gra filmowa, książka i atlas."),
    ("places", "Warsaw Map · Miejsca", "Miejsca atlasu — każde z własnym, stałym adresem."),
    ("tests", "Testy animacji", "Odtwarzacze testów 2D/2.5D (PL/EN)."),
    ("tool", "Narzędzia", "Laboratoria, panele i narzędzia produkcyjne."),
    ("demo", "Dema", "Wersje demonstracyjne pakietów."),
    ("other", "Indeks i panele", "Ta lista, podglądy gałęzi i panele pomocnicze."),
]
GROUP_LABEL = {gid: label for gid, label, _ in GROUPS}
GROUP_ORDER = {gid: i for i, (gid, _, _) in enumerate(GROUPS)}
BRANDS = ("WARSAW MAP", "WARSAW FIVE", "WARSZAWA MAPA")
PRECISION_PL = {"exact": "dokładne", "approx": "rejon", "fiction": "fikcja"}


# ── dane pomocnicze ────────────────────────────────────────────────────────
def _load(path: str, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return default


def load_nav() -> tuple[dict[str, dict], list[str]]:
    raw = _load(NAV, {})
    modules = raw.get("modules", []) if isinstance(raw, dict) else []
    by_href = {m.get("href"): m for m in modules if m.get("href")}
    order = [m.get("href") for m in modules if m.get("href")]
    return by_href, order


def load_places() -> tuple[dict[str, dict], dict[str, str]]:
    raw = _load(LOCATIONS, {})
    cats = {c.get("id"): c.get("name_pl") or c.get("id") or "" for c in raw.get("categories", [])}
    places = {p.get("id"): p for p in raw.get("locations", []) if p.get("id")}
    return places, cats


# ── teksty ─────────────────────────────────────────────────────────────────
def clip(text: str, limit: int = 170) -> str:
    text = re.sub(r"\s+", " ", html.unescape(text or "")).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:.—-")
    return cut + "…"


def clean_title(title: str) -> str:
    """`WARSAW MAP — panel produkcji` → `Panel produkcji`; zdejmuje marki."""
    parts = re.split(r"\s+[—–·]\s+", (title or "").strip())
    keep = [p.strip() for p in parts
            if p.strip() and not any(b in p.upper() for b in BRANDS)]
    out = keep[0] if keep else (title or "").strip()
    return out[:1].upper() + out[1:] if out else out


def first_sentence(text: str) -> str:
    text = re.sub(r"\s+", " ", (text or "")).strip()
    m = re.match(r"(.+?[.!?])(?:\s|$)", text)
    return m.group(1) if m else text


def page_title_desc(rel: str) -> tuple[str, str]:
    try:
        with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as fh:
            body = fh.read()
    except OSError:
        return rel, ""
    m = TITLE_RE.search(body)
    title = clean_title(m.group(1)) if m else rel
    desc = ""
    for tag in META_TAG_RE.findall(body):          # liniowo — regex z dwiema
        attrs = {k.lower(): v for k, v in ATTR_RE.findall(tag)}   # gałęziami
        if attrs.get("name", "").lower() == "description":         # backtrackował
            desc = html.unescape(attrs.get("content", "")).strip()
            break
    return title or rel, clip(desc)


def fold(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in norm if not unicodedata.combining(ch)).lower()


# ── zbieranie stron ────────────────────────────────────────────────────────
def href_for(rel: str) -> str:
    """Ścieżka względna z korzenia repo (działa lokalnie i na Pages)."""
    if rel == "index.html":
        return "./"
    if rel.endswith("/index.html"):
        return rel[: -len("index.html")]
    return rel


def url_path(abs_url: str) -> str:
    return abs_url[len(SITE_PREFIX):] if abs_url.startswith(SITE_PREFIX) else abs_url


def place_entry(rel: str) -> dict | None:
    """Wpis dla strony miejsca atlasu (z `locations.json`), albo None."""
    if not (rel.startswith("warsaw-map/miejsce/") and rel.endswith("/index.html")):
        return None
    pid = rel[len("warsaw-map/miejsce/"): -len("/index.html")]
    return pid or None


def classify(rel: str, module: dict | None, place: dict | None,
             cats: dict[str, str], n_places: int) -> dict:
    """Jeden wiersz listy: tytuł, opis, grupa i klucz sortowania w grupie."""
    entry = {"rel": rel, "href": href_for(rel), "url": build_sitemap.page_url(rel)}
    entry["path"] = url_path(entry["url"])

    if module:
        group = module.get("group") if module.get("group") in GROUP_LABEL else "other"
        return {**entry,
                "title": module.get("title_pl") or module.get("title") or rel,
                "title_en": module.get("title") or "",
                "desc": clip(module.get("desc_pl") or ""),
                "group": group, "source": "nav",
                "legacy": module.get("status") == "legacy"}

    if place:
        cat = cats.get(place.get("category"), "")
        summary = clip(first_sentence(place.get("summary_pl") or ""), 120)
        precision = PRECISION_PL.get(place.get("precision") or "", "")
        bits = [b for b in (cat, place.get("district") or "",
                            f"precyzja: {precision}" if precision else "") if b]
        desc = " · ".join(bits)
        desc = f"{desc} — {summary}" if desc and summary else (desc or summary)
        return {**entry,
                "title": place.get("name_pl") or entry["rel"],
                "title_en": place.get("name") or "",
                "desc": clip(desc), "group": "places", "source": "place",
                "legacy": False}

    title, desc = page_title_desc(rel)
    if rel == SELF:                           # sama lista stron
        return {**entry, "title": "Lista stron", "title_en": "Page index",
                "desc": "Ta strona: spis wszystkich opublikowanych stron serwisu z linkiem, opisem, ścieżką w repozytorium i adresem publikacji.",
                "group": "other", "source": "page", "legacy": False}
    if rel == "warsaw-map/miejsce/index.html":
        return {**entry, "title": "Miejsca — indeks atlasu", "title_en": "",
                "desc": clip(f"Spis wszystkich {n_places} miejsc WARSAW MAP — każde z własnym, stałym adresem, kartą i archiwum zdjęć." if n_places else desc),
                "group": "places", "source": "page", "legacy": False}
    return {**entry, "title": title, "title_en": "", "desc": desc,
            "group": "other", "source": "page", "legacy": False}


def collect() -> tuple[list[dict], dict]:
    pages = build_sitemap.walk_html()
    if SELF not in pages:                     # strona dopisuje samą siebie do zbioru
        pages = sorted(pages + [SELF])
    nav_by_href, nav_order = load_nav()
    places, cats = load_places()
    nav_pos = {href: i for i, href in enumerate(nav_order)}

    rows: list[dict] = []
    for rel in pages:
        pid = place_entry(rel)
        place = places.get(pid) if pid else None
        row = classify(rel, nav_by_href.get(rel), place, cats, len(places))

        # porządek w grupie: nav.json (kolejność rejestru), potem indeks miejsc
        # i miejsca wg dzielnicy/nazwy, reszta alfabetycznie po tytule
        if row["source"] == "nav":
            row["sort"] = (nav_pos.get(rel, 10_000), "", "")
        elif rel == "warsaw-map/miejsce/index.html":
            row["sort"] = (-1, "", "")
        elif row["source"] == "place":
            row["sort"] = (0, place.get("district") or "", fold(row["title"]))
        else:
            row["sort"] = (0, "", fold(row["title"]))
        rows.append(row)

    rows.sort(key=lambda r: (GROUP_ORDER.get(r["group"], 99), r["sort"], r["rel"]))
    for r in rows:
        r.pop("sort", None)
        haystack = " ".join([r["title"], r["title_en"], r["desc"], r["rel"], r["path"]])
        r["search"] = fold(haystack)

    counts = {gid: sum(1 for r in rows if r["group"] == gid) for gid, _, _ in GROUPS}
    stats = {
        "total": len(rows),
        "places": len(places),
        "modules": len([r for r in rows if r["source"] == "nav"]),
        "groups": {gid: n for gid, n in counts.items() if n},
    }
    return rows, stats


# ── HTML ───────────────────────────────────────────────────────────────────
CSS = """
  :root{--bg:#0a0c0f;--bg2:#12161b;--card:#161a20;--line:#262e38;--ink:#f0eade;--soft:#b6b4ae;
        --mut:#7d858f;--amber:#e5a340;--teal:#4e9d95}
  *{box-sizing:border-box}
  [hidden]{display:none !important}
  body{margin:0;background:var(--bg);color:var(--ink);
       font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;line-height:1.5}
  header{padding:2.6rem 1.2rem 1.9rem;border-bottom:1px solid var(--line);
         background:radial-gradient(90% 120% at 85% -20%,rgba(229,163,64,.13),transparent 60%),
                    radial-gradient(80% 100% at 0% 0%,rgba(78,157,149,.10),transparent 60%)}
  .wrap{max-width:1360px;margin:0 auto;padding:0 1.1rem}
  .eyebrow{color:var(--amber);letter-spacing:.22em;text-transform:uppercase;font-size:.7rem;font-weight:700;margin:0}
  h1{margin:.5rem 0 .35rem;font-size:clamp(1.9rem,4.6vw,3.1rem);line-height:1.05;
     font-family:Georgia,"Times New Roman",serif}
  .sub{color:var(--soft);max-width:78ch;margin:.2rem 0 1.1rem}
  .sub code,footer code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.8em;color:var(--mut)}
  .sub a,footer a{color:var(--teal)}
  .stats{display:flex;flex-wrap:wrap;gap:.55rem}
  .chip-stat{font-size:.76rem;padding:.4rem .8rem;border-radius:999px;border:1px solid var(--line);
        background:rgba(255,255,255,.04);color:var(--soft)}
  .chip-stat b{color:var(--amber)}
  .controls{display:none;flex-wrap:wrap;gap:.5rem;align-items:center;padding:1.1rem 0 .2rem}
  .js .controls{display:flex}
  .controls input{font:inherit;font-size:.86rem;color:var(--ink);background:var(--bg2);
        border:1px solid var(--line);border-radius:10px;padding:.5rem .8rem;min-width:min(340px,100%);flex:1 1 220px}
  .controls input::placeholder{color:var(--mut)}
  .controls input:focus-visible,button:focus-visible,a:focus-visible{outline:2px solid var(--amber);outline-offset:2px}
  button{font:inherit;font-size:.8rem;padding:.42rem .9rem;border-radius:999px;cursor:pointer;
         border:1px solid var(--line);background:transparent;color:var(--soft)}
  button[aria-pressed="true"]{background:var(--amber);color:#1a1208;border-color:var(--amber);font-weight:700}
  button b{color:var(--amber);margin-left:.25rem}
  button[aria-pressed="true"] b{color:#1a1208}
  main{padding:1.1rem 0 2.6rem}
  section.group{margin:0 0 2rem}
  section.group h2{font-family:Georgia,"Times New Roman",serif;font-weight:600;font-size:clamp(1.25rem,2.4vw,1.6rem);
        margin:.4rem 0 .15rem;display:flex;align-items:baseline;gap:.55rem;flex-wrap:wrap}
  section.group h2 .count{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.72rem;letter-spacing:.08em;
        color:var(--amber);border:1px solid rgba(229,163,64,.4);border-radius:999px;padding:.12rem .55rem}
  section.group .gdesc{color:var(--mut);font-size:.84rem;margin:0 0 .8rem}
  ul.pages{list-style:none;margin:0;padding:0;display:grid;gap:.7rem;
        grid-template-columns:repeat(auto-fill,minmax(340px,1fr))}
  @media(max-width:420px){ul.pages{grid-template-columns:1fr}}
  li.entry{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:.8rem .95rem;
        display:flex;flex-direction:column;gap:.3rem;min-width:0}
  li.entry .head{display:flex;align-items:center;gap:.45rem;flex-wrap:wrap}
  li.entry .title{color:var(--ink);text-decoration:none;font-weight:700;font-size:.98rem;line-height:1.25}
  li.entry .title:hover{color:var(--amber);text-decoration:underline}
  li.entry .desc{margin:0;color:var(--soft);font-size:.83rem}
  li.entry .foot{margin:.15rem 0 0;display:flex;flex-wrap:wrap;gap:.45rem;align-items:center;
        font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.7rem;color:var(--mut)}
  li.entry .foot code{color:var(--soft);word-break:break-all}
  li.entry .foot .path{color:var(--teal)}
  li.entry .tag{font-size:.62rem;letter-spacing:.08em;text-transform:uppercase;border:1px solid var(--line);
        border-radius:999px;padding:.06rem .42rem;color:var(--amber)}
  .result{min-height:1.3rem;color:var(--mut);font-size:.8rem;margin:.6rem 0 0}
  .empty-note{display:none;color:var(--soft);padding:1.4rem 0}
  .empty-note.on{display:block}
  footer{border-top:1px solid var(--line);padding:1.4rem 0 2.4rem;color:var(--mut);font-size:.82rem}
"""


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def render(rows: list[dict], stats: dict) -> str:
    total = stats["total"]
    n_places = stats["places"]
    n_groups = len(stats["groups"])
    canon = f"{BASE}{SELF}"
    title = "Lista stron — wszystkie strony WARSAW MAP / 04"
    desc = (
        f"Spis wszystkich {total} opublikowanych stron serwisu WARSAW MAP / 04 — "
        f"moduły, testy animacji, narzędzia, dema i {n_places} miejsc atlasu Warszawy. "
        "Linki, opisy i ścieżki w repozytorium."
    )
    if len(desc) > 300:                       # meta description: 40–300 (S-38)
        desc = f"Spis wszystkich {total} opublikowanych stron serwisu WARSAW MAP / 04 z linkami, opisami i ścieżkami w repozytorium."
    desc_attr = esc(desc)

    chips = [f'<button type="button" class="chip" data-filter="all" aria-pressed="true">Wszystkie <b>{total}</b></button>']
    for gid, label, _ in GROUPS:
        n = stats["groups"].get(gid, 0)
        if n:
            chips.append(
                f'<button type="button" class="chip" data-filter="{gid}" aria-pressed="false">{esc(label)} <b>{n}</b></button>'
            )

    sections = []
    for gid, label, gdesc in GROUPS:
        group_rows = [r for r in rows if r["group"] == gid]
        if not group_rows:
            continue
        items = []
        for r in group_rows:
            tag = '<span class="tag">legacy</span>' if r.get("legacy") else ""
            items.append(
                '      <li class="entry" data-group="{gid}" data-search="{search}">\n'
                '        <div class="head"><a class="title" href="{href}">{title}</a>{tag}</div>\n'
                '        <p class="desc">{desc}</p>\n'
                '        <p class="foot"><code>{rel}</code><span class="path">{path}</span></p>\n'
                '      </li>'.format(
                    gid=gid,
                    search=esc(r["search"]),
                    href=esc(r["href"]),
                    title=esc(r["title"]),
                    tag=(" " + tag) if tag else "",
                    desc=esc(r["desc"] or "—"),
                    rel=esc(r["rel"]),
                    path=esc(r["path"]),
                )
            )
        sections.append(
            f'''  <section class="group" aria-labelledby="g-{gid}">
    <h2 id="g-{gid}">{esc(label)} <span class="count">{len(group_rows)}</span></h2>
    <p class="gdesc">{esc(gdesc)}</p>
    <ul class="pages">
{chr(10).join(items)}
    </ul>
  </section>'''
        )

    script = """<script>
(function () {
  document.documentElement.classList.add('js');
  var entries = Array.prototype.slice.call(document.querySelectorAll('.entry'));
  var sections = Array.prototype.slice.call(document.querySelectorAll('section.group'));
  var chips = Array.prototype.slice.call(document.querySelectorAll('.chip'));
  var q = document.getElementById('q');
  var result = document.getElementById('result');
  var empty = document.getElementById('empty');
  var fold = function (s) {
    return (s || '').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
  };
  var group = 'all';
  function apply() {
    var needle = fold(q.value.trim());
    var shown = 0;
    entries.forEach(function (el) {
      var okGroup = group === 'all' || el.getAttribute('data-group') === group;
      var okQuery = !needle || el.getAttribute('data-search').indexOf(needle) !== -1;
      var on = okGroup && okQuery;
      el.hidden = !on;
      if (on) shown += 1;
    });
    sections.forEach(function (sec) {
      sec.hidden = !sec.querySelector('.entry:not([hidden])');
    });
    result.textContent = shown === entries.length ? '' : 'Pokazano ' + shown + ' z ' + entries.length + ' stron';
    empty.classList.toggle('on', shown === 0);
  }
  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      group = chip.getAttribute('data-filter');
      chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c === chip)); });
      apply();
    });
  });
  q.addEventListener('input', apply);
})();
</script>"""

    return f'''<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{desc_attr}">
<link rel="canonical" href="{esc(canon)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{desc_attr}">
<meta property="og:type" content="website">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<style>{CSS}</style>
</head>
<body>
<header>
  <div class="wrap">
    <p class="eyebrow">WARSAW MAP · 04 · INDEKS</p>
    <h1>Lista stron</h1>
    <p class="sub">Wszystkie opublikowane strony serwisu w jednym miejscu: moduły, testy animacji,
      narzędzia, dema i miejsca atlasu Warszawy — z linkiem, opisem, ścieżką w repozytorium
      i adresem publikacji. To ten sam zbiór stron co <a href="sitemap.xml">sitemap.xml</a>;
      strona jest generowana z dysku przez <code>tools/build_pages_list.py</code> (S-45),
      więc nowa strona pojawia się tutaj po przebudowie, a nie z ręcznej listy.
      Poza listą zostaje tylko panel administracyjny atlasu (<code>noindex</code>).</p>
    <div class="stats">
      <span class="chip-stat"><b>{total}</b> stron</span>
      <span class="chip-stat"><b>{n_groups}</b> grup</span>
      <span class="chip-stat"><b>{n_places}</b> miejsc</span>
      <span class="chip-stat"><b>{stats["modules"]}</b> modułów w nav.json</span>
    </div>
    <div class="controls">
      <label for="q" class="sub" style="margin:0;font-size:.8rem">Szukaj</label>
      <input type="search" id="q" placeholder="np. map, flow, kino, pałac…" autocomplete="off">
      {''.join(chips)}
    </div>
    <p class="result" id="result" aria-live="polite"></p>
  </div>
</header>
<main class="wrap">
{chr(10).join(sections)}
  <p class="empty-note" id="empty">Brak stron pasujących do filtra.</p>
</main>
<footer>
  <div class="wrap">
    <p>WARSAW MAP · 04 · Lista stron · <a href="./">strona główna</a> ·
      <a href="sitemap.xml">sitemap.xml</a> · <a href="plansze.html">plansze Full HD</a> ·
      <a href="glos.html">Voice Lab</a> · <a href="podglad-galezi.html">podgląd gałęzi</a></p>
    <p>Regeneracja: <code>python3 tools/build_pages_list.py</code> · kontrola w CI:
      <code>python3 tools/build_pages_list.py --check</code> · rejestr:
      <a href="WORKFLOW_REGISTRY.md">WORKFLOW_REGISTRY.md</a> (S-45)</p>
  </div>
</footer>
{script}
</body>
</html>
'''


def build() -> tuple[str, list[dict], dict]:
    rows, stats = collect()
    return render(rows, stats), rows, stats


def main() -> int:
    ap = argparse.ArgumentParser(description="S-45 — lista wszystkich opublikowanych stron")
    ap.add_argument("--check", action="store_true",
                    help="nie zapisuj; sprawdź aktualność strony na dysku (CI)")
    ap.add_argument("--json", action="store_true", help="raport maszynowy")
    args = ap.parse_args()

    page, rows, stats = build()
    current = ""
    if os.path.isfile(OUT):
        with open(OUT, encoding="utf-8", errors="replace") as fh:
            current = fh.read()
    stale = current != page

    if args.json:
        print(json.dumps({
            "pages": stats["total"],
            "places": stats["places"],
            "modules": stats["modules"],
            "groups": stats["groups"],
            "bytes": len(page.encode("utf-8")),
            "stale": stale,
        }, ensure_ascii=False, indent=2))
        return 1 if (args.check and stale) else 0

    if args.check:
        if stale:
            print("strony.html nieaktualny — uruchom tools/build_pages_list.py")
            return 1
        print(f"strony.html aktualny ({stats['total']} stron, {len(stats['groups'])} grup)")
        return 0

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(page)
    print(f"✓ strony.html — {stats['total']} stron w {len(stats['groups'])} grupach, "
          f"{len(page.encode('utf-8')) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
