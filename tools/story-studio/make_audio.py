#!/usr/bin/env python3
"""Generate the small, original audio beds shipped with STORY STUDIO.

Writes 44.1 kHz mono 16-bit WAVs into a temp folder; the sibling Node script
(encode_audio.mjs) encodes them to MP3 with lamejs. Every sound is synthesised
here from sine/noise/triangle oscillators + simple envelopes — no samples.

Run:  python3 tools/story-studio/make_audio.py /tmp/ss-audio-wav
"""
import math, os, random, struct, sys, wave

SR = 44100
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ss-audio-wav"
os.makedirs(OUT, exist_ok=True)
random.seed(4)


def write(name, samples):
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        frames = b"".join(struct.pack("<h", max(-32767, min(32767, int(s * 32767)))) for s in samples)
        w.writeframes(frames)
    print(name, round(len(samples) / SR, 2), "s")


def env(t, a, d, s=0.0, r=0.0, hold=None):
    """attack / decay envelope in seconds; optional sustain level & release"""
    if t < a:
        return t / a if a else 1.0
    if hold is None:
        k = (t - a) / d if d else 1.0
        return max(0.0, (1.0 - k) * (1.0 - s) + s)
    if t < a + hold:
        return 1.0
    k = (t - a - hold) / r if r else 1.0
    return max(0.0, 1.0 - k)


def tone(freq, dur, amp=0.2, wave_type="sine", detune=0.0, vibrato=0.0):
    out = []
    for i in range(int(dur * SR)):
        t = i / SR
        f = freq * (1 + detune) * (1 + vibrato * math.sin(2 * math.pi * 5.2 * t))
        ph = 2 * math.pi * f * t
        if wave_type == "sine":
            v = math.sin(ph)
        elif wave_type == "triangle":
            v = 2 / math.pi * math.asin(math.sin(ph))
        else:  # soft saw
            v = 2 * ((t * f) % 1.0) - 1
        out.append(v * amp)
    return out


def mix(base, add, at=0.0, amp=1.0):
    start = int(at * SR)
    need = start + len(add)
    if len(base) < need:
        base.extend([0.0] * (need - len(base)))
    for i, v in enumerate(add):
        base[start + i] += v * amp
    return base


def lowpass(data, alpha=0.08):
    out, prev = [], 0.0
    for v in data:
        prev += alpha * (v - prev)
        out.append(prev)
    return out


def ambience_night(dur=20.0):
    data = []
    for i in range(int(dur * SR)):
        t = i / SR
        # distant city hum: detuned low tones + filtered noise + occasional wind swell
        hum = 0.05 * math.sin(2 * math.pi * 54 * t) + 0.03 * math.sin(2 * math.pi * 81.5 * t)
        noise = random.uniform(-1, 1) * 0.05
        swell = 0.5 + 0.5 * math.sin(2 * math.pi * 0.07 * t + 1.2)
        data.append((hum + noise * swell) * 0.55)
    data = lowpass(data, 0.06)
    # far tram bell every ~7 s
    for k in range(3):
        bell = tone(1180, 1.4, 0.05, "sine") 
        bell = [v * env(i / SR, 0.005, 1.4) for i, v in enumerate(bell)]
        mix(data, bell, 3.4 + k * 7.1, 0.8)
    # gentle stereo-width shimmer
    return [v * env(i / SR, 1.2, dur - 1.2) for i, v in enumerate(data)]


def ambience_library(dur=16.0):
    data = [0.0] * int(dur * SR)
    # room tone + page turns + clock tick
    for i in range(len(data)):
        data[i] = random.uniform(-1, 1) * 0.018 + 0.012 * math.sin(2 * math.pi * 120 * i / SR)
    data = lowpass(data, 0.2)
    for at in (2.2, 6.4, 11.3):
        page = []
        for i in range(int(0.5 * SR)):
            t = i / SR
            page.append(random.uniform(-1, 1) * 0.16 * env(t, 0.01, 0.5) * (0.7 + 0.3 * math.sin(2 * math.pi * 900 * t)))
        mix(data, lowpass(page, 0.5), at, 1.0)
    for at in (4.0, 8.0, 12.0):
        tick = tone(2400, 0.045, 0.10, "triangle")
        mix(data, tick, at)
    return data


