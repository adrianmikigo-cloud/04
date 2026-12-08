#!/usr/bin/env python3
"""Render the static part of flow/index.html from flow/flow.json.

Why this exists
---------------
flow/ used to be a JavaScript-only page: the markup was an empty <div
id="stage"> and flow.js had to fetch flow.json before a single card existed.
If any link in that chain broke — an old browser choking on modern syntax, a
blocked/cached module, a proxy that refuses fetch — the page looked empty,
with no error and no films.

The catalogue is now rendered into the HTML at build time:

  * every catalogue item is a real <a href="…"> card, so the grid works with
    JavaScript disabled and opens its source video, image, or audio file directly,
  * the same data is inlined as <script id="flowData"> so the enhanced
    player does not need a network round-trip,
  * flow.js only takes over when it boots (filters, layouts, lightbox).

Conventions: HTML between the FLOW_STATIC_START/END markers is rewritten,
as is the flowData block. Everything else in flow/index.html is hand-written.

Run: python3 tools/build_flow_page.py   (after tools/build_flow_manifest.py)
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "flow" / "index.html"
DATA = ROOT / "flow" / "flow.json"

STATIC_START = "<!-- FLOW_STATIC_START -->"
STATIC_END = "<!-- FLOW_STATIC_END -->"
DATA_START = "<!-- FLOW_DATA_START -->"
DATA_END = "<!-- FLOW_DATA_END -->"

PLAY_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true">'
            '<path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>')


def esc(value):
    return html.escape(str(value if value is not None else ""), quote=True)


def media(rel):
    """Repo-root relative paths become sibling-relative (page is /flow/)."""
    if not rel:
        return ""
    low = rel.lower()
    if low.startswith(("http://", "https://", "//", "data:", "#", "../", "./")):
        return rel
    return "../" + rel.lstrip("/")


def media_kind(item):
    """Infer a browser-openable media type from the catalogue path."""
    declared = str(item.get("type") or item.get("kind") or "").lower()
    if declared in {"image", "photo", "picture"}:
        return "image"
    if declared in {"audio", "sound", "music"}:
        return "audio"
    suffix = pathlib.PurePosixPath(str(item.get("path") or "").split("?", 1)[0]).suffix.lower()
    if suffix in {".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif", ".svg", ".bmp", ".tif", ".tiff"}:
        return "image"
    if suffix in {".mp3", ".wav", ".ogg", ".opus", ".flac", ".m4a", ".aac", ".aiff", ".aif"}:
        return "audio"
    return "video"


def fmt_time(seconds):
    try:
        total = max(0, int(seconds or 0))
    except (TypeError, ValueError):
        return "—"
    return f"{total // 60}:{total % 60:02d}"


def fmt_meta(item):
    parts = []
    if item.get("duration"):
        parts.append(f"{fmt_time(item['duration'])} MIN")
    if item.get("fps"):
        parts.append(f"{round(float(item['fps']))} FPS")
    elif item.get("w") and item.get("h"):
        parts.append(f"{item['w']}×{item['h']}")
    if not parts:
        parts.append(media_kind(item).upper())
    return " · ".join(parts)


def order(items):
    """Same order the page uses for ALL: featured first, then longest, then title."""
    return sorted(
        items,
        key=lambda i: (
            -int(bool(i.get("featured"))),
            -(i.get("duration") or 0),
            (i.get("title") or "").lower(),
        ),
    )


def card(item, index):
    title = item.get("title") or item.get("id")
    kind = media_kind(item)
    poster_path = (item.get("big") or item.get("thumb") or item.get("poster")
                   or (item.get("path") if kind == "image" else ""))
    poster = media(poster_path)
    src = media(item.get("path"))
    badge = '<span class="feat">FEATURED</span>' if item.get("featured") else ""
    eager = ' fetchpriority="high"' if index < 2 else ' loading="lazy"'
    img = (f'<img src="{esc(poster)}" alt="{esc(title)} — poster"{eager} decoding="async">'
           if poster else f'<span class="media-placeholder {kind}" aria-hidden="true">'
                          f'{"♫" if kind == "audio" else "▶"}</span>')
    action = {"video": "Play", "image": "Open image", "audio": "Open audio"}[kind]
    duration_badge = fmt_time(item.get("duration")) if item.get("duration") and kind == "video" else kind.upper()
    play = f'<span class="fcard-play">{PLAY_SVG}</span>' if kind == "video" else ""
    return (
        f'<a class="fcard" data-open="{esc(item.get("id"))}" href="{esc(src)}"'
        f' target="_blank" rel="noopener" aria-label="{action} {esc(title)}">'
        f'<span class="fcard-media">{badge}{img}'
        f'<span class="badge-dur">{esc(duration_badge)}</span>{play}</span>'
        f'<span class="fcard-body">'
        f'<span class="fcard-cat">{esc(item.get("category"))}</span>'
        f'<span class="fcard-title">{esc(title)}</span>'
        f'<span class="fcard-meta"><span>{esc(fmt_meta(item))}</span>'
        f'<span>{esc(item.get("year") or "2026")}</span></span>'
        f'</span></a>'
    )


def build_static(items):
    cards = "\n".join(card(item, n) for n, item in enumerate(order(items)))
    return f'{STATIC_START}\n<div class="l-grid">\n{cards}\n</div>\n{STATIC_END}'


def build_data(catalogue):
    payload = json.dumps(catalogue, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/")
    return (f'{DATA_START}\n<script type="application/json" id="flowData">'
            f'{payload}</script>\n{DATA_END}')


def replace_block(text, start, end, block):
    i, j = text.find(start), text.find(end)
    if i == -1 or j == -1 or j < i:
        raise SystemExit(f"ERROR: markers {start} / {end} not found in {PAGE}")
    return text[:i] + block + text[j + len(end):]


def main():
    if not DATA.is_file():
        print("ERROR: flow/flow.json missing — run tools/build_flow_manifest.py first", file=sys.stderr)
        return 1
    catalogue = json.loads(DATA.read_text(encoding="utf-8"))
    items = catalogue["items"]
    page = PAGE.read_text(encoding="utf-8")

    page = replace_block(page, STATIC_START, STATIC_END, build_static(items))
    page = replace_block(page, DATA_START, DATA_END, build_data(catalogue))

    count = f"{len(items)} ITEMS"
    page = re.sub(r'(<span class="count-pill" id="catCount">)[^<]*(</span>)',
                  lambda m: m.group(1) + count + m.group(2), page, count=1)
    PAGE.write_text(page, encoding="utf-8")

    missing = [i for i in items
               if not (ROOT / i["path"]).is_file()
               or not (ROOT / (i.get("big") or i.get("thumb") or i.get("poster") or "")).is_file()]
    print(f"flow/index.html: {len(items)} static cards, inline data {len(json.dumps(catalogue)) // 1024} KB")
    if missing:
        print(f"WARNING: {len(missing)} entries point at files that are not on disk", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
