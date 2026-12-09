#!/usr/bin/env python3
"""Build the WARSAW FIVE — Cinematic Media Library central index.

Scans the real production folders (it never assumes they live in one place —
each root is listed explicitly) and writes `assets/studio/studio-index.json`,
the single source of truth consumed by /studio/.

  HEROES     assets/img/characters   assets/media/characters   assets/media/wallpapers
  KEYFRAMES  assets/img/keyframes    assets/media/keyframes    assets/media/acts (stills + cross-listed clips)
  CINEMATIC  assets/img/scenes       assets/img/styles         assets/img/cover      assets/img/poster
             assets/img/concept-art  assets/img/behind-the-scenes  assets/img/reference
             assets/img/props        assets/img/vehicles
  SCENERIE   assets/img/locations    assets/img/backgrounds    assets/media/scenery
  VIDEO      every video file in the repository (.mp4/.webm/.mov/.m4v/.ogv)
  TRAILER    the finished presentation cuts (cross-listing of VIDEO)
  LOGOS      assets/media/logos      (+ logo-sting animation clips, cross-listing)
  FLOW       flow/                   (every production clip + its same-stem poster)

Relations are computed from filename/path tokens with a TF-IDF weighting and
from real manifests (media-manifest.json / video-manifest.json). No relations
are invented — an item only links to another when they share a rare,
meaningful token or a same-stem poster.

Stdlib only, so the GitHub Pages workflow can regenerate the index on every
deploy without installing anything. Thumbnails are NOT generated here — they
are committed derivatives (see tools/build_studio_thumbs.py) and their paths
follow a strict convention recorded in the index.

Run:  python3 tools/build_studio_index.py
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import re
import sys
import unicodedata
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "studio" / "studio-index.json"
THUMBS = ROOT / "assets" / "studio" / "thumbs"

sys.path.insert(0, str(ROOT / "tools"))
try:  # reuse the stdlib image-header parser from build_media
    from build_media import read_image_size
except Exception:  # pragma: no cover - fallback if moved
    def read_image_size(path):  # type: ignore
        return None

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".svg"}
VIDEO_EXT = {".mp4", ".webm", ".mov", ".m4v", ".ogv"}
SKIP_DIRS = {".git", "node_modules", ".pages-out", "used_masters"}

CATALOG_DEFS = [
    ("heroes", "HEROES", "Bohaterowie",
     "Postacie, portrety, sylwetki, pozy i emocje",
     ["assets/img/characters", "assets/media/characters", "assets/media/wallpapers"]),
    ("keyframes", "KEYFRAMES", "Kadry kluczowe",
     "Ujęcia i sekwencje — kadry kluczowe, act shots,ujęcia aktu 1",
     ["assets/img/keyframes", "assets/media/keyframes", "assets/media/acts"]),
    ("cinematic", "CINEMATIC", "Materiały filmowe",
     "Kadry filmowe, sceny, style, concept art, key visuals i props",
     ["assets/img/scenes", "assets/img/styles", "assets/img/cover", "assets/img/poster",
      "assets/img/concept-art", "assets/img/behind-the-scenes", "assets/img/reference",
      "assets/img/props", "assets/img/vehicles"]),
    ("scenerie", "SCENERIE", "Lokacje",
     "Lokacje, krajobrazy, wnętrza, miasta i otoczenie",
     ["assets/img/locations", "assets/img/backgrounds", "assets/media/scenery"]),
    ("video", "VIDEO", "Materiały wideo",
     "Wszystkie materiały wideo — testy, klipy aktów, źródła",
     []),  # every video in the repo
    ("trailer", "TRAILER", "Zwiastuny",
     "Zwiastuny, zapowiedzi i gotowe sekwencje prezentacyjne",
     []),  # cross-list of VIDEO (rule-based)
    ("logos", "LOGOS", "Logotypy",
     "Logotypy, warianty, przezroczyste RGBA i animacje",
     ["assets/media/logos"]),
    ("flow", "FLOW", "Klipy produkcyjne",
     "Klipy produkcyjne MP4 — przejścia kamery, trailer, tramwaj i most",
     []),  # cross-list of VIDEO: every clip in flow/ (posters become thumbs)
]
PRIMARY_IMAGE_CATALOG = {
    "assets/img/characters": "heroes", "assets/media/characters": "heroes", "assets/media/wallpapers": "heroes",
    "assets/img/keyframes": "keyframes", "assets/media/keyframes": "keyframes", "assets/media/acts": "keyframes",
    "assets/img/scenes": "cinematic", "assets/img/styles": "cinematic", "assets/img/cover": "cinematic",
    "assets/img/poster": "cinematic", "assets/img/concept-art": "cinematic",
    "assets/img/behind-the-scenes": "cinematic", "assets/img/reference": "cinematic",
    "assets/img/props": "cinematic", "assets/img/vehicles": "cinematic",
    "assets/img/locations": "scenerie", "assets/img/backgrounds": "scenerie", "assets/media/scenery": "scenerie",
    "assets/media/logos": "logos",
}

STOPWORDS = {
    "the", "and", "of", "a", "to", "in", "on", "at", "with", "from", "for",
    "png", "jpg", "jpeg", "webp", "mp4", "webm", "mov",
    "assets", "img", "media", "act", "acts", "act1", "act2", "act3",
    "v01", "v02", "v03", "v04", "test", "final", "master", "new", "old",
    "image", "shot", "frame", "still", "render",
}
HERO_TOKENS = {"zosia", "kuba", "mila", "antek", "nina", "jadwiga", "wiktor", "halina", "tomasz"}


def rel(path: pathlib.Path) -> str:
    return path.relative_to(ROOT).as_posix()


def slugify_id(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]


def prettify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = re.sub(r"[-_]+", " ", text).strip()
    text = re.sub(r"\s+", " ", text)
    return text[:1].upper() + text[1:] if text else text


def strip_diacritics(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return [t for t in TOKEN_RE.findall(strip_diacritics(text.lower()))]


def title_from_name(stem: str) -> str:
    cleaned = re.sub(
        r"^(?:a\d{1,2}[-_]e\d{1,2}[-_]s\d{1,2}(?:[-_]\d{1,2})?|"
        r"(?:act\d+[-_])?ep\d{1,2}(?:[-_](?:sc|scene|s)\d{1,2})?(?:[-_]\d{1,2})?|"
        r"(?:sc|scene)\d{1,2}(?:[-_]\d{1,2})?|keyframe-\d+|char-\d{2}-[a-z]+|logo-(?:en|pl)-[a-z0-9]+|"
        r"board-[a-z0-9-]+|wallpaper_[a-z]+|scenery-\d+|scene-\d+[a-z]?|location-[a-z0-9-]+|style-\d+|"
        r"prop-[a-z0-9-]+|vehicle-[a-z0-9-]+|background-[a-z0-9-]+|concept-[a-z0-9-]+|process-[a-z0-9-]+|"
        r"reference-[a-z0-9-]+|palette-[a-z0-9-]+)[-_]*",
        "", stem)
    words = re.sub(r"[-_]+", " ", cleaned).strip(" .")
    if not words:
        words = re.sub(r"[-_]+", " ", stem).strip(" .")
    words = re.sub(r"\bcopy\b", "", words, flags=re.I).strip()
    return words[:1].upper() + words[1:] if words else prettify(stem)


ROOT_LABELS = {
    "assets/img/characters": "Postacie", "assets/media/characters": "Postacie",
    "assets/media/wallpapers": "Tapety",
    "assets/img/keyframes": "Seria kluczowa", "assets/media/keyframes": "Seria kluczowa",
    "assets/media/acts": "Sekwencje",
    "assets/img/scenes": "Sceny", "assets/img/styles": "Style renderingu",
    "assets/img/cover": "Key visual", "assets/img/poster": "Plakat",
    "assets/img/concept-art": "Concept art", "assets/img/behind-the-scenes": "Behind the scenes",
    "assets/img/reference": "Referencje", "assets/img/props": "Props", "assets/img/vehicles": "Pojazdy",
    "assets/img/locations": "Lokacje", "assets/img/backgrounds": "Tła / wnętrza",
    "assets/media/scenery": "Lokacje", "assets/media/logos": "Logotypy",
}

def subcategory(path: str, primary: str) -> str:
    """Human label for where the file lives — derived from paths, never invented."""
    p = pathlib.PurePosixPath(path)
    parts = p.parts
    root_label = None
    consumed = 0
    for root, label in ROOT_LABELS.items():
        rp = pathlib.PurePosixPath(root).parts
        if parts[: len(rp)] == rp:
            root_label, consumed = label, len(rp)
            break
    folders = list(parts[consumed:-1])

    labels: list[str] = [root_label] if root_label else []
    for seg in folders:
        low = seg.lower()
        m = re.fullmatch(r"act-(\d+)", low)
        if m:
            labels = ["Akt " + m.group(1)] + labels[:0] if False else ["Akt " + m.group(1)]
            continue
        m = re.fullmatch(r"(?:ep|e)(\d{1,2})-sc(?:ene)?(\d{1,2})(?:-(.+))?", low)
        if m:
            lab = f"EP {int(m.group(1)):02d} · SC {int(m.group(2)):02d}"
            if m.group(3):
                lab += " · " + prettify(m.group(3))
            labels.append(lab)
            continue
        if low.startswith("char-"):
            m2 = re.match(r"char-\d{2}-([a-z]+)", low)
            if m2:
                labels = ["Postacie · " + prettify(m2.group(1))]
                continue
        label_map = {
            "full_body": "Full body", "portraits": "Portraits",
            "expressions": "Wyrazy twarzy", "expressions-sheets": "Plansze emocji",
            "poses": "Pozy", "emotions": "Emocje", "gestures": "Gesty",
            "turnarounds": "Turnarounds", "ink3d": "Ink 3D · portrety",
            "extras": "Extras", "group": "Group",
            "05_render": "Rendery", "04_working_files": "Pliki robocze",
        }
        lab = label_map.get(low)
        if lab is None:
            lab = prettify(seg)
            if lab.lower() in {x.lower() for x in labels}:
                continue
        labels.append(lab)
    seen: list[str] = []
    for lab in labels:
        if lab and lab not in seen:
            seen.append(lab)
    return " · ".join(seen)

def logo_sub(name: str) -> str:
    n = name.lower()
    if n.startswith("board-"):
        return "Plansze porównawcze"
    base = "EN" if "-en-" in n or n.startswith("logo-en") else ("PL" if "-pl-" in n or n.startswith("logo-pl") else "Logo")
    if "transparent" in n:
        return base + " · Przezroczyste RGBA"
    if "map-transparent" in n:
        return base + " · Mapa RGBA"
    if "dark" in n:
        return base + " · Dark"
    if "spire" in n:
        return base + " · Spire"
    if "frameless" in n:
        return base + " · Frameless"
    return base


def hero_sub(name: str) -> str | None:
    m = re.match(r"(?i)wallpaper_([A-Za-z]+)_", name)
    if m:
        return "Tapety · " + prettify(m.group(1))
    return None


def load_json(path: pathlib.Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def gather_caption_maps():
    """basename -> caption dict, merged from every captions.json under cataloged roots."""
    merged: dict[str, dict] = {}
    roots = [r for _, _, _, _, rs in CATALOG_DEFS for r in rs]
    extra = ["assets/media/acts"]
    for root in set(roots + extra):
        base = ROOT / root
        if not base.is_dir():
            continue
        for cap in base.rglob("captions.json"):
            data = load_json(cap)
            if isinstance(data, dict):
                for key, val in data.items():
                    if isinstance(val, dict):
                        merged.setdefault(pathlib.PurePosixPath(key).name, val)
    return merged


def gather_manifest_maps():
    by_src: dict[str, dict] = {}
    mm = load_json(ROOT / "assets/data/media-manifest.json")
    if isinstance(mm, dict):
        for act_bucket in (mm.get("acts") or {}).values():
            for kind in ("images", "videos"):
                for it in act_bucket.get(kind, []) or []:
                    if it.get("src"):
                        by_src.setdefault(it["src"], {}).update(it)
        for key in ("logos", "characters", "latest", "branchVideos"):
            for it in mm.get(key) or []:
                if isinstance(it, dict) and it.get("src"):
                    by_src.setdefault(it["src"], {}).update(it)
    vm = load_json(ROOT / "assets/data/video-manifest.json")
    video_by_src: dict[str, dict] = {}
    if isinstance(vm, dict):
        for it in vm.get("films") or []:
            if it.get("src"):
                video_by_src[it["src"]] = it
                by_src.setdefault(it["src"], {}).update(it)
    return by_src, video_by_src


def load_keep_png() -> set[str]:
    keep: set[str] = set()
    p = ROOT / "tools" / "pages-keep-png.txt"
    if p.is_file():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                keep.add(line)
    return keep


def iter_repo_videos():
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in VIDEO_EXT:
            continue
        yield rel(path), path


def iter_catalog_images():
    seen: set[str] = set()
    for _id, _l, _pl, _d, roots in CATALOG_DEFS:
        for root in roots:
            base = ROOT / root
            if not base.is_dir():
                continue
            for path in base.rglob("*"):
                if not path.is_file():
                    continue
                if any(part in SKIP_DIRS for part in path.parts):
                    continue
                if path.suffix.lower() not in IMAGE_EXT:
                    continue
                r = rel(path)
                if r in seen:
                    continue
                seen.add(r)
                yield r, path


def thumb_paths(path: str) -> tuple[str, str]:
    """Convention-based thumbnail paths. Never the original file."""
    if path.startswith("assets/img/"):
        sub = path[len("assets/img/"):]
        stem = str(pathlib.PurePosixPath(sub).with_suffix(""))
        return f"assets/thumbs/{stem}.webp", f"assets/thumbs/{stem}@2x.webp"
    stem = str(pathlib.PurePosixPath(path).with_suffix(""))
    return f"assets/studio/thumbs/{stem}.webp", f"assets/studio/thumbs/{stem}@2x.webp"


def fmt_bytes(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return (f"{n:.1f} {unit}" if unit != "B" else f"{n} B")
        n /= 1024
    return f"{n} B"


def stable_stamp(fresh: dict) -> str:
    """Keep the previous `generated` when the new payload is otherwise identical."""
    now = datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        current = json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return now
    strip = lambda data: {k: v for k, v in data.items() if k != "generated"}
    return current.get("generated") or now if strip(current) == strip(fresh) else now


def main() -> int:
    captions = gather_caption_maps()
    by_src, video_by_src = gather_manifest_maps()
    keep_png = load_keep_png()

    items: list[dict] = []
    seen_paths: set[str] = set()

    def add_item(path: str, abs_path: pathlib.Path, primary: str | None, catalogs: list[str]):
        if path in seen_paths:
            return
        seen_paths.add(path)
        ext = abs_path.suffix.lower().lstrip(".")
        kind = "video" if abs_path.suffix.lower() in VIDEO_EXT else "image"
        name = abs_path.name
        stem = abs_path.stem
        stat = abs_path.stat()
        cap = captions.get(name) or {}
        man = by_src.get(path) or {}
        thumb, big = thumb_paths(path)
        size = None
        if kind == "image":
            try:
                size = read_image_size(abs_path)
            except Exception:
                size = None
        dur = man.get("duration") if kind == "video" else None
        w = (man.get("width") if kind == "video" else (size[0] if size else None))
        h = (man.get("height") if kind == "video" else (size[1] if size else None))
        poster = man.get("poster") if kind == "video" else None

        if primary is None:
            primary = "video"
        sub = subcategory(path, primary)
        low = name.lower()
        if primary == "logos":
            sub = logo_sub(name)
        if primary == "heroes" and re.fullmatch(r"char-\d{2}-[a-z]+-v\d{2}-.*", low):
            sub = "Warianty stylu"
        hs = hero_sub(name)
        if hs:
            sub = hs
        if primary == "video":
            cat = (man.get("category") or "").replace("-", " ")
            if "_silent" in low:
                sub = "Wersja wyciszona"
            elif man.get("category") == "animation-test":
                sub = "Test animacji"
            elif man.get("category") == "act-clip":
                sub = "Klip aktu"
            elif man.get("category") == "logo-variant":
                sub = "Animacja logo"
            elif man.get("category") == "source-upload":
                sub = "Materiał źródłowy"
            elif man.get("category") == "flow":
                sub = "Klip FLOW"
            elif cat:
                sub = prettify(cat)
            if "1600x672" in low:
                sub = "Alt. rozdzielczość"
            elif path.startswith("assets/media/films/"):
                sub = "Film scen 01–10 · lektor"
            elif path.startswith("demo/"):
                sub = "Film scen 01–10 · ambient"

        title = (cap.get("title") or man.get("title") or "").strip() or title_from_name(stem)
        title_pl = (cap.get("title_pl") or man.get("title_pl") or "").strip()
        note = (cap.get("note") or man.get("note") or "").strip()
        note_pl = (cap.get("note_pl") or man.get("note_pl") or "").strip()
        if man.get("added"):
            added = str(man["added"])
        else:
            added = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        tags = sorted({t for t in tokenize(stem + " " + path + " " + sub) if t not in STOPWORDS and len(t) > 1})
        item = {
            "id": slugify_id(path),
            "name": name,
            "path": path,
            "title": title,
            "titlePl": title_pl,
            "note": note,
            "notePl": note_pl,
            "catalog": primary,
            "catalogs": catalogs,
            "sub": sub,
            "kind": kind,
            "ext": ext,
            "bytes": stat.st_size,
            "mtime": added,
            "w": w,
            "h": h,
            "duration": dur,
            "fps": man.get("fps") if kind == "video" else None,
            "thumb": thumb if kind == "image" else (thumb_paths(poster)[0] if poster else None),
            "big": big if kind == "image" else (thumb_paths(poster)[1] if poster else None),
            "poster": poster,
            "origPublished": ext != "png" and "_silent.mp4" not in path.lower() or (ext == "png" and path in keep_png),
            "tags": tags,
            "related": [],
        }
        items.append(item)

    # (poster files get their own webp derivatives via tools/build_studio_thumbs.py)
    # images from cataloged roots
    for path, abs_path in iter_catalog_images():
        primary = None
        for prefix, cat in PRIMARY_IMAGE_CATALOG.items():
            if path.startswith(prefix + "/"):
                primary = cat
                break
        primary = primary or "cinematic"
        add_item(path, abs_path, primary, [primary])

    # every video in the repository
    for path, abs_path in iter_repo_videos():
        catalogs = ["video"]
        low = path.lower()
        vman = video_by_src.get(path) or {}
        cat = vman.get("category") or ""
        role = vman.get("role") or ""
        # acts clips are sequences of the story -> also browsable under KEYFRAMES
        if path.startswith("assets/media/acts/"):
            catalogs.append("keyframes")
        # finished presentation cuts -> TRAILER
        final_cut_tokens = ("warszawa-w-swietle", "keyframe-cinema", "unmapped-bridge",
                            "nocny-tramwaj-czworka", "stadion-druga-mapa", "pokoj_map",
                            "train-bridge", "lektor", "ambient")
        is_final = (cat in {"animation-test", "act-clip", "logo-variant"} and role != "silent") \
            or any(t in low for t in final_cut_tokens) and "_silent" not in low \
            or path.startswith("assets/media/films/") or path.startswith("demo/")
        if is_final:
            catalogs.append("trailer")
        # logo sting / reveal / endcard / bug are logo animations -> LOGOS
        if "train-bridge" in low or cat == "logo-variant":
            catalogs.append("logos")
        # flow/ holds the production-flow reel -> FLOW (clips + same-stem posters)
        if path.startswith("flow/") or cat == "flow":
            catalogs.append("flow")
        add_item(path, abs_path, "video", catalogs)

    # fill missing video metadata on silent / alt-resolution variants from their base film
    by_src_map, video_map = by_src, video_by_src
    for it in items:
        if it["kind"] != "video":
            continue
        if it["duration"] and it["poster"]:
            continue
        base = it["path"].replace("_1080p24_silent.mp4", "_1080p24.mp4") \
                          .replace("_1600x672.mp4", "_1080p24.mp4")
        man = by_src_map.get(base) or {}
        vman = video_map.get(base) or {}
        it["duration"] = it["duration"] or man.get("duration") or vman.get("duration")
        it["fps"] = it["fps"] or man.get("fps") or vman.get("fps")
        it["w"] = it["w"] or man.get("width") or vman.get("width")
        it["h"] = it["h"] or man.get("height") or vman.get("height")
        if not it["poster"]:
            poster = man.get("poster") or vman.get("poster")
            if poster:
                it["poster"] = poster
                it["thumb"], it["big"] = thumb_paths(poster)
            else:
                # frame derivatives committed by tools/build_studio_thumbs.py (cv2)
                ft, fb = thumb_paths(it["path"])
                if (ROOT / ft).is_file() and (ROOT / fb).is_file():
                    it["thumb"], it["big"] = ft, fb

    # poster map: video -> same-stem image (already in the index)
    path_to_id = {it["path"]: it["id"] for it in items}
    stem_index: dict[str, str] = {}
    for it in items:
        stem_index.setdefault(str(pathlib.PurePosixPath(it["path"]).with_suffix("")), it["id"])

    # ---- relations (TF-IDF over shared tokens) -------------------------
    N = len(items)
    df: dict[str, int] = {}
    token_sets: list[set[str]] = []
    for it in items:
        toks = set(it["tags"]) | {t for t in tokenize(it["sub"]) if t not in STOPWORDS}
        token_sets.append(toks)
        for t in toks:
            df[t] = df.get(t, 0) + 1

    def idf(t: str) -> float:
        return math.log((N + 1) / (df.get(t, 0) + 1)) + 1.0

    MAX_FREQ = max(40, int(N * 0.09))  # drop catalogue-wide markers
    kept = [ {t for t in toks if df.get(t, 0) <= MAX_FREQ and len(t) > 1} for toks in token_sets ]

    id_by_index = [it["id"] for it in items]
    for i, it in enumerate(items):
        ti = kept[i]
        if not ti:
            continue
        scores: dict[int, float] = {}
        for j, other in enumerate(items):
            if i == j:
                continue
            common = ti & kept[j]
            if not common:
                continue
            # iterate sorted: a set's order depends on PYTHONHASHSEED, and float
            # summation is order-sensitive — that made `related` differ run to run
            score = sum(idf(t) for t in sorted(common))
            # hero / scene / cap tokens are the strongest signal
            if HERO_TOKENS & common:
                score += 2.0
            if any(re.fullmatch(r"s\d{2}", t) for t in common):
                score += 1.5
            if any(re.fullmatch(r"e\d{2}", t) for t in common):
                score += 0.8
            if score >= 2.6:
                scores[j] = score
        # ties break on the item id, never on dict insertion order
        top = sorted(scores.items(), key=lambda kv: (-kv[1], id_by_index[kv[0]]))[:12]
        it["related"] = [id_by_index[j] for j, _ in top]

    # force-link videos with same-stem posters (both directions)
    for idx, it in enumerate(items):
        if it["kind"] != "video":
            continue
        stem = str(pathlib.PurePosixPath(it["path"]).with_suffix(""))
        poster_id = stem_index.get(stem)
        if poster_id:
            if poster_id not in it["related"]:
                it["related"] = ([poster_id] + it["related"])[:12]
            for other in items:
                if other["id"] == poster_id and it["id"] not in other["related"]:
                    other["related"] = ([it["id"]] + other["related"])[:12]

    # ---- smart collections (rule-based, real tokens only) ---------------
    def collection(id_, name, desc, predicate):
        ids = [it["id"] for it in items if predicate(it)]
        return {"id": id_, "name": name, "desc": desc, "ids": ids, "count": len(ids)}

    low_path = lambda it: it["path"].lower()
    collections = [
        collection("col-train-bridge", "Train on the Bridge",
                   "Ujęcia, plansze i klipy sekwencji z pociągiem nad mostem (Ep. 1, Sc. 01).",
                   lambda it: any(t in low_path(it) for t in ("train-bridge", "unmapped-bridge", "train_moving_on_bridge", "video-posters/train"))),
        collection("col-act1-opener", "Sezon 1 · Akt 1 · Nocny tramwaj",
                   "Cała sekwencja otwarcia: plansze aktu 1, klipy i testy animacji.",
                   lambda it: low_path(it).startswith("assets/media/acts/act-1/")),
        collection("col-animation-tests", "Testy animacji 01–06",
                   "Wszystkie rendery testów animacji z katalogu ANIMATION_TEST.",
                   lambda it: low_path(it).startswith("animation_test/") or "anim0" in low_path(it)),
        collection("col-logo-en", "Logo — WARSAW MAP (EN)",
                   "Angielska wersja logotypu: karty, warianty i przezroczyste RGBA.",
                   lambda it: "logo-en-" in it["name"].lower()),
        collection("col-logo-pl", "Logo — WARSZAWA MAPA (PL)",
                   "Polska wersja logotypu: karty, warianty i przezroczyste RGBA.",
                   lambda it: "logo-pl-" in it["name"].lower()),
        collection("col-logo-boards", "Plansze logotypów",
                   "Prezentowane plansze porównawcze wszystkich propozycji.",
                   lambda it: it["name"].lower().startswith("board-") and "logos" in low_path(it)),
        collection("col-transparent", "Przezroczyste RGBA",
                   "Wszystkie logotypy z prawdziwą przezroczystością (32-bit alpha).",
                   lambda it: "transparent" in it["name"].lower() and it["kind"] == "image"),
        collection("col-wallpapers", "Tapety — Piątka",
                   "Tapety promocyjne bohaterów w pełnej rozdzielczości (1920 px).",
                   lambda it: it["name"].upper().startswith("WALLPAPER_")),
        collection("col-character-boards", "Plansze postaci",
                   "Casting boards i lineupy wszystkich bohaterów.",
                   lambda it: it["name"].lower().startswith("board-char") or "/characters/" in low_path(it) and it["name"].lower().startswith("board")),
        collection("col-arcane", "Arcane / Fortiche",
                   "Materiały w stylu Arcane — painted oil look.",
                   lambda it: "_arcane" in it["name"].lower() or "arcane" in it["name"].lower()),
        collection("col-keyframe-run", "Keyframe'y 92–112",
                   "Seria klatek kluczowych #92–#112 (episode 8–12).",
                   lambda it: bool(re.search(r"keyframe-(9[2-9]|1[01][0-9])\b", it["name"].lower()))),
    ]
    collections = [c for c in collections if c["count"] > 0]

    # ---- stats ----------------------------------------------------------
    by_catalog: dict[str, int] = {}
    for it in items:
        for c in it["catalogs"]:
            by_catalog[c] = by_catalog.get(c, 0) + 1
    total_bytes = sum(it["bytes"] for it in items)
    duration_sum = sum(it["duration"] or 0 for it in items)

    catalogs_out = [
        {"id": cid, "label": label, "pl": pl, "desc": desc, "count": by_catalog.get(cid, 0)}
        for cid, label, pl, desc, _ in CATALOG_DEFS
    ]

    out = {
        "generated": "",
        "version": 1,
        "source": "tools/build_studio_index.py",
        "stats": {
            "total": len(items),
            "images": sum(1 for it in items if it["kind"] == "image"),
            "videos": sum(1 for it in items if it["kind"] == "video"),
            "totalBytes": total_bytes,
            "durationSec": round(duration_sum, 1),
            "byCatalog": by_catalog,
            "totalBytesHuman": fmt_bytes(total_bytes),
        },
        "catalogs": catalogs_out,
        "collections": collections,
        "items": items,
    }

    out["generated"] = stable_stamp(out)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"studio-index.json: {len(items)} items "
          f"({out['stats']['images']} images, {out['stats']['videos']} videos), "
          f"{len(collections)} collections, {fmt_bytes(OUT.stat().st_size)} index")
    for c in catalogs_out:
        print(f"  {c['label']:<10} {c['count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
