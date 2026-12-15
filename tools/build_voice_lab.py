#!/usr/bin/env python3
"""VOICE LAB — jeden katalog audio + jedna strona do odsłuchu (S-35).

Zasada: **pliki są prawdą**. Generator skanuje dysk (nie listę w HTML) i buduje
stronę `glos.html`, więc każda nowa próbka — także audio z innych katalogów —
pojawia się bez ręcznej edycji.

Co robi:

  1. skanuje całe repo w poszukiwaniu audio (mp3, wav, ogg, opus, m4a, flac, aac),
     pomijając `.git` i `.pages-out`;
  2. czyta opisy z `assets/audio/voice-lab/index.json` (emocja, kwestia, sesja)
     i dokleja je do plików; plik bez opisu dostaje plakietkę „bez opisu”;
  3. liczy czas trwania, kanały i głośność (bez ffmpeg — parser nagłówków
     MP3/WAV/OGG/FLAC, a gdy się nie uda, szacunek z rozmiaru i bitrate);
  4. grupuje: **Voice Lab** (próbki głosu) vs **audio projektu** (SFX, ambienty,
     muzyka, lektor filmowy) z katalogów `assets/`, `book02/`, `story-studio/`;
  5. przepisuje `glos.html`.

    python3 tools/build_voice_lab.py            # skan + strona
    python3 tools/build_voice_lab.py --check    # tylko porównaj (CI), rc 1 = nieaktualna
    python3 tools/build_voice_lab.py --stats    # liczby bez zapisu

Uwaga: strona jest statyczna i nie wymaga Pillow ani ffmpeg — działa na runnerze CI.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB_DIR = "assets/audio/voice-lab"
LAB_META = os.path.join(LAB_DIR, "index.json")
PAGE = "glos.html"
SKIP_DIRS = {".git", ".pages-out", "node_modules", ".venv", "__pycache__"}
AUDIO_EXT = {".mp3", ".wav", ".ogg", ".opus", ".m4a", ".flac", ".aac"}

# Kolejność i nazwy grup projektowych (reszta trafia do „inne”).
SOURCE_GROUPS = [
    ("lektor", "Lektor filmowy", "Narracja zmontowana pod filmy (katalog assets/audio/narration)."),
    ("sfx", "SFX", "Efekty dźwiękowe — syntetyczne i samplowane."),
    ("ambient", "Ambienty i muzyka", "Tła i motywy muzyczne z gry, książki i Story Studio."),
]


# ── metadane plików ────────────────────────────────────────────────────────
def _mp3_duration(fh, size):
    """Czas z nagłówka Xing/Info albo szacunek z bitrate pierwszego frame'u."""
    data = fh.read()
    # ID3v2 na początku
    off = 0
    if data[:3] == b"ID3" and len(data) > 10:
        tag_size = ((data[6] & 0x7F) << 21) | ((data[7] & 0x7F) << 14) | \
                   ((data[8] & 0x7F) << 7) | (data[9] & 0x7F)
        off = 10 + tag_size
    i = off
    bitrates_v1l3 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0]
    sample_rates = {0: 44100, 1: 48000, 2: 32000, 3: 0}
    while i + 4 <= len(data):
        if data[i] == 0xFF and (data[i + 1] & 0xE0) == 0xE0:
            h = data[i:i + 4]
            ver = (h[1] >> 3) & 3          # 3 = MPEG1, 2 = MPEG2, 0 = MPEG2.5
            layer = (h[1] >> 1) & 3         # 1 = Layer III
            br_idx = (h[2] >> 4) & 0x0F
            sr_idx = (h[2] >> 2) & 3
            # Layer III w MPEG1 ma 1152 próbki na ramkę, MPEG2/2.5 — 576.
            if layer == 1 and br_idx and sample_rates.get(sr_idx):
                br = bitrates_v1l3[br_idx] * 1000
                if br:
                    # Xing/Info: liczba ramek → czas
                    window = data[i:i + 200]
                    if b"Xing" in window or b"Info" in window:
                        tag = b"Xing" if b"Xing" in window else b"Info"
                        j = data.index(tag, i)
                        flags = struct.unpack(">I", data[j + 4:j + 8])[0]
                        if flags & 1:
                            frames = struct.unpack(">I", data[j + 8:j + 12])[0]
                            spf = 1152 if ver == 3 else 576
                            return frames * spf / sample_rates[sr_idx]
                    audio_bytes = size - off
                    return audio_bytes * 8 / br
        i += 1
    return None


