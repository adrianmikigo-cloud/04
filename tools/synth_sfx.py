#!/usr/bin/env python3
"""Syntetyczne SFX dla WARSAW FIVE (numpy+scipy, bez zewnetrznych sampli).

Generuje proste, proceduralne dzwieki WAV (mono 22050 Hz) do assets/audio/sfx/:
- rain.wav        szum deszczu (pasma + wolna modulacja, zapetlony)
- tram-bell.wav   dzwonek tramwajowy (metaliczne czastkowe, 3 uderzenia)
- knocking.wav    pukanie w rytm trasy (scena 'Pod podwórkiem')
- lamp-buzz.wav   brzeczenie lampy + trzaski
- city-night.wav  nocne miasto (szum brunatny, zapetlony)

Uzycie:  python3 tools/synth_sfx.py
"""
import pathlib

import numpy as np
from scipy.io.wavfile import write as wav_write
from scipy.signal import butter, sosfilt

SR = 22050
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "audio" / "sfx"
rng = np.random.default_rng(7)


def norm(x, peak=0.8):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def save(name, x):
    OUT.mkdir(parents=True, exist_ok=True)
    wav_write(OUT / name, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    print(f"{name:16s} {len(x) / SR:5.1f}s  peak={np.max(np.abs(x)):.2f}")


def bandpass(x, lo, hi, order=4):
    sos = butter(order, [lo, hi], btype="bandpass", fs=SR, output="sos")
    return sosfilt(sos, x)


def lowpass(x, hi, order=4):
    sos = butter(order, hi, btype="lowpass", fs=SR, output="sos")
    return sosfilt(sos, x)


def loop_xfade(x, fade_s=1.5):
    """Blend tail into head so the file loops seamlessly (length preserved)."""
    n = int(fade_s * SR)
    if len(x) <= 2 * n:
        return x
    w = np.linspace(0.0, 1.0, n)
    return np.concatenate([x[:-n], x[-n:] * (1 - w) + x[:n] * w])


def main():
    # --- rain (20 s, loop) ---
    n = 20 * SR
    white = rng.standard_normal(n)
    rain = bandpass(white, 500, 3500) * 0.6 + lowpass(white, 900) * 0.8
    am = 0.75 + 0.25 * np.sin(2 * np.pi * 0.13 * np.arange(n) / SR)
    save("rain.wav", norm(loop_xfade(rain * am, 1.5), 0.75))

    # --- tram bell (5 s, 3 strikes) ---
    bell = np.zeros(5 * SR)

    def strike(t0, f0=1760.0):
        t = np.arange(int(1.2 * SR)) / SR
        sig = (
            np.sin(2 * np.pi * f0 * t)
            + 0.6 * np.sin(2 * np.pi * f0 * 1.5 * t)
            + 0.35 * np.sin(2 * np.pi * f0 * 2.24 * t)
            + 0.15 * np.sin(2 * np.pi * f0 * 3.01 * t)
        ) * np.exp(-t * 4.5)
        i = int(t0 * SR)
        bell[i : i + len(sig)] += sig

    for t0 in (0.2, 0.95, 2.3):
        strike(t0)
    save("tram-bell.wav", norm(bell, 0.8))

    # --- knocking in tram rhythm (6 s) ---
    knock = np.zeros(6 * SR)

    def hit(t0):
        t = np.arange(int(0.18 * SR)) / SR
        body = np.sin(2 * np.pi * 165 * t) * np.exp(-t * 38)
        click = bandpass(rng.standard_normal(len(t)), 1200, 4000) * np.exp(-t * 90)
        sig = body * 0.9 + click * 0.5
        i = int(t0 * SR)
        knock[i : i + len(sig)] += sig

    for t0 in (0.1, 0.55, 1.0, 2.3, 2.75, 3.2, 4.6):
        hit(t0)
    save("knocking.wav", norm(knock, 0.85))

    # --- lamp buzz + crackle (10 s) ---
    n = 10 * SR
    t = np.arange(n) / SR
    buzz = (
        0.5 * np.sin(2 * np.pi * 50 * t)
        + 0.28 * np.sin(2 * np.pi * 100 * t)
        + 0.12 * np.sin(2 * np.pi * 150 * t)
    ) * 0.10
    for _ in range(60):
        i = int(rng.integers(0, n - 2000))
        length = int(rng.integers(30, 300))
        buzz[i : i + length] += rng.standard_normal(length) * 0.25 * np.exp(-np.arange(length) / 40)
    save("lamp-buzz.wav", norm(buzz, 0.5))

    # --- city night brown noise (20 s, loop) ---
    white = rng.standard_normal(20 * SR)
    brown = np.cumsum(white)
    brown -= np.linspace(brown[0], brown[-1], len(brown))
    city = lowpass(brown, 280)
    city *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * np.arange(len(city)) / SR)
    save("city-night.wav", norm(loop_xfade(city, 2.0), 0.6))

    print("done ->", OUT)


if __name__ == "__main__":
    main()
