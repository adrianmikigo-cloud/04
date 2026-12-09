#!/usr/bin/env python3
"""Build the unified act, episode & scene multimedia manifest (stdlib only).

Runs automatically in .github/workflows/pages.yml on every push to main (no
third-party packages required).

Drop images or clips into:
  assets/media/acts/act-<n>/                             (act-level media)
  assets/media/acts/act-<n>/ep<EE>-sc<SS>-<scene-id>/    (auto-linked to BOTH act & scene)
  assets/media/scenes/ep<EE>-sc<SS>-<scene-id>/          (optional alternative root)

Recommended file naming standard:
  a{ACT:02d}-e{EP:02d}-s{SCENE:02d}-{SHOT:02d}-{slug}.{ext}

  Example:
    assets/media/acts/act-1/ep01-sc01-tram-chase/a01-e01-s01-01-boarding-the-four.png
      -> Act I, Episode 1, Scene 01 (tram-chase), Shot 01, title "Boarding the four"

Even without subfolders, files whose name matches `a01-e01-s01-...` or
`ep01-sc01-...` or contains a scene id from assets/data/project.json are
automatically linked to their scene, episode and act.

Optional bilingual titles/notes can be placed in a `captions.json` file in the
same folder:
  {
    "a01-e01-s01-01-boarding-the-four.png": {
      "title": "Boarding the Number 4",
      "title_pl": "Wejście do „czwórki”",
      "note": "Optional English description.",
      "note_pl": "Opcjonalny opis po polsku."
    }
  }

Preserves each file's `added` ISO-8601 UTC timestamp from the existing manifest
(so shallow CI clones on GitHub Pages keep authentic chronological order) and
resolves first-added timestamps for brand-new files from git history (falling
back to filesystem mtime). Outputs `acts`, `episodes`, `scenes`, `counts`, and
a newest-first `latest` array that powers both index.html and catalog.html.

Output: assets/data/media-manifest.json
Usage:  python3 tools/build_media.py
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import pathlib
import re
import struct
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
ACTS_ROOT = ROOT / "assets" / "media" / "acts"
SCENES_ROOT = ROOT / "assets" / "media" / "scenes"
LOGOS_ROOT = ROOT / "assets" / "media" / "logos"
CHARS_ROOT = ROOT / "assets" / "media" / "characters"
PROJECT_JSON = ROOT / "assets" / "data" / "project.json"
OUT = ROOT / "assets" / "data" / "media-manifest.json"
KEEP_PNG: set[str] = set()   # filled in main() from tools/pages-keep-png.txt

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".svg"}
VIDEO_EXTS = {".mp4", ".webm", ".mov", ".m4v", ".ogv"}
KNOWN_ACTS = [1, 2, 3]
ROMAN_MAP = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}

# Structured naming patterns
RE_FULL_CODE = re.compile(
    r"(?:^|[^a-z0-9])a(\d{1,2})[-_]e(\d{1,2})[-_]s(\d{1,2})(?:[-_](\d{1,2}))?(?=[^a-z0-9]|$)",
    re.IGNORECASE,
)
RE_EP_SC = re.compile(
    r"(?:^|[^a-z0-9])(?:ep|e)(\d{1,2})[-_](?:sc|scene|s)(\d{1,2})(?:[-_](\d{1,2}))?(?=[^a-z0-9]|$)",
    re.IGNORECASE,
)
RE_EP_ONLY = re.compile(r"(?:^|[^a-z0-9])(?:act\d+[-_])?ep(\d{1,2})(?=[^a-z0-9]|$)", re.IGNORECASE)
RE_PREFIX_STRIP = re.compile(
    r"^(?:a\d{1,2}[-_]e\d{1,2}[-_]s\d{1,2}(?:[-_]\d{1,2})?|"
    r"(?:act\d+[-_])?ep\d{1,2}(?:[-_](?:sc|scene|s)\d{1,2})?(?:[-_]\d{1,2})?|"
    r"(?:sc|scene)\d{1,2}(?:[-_]\d{1,2})?)[-_]+",
    re.IGNORECASE,
)


def natural_key(text: str):
    parts = re.split(r"(\d+)", text)
    return [int(x) if x.isdigit() else x.lower() for x in parts]


def rel(path: pathlib.Path) -> str:
    return path.relative_to(ROOT).as_posix()


def load_keep_png() -> set[str]:
    """PNG masters the Pages artifact actually publishes (tools/pages-keep-png.txt).

    A PNG outside this list stays in the repository but 404s on the website.
    The catalogue uses the same contract as /studio/: point "open original" at
    the published derivative instead of a dead master, and say so in the title.
    """
    keep: set[str] = set()
    list_path = ROOT / "tools" / "pages-keep-png.txt"
    if list_path.is_file():
        for line in list_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                keep.add(line)
    return keep


def light_paths(path: pathlib.Path) -> tuple[str | None, str | None]:
    """Light WebP derivatives for a published PNG, or (None, None).

    The catalogue grid and the lightbox do not need a multi-megabyte PNG
    master: `tools/build_studio_thumbs.py` already writes a 480 px `thumb` and
    a 1500 px `big` WebP for every artwork (that is what /studio/ shows). The
    same files serve the catalogue, so a fully scrolled catalogue page stops
    pulling ~300 MB of PNG masters. `src` keeps pointing at the original, which
    stays the "open the master" target.

    Paths follow build_studio_index.thumb_paths(): assets/img/... maps to
    assets/thumbs/..., everything else to assets/studio/thumbs/...
    """
    if path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        return None, None
    rp = rel(path)
    if rp.startswith("assets/img/"):
        stem = rp[len("assets/img/"):].rsplit(".", 1)[0]
        thumb, big = f"assets/thumbs/{stem}.webp", f"assets/thumbs/{stem}@2x.webp"
    else:
        stem = rp.rsplit(".", 1)[0]
        thumb, big = f"assets/studio/thumbs/{stem}.webp", f"assets/studio/thumbs/{stem}@2x.webp"
    ok_thumb = (ROOT / thumb).is_file()
    ok_big = (ROOT / big).is_file()
    return (thumb if ok_thumb else None), (big if ok_big else None)


def title_from_name(path: pathlib.Path, strip_code: bool = True) -> str:
    stem = path.stem
    if strip_code:
        cleaned = RE_PREFIX_STRIP.sub("", stem)
        if cleaned:
            stem = cleaned
    words = re.sub(r"[-_]+", " ", stem).strip()
    return words[:1].upper() + words[1:] if words else path.stem


def to_utc_iso(raw: str) -> str | None:
    text = raw.strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_existing_added() -> dict[str, str]:
    """Read previously recorded `added` timestamps from media-manifest.json."""
    if not OUT.is_file():
        return {}
    try:
        prev = json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    out: dict[str, str] = {}
    for bucket_group in (prev.get("acts") or {}).values():
        for kind in ("images", "videos"):
            for it in bucket_group.get(kind) or []:
                src = it.get("src")
                added = it.get("added")
                if isinstance(src, str) and isinstance(added, str) and added:
                    out[src] = added
    for it in prev.get("logos") or []:
        src = it.get("src")
        added = it.get("added")
        if isinstance(src, str) and isinstance(added, str) and added and src not in out:
            out[src] = added
    for it in prev.get("characters") or []:
        src = it.get("src")
        added = it.get("added")
        if isinstance(src, str) and isinstance(added, str) and added and src not in out:
            out[src] = added
    for it in prev.get("latest") or []:
        src = it.get("src")
        added = it.get("added")
        if isinstance(src, str) and isinstance(added, str) and added and src not in out:
            out[src] = added
    return out


def load_branch_added() -> dict[str, str]:
    """`branchVideos` keeps its own `added` — reuse it instead of re-deriving.

    `load_existing_added()` reads acts/episodes/scenes, logos, characters and
    `latest`, but not `branchVideos`; without this map every video is dated by
    git, and in a squashed history that is the squash commit, not the file.
    """
    if not OUT.is_file():
        return {}
    try:
        prev = json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    out: dict[str, str] = {}
    for it in prev.get("branchVideos") or []:
        src = it.get("src")
        added = it.get("added")
        if isinstance(src, str) and isinstance(added, str) and added:
            out.setdefault(src, added)
    return out


def load_git_added_map() -> dict[str, str]:
    """Collect first-added commit UTC timestamps for assets/media via git log."""
    try:
        res = subprocess.run(
            [
                "git",
                "log",
                "--diff-filter=A",
                "--format=__COMMIT__%cI",
                "--name-only",
                "--",
                "assets/media",
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return {}
    if res.returncode != 0 or not res.stdout:
        return {}
    added: dict[str, str] = {}
    cur_ts: str | None = None
    for line in res.stdout.splitlines():
        if line.startswith("__COMMIT__"):
            cur_ts = to_utc_iso(line[len("__COMMIT__") :])
        elif line.strip() and cur_ts:
            # git log walks newest->oldest, so overwriting leaves earliest 'A' date
            added[line.strip()] = cur_ts
    return added


def file_mtime_iso(path: pathlib.Path) -> str:
    try:
        ts = path.stat().st_mtime
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except OSError:
        return datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_image_size(path: pathlib.Path) -> tuple[int, int] | None:
    """Return (width, height) using stdlib binary header inspection only."""
    try:
        with path.open("rb") as f:
            head = f.read(32)
            # PNG
            if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n":
                w, h = struct.unpack(">II", head[16:24])
                return (w, h) if w > 0 and h > 0 else None
            # GIF
            if len(head) >= 10 and head[:6] in (b"GIF87a", b"GIF89a"):
                w, h = struct.unpack("<HH", head[6:10])
                return (w, h) if w > 0 and h > 0 else None
            # WebP
            if len(head) >= 30 and head[:4] == b"RIFF" and head[8:12] == b"WEBP":
                chunk = head[12:16]
                if chunk == b"VP8X":
                    w = 1 + int.from_bytes(head[24:27], "little")
                    h = 1 + int.from_bytes(head[27:30], "little")
                    return (w, h)
                if chunk == b"VP8 " and head[23:26] == b"\x9d\x01\x2a":
                    w, h = struct.unpack("<HH", head[26:30])
                    return (w & 0x3FFF, h & 0x3FFF)
                if chunk == b"VP8L" and head[20] == 0x2F:
                    b0, b1, b2, b3 = head[21:25]
                    w = 1 + (b0 | ((b1 & 0x3F) << 8))
                    h = 1 + (((b1 & 0xC0) >> 6) | (b2 << 2) | ((b3 & 0x0F) << 10))
                    return (w, h)
            # JPEG
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    marker_start = f.read(1)
                    if not marker_start:
                        break
                    if marker_start != b"\xff":
                        continue
                    m = f.read(1)
                    while m == b"\xff":
                        m = f.read(1)
                    if not m:
                        break
                    code = m[0]
                    if code in (0xD8, 0xD9, 0x01) or (0xD0 <= code <= 0xD7):
                        continue
                    seg_len_b = f.read(2)
                    if len(seg_len_b) < 2:
                        break
                    seg_len = struct.unpack(">H", seg_len_b)[0]
                    if code in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        sof = f.read(5)
                        if len(sof) == 5:
                            _, h, w = struct.unpack(">BHH", sof)
                            return (w, h) if w > 0 and h > 0 else None
                        break
                    f.seek(max(0, seg_len - 2), 1)
    except OSError:
        return None
    return None


def load_scene_index() -> tuple[list[dict], dict[int, int]]:
    """Return list of scene metadata dicts and episode -> act mapping."""
    if not PROJECT_JSON.is_file():
        return [], {}
    data = json.loads(PROJECT_JSON.read_text(encoding="utf-8"))
    ep_to_act: dict[int, int] = {}
    for a in data.get("acts") or []:
        anum = int(a.get("number", 1))
        for ep in a.get("episodes") or []:
            ep_to_act[int(ep)] = anum

    scenes: list[dict] = []
    for order_idx, s in enumerate(data.get("scenes") or []):
        ep = int(s["episode"]) if s.get("episode") is not None else None
        act_tok = str(s.get("act") or "").strip().split()
        act_fallback = ROMAN_MAP.get(act_tok[-1], 1) if act_tok else 1
        act = ep_to_act.get(ep, act_fallback) if ep is not None else act_fallback
        num_raw = str(s.get("number") or "").strip()
        num_int = int(num_raw) if num_raw.isdigit() else None
        num_pad = f"{num_int:02d}" if num_int is not None else num_raw
        sid = str(s.get("id") or "").strip()
        folder_slug = f"ep{ep:02d}-sc{num_pad}-{sid}" if (ep is not None and num_pad) else sid
        scenes.append(
            {
                "id": sid,
                "order": order_idx,
                "number": num_pad,
                "number_int": num_int,
                "episode": ep,
                "act": act,
                "folder": f"assets/media/acts/act-{act}/{folder_slug}",
                "pattern": f"a{act:02d}-e{ep:02d}-s{num_pad}-01-slug.png"
                if (ep is not None and num_pad)
                else f"a{act:02d}-{sid}-01-slug.png",
            }
        )
    return scenes, ep_to_act


def load_captions(folder: pathlib.Path, cache: dict[pathlib.Path, dict]) -> dict:
    if folder not in cache:
        cap_file = folder / "captions.json"
        if cap_file.is_file():
            try:
                raw = json.loads(cap_file.read_text(encoding="utf-8"))
                cache[folder] = raw if isinstance(raw, dict) else {}
            except (OSError, json.JSONDecodeError):
                cache[folder] = {}
        else:
            cache[folder] = {}
    return cache[folder]


def resolve_meta(
    path: pathlib.Path,
    default_act: int | None,
    scenes: list[dict],
    by_id: dict[str, dict],
    by_ep_num: dict[tuple[int, int], dict],
    by_num_unique: dict[int, dict],
    ep_to_act: dict[int, int],
) -> dict:
    stem = path.stem
    parents = [p.name for p in path.parents if p not in (ROOT, ACTS_ROOT, SCENES_ROOT) and ROOT in p.parents]
    haystack_parts = [stem] + parents

    act = default_act
    episode: int | None = None
    scene_num: int | None = None
    shot: str | None = None
    matched_scene: dict | None = None

    # 1. Explicit full code a01-e01-s01-01 in filename (or parent folder)
    for part in haystack_parts:
        m = RE_FULL_CODE.search(part)
        if m:
            act = int(m.group(1))
            episode = int(m.group(2))
            scene_num = int(m.group(3))
            if m.group(4) and shot is None:
                shot = f"{int(m.group(4)):02d}"
            break

    # 2. Folder/file ep01-sc01 style
    if episode is None or scene_num is None:
        for part in haystack_parts:
            m = RE_EP_SC.search(part)
            if m:
                if episode is None:
                    episode = int(m.group(1))
                if scene_num is None:
                    scene_num = int(m.group(2))
                if m.group(3) and shot is None and part == stem:
                    shot = f"{int(m.group(3)):02d}"
                break

    # Resolve scene via (episode, scene_num)
    if episode is not None and scene_num is not None:
        matched_scene = by_ep_num.get((episode, scene_num)) or by_num_unique.get(scene_num)

    # 3. Match exact scene id in nearest parent folder name (e.g. ep01-sc01-tram-chase or tram-chase)
    if matched_scene is None:
        ids_desc = sorted(by_id.keys(), key=len, reverse=True)
        for part in parents:
            low = part.lower()
            if low in by_id:
                matched_scene = by_id[low]
                break
            for sid in ids_desc:
                if low.endswith("-" + sid) or low.endswith("_" + sid):
                    matched_scene = by_id[sid]
                    break
            if matched_scene is not None:
                break

    # 4. Fallback episode-only tag (e.g. act1-ep01-tram-interior.png)
    if matched_scene is None and episode is None:
        for part in haystack_parts:
            m = RE_EP_ONLY.search(part)
            if m:
                episode = int(m.group(1))
                break

    if matched_scene is not None:
        act = matched_scene["act"]
        episode = matched_scene["episode"]
        scene_num = matched_scene["number_int"]
    elif act is None and episode is not None:
        act = ep_to_act.get(episode)

    meta: dict = {}
    if act is not None:
        meta["act"] = act
    if episode is not None:
        meta["episode"] = episode
    if matched_scene is not None:
        meta["scene"] = matched_scene["id"]
        if matched_scene["number"]:
            meta["sceneNumber"] = matched_scene["number"]
    if shot is not None:
        meta["shot"] = shot
    return meta


def main() -> int:
    global KEEP_PNG
    KEEP_PNG = load_keep_png()

    scenes, ep_to_act = load_scene_index()
    by_id = {s["id"].lower(): s for s in scenes if s["id"]}
    scene_order = {s["id"]: s["order"] for s in scenes if s["id"]}
    by_ep_num: dict[tuple[int, int], dict] = {}
    num_counts: dict[int, list[dict]] = {}
    for s in scenes:
        if s["episode"] is not None and s["number_int"] is not None:
            by_ep_num[(s["episode"], s["number_int"])] = s
        if s["number_int"] is not None:
            num_counts.setdefault(s["number_int"], []).append(s)
    by_num_unique = {k: v[0] for k, v in num_counts.items() if len(v) == 1}

    prev_added = load_existing_added()
    prev_added.update({k: v for k, v in load_branch_added().items() if k not in prev_added})
    git_added = load_git_added_map()

    act_numbers = set(KNOWN_ACTS)
    if ACTS_ROOT.is_dir():
        for child in ACTS_ROOT.iterdir():
            m = re.fullmatch(r"act-(\d+)", child.name)
            if child.is_dir() and m:
                act_numbers.add(int(m.group(1)))

    # Collect media files from both assets/media/acts/act-*/ and optional assets/media/scenes/
    found: list[tuple[pathlib.Path, int | None]] = []
    seen_src: set[str] = set()

    for n in sorted(act_numbers):
        folder = ACTS_ROOT / f"act-{n}"
        if not folder.is_dir():
            continue
        files = sorted(
            (p for p in folder.rglob("*") if p.is_file() and not p.name.startswith(".")),
            key=lambda p: natural_key(rel(p)),
        )
        for p in files:
            ext = p.suffix.lower()
            if ext in IMAGE_EXTS or ext in VIDEO_EXTS:
                rp = rel(p)
                if rp not in seen_src:
                    seen_src.add(rp)
                    found.append((p, n))

    if SCENES_ROOT.is_dir():
        files = sorted(
            (p for p in SCENES_ROOT.rglob("*") if p.is_file() and not p.name.startswith(".")),
            key=lambda p: natural_key(rel(p)),
        )
        for p in files:
            ext = p.suffix.lower()
            if ext in IMAGE_EXTS or ext in VIDEO_EXTS:
                rp = rel(p)
                if rp not in seen_src:
                    seen_src.add(rp)
                    found.append((p, None))

    # Build lookup of images by directory and stem for video posters
    images_by_dir: dict[pathlib.Path, list[pathlib.Path]] = {}
    images_by_key: dict[tuple[pathlib.Path, str], pathlib.Path] = {}
    for p, _ in found:
        if p.suffix.lower() in IMAGE_EXTS:
            images_by_dir.setdefault(p.parent, []).append(p)
            images_by_key[(p.parent, p.stem)] = p

    acts_out: dict[str, dict] = {str(n): {"images": [], "videos": []} for n in sorted(act_numbers)}
    episodes_out: dict[str, dict] = {}
    scenes_out: dict[str, dict] = {
        s["id"]: {
            "act": s["act"],
            "episode": s["episode"],
            "number": s["number"],
            "folder": s["folder"],
            "pattern": s["pattern"],
            "images": [],
            "videos": [],
        }
        for s in scenes
    }

    all_images: list[dict] = []
    all_videos: list[dict] = []
    captions_cache: dict[pathlib.Path, dict] = {}

    for p, default_act in found:
        ext = p.suffix.lower()
        is_img = ext in IMAGE_EXTS
        rp = rel(p)
        meta = resolve_meta(p, default_act, scenes, by_id, by_ep_num, by_num_unique, ep_to_act)
        has_structured = bool(meta.get("scene"))
        caps = load_captions(p.parent, captions_cache)
        cap = caps.get(p.name) or caps.get(p.stem) or {}

        added_ts = cap.get("added") or prev_added.get(rp) or git_added.get(rp) or file_mtime_iso(p)

        item: dict = {
            "src": rp,
            "title": cap.get("title") or title_from_name(p, strip_code=has_structured),
        }
        if cap.get("title_pl"):
            item["title_pl"] = cap["title_pl"]
        if cap.get("note"):
            item["note"] = cap["note"]
        if cap.get("note_pl"):
            item["note_pl"] = cap["note_pl"]

        if is_img:
            dims = read_image_size(p)
            if dims:
                item["width"], item["height"] = dims
            thumb, big = light_paths(p)
            if thumb:
                item["thumb"] = thumb
            if big:
                item["big"] = big
            item["origPublished"] = rp in KEEP_PNG
        else:
            poster = images_by_key.get((p.parent, p.stem))
            if poster is None:
                same_dir = images_by_dir.get(p.parent) or []
                if same_dir:
                    poster = same_dir[0]
            item["poster"] = rel(poster) if poster else ""

        item.update(meta)
        if added_ts:
            item["added"] = added_ts

        bucket = "images" if is_img else "videos"
        (all_images if is_img else all_videos).append(item)

        act_num = meta.get("act")
        if act_num is not None:
            acts_out.setdefault(str(act_num), {"images": [], "videos": []})[bucket].append(item)

        ep_num = meta.get("episode")
        if ep_num is not None:
            ep_entry = episodes_out.setdefault(
                str(ep_num),
                {"act": act_num or ep_to_act.get(ep_num), "images": [], "videos": []},
            )
            ep_entry[bucket].append(item)

        scene_id = meta.get("scene")
        if scene_id and scene_id in scenes_out:
            scenes_out[scene_id][bucket].append(item)

    sorted_episodes = {k: episodes_out[k] for k in sorted(episodes_out, key=lambda x: int(x))}
    linked_scenes = {sid: v for sid, v in scenes_out.items() if v["images"] or v["videos"]}

    # Optional series logos & presentation boards in assets/media/logos/
    logos_out: list[dict] = []
    if LOGOS_ROOT.is_dir():
        logo_files = sorted(
            (
                p
                for p in LOGOS_ROOT.rglob("*")
                if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in IMAGE_EXTS
            ),
            key=lambda p: (
                0 if "mega" in p.name.lower() else (1 if p.name.lower().startswith("board-") else 2),
                natural_key(rel(p)),
            ),
        )
        # Share one batch UTC timestamp across newly created files without git history yet
        batch_fallback_ts = (
            max((file_mtime_iso(p) for p in logo_files), default="")
            if logo_files
            else ""
        )
        for p in logo_files:
            rp = rel(p)
            caps = load_captions(p.parent, captions_cache)
            cap = caps.get(p.name) or caps.get(p.stem) or {}
            added_ts = cap.get("added") or prev_added.get(rp) or git_added.get(rp) or batch_fallback_ts
            is_board = (cap.get("group") == "board") or p.name.lower().startswith("board-")
            item: dict = {
                "src": rp,
                "title": cap.get("title") or title_from_name(p, strip_code=False),
                "category": "logo",
                "isBoard": is_board,
            }
            thumb, big = light_paths(p)
            if thumb:
                item["thumb"] = thumb
            if big:
                item["big"] = big
            item["origPublished"] = rp in KEEP_PNG
            if cap.get("title_pl"):
                item["title_pl"] = cap["title_pl"]
            if cap.get("note"):
                item["note"] = cap["note"]
            if cap.get("note_pl"):
                item["note_pl"] = cap["note_pl"]
            if cap.get("lang"):
                item["lang"] = cap["lang"]
            if cap.get("style"):
                item["style"] = cap["style"]
            if cap.get("transparent") or "-transparent" in p.name.lower():
                item["transparent"] = True
            dims = read_image_size(p)
            if dims:
                item["width"], item["height"] = dims
            if added_ts:
                item["added"] = added_ts
            logos_out.append(item)

    # Optional character casting explorations & comparison boards in assets/media/characters/
    characters_out: list[dict] = []
    if CHARS_ROOT.is_dir():
        char_files = sorted(
            (
                p
                for p in CHARS_ROOT.rglob("*")
                if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in IMAGE_EXTS
            ),
            key=lambda p: (
                0 if p.name.lower().startswith("board-") else 1,
                natural_key(rel(p)),
            ),
        )
        char_fallback_ts = (
            max((file_mtime_iso(p) for p in char_files), default="")
            if char_files
            else ""
        )
        for p in char_files:
            rp = rel(p)
            caps = load_captions(p.parent, captions_cache)
            cap = caps.get(p.name) or caps.get(p.stem) or {}
            added_ts = cap.get("added") or prev_added.get(rp) or git_added.get(rp) or char_fallback_ts
            is_board = (cap.get("group") == "board") or p.name.lower().startswith("board-")
            item = {
                "src": rp,
                "title": cap.get("title") or title_from_name(p, strip_code=False),
                "category": "character",
                "isBoard": is_board,
            }
            thumb, big = light_paths(p)
            if thumb:
                item["thumb"] = thumb
            if big:
                item["big"] = big
            item["origPublished"] = rp in KEEP_PNG
            if cap.get("title_pl"):
                item["title_pl"] = cap["title_pl"]
            if cap.get("note"):
                item["note"] = cap["note"]
            if cap.get("note_pl"):
                item["note_pl"] = cap["note_pl"]
            if cap.get("variant"):
                item["variant"] = cap["variant"]
            if cap.get("character"):
                item["character"] = cap["character"]
            if cap.get("group"):
                item["group"] = cap["group"]
            dims = read_image_size(p)
            if dims:
                item["width"], item["height"] = dims
            if added_ts:
                item["added"] = added_ts
            characters_out.append(item)

    combined_images = all_images + logos_out + characters_out

    # Newest-first feed powering catalog.html slider & "Latest graphics" shelf
    def latest_sort_key(it: dict):
        added = it.get("added") or ""
        cat = it.get("category") or ""
        is_special_board = 2 if (cat in ("logo", "character") and it.get("isBoard")) else (1 if cat in ("logo", "character") else 0)
        has_scene = 1 if it.get("scene") else 0
        act = int(it.get("act") or 0)
        ep = int(it.get("episode") or 0)
        sc_ord = scene_order.get(it.get("scene") or "", -1)
        shot = int(it["shot"]) if str(it.get("shot") or "").isdigit() else 0
        # For logos/characters sharing the same batch timestamp, keep ascending order (board-01 first)
        group_rank = 0
        if cat == "logo":
            try:
                group_rank = len(logos_out) - logos_out.index(it)
            except ValueError:
                group_rank = 0
        elif cat == "character":
            try:
                group_rank = len(characters_out) - characters_out.index(it)
            except ValueError:
                group_rank = 0
        return (added, is_special_board, group_rank, has_scene, act, ep, sc_ord, shot, it.get("src") or "")

    latest_images = sorted(combined_images, key=latest_sort_key, reverse=True)
    last_added = max((it.get("added") or "" for it in combined_images), default="")

    counts = {
        "totalImages": len(all_images),
        "totalVideos": len(all_videos),
        "linkedScenes": len(linked_scenes),
        "linkedImages": sum(len(v["images"]) for v in linked_scenes.values()),
        "linkedVideos": sum(len(v["videos"]) for v in linked_scenes.values()),
        "logos": len(logos_out),
        "logoBoards": sum(1 for x in logos_out if x.get("isBoard")),
        "characters": len(characters_out),
        "characterBoards": sum(1 for x in characters_out if x.get("isBoard")),
        "byAct": {k: len(acts_out[k]["images"]) for k in sorted(acts_out, key=lambda x: int(x))},
    }

    manifest = {
        "source": "assets/media/acts",
        "naming": "a{act:02d}-e{ep:02d}-s{scene:02d}-{shot:02d}-{slug}.{ext}",
        "lastAdded": last_added,
        "counts": counts,
        "note": (
            "Generated by tools/build_media.py — do not edit by hand; drop files into "
            "assets/media/acts/act-<n>/ (or subfolder ep<EE>-sc<SS>-<scene-id>/), "
            "assets/media/logos/, or assets/media/characters/ and regenerate "
            "(the Pages workflow does this on every deploy)."
        ),
        "acts": {k: acts_out[k] for k in sorted(acts_out, key=lambda x: int(x))},
        "episodes": sorted_episodes,
        "scenes": linked_scenes,
        "logos": logos_out,
        "characters": characters_out,
        "latest": latest_images,
    }

    # Enrich videos & attach branch-wide films outside assets/media/acts/ (no MP4 duplication)
    from build_video_manifest import build_manifest as build_video_manifest
    vm = build_video_manifest()

    v_by_src = {f["src"]: f for f in vm.get("films", [])}
    v_by_src.update({e["src"]: e for e in vm.get("additionalFiles", [])})
    for it in all_videos:
        vinfo = v_by_src.get(it["src"])
        if not vinfo:
            continue
        it.update({
            "videoId": v_by_src.get(vinfo["canonicalSrc"], vinfo)["id"],
            "videoCategory": vinfo["category"],
            "canonicalSrc": vinfo["canonicalSrc"],
            "videoWidth": vinfo["width"],
            "videoHeight": vinfo["height"],
            "fps": vinfo["fps"],
            "duration": vinfo["duration"],
            "bytes": vinfo["bytes"],
            "sha256": vinfo["sha256"],
            "colorSpace": vinfo.get("colorSpace") or "",
            "hasAudioTrack": vinfo.get("hasAudioTrack", False),
            "loudness": vinfo.get("loudness") or {},
            "playerUrl": vinfo.get("playerUrl") or "",
            "reportUrl": vinfo.get("reportUrl") or "",
        })

    branch_videos = []
    for f in vm.get("films", []):
        # Skip films already represented in the catalog by their drop-zone copy (Tests 02, 04, 05)
        if f.get("inActDropzone") or f.get("catalogSrc"):
            continue
        branch_videos.append({
            "src": f["src"],
            "poster": f["poster"],
            "title": f["title"],
            "title_pl": f["title_pl"],
            "note": f["note"],
            "note_pl": f["note_pl"],
            "act": f.get("act"),
            "episode": f.get("episode"),
            "scene": f.get("scene"),
            # the video manifest re-derives `added` from git; in a squashed
            # history that is the squash date, so the media manifest keeps the
            # older, more truthful stamp it already published
            "added": (load_existing_added().get(f["src"]) or load_branch_added().get(f["src"])
                      or f.get("added") or ""),
            "videoId": f["id"],
            "videoCategory": f["category"],
            "canonicalSrc": f["src"],
            "videoWidth": f["width"],
            "videoHeight": f["height"],
            "fps": f["fps"],
            "duration": f["duration"],
            "bytes": f["bytes"],
            "sha256": f["sha256"],
            "colorSpace": f.get("colorSpace") or "",
            "hasAudioTrack": f.get("hasAudioTrack", False),
            "loudness": f.get("loudness") or {},
            "playerUrl": f.get("playerUrl") or "",
            "reportUrl": f.get("reportUrl") or "",
            "catalogSrc": f.get("catalogSrc") or "",
        })
    manifest["branchVideos"] = branch_videos
    manifest["videoSummary"] = vm.get("counts", {})
    counts["branchVideos"] = len(branch_videos)
    counts["allPrimaryFilms"] = vm.get("counts", {}).get("primaryFilms", 0)
    counts["allVideoFiles"] = vm.get("counts", {}).get("totalFiles", 0)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for k in manifest["acts"]:
        a = manifest["acts"][k]
        print(f"act-{k}: {len(a['images'])} image(s), {len(a['videos'])} video(s)")
    print(
        f"linked scenes: {counts['linkedScenes']} "
        f"({counts['linkedImages']} image(s), {counts['linkedVideos']} video(s))"
    )
    print(f"logos: {counts['logos']} image(s) ({counts['logoBoards']} board(s))")
    print(f"characters: {counts['characters']} image(s) ({counts['characterBoards']} board(s))")
    print(f"latest feed: {len(latest_images)} image(s) (newest: {last_added or 'n/a'})")
    print(
        f"video: {len(all_videos)} drop-zone clip(s) + {len(branch_videos)} branch film(s) by reference "
        f"= {counts['allPrimaryFilms']} primary films / {counts['allVideoFiles']} MP4 files in branch"
    )
    print(f"wrote {rel(OUT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