def probe(path):
    """(seconds, channels, sample_rate) — najlepszy dostępny odczyt nagłówka."""
    size = os.path.getsize(path)
    ext = os.path.splitext(path)[1].lower()
    try:
        with open(path, "rb") as fh:
            if ext == ".wav":
                head = fh.read(64)
                if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
                    i = 12
                    fh.seek(0)
                    data = fh.read(4096)
                    while i + 8 <= len(data):
                        cid = data[i:i + 4]
                        csize = struct.unpack("<I", data[i + 4:i + 8])[0]
                        if cid == b"fmt ":
                            ch, rate = struct.unpack("<HI", data[i + 10:i + 16])
                            bits = struct.unpack("<H", data[i + 22:i + 24])[0]
                            byte_rate = rate * ch * max(bits, 8) // 8
                            dur = (size - 44) / byte_rate if byte_rate else None
                            return dur, ch, rate
                        i += 8 + csize + (csize & 1)
                return size / (44100 * 2), 1, 44100
            if ext == ".mp3":
                fh.seek(0)
                return _mp3_duration(fh, size), 1, 44100
            if ext in (".ogg", ".opus"):
                fh.seek(0)
                data = fh.read(size if size < 2_000_000 else 2_000_000)
                m = re.search(rb"OggS", data)
                rate = 48000 if ext == ".opus" else 44100
                if m:
                    # pierwszy granule position to zwykle 0; użyj ostatniej strony
                    fh.seek(max(0, size - 65536))
                    tail = fh.read()
                    last = tail.rfind(b"OggS")
                    if last >= 0 and last + 14 <= len(tail):
                        gran = struct.unpack("<Q", tail[last + 6:last + 14])[0]
                        if gran:
                            return gran / rate, 2, rate
                return size * 8 / 96000, 2, rate
            if ext == ".flac":
                fh.seek(0)
                data = fh.read(8192)
                i = data.find(b"STREAMINFO")
                if i >= 0 and i + 18 <= len(data):
                    block = data[i + 4:i + 18]
                    rate_ch = struct.unpack(">Q", block)[0]
                    rate = rate_ch >> 44
                    ch = ((rate_ch >> 41) & 0x7) + 1
                    total = rate_ch & 0xFFFFFFFFF
                    if rate:
                        return total / rate, ch, rate
    except OSError:
        pass
    # fallback: ~128 kbps
    return size * 8 / 128000, 0, 0


# ── skan katalogów ─────────────────────────────────────────────────────────
def scan_audio():
    """Każdy plik audio w repo (poza katalogami roboczymi)."""
    found = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            if os.path.splitext(name)[1].lower() in AUDIO_EXT:
                rel = os.path.relpath(os.path.join(root, name), ROOT).replace(os.sep, "/")
                found.append(rel)
    return found


