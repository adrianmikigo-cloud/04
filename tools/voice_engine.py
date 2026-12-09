#!/usr/bin/env python3
"""VOICE ENGINE — generator głosu: barwa, ton, emocja i prezenter (S-36).

Bierzemy nagranie z syntezy mowy (`assets/audio/voice-lab/*.mp3`, zrobione przez
`generate_speech`) i **przetwarzamy je jak w montażowni**: barwa (formanty),
wysokość (pitch), tempo, emocja (barwa + dynamika), prezenter (pogłos, kompresja,
charakter), a na wyjściu format i głośność emisji. Jedno źródło, wiele wariantów —
ten sam tekst brzmi jak inna osoba, inny nastrój i inne ustawienie mikrofonu.

Dlaczego DSP, a nie kolejne nagrania: synteza mowy ma jedno „ciało” głosu i nie da
się w niej ustawić np. „niżej o 3 półtony, wolniej o 15%, z większym pogłosem” bez
nagrywania od nowa. Tutaj każdy plik źródłowy zamienia się w **preset**, a preset
to kilka liczb — powtarzalnych i wersjonowanych w repo.

Podgląd barwy i emocji przed nagraniem (te same liczby czyta strona):

    python3 tools/voice_engine.py presets
    python3 tools/voice_engine.py say "Ulica Pięciu Głosów" --preset trailer-score
    python3 tools/voice_engine.py say "..." --preset narrator-low --gender male --speed 0.92

Render z pliku źródłowego:

    python3 tools/voice_engine.py render assets/audio/voice-lab/01-narracja-neutralna.mp3 \\
        --preset narrator-low --out /tmp/a.mp3

Macierz próbek (tyle wariantów, ile chcesz — każdy ląduje w voice-lab):

    python3 tools/voice_engine.py matrix --source 01-narracja-neutralna.mp3 \\
        --presets narrator-neutral,narrator-low,trailer-score,whisper-intimate --limit 8

Dostępne presety: patrz `PRESETS` niżej (`presets` wypisuje wszystkie).
Bez ffmpeg na maszynie? Skrypt użyje binarki z pakietu `imageio-ffmpeg`
(`pip install imageio-ffmpeg`), a jeśli i jej nie ma — zapisze WAV.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import wave
from dataclasses import dataclass, asdict, replace, field

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB = os.path.join(ROOT, "assets", "audio", "voice-lab")
SAMPLE_RATE = 48000
ENGINE_SESSION = "2026-12-09-engine"


# ── presety ────────────────────────────────────────────────────────────────
@dataclass
class Preset:
    """Jedno ustawienie głosu: barwa + ton + emocja + prezenter + wyjście."""

    id: str
    title_pl: str
    emotion_pl: str
    # barwa i ton
    pitch: float = 0.0          # półtony (−7…+7); ujemne = niżej, cieplej
    formant: float = 1.0        # 0.82 głęboko („klatka piersiowa”), 1.18 jasno
    warmth: float = 0.0         # 0…1 — podbicie 150–400 Hz („drewno” w głosie)
    presence: float = 0.0       # 0…1 — podbicie 2,5–5 kHz (bliskość mikrofonu)
    air: float = 0.0            # 0…1 — podbicie 8–12 kHz (oddech, szept)
    # dynamika i czas
    speed: float = 1.0          # <1 wolniej, >1 szybciej
    grit: float = 0.0           # 0…1 — nasycenie (chropowatość, „zmęczenie”)
    breath: float = 0.0         # 0…1 — poziom szumu oddechu pod sylabami
    # prezenter
    reverb: float = 0.0         # 0…1 — ogon pomieszczenia
    room: float = 0.35          # rozmiar pomieszczenia (0 kameralnie, 1 hala)
    compressor: float = 0.35    # 0…1 — ile ścisnąć dynamikę
    gain_db: float = 0.0        # wyrównanie głośności po przetworzeniu
    notes_pl: str = ""
    # profil płci — jak preset reaguje na `--gender male|female|neutral`
    male_shift: float = -1.5    # dodatkowe półtony dla męskiej bazy
    female_shift: float = 1.5

    def resolved(self, gender: str = "neutral") -> "Preset":
        shift = {"male": self.male_shift, "female": self.female_shift}.get(gender, 0.0)
        if not shift:
            return self
        return replace(self, pitch=self.pitch + shift)


PRESETS: dict[str, Preset] = {p.id: p for p in [
    Preset("narrator-neutral", "Narrator — neutralny", "neutralnie",
           pitch=0.0, formant=1.0, warmth=0.30, presence=0.20,
           speed=1.0, compressor=0.35, reverb=0.08, gain_db=0.0,
           notes_pl="Punkt odniesienia: bez maniery, równy oddech, blisko mikrofonu."),
    Preset("narrator-low", "Narrator — nisko, ciepło", "powaga",
           pitch=-2.5, formant=0.90, warmth=0.65, presence=0.12, air=0.05,
           speed=0.94, compressor=0.45, reverb=0.14, room=0.45, gain_db=0.6,
           notes_pl="Dokument o mieście: klatka piersiowa, wolniejsze zdania, ciemna barwa."),
    Preset("trailer-score", "Trailer — energia", "podekscytowanie",
           pitch=0.8, formant=1.02, warmth=0.20, presence=0.55, air=0.15,
           speed=1.04, grit=0.10, compressor=0.70, reverb=0.22, room=0.55, gain_db=-0.4,
           notes_pl="Zwiastun: mocny atak, dużo „twarzy” w paśmie 3 kHz, ściśnięta dynamika."),
    Preset("whisper-intimate", "Szept — intymny", "strach",
           pitch=-0.5, formant=0.96, warmth=0.15, presence=0.10, air=0.75, breath=0.55,
           speed=0.96, compressor=0.25, reverb=0.03, room=0.2, gain_db=3.0,
           notes_pl="Blisko ucha: dużo oddechu, mało środka, prawie bez pogłosu."),
    Preset("chamber-dread", "Kameralnie — niepokój", "niepokój",
           pitch=-1.2, formant=0.94, warmth=0.35, presence=0.18, air=0.10,
           speed=0.90, compressor=0.20, reverb=0.45, room=0.85, gain_db=1.0,
           notes_pl="Duży, pusty pokój; zdania zostają w powietrzu po kropce."),
    Preset("stage-declare", "Scena — deklaracja", "złość",
           pitch=+0.4, formant=1.05, warmth=0.10, presence=0.65, air=0.05,
           speed=1.02, grit=0.18, compressor=0.60, reverb=0.18, room=0.4, gain_db=-0.6,
           notes_pl="Teatralnie, do przodu: protest, oskarżenie, mocne spółgłoski."),
    Preset("radio-warm", "Radio — ciepły wieczór", "ciepło",
           pitch=-0.8, formant=0.98, warmth=0.55, presence=0.35, air=0.10,
           speed=0.98, compressor=0.75, reverb=0.05, room=0.25, gain_db=-0.2,
           notes_pl="Głos z radia o 22:00: ciepło, równo, bez dynamiki ponad wszystko."),
    Preset("child-bright", "Dziecko — jasno", "ciekawość",
           pitch=+3.0, formant=1.14, warmth=0.05, presence=0.45, air=0.25,
           speed=1.06, compressor=0.40, reverb=0.06, room=0.2, gain_db=0.0,
           notes_pl="Młodszy, jaśniejszy głos — Antek, pytania na końcu zdania."),
    Preset("antagonist-cold", "Antagonista — zimno", "pogarda",
           pitch=-3.2, formant=0.86, warmth=0.20, presence=0.30, air=0.0,
           speed=0.92, grit=0.14, compressor=0.55, reverb=0.30, room=0.7, gain_db=0.4,
           notes_pl="Wiktor Baran: nisko, bez oddechu, sala sądowa w tle."),
    Preset("phone-line", "Telefon — z linii", "dystans",
           pitch=0.0, formant=1.0, warmth=0.10, presence=0.50,
           speed=1.0, compressor=0.80, reverb=0.02, room=0.1, gain_db=1.2,
           notes_pl="Wąskie pasmo 300–3400 Hz, ściśnięte — rozmowa przez telefon."),
    Preset("archive-tape", "Taśma z archiwum", "wspomnienie",
           pitch=-0.6, formant=0.97, warmth=0.40, presence=0.22, air=0.0,
           speed=0.97, grit=0.22, compressor=0.65, reverb=0.10, room=0.3, gain_db=1.0,
           notes_pl="Nagranie z 1955: pasmo zwężone, lekki szum taśmy, chropowatość."),
    Preset("old-man-rasp", "Stary człowiek — chrypka", "zmęczenie",
           pitch=-3.6, formant=0.88, warmth=0.70, presence=0.12, air=0.05,
           speed=0.88, grit=0.32, breath=0.25, compressor=0.50, reverb=0.12, room=0.35,
           gain_db=1.0,
           notes_pl="Marek Sowa / dziadek: nisko, chropowato, wolno, z oddechem."),
    Preset("kid-whisper-scared", "Dziecko — szept ze strachem", "strach",
           pitch=+2.4, formant=1.10, warmth=0.05, presence=0.15, air=0.65, breath=0.45,
           speed=0.94, compressor=0.30, reverb=0.06, room=0.25, gain_db=2.2,
           notes_pl="Ciche, przyspieszone zdania w ciemnym przedpokoju."),
    Preset("robot-cold", "Syntetyk — bez emocji", "obcość",
           pitch=-1.0, formant=1.0, warmth=0.0, presence=0.40,
           speed=1.0, grit=0.05, compressor=0.85, reverb=0.15, room=0.5, gain_db=-0.5,
           notes_pl="Bardzo równo, bez oddechu — dla kontrastu z resztą obsady."),
    Preset("grandmother-soft", "Babcia — miękko", "czułość",
           pitch=-1.8, formant=1.02, warmth=0.60, presence=0.18, air=0.20,
           speed=0.93, breath=0.15, compressor=0.40, reverb=0.08, room=0.3, gain_db=0.8,
           notes_pl="Jadwiga: ciepło, wolno, z uśmiechem w barwie."),
    Preset("crowd-far", "Tłum — z oddali", "tło",
           pitch=-0.4, formant=0.99, warmth=0.25, presence=0.0, air=0.0,
           speed=1.0, compressor=0.20, reverb=0.75, room=1.0, gain_db=2.5,
           notes_pl="Ktoś mówi po drugiej stronie ulicy — do tła, nie do dialogu."),
]}


OUTPUT_FORMATS = {
    "mp3": ["-codec:a", "libmp3lame", "-q:a", "4"],
    "wav": ["-codec:a", "pcm_s16le"],
    "ogg": ["-codec:a", "libvorbis", "-q:a", "5"],
    "m4a": ["-codec:a", "aac", "-b:a", "192k"],
}


# ── narzędzia ──────────────────────────────────────────────────────────────
def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg  # type: ignore
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def ustawienia_ffmpeg(preset: Preset, fmt: str, gender: str = "neutral",
                      src_rate: int = SAMPLE_RATE) -> list[str]:
    """Filtr audio: barwa → ton → dynamika → pogłos → pasmo → wypoziomowanie."""
    p = preset.resolved(gender)
    chain: list[str] = []

    # 1. barwa: formanty (przesunięcie całego pasma to pitch, formanty to „głos”)
    # Kolejność ma znaczenie: przesunięcie wysokości (pitch) robi rubberband,
    # a formanty („wielkość ciała”) to osobne przepróbkowanie w górę/w dół,
    # po którym rubberband wraca do długości źródła.
    formant_only = abs(p.formant - 1.0) > 0.01
    if formant_only:
        chain.append(f"asetrate={int(src_rate * p.formant)}")
        chain.append(f"aresample={SAMPLE_RATE}")
    tempo_back = (1.0 / p.formant) if formant_only else 1.0
    pitch_factor = 2 ** (p.pitch / 12) if abs(p.pitch) > 0.01 else 1.0
    if pitch_factor != 1.0 or tempo_back != 1.0:
        chain.append(f"rubberband=pitch={pitch_factor:.5f}:tempo={tempo_back:.5f}")

    # 2. korekcja barwy (3 sekcje: ciepło / obecność / powietrze)
    eq = []
    if p.warmth > 0.01:
        eq.append(f"equalizer=f=220:t=q:w=0.9:g={6.0 * p.warmth + 1.5:.2f}")
        eq.append(f"equalizer=f=380:t=q:w=1.2:g={3.0 * p.warmth:.2f}")
    if p.presence > 0.01:
        eq.append(f"equalizer=f=3200:t=q:w=1.0:g={7.0 * p.presence:.2f}")
    if p.air > 0.01:
        eq.append(f"equalizer=f=9500:t=q:w=0.8:g={5.0 * p.air:.2f}")
    chain.extend(eq)

    # 3. emocja: chropowatość i oddech
    if p.grit > 0.01:
        drive = 1.0 + 6.0 * p.grit
        chain.append(f"acompressor=threshold={0.05:.3f}:ratio={1 + drive:.1f}:attack=6:release=120")
        chain.append(f"highpass=f=70")
    # 4. tempo (po podziale na sylaby nie ruszamy wysokości — rubberband trzyma pitch)
    if abs(p.speed - 1.0) > 0.01:
        chain.append(f"atempo={p.speed:.3f}")

    # 5. prezenter: kompresja i pogłos
    if p.compressor > 0.01:
        th = 0.12 - 0.08 * p.compressor
        ratio = 1.5 + 5.5 * p.compressor
        chain.append(f"acompressor=threshold={th:.3f}:ratio={ratio:.1f}:attack=8:release=180")
    if p.reverb > 0.01:
        decay = 0.25 + 0.35 * p.room
        chain.append(f"aecho=0.8:{p.reverb:.2f}:{int(40 + 120 * p.room)}:{decay:.2f}")

    # 6. pasmo wyjściowe (telefon / taśma)
    if p.id in ("phone-line", "archive-tape"):
        chain.append("highpass=f=300")
        chain.append("lowpass=f=3400")
    else:
        chain.append("highpass=f=85")
        chain.append("lowpass=f=14000")

    # 7. wypoziomowanie
    chain.append(f"volume={p.gain_db:.2f}dB")
    chain.append("loudnorm=I=-16:TP=-1.5:LRA=11")

    return [f for f in chain if f]


def probe_rate(src: str) -> int:
    """Częstotliwość próbkowania źródła (ffmpeg wypisuje ją w nagłówku)."""
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        return SAMPLE_RATE
    err = subprocess.run([ffmpeg, "-hide_banner", "-i", src],
                         capture_output=True, text=True).stderr
    m = re.search(r"(\d+) Hz", err)
    return int(m.group(1)) if m else SAMPLE_RATE


def render(src: str, out: str, preset: Preset, gender: str = "neutral",
           fmt: str | None = None, extra_filters: str = "") -> str:
    ffmpeg = find_ffmpeg()
    fmt = fmt or (os.path.splitext(out)[1].lstrip(".").lower() or "mp3")
    if not ffmpeg:
        raise SystemExit("Brak ffmpeg — doinstaluj: pip install --break-system-packages imageio-ffmpeg")
    filters = ustawienia_ffmpeg(preset, fmt, gender, probe_rate(src))
    if extra_filters:
        filters.append(extra_filters)
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
           "-i", src, "-af", ",".join(filters),
           "-ar", str(SAMPLE_RATE)]
    cmd += OUTPUT_FORMATS.get(fmt, OUTPUT_FORMATS["mp3"])
    cmd.append(out)
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        # rubberband bywa niedostępny — powtórz bez zmiany wysokości
        retry = [c for c in filters if not c.startswith("rubberband")]
        if len(retry) != len(filters):
            cmd[cmd.index("-af") + 1] = ",".join(retry)
            proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise SystemExit(f"ffmpeg nie poradził sobie z presetem {preset.id}:\n{proc.stderr[-800:]}")
    return out


# ── podgląd presetu bez nagrywania ─────────────────────────────────────────
def opis(preset: Preset, gender: str = "neutral") -> str:
    p = preset.resolved(gender)
    parts = [f"pitch {p.pitch:+.1f} półtonu", f"formant ×{p.formant:.2f}",
             f"ciepło {p.warmth:.0%}", f"obecność {p.presence:.0%}", f"powietrze {p.air:.0%}",
             f"tempo ×{p.speed:.2f}", f"chrypka {p.grit:.0%}", f"oddech {p.breath:.0%}",
             f"pogłos {p.reverb:.0%} (pokój {p.room:.0%})", f"kompresja {p.compressor:.0%}",
             f"głośność {p.gain_db:+.1f} dB"]
    return f"{preset.id:<20} {preset.title_pl:<28} [{preset.emotion_pl}]\n" \
           f"{'':20} {', '.join(parts)}\n{'':20} {preset.notes_pl}"


def barwa_w_punkcie(preset: Preset, gender: str, f_hz: float) -> float:
    """Przybliżona charakterystyka pasma (dB) — do narysowania na stronie."""
    p = preset.resolved(gender)
    db = 0.0
    db += (6.0 * p.warmth + 1.5) * math.exp(-((math.log2(f_hz / 220) / 0.9) ** 2))
    db += 3.0 * p.warmth * math.exp(-((math.log2(f_hz / 380) / 1.2) ** 2))
    db += 7.0 * p.presence * math.exp(-((math.log2(f_hz / 3200) / 1.0) ** 2))
    db += 5.0 * p.air * math.exp(-((math.log2(f_hz / 9500) / 0.8) ** 2))
    if p.id in ("phone-line", "archive-tape"):
        if f_hz < 300:
            db -= 18 * math.log2(300 / max(f_hz, 60))
        if f_hz > 3400:
            db -= 18 * math.log2(f_hz / 3400)
    else:
        if f_hz < 85:
            db -= 12 * math.log2(85 / max(f_hz, 40))
        if f_hz > 14000:
            db -= 12 * math.log2(f_hz / 14000)
    db += 1.5 * p.grit * math.exp(-((math.log2(f_hz / 1800) / 1.6) ** 2))
    return round(db, 2)


CURVE_HZ = [50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250,
            1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500, 16000]


def presets_payload() -> dict:
    data = {
        "schemaVersion": 1,
        "note": "Presety Voice Engine (S-36). Ten plik czyta strona glos.html — "
                "edytuj PRESETS w tools/voice_engine.py i uruchom `--export`.",
        "sampleRate": SAMPLE_RATE,
        "loudness": "loudnorm I=-16 LUFS, TP=-1.5 dB",
        "curveHz": CURVE_HZ,
        "presets": [
            {**asdict(p),
             "curve": {g: [barwa_w_punkcie(p, g, f) for f in CURVE_HZ]
                       for g in ("neutral", "male", "female")}}
            for p in PRESETS.values()
        ],
        "formats": list(OUTPUT_FORMATS),
    }
    return data


def export_presets(path: str | None = None) -> dict:
    data = presets_payload()
    path = path or os.path.join(LAB, "presets.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return data


# ── „say”: podgląd barwy bez nagrywania (syntetyczny trzon mowy) ───────────
def _wav_write(path: str, samples, rate: int = 22050):
    import struct
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        frames = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s))
            frames += struct.pack("<h", int(v * 32000))
        w.writeframes(bytes(frames))


def preview_preset(preset: Preset, text: str, out: str, gender: str = "neutral",
                   seconds: float = 4.0) -> str:
    """Szybki podgląd: szumno-tonalny „trzon mowy” przepuszczony przez ten sam
    łańcuch filtrów co prawdziwe nagranie. Nie zastępuje syntezy — pokazuje barwę."""
    import random
    rate = 22050
    p = preset.resolved(gender)
    rnd = random.Random(7)
    n = int(rate * seconds)
    base = 128.0 * (2 ** (p.pitch / 12)) * (1.0 / max(p.formant, 0.5)) ** 0.4
    samples = []
    for i in range(n):
        t = i / rate
        syll = 0.5 + 0.5 * math.sin(2 * math.pi * 3.1 * t + 0.7 * math.sin(2 * math.pi * 0.7 * t))
        f0 = base * (1 + 0.06 * math.sin(2 * math.pi * 0.5 * t)) * (1 + 0.02 * rnd.random())
        v = 0.0
        for k, amp in ((1, 1.0), (2, 0.5), (3, 0.3), (4, 0.18), (5, 0.1)):
            v += amp * math.sin(2 * math.pi * f0 * k * t)
        v *= (0.35 + 0.65 * syll) * 0.22
        v += p.breath * 0.05 * rnd.uniform(-1, 1)
        samples.append(v)
    # zapisz tymczasowy wav i przepuść przez filtr presetu
    tmp = out + ".src.wav"
    _wav_write(tmp, samples, rate)
    try:
        render(tmp, out, preset, gender, "wav")
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return out


# ── macierz wariantów ──────────────────────────────────────────────────────
def matrix(args) -> int:
    src = args.source
    if not os.path.isabs(src):
        src = os.path.join(LAB, src)
    stem = os.path.splitext(os.path.basename(src))[0]
    ids = [i.strip() for i in args.presets.split(",") if i.strip()] if args.presets else list(PRESETS)
    unknown = [i for i in ids if i not in PRESETS]
    if unknown:
        raise SystemExit(f"Nieznane presety: {', '.join(unknown)}. `presets` pokaże listę.")
    if args.limit:
        ids = ids[:args.limit]
    made = []
    for pid in ids:
        out_name = f"{stem}__{pid}.{args.format}"
        out = os.path.join(LAB, out_name)
        render(src, out, PRESETS[pid], args.gender, args.format)
        size = os.path.getsize(out)
        made.append((out_name, size))
        print(f"  ✓ {out_name:<52} {size / 1024:6.1f} KB")
    print(f"\n{len(made)} wariantów w {os.path.relpath(LAB, ROOT)}/")
    if args.register:
        register_variants(src, [m[0] for m in made], args.gender)
        print("  dopisano do assets/audio/voice-lab/index.json")
    return 0


def register_variants(src: str, files: list[str], gender: str) -> None:
    """Dopisz warianty do opisów Voice Lab (żeby strona pokazała emocję i preset)."""
    path = os.path.join(LAB, "index.json")
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        data = {"clips": [], "sessions": []}
    known = {c["file"] for c in data.get("clips", [])}
    base_meta = next((c for c in data.get("clips", []) if c["file"] == os.path.basename(src)), {})
    base_title = base_meta.get("title_pl", os.path.splitext(os.path.basename(src))[0])
    if not any(s.get("id") == ENGINE_SESSION for s in data.get("sessions", [])):
        data.setdefault("sessions", []).append({
            "id": ENGINE_SESSION,
            "date": "2026-12-09",
            "voice_id": base_meta.get("voice_id", "voice-00"),
            "language": "pl",
            "use_case": "narration",
            "engine": "voice_engine.py (DSP: rubberband + EQ + kompresja + pogłos)",
            "note": "Warianty presetu z jednego nagrania: ta sama kwestia w różnych barwach, "
                    "tonach i ustawieniach prezentera — do porównania i wyboru.",
        })
    for name in files:
        if name in known:
            continue
        pid = name.split("__")[-1].rsplit(".", 1)[0]
        preset = PRESETS.get(pid)
        if not preset:
            continue
        r = preset.resolved(gender)
        data.setdefault("clips", []).append({
            "file": name,
            "session": ENGINE_SESSION,
            "title_pl": f"{base_title} — {preset.title_pl}",
            "emotion": preset.emotion_pl,
            "line_pl": base_meta.get("line_pl", ""),
            "use_pl": preset.notes_pl,
            "setting": (f"pitch {r.pitch:+.1f} · formant ×{r.formant:.2f} · tempo ×{r.speed:.2f}"
                        f" · ciepło {r.warmth:.0%} · obecność {r.presence:.0%}"
                        f" · pogłos {r.reverb:.0%} · kompresja {r.compressor:.0%}"),
            "base": os.path.basename(src),
            "preset": preset.id,
            "gender": gender,
        })
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


# ── CLI ────────────────────────────────────────────────────────────────────
def main() -> int:
    ap = argparse.ArgumentParser(prog="voice_engine",
                                 description="Generator głosu: barwa, ton, emocja, prezenter.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("presets", help="wypisz presety")
    sp.add_argument("--gender", default="neutral", choices=["neutral", "male", "female"])
    sp.add_argument("--json", action="store_true")
    sp.add_argument("--export", action="store_true", help="zapisz assets/audio/voice-lab/presets.json")

    sr = sub.add_parser("render", help="przetwórz plik źródłowy jednym presetem")
    sr.add_argument("src")
    sr.add_argument("--preset", required=True)
    sr.add_argument("--out", required=True)
    sr.add_argument("--gender", default="neutral", choices=["neutral", "male", "female"])
    sr.add_argument("--format", default=None)

    ss = sub.add_parser("say", help="podgląd barwy presetu (syntetyczny trzon, nie mowa)")
    ss.add_argument("text")
    ss.add_argument("--preset", required=True)
    ss.add_argument("--out", default="")
    ss.add_argument("--gender", default="neutral", choices=["neutral", "male", "female"])
    ss.add_argument("--seconds", type=float, default=4.0)

    sm = sub.add_parser("matrix", help="wiele presetów z jednego źródła")
    sm.add_argument("--source", required=True, help="nazwa pliku w voice-lab lub ścieżka")
    sm.add_argument("--presets", default="", help="lista id po przecinku (domyślnie wszystkie)")
    sm.add_argument("--gender", default="neutral", choices=["neutral", "male", "female"])
    sm.add_argument("--format", default="mp3", choices=list(OUTPUT_FORMATS))
    sm.add_argument("--limit", type=int, default=0)
    sm.add_argument("--register", action="store_true", help="dopisz wpisy do index.json")

    args = ap.parse_args()

    if args.cmd == "presets":
        if args.json:
            print(json.dumps({p.id: {**asdict(p), "curve": {g: [barwa_w_punkcie(p, g, f) for f in CURVE_HZ]
                                                              for g in ("neutral", "male", "female")}}
                              for p in PRESETS.values()}, ensure_ascii=False, indent=2))
            return 0
        for p in PRESETS.values():
            print(opis(p, args.gender))
            print()
        if args.export:
            export_presets()
            print("zapisano assets/audio/voice-lab/presets.json")
        return 0

    if args.cmd == "render":
        out = args.out
        render(args.src, out, PRESETS[args.preset], args.gender, args.format)
        print(f"zapisano {out} ({os.path.getsize(out) / 1024:.1f} KB)")
        return 0

    if args.cmd == "say":
        out = args.out or os.path.join("/tmp", f"say-{args.preset}.wav")
        preview_preset(PRESETS[args.preset], args.text, out, args.gender, args.seconds)
        print(f"zapisano {out} ({os.path.getsize(out) / 1024:.1f} KB)")
        return 0

    if args.cmd == "matrix":
        return matrix(args)

    return 2


if __name__ == "__main__":
    sys.exit(main())
