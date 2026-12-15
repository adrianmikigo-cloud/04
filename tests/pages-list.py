#!/usr/bin/env python3
"""Tests for `tools/build_pages_list.py` — the site-wide page list (`strony.html`).

    python3 tests/pages-list.py

The list is generated from disk, so the test breaks each source in a throwaway
copy and checks what the builder is supposed to do:

  1. every published page in the tree is on the list, each exactly once,
     with a relative link that resolves to the real file;
  2. the set equals `sitemap.xml` (S-39) — the list adds its own page, which
     the sitemap does not know about yet on a first build, and stays in step
     with the sitemap after a rebuild;
  3. the page is self-contained: valid metadata (title, description, lang,
     one h1, canonical, og:title), no external resources, non-empty groups;
  4. nav.json wins for registered modules (title/description/group), places
     come from `locations.json` with district and precision stated;
  5. a new HTML page appears on the list after a rebuild and disappears when
     it is removed; a page without metadata still gets an entry;
  6. --check reports a stale page instead of writing it, and passes after a
     rebuild (CI gate).

Exit code 0 = every case behaved as specified.
"""
from __future__ import annotations

import html as _html
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
FAILS: list[str] = []
PASSED = 0

KEEP = (
    "tools/build_pages_list.py",
    "tools/build_sitemap.py",
    "assets/data/nav.json",
    "warsaw-map/data/locations.json",
)


def check(name: str, condition: bool, detail: str = "") -> None:
    global PASSED
    if condition:
        PASSED += 1
    else:
        FAILS.append(f"{name}{' — ' + detail if detail else ''}")