def music_map(dur=26.0):
    # slow minor arpeggio bed: A minor-ish, soft triangle with pad
    notes = [220.0, 261.63, 329.63, 392.0, 329.63, 261.63]
    data = [0.0] * int(dur * SR)
    for i in range(len(data)):
        t = i / SR
        pad = 0.035 * math.sin(2 * math.pi * 110 * t) + 0.025 * math.sin(2 * math.pi * 164.81 * t)
        data[i] += pad * (0.55 + 0.45 * math.sin(2 * math.pi * 0.05 * t))
    step = 0.75
    t0 = 1.0
    k = 0
    while t0 < dur - 2:
        f = notes[k % len(notes)]
        n = tone(f, 2.4, 0.075, "triangle", detune=0.0015)
        n = [v * env(i / SR, 0.03, 2.4, hold=0.6, r=0.9) for i, v in enumerate(n)]
        mix(data, n, t0)
        t0 += step
        k += 1
    return [v * env(i / SR, 2.0, dur - 3.0) for i, v in enumerate(data)]


def music_tension(dur=22.0):
    data = [0.0] * int(dur * SR)
    for i in range(len(data)):
        t = i / SR
        pulse = (0.5 + 0.5 * math.sin(2 * math.pi * 1.1 * t)) ** 6
        bass = 0.10 * math.sin(2 * math.pi * 55 * t) * (0.4 + 0.6 * pulse)
        hi = 0.018 * math.sin(2 * math.pi * 440 * t + 0.5) * (0.3 + 0.7 * pulse)
        data[i] += bass + hi
    # rising cluster near the end
    for f in (233.08, 246.94, 349.23):
        n = tone(f, 6.0, 0.028, "sine", vibrato=0.002)
        n = [v * env(i / SR, 3.0, 3.0) for i, v in enumerate(n)]
        mix(data, n, dur - 7.0)
    return [v * env(i / SR, 1.5, dur - 2.0) for i, v in enumerate(data)]


def sfx_tram_bell(dur=2.6):
    data = [0.0] * int(dur * SR)
    for k, f in enumerate((988, 1318, 1976)):
        n = tone(f, 1.6, 0.18 / (k + 1), "sine")
        n = [v * env(i / SR, 0.004, 1.6) for i, v in enumerate(n)]
        mix(data, n, 0.02)
        mix(data, [v * 0.6 for v in n], 0.42)
    return data


def sfx_door(dur=1.8):
    data = []
    for i in range(int(dur * SR)):
        t = i / SR
        v = random.uniform(-1, 1) * 0.20 * math.exp(-t * 3.2) * (0.6 + 0.4 * math.sin(2 * math.pi * 90 * t))
        v += 0.10 * math.sin(2 * math.pi * 70 * t) * env(t, 0.02, 0.9)
        data.append(v)
    return lowpass(data, 0.35)


def sfx_paper(dur=1.2):
    data = []
    for i in range(int(dur * SR)):
        t = i / SR
        burst = math.exp(-((t % 0.28) * 14)) * 0.5 + 0.5
        data.append(random.uniform(-1, 1) * 0.22 * burst * env(t, 0.005, dur))
    return lowpass(data, 0.6)


def sfx_steps(dur=4.6):
    data = [0.0] * int(dur * SR)
    beat = 0.52
    t = 0.12
    while t < dur - 0.3:
        step = []
        for i in range(int(0.22 * SR)):
            tt = i / SR
            thump = 0.20 * math.sin(2 * math.pi * (90 - 40 * tt) * tt) * env(tt, 0.002, 0.2)
            splash = random.uniform(-1, 1) * 0.10 * env(tt, 0.002, 0.16)
            step.append(thump + splash)
        mix(data, lowpass(step, 0.5), t)
        t += beat * (0.94 + 0.12 * random.random())
    return data


def sfx_pencil(dur=3.4):
    data = []
    for i in range(int(dur * SR)):
        t = i / SR
        scr = random.uniform(-1, 1) * 0.10 * (0.5 + 0.5 * math.sin(2 * math.pi * 7.3 * t))
        scr *= 0.7 + 0.3 * math.sin(2 * math.pi * 1.7 * t)
        data.append(scr * env(t, 0.05, dur))
    return lowpass(data, 0.75)


def sfx_rain(dur=14.0):
    data = [random.uniform(-1, 1) * 0.12 for _ in range(int(dur * SR))]
    data = lowpass(data, 0.5)
    # drops
    for _ in range(60):
        at = random.uniform(0, dur - 0.3)
        n = tone(random.uniform(900, 2400), 0.09, 0.02, "sine")
        mix(data, [v * env(i / SR, 0.002, 0.09) for i, v in enumerate(n)], at)
    return [v * env(i / SR, 1.5, dur - 2.0) for i, v in enumerate(data)]


write("amb-night-city", ambience_night())
write("amb-library-archive", ambience_library())
write("music-the-map", music_map())
write("music-tension-pulse", music_tension())
write("sfx-tram-bell", sfx_tram_bell())
write("sfx-door-slide", sfx_door())
write("sfx-paper-turn", sfx_paper())
write("sfx-footsteps-wet", sfx_steps())
write("sfx-pencil-scratch", sfx_pencil())
write("sfx-rain-loop", sfx_rain())
