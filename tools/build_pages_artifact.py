#!/usr/bin/env python3
"""
Build the tree that GitHub Pages publishes.

The repository is the archive: it keeps every PNG master, every render variant
and the audit copies under ANIMATION_TEST/*/05_RENDER/used_masters/. That tree
is ~1.4 GiB, which is over the 1 GiB Pages budget, and uploading the whole
thing made deploys time out and fail.

The *published* site only needs a subset:

  1. PNG masters that a page actually requests. Every artwork also has a WebP
     twin in assets/img-webp/ (that is what <picture> resolves to), but some
     pages still ask for the PNG directly — og:image, plain <img src> in the
     books and the anim demo, and Story Studio's seed data. Those stay.
  2. Everything outside assets/img, ANIMATION_TEST and the audit copies.
  3. ANIMATION_TEST itself, minus the per-render used_masters copies (they are
     bit-identical to files under assets/) and the large *_silent.mp4 variants
     (> 10 MiB: the pages play the scored cut, so re-shipping a 20–35 MiB
     no-audio twin is not worth ~105 MiB of the 1 GiB Pages budget). Small
     silent renders stay, because /video.html lists every silent file in
     video-manifest.json as a real download and those links used to 404.

The retained PNG set is derived from the checked-in allow-list at
tools/pages-keep-png.txt, so it is reviewable — no guessing at build time.
Anything upstream adds that a page needs will fall outside the allow-list and
can be re-added by regenerating that file (see its header).

Run: python3 tools/build_pages_artifact.py
"""
import os
import shutil
import sys

SRC = '.'
DST = '.pages-out'
SKIP_DIRS = {'.git', '.pages-out', 'node_modules'}
ALLOW_LIST = os.path.join('tools', 'pages-keep-png.txt')

# Rows of the audit copies; the originals live under assets/.
DROP_DIR_NAMES = {'used_masters'}


def load_allow_list():
    keep = set()
    if not os.path.isfile(ALLOW_LIST):
        return keep
    with open(ALLOW_LIST, encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith('#'):
                keep.add(line)
    return keep


# Silent renders above this size are the download-only duplicates of the scored
# cut; the small ones are cheap enough to publish so /video.html never 404s.
SILENT_KEEP_BYTES = 10 * 1024 * 1024


def is_collapsed_video(rel, size):
    """True for a silent render big enough to be worth collapsing."""
    if not rel.endswith('.mp4') or '_silent.mp4' not in rel:
        return False
    return size > SILENT_KEEP_BYTES


def main():
    keep_png = load_allow_list()
    if not keep_png:
        print('ERROR: %s missing or empty — refusing to publish without it' % ALLOW_LIST)
        return 1
    if os.path.isdir(DST):
        shutil.rmtree(DST)

    kept = dropped_png = dropped_video = 0
    dropped_bytes = 0
    for root, dirs, files in os.walk(SRC):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and d not in DROP_DIR_NAMES]
        rel_root = os.path.relpath(root, SRC)
        out_root = DST if rel_root == '.' else os.path.join(DST, rel_root)
        os.makedirs(out_root, exist_ok=True)
        for name in files:
            src = os.path.join(root, name)
            rel = os.path.relpath(src, SRC).replace(os.sep, '/')
            size = os.path.getsize(src)
            if name.lower().endswith('.png') and rel not in keep_png:
                dropped_png += 1
                dropped_bytes += size
                continue
            if is_collapsed_video(rel, size):
                dropped_video += 1
                dropped_bytes += size
                continue
            shutil.copy2(src, os.path.join(out_root, name))
            kept += 1

    total = 0
    for root, _dirs, files in os.walk(DST):
        for f in files:
            total += os.path.getsize(os.path.join(root, f))
    print(f'published {kept} files')
    print(f'skipped {dropped_png} unreferenced PNG masters and '
          f'{dropped_video} large silent render duplicates '
          f'({dropped_bytes / 1048576:.0f} MiB)')
    print(f'publish tree: {total / 1073741824:.2f} GiB')
    if total > 1073741824:
        print('WARNING: publish tree is still over the 1 GiB Pages budget')
    return 0


if __name__ == '__main__':
    sys.exit(main())
