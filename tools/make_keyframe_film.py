#!/usr/bin/env python3
"""Montaz MP4 z keyframe'ow: Ken Burns (push/pull) + fade + ambient/lektor.

Zrodla klatek z assets/data/project.json (keyframes[]; obsluga obu domow:
assets/img/<file> oraz assets/media/... dla kluczy media/...).
Wideo kodowane binarka ffmpeg z pakietu imageio-ffmpeg (pip install imageio-ffmpeg).

Przyklady:
  # same klatki scen 1-10, 3 s kazda, ambient z gry w tle
  python3 tools/make_keyframe_film.py --kf 76 77 78 79 80 81 82 83 84 85 \
      --seconds 3 --ambient book02/audio/game-intro.mp3 --ambient-vol 0.15 \
      --out demo/keyframes-scenes-01-10-ambient.mp4

  # z lektorem (WAV z generate_speech)
  python3 tools/make_keyframe_film.py --kf 76 77 78 --seconds 4 \
      --ambient book02/audio/game-archive.mp3 --narration audio/lektor.wav \
      --out demo/film-z-lektorem.mp4
"""
import argparse
import json
import pathlib
import re
import subprocess

import imageio_ffmpeg
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 1600, 672


def resolve_frames(nums):
    data = json.loads((ROOT / "assets/data/project.json").read_text(encoding="utf-8"))
    by_num = {}
    for e in data["keyframes"]:
        m = re.search(r"keyframe-(\d+)-", e["file"])
        if m:
            by_num[int(m.group(1))] = e["file"]
    paths = []
    for n in nums:
        f = by_num[n]
        p = ROOT / "assets" / f if f.startswith("media/") else ROOT / "assets/img" / f
        if not p.exists():
            raise SystemExit(f"brak pliku klatki {n}: {p}")
        paths.append(p)
    return paths


def kb_frame(im, z):
    nw, nh = int(W * z), int(H * z)
    scaled = im.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - W) // 2, (nh - H) // 2
    return scaled.crop((left, top, left + W, top + H))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kf", nargs="+", type=int, required=True, help="numery keyframe'ow")
    ap.add_argument("--seconds", type=float, default=3.0, help="sekund na klatke")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ambient", default="", help="plik audio w petli (mp3/wav)")
    ap.add_argument("--ambient-vol", type=float, default=0.18)
    ap.add_argument("--narration", default="", help="plik lektora (wav/mp3)")
    ap.add_argument("--narration-delay", type=float, default=1.0)
    ap.add_argument("--crf", type=int, default=20)
    args = ap.parse_args()

    paths = resolve_frames(args.kf)
    per = int(round(args.seconds * args.fps))
    total = args.seconds * len(paths)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    cmd = [ffmpeg, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(args.fps), "-i", "-"]
    audio_inputs = []
    if args.ambient:
        cmd += ["-stream_loop", "-1", "-i", args.ambient]
        audio_inputs.append("amb")
    if args.narration:
        cmd += ["-i", args.narration]
        audio_inputs.append("nar")

    graph = [f"[0:v]fade=t=in:st=0:d=0.6,fade=t=out:st={max(total - 0.8, 0):.2f}:d=0.8[vout]"]
    labels = []
    for j, kind in enumerate(audio_inputs, start=1):
        if kind == "amb":
            graph.append(
                f"[{j}:a]atrim=end={total},asetpts=PTS-STARTPTS,volume={args.ambient_vol},"
                f"afade=t=out:st={max(total - 2, 0):.2f}:d=2[amb]"
            )
            labels.append("[amb]")
        else:
            d = int(args.narration_delay * 1000)
            graph.append(f"[{j}:a]adelay={d}|{d},volume=1.0[nar]")
            labels.append("[nar]")
    if len(labels) == 1:
        graph.append(f"{labels[0]}anull[aout]")
    elif len(labels) > 1:
        graph.append("".join(labels) + f"amix=inputs={len(labels)}:duration=first:dropout_transition=0:normalize=0[aout]")

    cmd += ["-filter_complex", ";".join(graph), "-map", "[vout]"]
    if labels:
        cmd += ["-map", "[aout]"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(args.crf),
            "-preset", "medium"]
    if labels:
        cmd += ["-c:a", "aac", "-b:a", "160k"]
    cmd += ["-t", f"{total:.2f}", args.out]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL)
    for fi, p in enumerate(paths):
        im = Image.open(p).convert("RGB")
        push_in = (fi % 2 == 0)
        for k in range(per):
            frac = k / max(per - 1, 1)
            z = (1.0 + 0.10 * frac) if push_in else (1.10 - 0.10 * frac)
            frame = kb_frame(im, z)
            proc.stdin.write(np.asarray(frame, dtype=np.uint8).tobytes())
        print(f"klatka {fi + 1}/{len(paths)}: {p.name}")
    proc.stdin.close()
    proc.wait()
    print("wrote", args.out, "exit", proc.returncode)
    if proc.returncode != 0:
        raise SystemExit("ffmpeg nie powiodl sie")


if __name__ == "__main__":
    main()
