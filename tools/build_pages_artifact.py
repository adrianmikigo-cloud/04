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
     bit-identical to files under assets/) and the *_silent.mp4 variants (the
     pages only ever play the scored cut; silent downloads are collapsed onto
     the scored file the same way GitHub's own "download" links behave).

The retained PNG set is derived from the checked-in allow-list at
tools/pages-keep-png.txt, so it is reviewable — no guessing at build time.
Anything upstream adds that a page needs will fall outside the allow-list and
can be re-added by regenerating that file (see its header).

Run: python3 tools/build_pages_artifact.py
"""
import hashlib
import os
import shutil
import sys

SRC = '.'
DST = '.pages-out'
SKIP_DIRS = {'.git', '.pages-out', 'node_modules'}
TEXT_EXTS = {'.html', '.json', '.js', '.css', '.webmanifest'}
DOC_EXTS = {'.md', '.txt'}  # prose may mention a filename; it is never a link
DEDUPE_MIN = 200 * 1024          # anything smaller is not worth rewriting pages for
BUDGET = 1024 * 1024 * 1024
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


def is_collapsed_video(rel):
    """Silent renders are download-only duplicates of the scored cut."""
    if not rel.endswith('.mp4'):
        return False
    return '_silent.mp4' in rel


def digest(path):
    h = hashlib.sha1()
    with open(path, 'rb') as fh:
        for block in iter(lambda: fh.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def text_files(dst):
    for root, dirs, files in os.walk(dst):
        for name in files:
            if os.path.splitext(name)[1].lower() in TEXT_EXTS:
                yield os.path.join(root, name)


def rewrite(dst, page, old, new):
    """Point every reference that resolved to `old` at `new` instead."""
    try:
        body = open(page, encoding='utf-8').read()
    except (UnicodeDecodeError, OSError):
        return False
    base = os.path.dirname(page)
    variants = {
        os.path.relpath(old, base).replace(os.sep, '/'),
        os.path.relpath(old, dst).replace(os.sep, '/'),
        '/' + os.path.relpath(old, dst).replace(os.sep, '/'),
    }
    replacements = os.path.relpath(new, base).replace(os.sep, '/')
    root_rel = os.path.relpath(new, dst).replace(os.sep, '/')
    changed = False
    for variant in sorted(variants, key=len, reverse=True):
        if variant and variant in body:
            target = replacements if variant == os.path.relpath(old, base).replace(os.sep, '/') else root_rel
            if variant.startswith('/'):
                target = '/' + root_rel
            body = body.replace(variant, target)
            changed = True
    if changed:
        open(page, 'w', encoding='utf-8').write(body)
    return changed


def dedupe(dst):
    """Byte-identical files are published once.

    The same render sits in ANIMATION_TEST and in assets/media/acts, and the same bridge clip
    sits at the repository root and in flow/. Publishing both costs ~58 MiB of a 1 GiB budget.
    The copy under assets/ wins, every text reference is rewritten to it, and any reference
    left dangling fails the build instead of shipping a 404.
    """
    groups = {}
    for root, _dirs, files in os.walk(dst):
        for name in files:
            path = os.path.join(root, name)
            if os.path.getsize(path) < DEDUPE_MIN:
                continue
            groups.setdefault(digest(path), []).append(path)

    saved = 0
    removed = []
    for paths in groups.values():
        if len(paths) < 2:
            continue
        paths.sort(key=lambda p: (0 if os.path.relpath(p, dst).startswith('assets/') else 1,
                                  len(os.path.relpath(p, dst))))
        keep, drop = paths[0], paths[1:]
        for path in drop:
            for page in text_files(dst):
                rewrite(dst, page, path, keep)
            saved += os.path.getsize(path)
            removed.append(os.path.relpath(path, dst))
            os.remove(path)

    if removed:
        stale = []
        # Path-like references only: a bare filename in a `name` field is a label, not a link.
        needles = [path.replace(os.sep, '/') for path in removed]
        for page in text_files(dst):
            body = open(page, encoding='utf-8', errors='ignore').read()
            for needle in needles:
                if needle in body:
                    stale.append(f'{os.path.relpath(page, dst)} → {needle}')
        if stale:
            print('ERROR: references left after dedupe:')
            for item in stale[:10]:
                print('  ', item)
            return saved, False
    print(f'dedupe: removed {len(removed)} duplicate files ({saved / 1048576:.0f} MiB)')
    return saved, True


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
            if is_collapsed_video(rel):
                dropped_video += 1
                dropped_bytes += size
                continue
            shutil.copy2(src, os.path.join(out_root, name))
            kept += 1

    saved, clean = dedupe(DST)
    if not clean:
        return 1

    total = 0
    for root, _dirs, files in os.walk(DST):
        for f in files:
            total += os.path.getsize(os.path.join(root, f))
    print(f'published {kept} files')
    print(f'skipped {dropped_png} unreferenced PNG masters and '
          f'{dropped_video} silent render duplicates '
          f'({dropped_bytes / 1048576:.0f} MiB)')
    print(f'publish tree: {total / 1073741824:.2f} GiB ({total / 1048576:.0f} MB of 1024 MB)')
    if total > BUDGET:
        print('ERROR: publish tree is over the 1 GiB Pages budget — trim before merging')
        return 1
    if total > BUDGET * 0.95:
        print('WARNING: publish tree is above 95% of the Pages budget')
    return 0


if __name__ == '__main__':
    sys.exit(main())
