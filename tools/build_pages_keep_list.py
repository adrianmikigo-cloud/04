#!/usr/bin/env python3
"""
Rewrite tools/pages-keep-png.txt from the measured request list.

Input:  /tmp/measured_png.txt  (one repo-relative PNG path per line), produced
        by tools/measure_pages_requests.mjs

Output: tools/pages-keep-png.txt, consumed by tools/build_pages_artifact.py

Splitting the measurement (needs a browser) from the list generation (pure
text) keeps this step reviewable in a diff: regenerate, then check what
disappeared before committing.
"""
import os
import sys

MEASURED = '/tmp/measured_png.txt'
OUT = os.path.join(os.path.dirname(__file__), 'pages-keep-png.txt')

HEADER = """# Image files published on GitHub Pages.
#
# The repository is the archive (~1.4 GiB: every PNG master, every render
# variant, the audit copies). Publishing all of it exceeds the 1 GiB Pages
# budget and made deploys time out and fail.
#
# This list is MEASURED, not guessed: tools/measure_pages_requests.mjs loads
# every route in a browser with full scroll and records each .png URL the page
# actually requests. Regenerate after adding artwork to a page:
#
#   node tools/measure_pages_requests.mjs http://127.0.0.1:4321
#   python3 tools/build_pages_keep_list.py
#
# PNGs not listed here stay in the repository but are skipped when building the
# Pages artifact (tools/build_pages_artifact.py).
"""


def main():
    if not os.path.isfile(MEASURED):
        print(f'ERROR: {MEASURED} not found — run tools/measure_pages_requests.mjs first')
        return 1
    with open(MEASURED, encoding='utf-8') as fh:
        rows = sorted({line.strip() for line in fh if line.strip()})
    missing = [r for r in rows if not os.path.isfile(r)]
    if missing:
        print(f'WARNING: {len(missing)} measured paths are not in the working tree, e.g. {missing[:3]}')
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(HEADER)
        fh.write('\n'.join(rows))
        fh.write('\n')
    print(f'wrote {len(rows)} entries to {OUT}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