def load_meta():
    try:
        with open(os.path.join(ROOT, LAB_META), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {"sessions": [], "clips": []}


def classify(rel):
    """(grupa, podgrupa) — voice-lab osobno, reszta z katalogu źródłowego."""
    parts = rel.split("/")
    if rel.startswith(LAB_DIR + "/"):
        return "lab", "voice"
    if "narration" in parts or "lektor" in rel:
        return "project", "lektor"
    name = parts[-1].lower()
    if "sfx" in parts or name.startswith("sfx") or any(
            k in name for k in ("rain", "bell", "knock", "buzz", "steps", "door", "paper", "pencil")):
        return "project", "sfx"
    if any(k in name for k in ("amb", "ambient", "music", "game-", "ending-", "score")):
        return "project", "ambient"
    return "project", "inne"


def fmt_time(sec):
    if not sec:
        return "—"
    sec = round(sec, 1)
    m, s = divmod(sec, 60)
    return f"{int(m)}:{s:04.1f}" if m else f"{s:.1f} s"


def fmt_size(b):
    return f"{b / 1024 / 1024:.1f} MB" if b >= 1024 * 1024 else f"{max(1, round(b / 1024))} KB"


CONTEXT = {
    "01-narracja-neutralna.mp3": "neutralnie, bez nacisku na zdanie",
    "02-strach-szept.mp3": "cichy oddech, krótkie zdania",
    "03-zlosc.mp3": "mocny akcent na „nie mów mi”",
    "04-czulosc.mp3": "wolno, z pauzą po imieniu",
    "05-naglenie.mp3": "głośno, tempo wysokie",
    "06-smutek.mp3": "zdanie urywane, dużo ciszy",
    "07-trailer-energia.mp3": "trzy krótkie ciosy, potem tytuł",
    "08-dokument-spokoj.mp3": "liczby jako rytm zdania, cisza po kropce",
    "09-radosc.mp3": "trzy wykrzyknienia pod rząd",
    "10-pytanie-ciekawosc.mp3": "pytanie zawieszone na końcu",
}


def build_items(meta):
    clips_meta = {c["file"]: c for c in meta.get("clips", [])}
    project_meta = {p["path"]: p for p in meta.get("project", [])}
    sessions = {s["id"]: s for s in meta.get("sessions", [])}
    items = []
    for rel in scan_audio():
        size = os.path.getsize(os.path.join(ROOT, rel))
        dur, ch, rate = probe(os.path.join(ROOT, rel))
        group, sub = classify(rel)
        name = rel.split("/")[-1]
        m = clips_meta.get(name) if group == "lab" else None
        pm = project_meta.get(rel) if group == "project" else None
        session = sessions.get(m.get("session", ""), {}) if m else {}
        title = (m or pm or {}).get("title_pl") or re.sub(r"[-_]+", " ", os.path.splitext(name)[0]).strip()
        items.append({
            "rel": rel,
            "name": name,
            "group": group,
            "sub": sub,
            "title": title,
            "emotion": (m or {}).get("emotion", ""),
            "line": (m or {}).get("line_pl", ""),
            "use": (m or pm or {}).get("use_pl", ""),
            "context": ((m or {}).get("setting") or CONTEXT.get(name, "")) if group == "lab" else "",
            "preset": (m or {}).get("preset", ""),
            "base": (m or {}).get("base", ""),
            "gender": (m or {}).get("gender", ""),
            "session": session.get("id", ""),
            "sessionNote": session.get("note", ""),
            "voiceId": session.get("voice_id", ""),
            "engine": session.get("engine", ""),
            "described": bool(m or pm),
            "seconds": round(dur, 2) if dur else 0,
            "time": fmt_time(dur),
            "channels": ch,
            "rate": rate,
            "bytes": size,
            "size": fmt_size(size),
            "dir": "/".join(rel.split("/")[:-1]),
        })
    order = {"lab": 0, "project": 1}
    items.sort(key=lambda i: (order.get(i["group"], 9), i["sub"], i["rel"]))
    return items


# ── strona ─────────────────────────────────────────────────────────────────
def load_presets():
    """Presety Voice Engine (S-36): eksport presets.json albo — gdy go brak —
    bezpośrednio z tools/voice_engine.py, żeby strona nie rozjechała się z silnikiem."""
    path = os.path.join(ROOT, LAB_DIR, "presets.json")
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        if data.get("presets"):
            return data
    except (OSError, json.JSONDecodeError):
        pass
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import voice_engine  # type: ignore
        return voice_engine.presets_payload()
    except Exception:
        return {"presets": [], "curveHz": [], "formats": []}


def render(items, meta):
    lab = [i for i in items if i["group"] == "lab"]
    project = [i for i in items if i["group"] == "project"]
    emotions = sorted({i["emotion"] for i in lab if i["emotion"]})
    dirs = sorted({i["dir"] for i in project})
    sessions = meta.get("sessions", [])
    total_bytes = sum(i["bytes"] for i in items)
    payload = json.dumps(items, ensure_ascii=False, indent=1)
    presets_data = load_presets()
    preset_payload = json.dumps(presets_data.get("presets", []), ensure_ascii=False)
    variants = [i for i in lab if i["preset"]]

    chips = ['<button class="chip on" data-f="all">Wszystko <b>%d</b></button>' % len(items)]
    chips.append('<button class="chip" data-f="lab">Voice Lab <b>%d</b></button>' % len(lab))
    chips.append('<button class="chip" data-f="project">Audio projektu <b>%d</b></button>' % len(project))
    for e in emotions:
        chips.append('<button class="chip emo" data-f="emo:%s">%s</button>' % (e, e))
    if variants:
        chips.append('<button class="chip" data-f="engine">Warianty silnika <b>%d</b></button>'
                     % len(variants))
    chips.append('<button class="chip" data-f="undescribed">Bez opisu <b>%d</b></button>'
                 % len([i for i in lab if not i["described"]]))

    sess_html = "".join(
        f'<li><b>{s.get("id","")}</b> · {s.get("date","")} · głos <code>{s.get("voice_id","")}</code>'
        f' · {s.get("engine","")}<br><span>{s.get("note","")}</span></li>'
        for s in sessions)
    dirs_html = "".join(f"<code>{d}/</code>" for d in dirs)

    return f"""<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voice Lab — próbki głosu · WARSAW FIVE / 04</title>
<meta name="description" content="Laboratorium głosu: wszystkie próbki audio projektu w jednym miejscu — emocje, ustawienia syntezy, czas trwania, odsłuch i pobieranie.">
<link rel="canonical" href="https://adrianmikigo-cloud.github.io/04/glos.html">
<meta property="og:title" content="Voice Lab — próbki głosu · WARSAW FIVE / 04">
<meta property="og:description" content="Laboratorium głosu: wszystkie próbki audio projektu w jednym miejscu — emocje, ustawienia syntezy, czas trwania, odsłuch i pobieranie.">
<style>
  :root{{--bg:#0a0c0f;--bg2:#11151a;--card:#161a20;--line:#262e38;--ink:#f0eade;--soft:#b6b4ae;
        --mut:#7d858f;--amber:#e5a340;--teal:#4e9d95;--ok:#78c88c;--bad:#e06c5a}}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--ink);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;line-height:1.5}}
  header{{padding:2.6rem 1.2rem 1.8rem;border-bottom:1px solid var(--line);
    background:radial-gradient(90% 120% at 85% -20%,rgba(229,163,64,.13),transparent 60%),
               radial-gradient(80% 100% at 0% 0%,rgba(78,157,149,.10),transparent 60%)}}
  .wrap{{max-width:1240px;margin:0 auto;padding:0 1.1rem}}
  .eyebrow{{color:var(--amber);letter-spacing:.22em;text-transform:uppercase;font-size:.7rem;font-weight:700;margin:0}}
  h1{{margin:.5rem 0 .35rem;font-size:clamp(1.8rem,4.4vw,3rem);line-height:1.05;font-family:Georgia,"Times New Roman",serif}}
  .sub{{color:var(--soft);max-width:74ch;margin:.2rem 0 1.1rem}}
  .stats{{display:flex;flex-wrap:wrap;gap:.55rem}}
  .stat{{font-size:.76rem;padding:.4rem .8rem;border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.04);color:var(--soft)}}
  .stat b{{color:var(--amber)}}
  .panel{{border:1px solid var(--line);border-radius:14px;background:var(--bg2);padding:1rem 1.1rem;margin:1.4rem 0}}
  .panel h2{{margin:.1rem 0 .6rem;font-size:.95rem;letter-spacing:.04em;text-transform:uppercase;color:var(--amber)}}
  .panel ul{{margin:.2rem 0 0;padding-left:1.1rem;color:var(--soft);font-size:.86rem}}
  .panel li{{margin-bottom:.4rem}}
  .panel code{{background:rgba(255,255,255,.06);padding:.05rem .35rem;border-radius:5px;font-size:.82em}}
  .filters{{display:flex;flex-wrap:wrap;gap:.45rem;padding:.4rem 0 .6rem}}
  .chip{{font:inherit;font-size:.79rem;padding:.42rem .85rem;border-radius:999px;cursor:pointer;
    border:1px solid var(--line);background:transparent;color:var(--soft)}}
  .chip b{{color:var(--amber);margin-left:.25rem}}
  .chip.on{{background:var(--amber);color:#1a1208;border-color:var(--amber);font-weight:700}}
  .chip.on b{{color:#1a1208}}
  .chip.emo{{border-color:rgba(78,157,149,.5);color:var(--teal)}}
  .grid{{display:grid;gap:.9rem;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));padding:.2rem 0 3rem}}
  .pgrid{{display:grid;gap:.7rem;grid-template-columns:repeat(auto-fill,minmax(260px,1fr))}}
  .pcard{{border:1px solid var(--line);border-radius:12px;background:var(--card);padding:.7rem .8rem}}
  .pcard h3{{margin:0 0 .15rem;font-size:.86rem;line-height:1.25}}
  .pcard .emo{{font-size:.7rem;color:var(--teal)}}
  .pcard svg{{width:100%;height:54px;display:block;margin:.35rem 0}}
  .pcard .kv{{font-size:.68rem;color:var(--mut);line-height:1.5}}
  .pcard .kv b{{color:var(--soft);font-weight:600}}
  .card{{border:1px solid var(--line);border-radius:14px;background:var(--card);padding:.9rem 1rem;display:flex;flex-direction:column;gap:.55rem}}
  .card.playing{{border-color:var(--amber);box-shadow:0 0 0 1px rgba(229,163,64,.35) inset}}
  .row{{display:flex;align-items:center;gap:.6rem}}
  .play{{flex:0 0 auto;width:2.35rem;height:2.35rem;border-radius:50%;border:1px solid var(--line);
    background:rgba(229,163,64,.14);color:var(--amber);cursor:pointer;display:grid;place-items:center}}
  .play svg{{width:1.05rem;height:1.05rem}}
  .ttl{{font-weight:700;font-size:.95rem;line-height:1.25}}
  .meta{{font-size:.72rem;color:var(--mut);letter-spacing:.03em}}
  .badge{{display:inline-block;font-size:.68rem;padding:.14rem .5rem;border-radius:999px;border:1px solid var(--line);color:var(--soft)}}
  .badge.emo{{color:var(--teal);border-color:rgba(78,157,149,.45)}}
  .badge.warn{{color:var(--bad);border-color:rgba(224,108,90,.45)}}
  .line{{font-size:.84rem;color:var(--ink);opacity:.92;border-left:2px solid rgba(229,163,64,.5);padding-left:.6rem}}
  .use{{font-size:.76rem;color:var(--mut)}}
  audio{{width:100%;height:2.1rem;filter:invert(.92) hue-rotate(180deg)}}
  .dl{{font-size:.74rem;color:var(--teal);text-decoration:none}}
  .dl:hover{{text-decoration:underline}}
  .empty{{display:none;color:var(--mut);text-align:center;padding:2rem 0 3rem}}
  footer{{border-top:1px solid var(--line);padding:1.2rem;color:var(--mut);font-size:.8rem;text-align:center}}
  footer a{{color:var(--teal)}}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <p class="eyebrow">WARSAW FIVE · 04 · laboratorium</p>
    <h1>Voice Lab</h1>
    <p class="sub">Wszystkie próbki głosu i całe audio projektu w jednym miejscu: krótkie kwestie z emocjami,
      różne ustawienia syntezy, lektor filmowy, efekty i ambienty. Kliknij <b>▶</b>, żeby odsłuchać,
      albo pobierz plik. Lista jest generowana z dysku (<code>tools/build_voice_lab.py</code>) — nowa próbka
      pojawia się tutaj sama.</p>
    <div class="stats">
      <span class="stat">próbki głosu <b>{len(lab)}</b></span>
      <span class="stat">audio projektu <b>{len(project)}</b></span>
      <span class="stat">emocje <b>{len(emotions)}</b></span>
      <span class="stat">presety <b>{len(presets_data.get("presets", []))}</b></span>
      <span class="stat">warianty silnika <b>{len(variants)}</b></span>
      <span class="stat">katalogi <b>{len({i["dir"] for i in items})}</b></span>
      <span class="stat">razem <b>{fmt_size(total_bytes)}</b></span>
    </div>
  </div>
</header>

<main class="wrap">
  <section class="panel">
    <h2>Sesje syntezy</h2>
    <ul>{sess_html or "<li>brak opisanych sesji</li>"}</ul>
    <p class="use" style="margin-top:.6rem">Katalogi źródłowe audio projektu: {dirs_html}</p>
  </section>

  <section class="panel" id="engine">
    <h2>Generator głosu — 16 presetów (V-01…V-16)</h2>
    <p class="use" style="margin:.1rem 0 .8rem">Każdy preset to zestaw liczb: barwa (formanty), ton (półtony),
      ciepło / obecność / powietrze w paśmie, tempo, chrypka, pogłos i kompresja. Krzywa pokazuje, jak preset
      zmienia pasmo — wybierz bazę, żeby porównać. Warianty poniżej w galerii powstały z tych ustawień
      przez <code>tools/voice_engine.py</code>.</p>
    <div class="filters" role="group" aria-label="Baza głosu">
      <button class="chip on" data-g="neutral">neutralna</button>
      <button class="chip" data-g="male">męska</button>
      <button class="chip" data-g="female">żeńska</button>
      <span class="stat" style="margin-left:auto">presety: <b id="pc"></b></span>
    </div>
    <div class="pgrid" id="pgrid"></div>
  </section>

  <div class="filters" role="group" aria-label="Filtr próbek">
    {"".join(chips)}
  </div>

  <div class="grid" id="grid"></div>
  <p class="empty" id="empty">Brak pozycji w tym filtrze.</p>
</main>

<footer>
  <div class="wrap">WARSAW FIVE · Voice Lab · <a href="./">strona główna</a> · <a href="plansze.html">plansze Full HD</a> ·
  <a href="podglad-galezi.html">galeria grafik</a> · <a href="strony.html">lista stron</a></div>
</footer>

<script>
const ITEMS = {payload};

const PLAY = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>';
const STOP = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 7h10v10H7z"/></svg>';
let current = null;

function card(it) {{
  const el = document.createElement('article');
  el.className = 'card';
  el.dataset.group = it.group;
  el.dataset.emotion = it.emotion || '';
  el.dataset.described = it.described ? '1' : '0';
  const badges = [];
  if (it.emotion) badges.push(`<span class="badge emo">${{it.emotion}}</span>`);
  if (!it.described) badges.push('<span class="badge warn">bez opisu</span>');
  badges.push(`<span class="badge">${{it.time}}</span>`);
  if (it.channels) badges.push(`<span class="badge">${{it.channels === 1 ? 'mono' : 'stereo'}} ${{(it.rate/1000).toFixed(1)}} kHz</span>`);
  el.innerHTML = `
    <div class="row">
      <button class="play" aria-label="Odtwórz ${{it.title}}">${{PLAY}}</button>
      <div>
        <div class="ttl">${{it.title}}</div>
        <div class="meta">${{it.dir}}/ · ${{it.size}}</div>
      </div>
    </div>
    <div>${{badges.join(' ')}}</div>
    ${{it.line ? `<p class="line">„${{it.line}}”</p>` : ''}}
    ${{it.use ? `<p class="use"><b>Zastosowanie:</b> ${{it.use}}</p>` : ''}}
    ${{it.context && it.context !== it.use ? `<p class="use"><b>Ustawienie:</b> ${{it.context}}</p>` : ''}}
    <audio preload="none" src="${{encodeURI(it.rel)}}"></audio>
    <a class="dl" href="${{encodeURI(it.rel)}}" download>Pobierz ${{it.name.split('.').pop().toUpperCase()}} ↓</a>`;
  const audio = el.querySelector('audio');
  const btn = el.querySelector('.play');
  btn.addEventListener('click', () => {{
    if (current === audio && !audio.paused) {{ audio.pause(); return; }}
    if (current && current !== audio) {{ current.pause(); }}
    current = audio;
    audio.play();
  }});
  audio.addEventListener('play', () => {{
    document.querySelectorAll('.card.playing').forEach(c => c.classList.remove('playing'));
    el.classList.add('playing');
    btn.innerHTML = STOP;
  }});
  audio.addEventListener('pause', () => {{ btn.innerHTML = PLAY; el.classList.remove('playing'); }});
  audio.addEventListener('ended', () => {{ btn.innerHTML = PLAY; el.classList.remove('playing'); }});
  return el;
}}

const grid = document.getElementById('grid');
const empty = document.getElementById('empty');
ITEMS.forEach(it => grid.appendChild(card(it)));

let filter = 'all';
function apply() {{
  let shown = 0;
  grid.querySelectorAll('.card').forEach((el, idx) => {{
    const it = ITEMS[idx];
    let ok = true;
    if (filter === 'lab' || filter === 'project') ok = it.group === filter;
    else if (filter === 'engine') ok = !!it.preset;
    else if (filter === 'undescribed') ok = !it.described;
    else if (filter.startsWith('emo:')) ok = it.emotion === filter.slice(4);
    el.style.display = ok ? '' : 'none';
    if (ok) shown++;
  }});
  empty.style.display = shown ? 'none' : 'block';
}}

// ── generator głosu: karty presetów ──────────────────────────────────────
const PRESETS = {preset_payload};
const CURVE_HZ = {json.dumps(presets_data.get("curveHz", []))};
let baseGender = 'neutral';

function curveSvg(p, gender) {{
  const db = (p.curve && p.curve[gender]) ? p.curve[gender] : [];
  if (!db.length) return '';
  const W = 240, H = 54, lo = -18, hi = 12;
  const x = i => (i / (CURVE_HZ.length - 1)) * W;
  const y = v => H - ((Math.max(lo, Math.min(hi, v)) - lo) / (hi - lo)) * H;
  const pts = db.map((v, i) => `${{x(i).toFixed(1)}},${{y(v).toFixed(1)}}`).join(' ');
  const zero = y(0).toFixed(1);
  return `<svg viewBox="0 0 ${{W}} ${{H}}" preserveAspectRatio="none" aria-hidden="true">
    <line x1="0" x2="${{W}}" y1="${{zero}}" y2="${{zero}}" stroke="#262e38" stroke-width="1"/>
    <polyline points="${{pts}}" fill="none" stroke="#e5a340" stroke-width="1.6"/>
  </svg>`;
}}

function paramChips(p) {{
  const items = [
    ['pitch', `${{p.pitch >= 0 ? '+' : ''}}${{p.pitch.toFixed(1)}} półtonu`],
    ['formant', `×${{p.formant.toFixed(2)}}`],
    ['tempo', `×${{p.speed.toFixed(2)}}`],
    ['ciepło', `${{Math.round(p.warmth * 100)}}%`],
    ['obecność', `${{Math.round(p.presence * 100)}}%`],
    ['pogłos', `${{Math.round(p.reverb * 100)}}%`],
    ['kompresja', `${{Math.round(p.compressor * 100)}}%`],
  ];
  return items.map(([k, v]) => `<span><b>${{k}}</b> ${{v}}</span>`).join(' · ');
}}

function renderPresets() {{
  const grid = document.getElementById('pgrid');
  grid.innerHTML = '';
  PRESETS.forEach(p => {{
    const variant = ITEMS.find(it => it.preset === p.id && (it.gender || 'neutral') === baseGender)
      || ITEMS.find(it => it.preset === p.id);
    const card = document.createElement('article');
    card.className = 'pcard';
    card.innerHTML = `
      <h3>${{p.title_pl}}</h3>
      <div class="emo">${{p.emotion_pl}}</div>
      ${{curveSvg(p, baseGender)}}
      <div class="kv">${{paramChips(p)}}</div>
      <div class="kv" style="margin-top:.35rem">${{p.notes_pl}}</div>
      <div style="margin-top:.45rem">${{variant
        ? `<a class="dl" href="${{encodeURI(variant.rel)}}" download>Wariant: ${{variant.time}} — pobierz ↓</a>`
        : `<span class="badge warn">brak nagrania</span> <span class="kv">voice_engine.py matrix --presets ${{p.id}}</span>`}}</div>`;
    grid.appendChild(card);
  }});
  document.getElementById('pc').textContent = PRESETS.length;
}}

document.querySelectorAll('[data-g]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('[data-g]').forEach(b => b.classList.remove('on'));
    btn.classList.add('on');
    baseGender = btn.dataset.g;
    renderPresets();
  }});
}});
renderPresets();

document.querySelectorAll('.chip').forEach(chip => {{
  chip.addEventListener('click', () => {{
    document.querySelectorAll('.chip').forEach(c => c.classList.remove('on'));
    chip.classList.add('on');
    filter = chip.dataset.f;
    apply();
  }});
}});
apply();
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description="Voice Lab — audio z dysku → glos.html")
    ap.add_argument("--check", action="store_true", help="tylko sprawdź aktualność strony")
    ap.add_argument("--stats", action="store_true", help="liczby bez zapisu")
    args = ap.parse_args()

    meta = load_meta()
    items = build_items(meta)
    lab = [i for i in items if i["group"] == "lab"]
    project = [i for i in items if i["group"] == "project"]
    undescribed = [i for i in items if not i["described"] and i["group"] == "lab"]

    if args.stats or args.check:
        print(f"voice-lab: {len(lab)} próbek, {len(project)} plików audio projektu, "
              f"{sum(i['bytes'] for i in items) / 1024 / 1024:.1f} MB")
        for i in lab:
            print(f"  {i['time']:>7}  {i['emotion'] or '—':<12} {i['name']}")
        if undescribed:
            print(f"  UWAGA: {len(undescribed)} próbek bez opisu w {LAB_META}")
        if args.stats:
            return 0

    if args.check:
        # presets.json musi odpowiadać PRESETS w silniku (inaczej strona kłamie)
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        try:
            import voice_engine  # type: ignore
            fresh = voice_engine.presets_payload()
            path = os.path.join(ROOT, LAB_DIR, "presets.json")
            old_json = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
            if old_json != fresh:
                print("ERROR: assets/audio/voice-lab/presets.json nie odpowiada PRESETS "
                      "w tools/voice_engine.py — uruchom: python3 tools/voice_engine.py presets --export")
                return 1
        except ImportError:
            pass

    html = render(items, meta)
    target = os.path.join(ROOT, PAGE)
    if args.check:
        old = ""
        if os.path.exists(target):
            with open(target, encoding="utf-8") as fh:
                old = fh.read()
        if old != html:
            print(f"ERROR: {PAGE} nieaktualna — uruchom python3 tools/build_voice_lab.py")
            return 1
        print(f"OK: {PAGE} aktualna")
        return 0

    with open(target, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"zapisano {PAGE}: {len(lab)} próbek głosu + {len(project)} plików audio projektu "
          f"({len(html) / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