def make_copy() -> pathlib.Path:
    """The builder's inputs + every real HTML page (they are ~1.3 MB in total)."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="pages-list-"))
    for rel in KEEP:
        dst = tmp / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dst)
    for src in ROOT.rglob("*.html"):
        rel = src.relative_to(ROOT)
        if any(part in {".git", ".pages-out", "node_modules"} for part in rel.parts):
            continue
        dst = tmp / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    return tmp


def run_build(copy: pathlib.Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(copy / "tools" / "build_pages_list.py"), *args],
        capture_output=True, text=True, cwd=copy,
    )


def tree_pages(copy: pathlib.Path) -> list[str]:
    """Every published HTML page the builder should see (sitemap rule)."""
    out = []
    for path in copy.rglob("*.html"):
        rel = path.relative_to(copy).as_posix()
        if rel == "warsaw-map/admin.html":
            continue
        out.append(rel)
    return sorted(out)


def entries(page: str) -> list[dict]:
    """Extract the rendered entries: href, group, search, foot path."""
    out = []
    for m in re.finditer(r'<li class="entry" data-group="([^"]+)" data-search="[^"]*">(.*?)</li>', page, re.S):
        body = m.group(2)
        href = re.search(r'<a class="title" href="([^"]+)">', body)
        title = re.search(r'<a class="title" href="[^"]+">(.*?)</a>', body)
        rel = re.search(r"<code>(.*?)</code>", body)
        out.append({
            "group": m.group(1),
            "href": href.group(1) if href else "",
            "title": _html.unescape(title.group(1)) if title else "",
            "rel": rel.group(1) if rel else "",
            "body": body,
        })
    return out


def main() -> int:
    copy = make_copy()
    page_path = copy / "strony.html"

    # ── 1. first build covers every published page exactly once
    proc = run_build(copy)
    check("the first build succeeds", proc.returncode == 0, proc.stderr.strip()[:200])
    check("strony.html is written", page_path.is_file())
    page = page_path.read_text(encoding="utf-8")
    rows = entries(page)
    wanted = tree_pages(copy) + ["strony.html"]
    listed = [r["rel"] for r in rows]
    check("every published page is listed", set(wanted) <= set(listed),
          f"brakuje: {sorted(set(wanted) - set(listed))[:3]}")
    check("the list adds no extra page", set(listed) <= set(wanted),
          f"nadmiarowe: {sorted(set(listed) - set(wanted))[:3]}")
    check("no page is listed twice", len(listed) == len(set(listed)),
          f"{len(listed)} wpisów, {len(set(listed))} unikalnych")
    check("the list includes itself", "strony.html" in listed)

    # every href resolves to the real file from the list's location
    unresolved = []
    for r in rows:
        target = r["href"]
        if target == "./":
            path = copy / "index.html"
        elif target.endswith("/"):
            path = copy / target / "index.html"
        else:
            path = copy / target
        if not path.is_file():
            unresolved.append(r["href"])
    check("every href resolves to an existing file", not unresolved, ", ".join(unresolved[:4]))

    # ── 2. the set matches sitemap.xml (plus strony.html on the first build)
    run_build(copy)
    sys.path.insert(0, str(copy / "tools"))
    import importlib
    sitemap_mod = importlib.import_module("build_sitemap")
    sitemap_pages = set(sitemap_mod.walk_html())
    rows2 = entries(page_path.read_text(encoding="utf-8"))
    listed2 = {r["rel"] for r in rows2}
    check("the list equals the sitemap page set", listed2 == sitemap_pages,
          f"lista−sitemap: {sorted(listed2 - sitemap_pages)[:3]}, sitemap−lista: {sorted(sitemap_pages - listed2)[:3]}")
    check("admin panel stays off the list", "warsaw-map/admin.html" not in listed2)

    # ── 3. metadata and self-containment
    check("title present", "<title>" in page and "Lista stron" in page)
    desc = ""
    for tag in re.findall(r"<meta\b[^>]*>", page, re.I):
        attrs = dict(re.findall(r'([a-zA-Z-]+)="([^"]*)"', tag))
        if attrs.get("name") == "description":
            desc = attrs.get("content", "")
    check("description within 40–300 chars", 40 <= len(desc) <= 300, str(len(desc)))
    check("lang on <html>", re.search(r'<html[^>]+lang="pl"', page) is not None)
    check("exactly one <h1>", len(re.findall(r"<h1[\s>]", page)) == 1)
    canon = re.search(r'<link rel="canonical" href="([^"]+)"', page)
    check("canonical under the Pages base",
          canon is not None and canon.group(1) == "https://adrianmikigo-cloud.github.io/04/strony.html")
    check("og:title present", re.search(r'<meta property="og:title" content="[^"]+"', page) is not None)
    body = page.split("<script>")[0]
    loaded = re.findall(r'<(?:script|img|iframe|source|video|audio)\b[^>]*\bsrc="https?://', body, re.I)
    loaded += re.findall(r'<link\b[^>]*rel="(?:stylesheet|preconnect|preload)"[^>]*href="https?://', body, re.I)
    check("no external resource is loaded", not loaded, ", ".join(loaded[:2]))
    check("no absolute /04/ link in the markup", re.search(r'href="/04/', body) is None)
    groups = re.findall(r'<section class="group" aria-labelledby="g-([a-z]+)"', page)
    check("several groups are rendered", len(groups) >= 4, ", ".join(groups))
    check("entries are distributed across groups",
          len({r["group"] for r in rows2}) == len(groups), str(len(groups)))

    # ── 4. nav.json wins for modules; places come from locations.json
    nav = json.loads((copy / "assets/data/nav.json").read_text(encoding="utf-8"))
    nav_hrefs = {mod["href"]: mod for mod in nav["modules"]}
    wrong_title = []
    for r in rows2:
        mod = nav_hrefs.get(r["rel"])
        if mod and r["title"] and mod.get("title_pl") and r["title"] != mod["title_pl"]:
            wrong_title.append(r["rel"])
    check("registered modules use the nav.json title", not wrong_title, ", ".join(wrong_title[:3]))
    sample = rows2[0]
    check("module entries carry their group from nav.json",
          all(r["group"] == nav_hrefs[r["rel"]].get("group") for r in rows2 if r["rel"] in nav_hrefs))

    places = json.loads((copy / "warsaw-map/data/locations.json").read_text(encoding="utf-8"))["locations"]
    place_rows = [r for r in rows2 if r["group"] == "places"
                  and r["rel"].startswith("warsaw-map/miejsce/") and r["rel"] != "warsaw-map/miejsce/index.html"]
    check("every place in locations.json has an entry", len(place_rows) == len(places),
          f"{len(place_rows)} vs {len(places)}")
    by_pid = {p["id"]: p for p in places}
    first = place_rows[0]
    pid = first["rel"].split("/")[-2]
    place = by_pid.get(pid)
    check("a place entry uses the Polish name", place is not None and place["name_pl"] in first["title"])
    check("a place entry states district and precision",
          place is not None and place.get("district", "") in first["body"] and "precyzja:" in first["body"])
    check("the places index comes first in its group",
          rows2[next(i for i, r in enumerate(rows2) if r["group"] == "places")]["rel"]
          == "warsaw-map/miejsce/index.html")

    # ── 5. a new page appears; a removed page disappears; a bare page still lists
    extra = copy / "nowa-strona" / "index.html"
    extra.parent.mkdir(parents=True)
    extra.write_text("<!doctype html><html lang='pl'><head><title>Nowa strona testowa</title>"
                     "<meta name='description' content='Strona testowa bez rejestru — sprawdza wpis z metadanych.'>"
                     "<link rel='canonical' href='https://adrianmikigo-cloud.github.io/04/nowa-strona/'></head>"
                     "<body><h1>Nowa strona</h1></body></html>", encoding="utf-8")
    run_build(copy)
    page = page_path.read_text(encoding="utf-8")
    check("a new page appears after a rebuild", "nowa-strona/index.html" in page and "Nowa strona testowa" in page)
    check("a new page joins the index group", 'data-group="other" data-search="nowa strona testowa' in page)
    extra.unlink()
    extra.parent.rmdir()
    run_build(copy)
    check("a removed page disappears after a rebuild", "nowa-strona/index.html" not in page_path.read_text(encoding="utf-8"))

    bare = copy / "brana.html"
    bare.write_text("<!doctype html><html lang='pl'><head><title>Brana strona</title></head><body></body></html>",
                    encoding="utf-8")
    proc = run_build(copy)
    check("a page without metadata does not break the build", proc.returncode == 0, proc.stderr.strip()[:160])
    check("a page without metadata still gets an entry", "brana.html" in page_path.read_text(encoding="utf-8"))
    bare.unlink()
    run_build(copy)

    # ── 6. --check reports a stale page instead of writing it
    (copy / "assets/data/nav.json").write_text(
        (copy / "assets/data/nav.json").read_text(encoding="utf-8").replace("Kino wideo", "Kino wideo (test)", 1),
        encoding="utf-8")
    proc = run_build(copy, "--check")
    check("--check fails on a stale page", proc.returncode == 1, proc.stdout.strip()[:120])
    check("--check names the stale file", "strony.html" in proc.stdout, proc.stdout.strip()[:120])
    run_build(copy)
    proc = run_build(copy, "--check")
    check("--check passes after a rebuild", proc.returncode == 0 and "aktualny" in proc.stdout,
          proc.stdout.strip()[:120])

    # the report is machine-readable
    proc = run_build(copy, "--json")
    data = json.loads(proc.stdout)
    check("--json reports the page count", data.get("pages") == len(entries(page_path.read_text(encoding="utf-8"))),
          str(data.get("pages")))
    check("--json reports freshness", data.get("stale") is False)

    shutil.rmtree(copy, ignore_errors=True)

    if FAILS:
        print(f"\npages list: {PASSED} passed, {len(FAILS)} failed")
        for fail in FAILS:
            print(f"  - {fail}")
        return 1
    print(f"\npages list: {PASSED} passed, 0 failed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
