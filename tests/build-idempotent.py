#!/usr/bin/env python3
"""Regression test: `tools/build_all.py` must not churn the tree.

The builders used to re-derive `added` stamps from git and to stamp
`generated` with wall-clock time on every run, so a second identical build
rewrote five files. Two things broke here:

  * a squashed history makes every file look added at the squash date, which
    silently rewrote published dates;
  * `related` lists in the studio index were ranked by `sum()` over a *set*,
    and float addition is order-sensitive — ties flipped between processes.

This test copies the repository metadata it needs into a temp dir, runs the
code-owning steps twice, and asserts the second run is a no-op. It is fast
because it only runs the deterministic catalogue builders, not the media
probes, and it never touches the real worktree.

Run: python3 tests/build-idempotent.py
"""

from __future__ import annotations

import filecmp
import os
import pathlib
import shutil
import shlex
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent

# The steps that used to churn. Each entry is (script, outputs it owns).
STEPS = [
    ("tools/build_video_manifest.py", ["assets/data/video-manifest.json"]),
    ("tools/build_media.py", ["assets/data/media-manifest.json"]),
    ("tools/build_flow_manifest.py", ["flow/flow.json"]),
    ("tools/build_flow_page.py", ["flow/index.html"]),
    ("tools/build_studio_index.py", ["assets/studio/studio-index.json"]),
    ("tools/build_place_pages.py", ["warsaw-map/miejsce"]),
    ("tools/build_pages_list.py", ["strony.html"]),
]

passed = 0
failed = 0


def ok(label: str) -> None:
    global passed
    passed += 1
    print(f"  ✓ {label}")


def bad(label: str, detail: str = "") -> None:
    global failed
    failed += 1
    print(f"  ✗ {label}" + (f"\n      {detail}" if detail else ""))


def snapshot(base: pathlib.Path, outputs: list[str]) -> dict[str, bytes | None]:
    """Read every output under `base`; directories are walked recursively."""
    state: dict[str, bytes | None] = {}
    for rel in outputs:
        target = base / rel
        if target.is_dir():
            for path in sorted(target.rglob("*")):
                if path.is_file():
                    state[str(path.relative_to(base))] = path.read_bytes()
        elif target.is_file():
            state[rel] = target.read_bytes()
        else:
            state[rel] = None
    return state


def run_step(base: pathlib.Path, script: str) -> tuple[int, str]:
    env = dict(os.environ, PYTHONHASHSEED="random")
    env.pop("CITY_REBORN_ANCHOR", None)
    res = subprocess.run(
        [sys.executable, script],
        cwd=base,
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
    )
    return res.returncode, (res.stdout + res.stderr)[-800:]


def main() -> int:
    print("\nbuild idempotence")
    with tempfile.TemporaryDirectory(prefix="warfive-idem-") as tmp:
        base = pathlib.Path(tmp)
        # A real working copy of tracked files is what the builders walk. Use
        # `git archive` so untracked scratch files never leak into the test.
        #
        # Pipe it instead of capturing: the repository tree is ~1.9 GB, and
        # `capture_output=True` held the whole tar in memory (twice, for
        # stdout bytes plus the write into base). That was an OOM kill on a
        # 4 GB machine, so the suite could never run locally.
        extract = subprocess.run(
            f"git archive --format=tar HEAD | tar -x -C {shlex.quote(str(base))}",
            cwd=ROOT,
            shell=True,
            capture_output=True,
            text=True,
            timeout=900,
        )
        if extract.returncode != 0:
            bad("git archive HEAD | tar -x", (extract.stdout + extract.stderr)[-400:])
            return 1

        # Test the builders as they are in the working tree, not as they were
        # in HEAD: the archive carries the committed copies, which may be older.
        shutil.rmtree(base / "tools", ignore_errors=True)
        shutil.copytree(ROOT / "tools", base / "tools",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

        # The place pages are generated from the working tree's own data files,
        # which are already in the archive; nothing else is needed.

        outputs = [rel for _, rels in STEPS for rel in rels]

        for script, _ in STEPS:
            code, log = run_step(base, script)
            if code != 0:
                bad(f"{script} (pierwszy przebieg)", log)
                return 1
        ok(f"pierwszy przebieg: {len(STEPS)} kroków")

        first = snapshot(base, outputs)
        missing = [rel for rel, data in first.items() if data is None]
        if missing:
            bad("wyniki istnieją po pierwszym przebiegu", ", ".join(missing[:4]))
        else:
            ok(f"wyniki istnieją ({len(first)} plików)")

        for script, _ in STEPS:
            code, log = run_step(base, script)
            if code != 0:
                bad(f"{script} (drugi przebieg)", log)
                return 1
        second = snapshot(base, outputs)
        ok(f"drugi przebieg: {len(STEPS)} kroków")

        drifted = sorted(rel for rel in first if first[rel] != second.get(rel))
        if drifted:
            bad("drugi przebieg nie rusza drzewa", f"zmienione: {', '.join(drifted[:4])}")
            for rel in drifted[:2]:
                if first[rel] and second.get(rel):
                    a = first[rel].decode("utf-8", "replace").splitlines()
                    b = second[rel].decode("utf-8", "replace").splitlines()
                    for line_a, line_b in zip(a, b):
                        if line_a != line_b:
                            print(f"      {rel}\n        - {line_a[:120]}\n        + {line_b[:120]}")
                            break
        else:
            ok("drugi przebieg nie rusza drzewa (0 zmienionych plików)")

        # Hash seed must not matter: the studio index ranks by score, and a set
        # iteration order leaked into the result before.
        code, log = run_step(base, "tools/build_studio_index.py")
        if code != 0:
            bad("build_studio_index.py (PYTHONHASHSEED)", log)
        else:
            third = snapshot(base, ["assets/studio/studio-index.json"])
            if third["assets/studio/studio-index.json"] == second["assets/studio/studio-index.json"]:
                ok("studio-index niezależny od PYTHONHASHSEED")
            else:
                bad("studio-index niezależny od PYTHONHASHSEED",
                    "ten sam plik wyjściowy zmienił się między procesami")

    print(f"\nbuild idempotence: {passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
