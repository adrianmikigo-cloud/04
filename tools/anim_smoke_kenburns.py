"""SERIAL STUDIO 2D — smoke test renderera MP4 (opcja B: MoviePy path).

Renderuje 2 s Kena Burnsa + caption banda z ISTNIEJĄCEGO assetu (scene-01).
Użycie:
  python3 -m venv .venv && .venv/bin/pip install -r tools/anim_requirements.txt
  .venv/bin/python tools/anim_smoke_kenburns.py [output.mp4]

Wymaga: venv z tools/anim_requirements.txt (imageio-ffmpeg dostarcza ffmpeg — bez systemowego ffmpeg).
Uwaga: imageio-ffmpeg bundluje ffmpeg z flagami GPL — artefakt tylko do użytku wewnętrznego.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
from moviepy import ImageSequenceClip, CompositeVideoClip, ImageClip

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets/img/scenes/scene-01-the-night-tram.png")
FPS, DUR = 24, 2.0
W, H = 1600, 672
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/warsaw-five-smoke.mp4"
os.makedirs("/tmp/kb-frames", exist_ok=True)

base = Image.open(SRC).convert("RGB")
n = int(FPS * DUR)
frames = []
for i in range(n):
    z = 1.0 + 0.12 * (i / (n - 1))          # push-in 1.00 -> 1.12
    nw, nh = int(W * z), int(H * z)
    scaled = base.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - W) // 2, (nh - H) // 2
    frame_path = f"/tmp/kb-frames/f_{i:03d}.png"
    scaled.crop((left, top, left + W, top + H)).save(frame_path)
    frames.append(frame_path)

# caption band as PNG (DejaVu, RGBA)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
band = Image.new("RGBA", (W, 110), (10, 18, 24, 200))
d = ImageDraw.Draw(band)
d.text((48, 26), "WARSAW FIVE — THE NIGHT TRAM", font=font, fill=(201, 162, 39, 255))
band.save("/tmp/kb-frames/caption.png")

main_clip = ImageSequenceClip(frames, fps=FPS)
cap = (ImageClip("/tmp/kb-frames/caption.png").with_duration(DUR)
       .with_position(("center", H - 130))
       .with_start(0.35)
       .with_effects([__import__("moviepy").vfx.CrossFadeIn(0.4)]))
final = CompositeVideoClip([main_clip, cap], size=(W, H))
final.write_videofile(OUT, fps=FPS, codec="libx264", audio=False, logger=None)
print("OK ->", OUT, os.path.getsize(OUT), "bytes;",
      "duration", round(final.duration, 2), "s @", FPS, "fps;", W, "x", H)
