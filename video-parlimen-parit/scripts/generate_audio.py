#!/usr/bin/env python3
"""
Penjana muzik & kesan bunyi ASLI (disintesis secara prosedur — bebas royalti, tiada sampel berhak cipta).

Output (public/audio/):
  music.wav            muzik instrumental sinematik orkestra 175 s (strings, brass rendah, piano ostinato, timpani)
  sfx/whoosh.wav       transisi lembut
  sfx/impact.wav       hentakan sinematik lembut
  sfx/ui.wav           bunyi antara muka digital
  sfx/tick.wav         bunyi pembilang nombor
  sfx/ambient-rural.wav  suasana luar bandar (angin, burung, cengkerik, air) 20 s boleh diulang

Muzik boleh digantikan dengan trek berlesen sendiri: letak sebagai public/audio/music.wav (175 s).

Keperluan: pip install numpy scipy
"""
import os

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100
DUR = 175.0
N = int(SR * DUR)
rng = np.random.default_rng(69)
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "audio")
os.makedirs(os.path.join(OUT, "sfx"), exist_ok=True)

# Sempadan babak (saat) — mesti sepadan dengan src/data/narration.json
BOUNDS = [0, 10, 25, 43, 56, 68, 80, 92, 102, 112, 128, 138, 158, 168, 175]


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def add(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    n = buf.shape[1]
    if i >= n or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    s = sig[: max(0, n - i)]
    buf[0, i : i + len(s)] += s * np.cos((pan + 1) * np.pi / 4) * gain
    buf[1, i : i + len(s)] += s * np.sin((pan + 1) * np.pi / 4) * gain


def curve(points, n=N):
    t = np.arange(n) / SR
    xs, ys = zip(*points)
    return np.interp(t, xs, ys)


def reverb(stereo, seconds=3.0, wet=0.32, seed=1):
    r = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    out = np.zeros_like(stereo)
    for ch in range(2):
        ir = lp(r.standard_normal(n) * np.exp(-t * 6.9 / seconds), 5000)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[ch] = fftconvolve(stereo[ch], ir)[: stereo.shape[1]]
    return stereo * (1 - wet) + out * wet


def saw_ensemble(note, dur, bright=2600, voices=(-0.08, 0.0, 0.07), att=0.8, rel=0.9, vib=0.003):
    f = midi(note)
    t = np.arange(int((dur + rel * 2.5) * SR)) / SR
    sig = np.zeros_like(t)
    for det in voices:
        v = 1 + vib * np.sin(2 * np.pi * (4.8 + det * 5) * t + rng.uniform(0, 6))
        ph = 2 * np.pi * np.cumsum(f * 2 ** (det / 12) * v) / SR
        for k in range(1, 16):
            if f * k > 8000:
                break
            sig += np.sin(k * ph) / k
    env = (1 - np.exp(-t / att)) * np.where(t > dur, np.exp(-(t - dur) / rel), 1.0)
    return lp(sig * env, bright) / len(voices)


def brass(note, dur):
    return saw_ensemble(note, dur, bright=1100, voices=(-0.05, 0.05), att=0.35, rel=0.6, vib=0.0015) * 1.2


def piano(note, dur, vel=0.5):
    f = midi(note)
    t = np.arange(int((dur + 2.0) * SR)) / SR
    sig = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > SR / 2.2:
            break
        sig += (1 / k ** 1.3) * np.exp(-t * (0.7 + 0.4 * k + f / 800)) * np.sin(2 * np.pi * fk * t)
    rel = np.where(t > dur, np.exp(-(t - dur) * 5.0), 1.0)
    return lp(sig * rel * np.minimum(1, t / 0.004) * vel, 1500 + 4000 * vel)


def timpani(note=38, vel=0.8):
    f = midi(note)
    t = np.arange(int(2.8 * SR)) / SR
    pitch = f * (1 + 0.06 * np.exp(-t * 18))
    ph = 2 * np.pi * np.cumsum(pitch) / SR
    body = (np.sin(ph) + 0.4 * np.sin(1.5 * ph) + 0.2 * np.sin(2.0 * ph)) * np.exp(-t * 2.2)
    skin = lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 25) * 0.5
    return (body + skin) * vel


# Progresi D minor sinematik (setiap kord ~5 s). Nada lembut, berwibawa.
CH = {
    "Dm": [38, 50, 53, 57, 62], "Bb": [34, 50, 53, 58, 62], "F": [41, 48, 53, 57, 60],
    "C": [36, 48, 52, 55, 60], "Gm": [43, 50, 55, 58, 62], "A": [45, 52, 57, 61, 64],
    "Am": [45, 52, 57, 60, 64], "Dsus": [38, 50, 55, 57, 62], "D": [38, 50, 54, 57, 62],
}
PROG = ["Dm", "Bb", "F", "C"] * 2 + ["Gm", "Bb", "F", "A"] + ["Dm", "Bb", "F", "C"] * 3 + [
    "Gm", "Bb", "Dm", "A"] + ["Dm", "Bb", "F", "C"] * 3 + ["Gm", "Bb", "F", "A", "Dm", "Bb", "F", "C", "Bb", "Dsus", "D"]


def build_music():
    buf = np.zeros((2, N))
    strings = np.zeros((2, N))
    low = np.zeros((2, N))
    seg = DUR / len(PROG)
    for ci, name in enumerate(PROG):
        t0 = ci * seg
        notes = CH[name]
        for j, n in enumerate(notes[1:]):
            add(strings, saw_ensemble(n + (12 if j >= 2 else 0), seg + 0.2), t0 - 0.1, 0.10, -0.6 + j * 0.4)
        add(low, saw_ensemble(notes[0], seg + 0.2, bright=700), t0 - 0.1, 0.16, 0.0)
        if 10 <= t0 < 158 and ci % 2 == 0:
            add(low, brass(notes[0] + 12, seg * 1.6), t0, 0.10, -0.1)
        # Piano ostinato (not ke-8 lembut, 96 bpm) — rasa "data / dokumentari"
        if 8 <= t0 < 166:
            step = 60 / 96 / 2
            pat = [1, 2, 3, 2, 4, 2, 3, 2]
            k = 0
            t = t0
            while t < t0 + seg - 0.01:
                add(buf, piano(notes[pat[k % 8]] + 12, step * 1.6, 0.20 + (0.05 if k % 8 == 0 else 0)), t, 0.55, 0.3 * np.sin(k))
                t += step
                k += 1
    strings *= curve([(0, 0.0), (3, 0.55), (10, 0.7), (60, 0.85), (120, 1.0), (150, 1.1), (166, 1.2), (172, 0.7), (175, 0)])
    low *= curve([(0, 0.4), (8, 0.8), (150, 1.0), (168, 1.2), (175, 0)])
    buf += strings + low
    # Timpani pada setiap sempadan babak (hentakan lembut)
    for b in BOUNDS[1:-1]:
        add(buf, timpani(38, 0.5), b - 0.05, 0.5)
    add(buf, timpani(38, 0.9), 0.4, 0.6)
    add(buf, timpani(33, 0.9), 168.0, 0.7)
    # Penutup: kord D major panjang
    for j, n in enumerate([50, 54, 57, 62, 66, 69]):
        add(buf, piano(n + 12, 4.5, 0.32), 169.0 + j * 0.25, 0.7, -0.4 + j * 0.16)
    buf *= curve([(0, 0), (1.5, 1), (171, 1), (174.8, 0), (175, 0)])
    buf = reverb(buf, 3.2, 0.34, seed=3)
    buf = hp(buf, 32)
    buf /= np.max(np.abs(buf)) + 1e-9
    return buf * 0.88


def whoosh():
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    env = np.sin(np.pi * np.clip(t / 1.2, 0, 1)) ** 2
    sweep = np.zeros(n)
    for i, (lo, hi) in enumerate([(300, 900), (700, 2000), (1500, 4000), (900, 2600)]):
        seg = slice(i * n // 4, (i + 1) * n // 4)
        sweep[seg] = bp(noise, lo, hi)[seg]
    return lp(sweep, 4500) * env * 0.8


def impact():
    t = np.arange(int(2.5 * SR)) / SR
    sub = np.sin(2 * np.pi * 45 * t * (1 + 0.5 * np.exp(-t * 8))) * np.exp(-t * 2.0)
    thud = lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 9) * 0.8
    shimmer = hp(rng.standard_normal(len(t)), 5000) * np.exp(-t * 3) * 0.05
    return (sub + thud + shimmer) * 0.9


def ui_blip():
    t = np.arange(int(0.25 * SR)) / SR
    f = 1250 + 700 * (t < 0.06)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22)
    return s * 0.5 + 0.2 * np.sin(2 * np.pi * 2500 * t) * np.exp(-t * 60)


def tick():
    t = np.arange(int(0.05 * SR)) / SR
    return (np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 200) + bp(rng.standard_normal(len(t)), 2000, 7000) * np.exp(-t * 300) * 0.3) * 0.6


def ambient_rural(d=20.0):
    n = int(d * SR)
    buf = np.zeros((2, n))
    wind = lp(rng.standard_normal(n), 500) * (0.6 + 0.4 * np.sin(2 * np.pi * np.arange(n) / SR / 7))
    water = bp(rng.standard_normal(n), 400, 2500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * np.arange(n) / SR * 0.9)))
    for ch in range(2):
        buf[ch] += wind * 0.25 + water * 0.06
    # cengkerik
    t = np.arange(n) / SR
    cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0.6) * (np.sin(2 * np.pi * 0.7 * t) > 0)
    buf[0] += cr * 0.015
    buf[1] += np.roll(cr, 9000) * 0.012
    # burung (kicauan FM ringkas)
    for _ in range(14):
        st = rng.uniform(0, d - 1)
        ln = rng.uniform(0.12, 0.35)
        tt = np.arange(int(ln * SR)) / SR
        f0 = rng.uniform(2500, 4200)
        chirp = np.sin(2 * np.pi * np.cumsum(f0 + 900 * np.sin(2 * np.pi * rng.uniform(8, 18) * tt)) / SR)
        chirp *= np.sin(np.pi * tt / ln) ** 2
        add(buf, chirp * 0.05, st, 1.0, rng.uniform(-0.8, 0.8))
    # lembutkan hujung untuk ulangan lancar
    fade = int(0.5 * SR)
    buf[:, :fade] *= np.linspace(0, 1, fade)
    buf[:, -fade:] *= np.linspace(1, 0, fade)
    return buf / (np.max(np.abs(buf)) + 1e-9) * 0.6


def write(path, x):
    x = np.atleast_2d(x)
    if x.shape[0] == 1:
        x = np.vstack([x, x])
    wavfile.write(path, SR, (np.clip(x.T, -1, 1) * 32767).astype(np.int16))
    print("ditulis", os.path.relpath(path))


if __name__ == "__main__":
    write(os.path.join(OUT, "sfx", "whoosh.wav"), whoosh())
    write(os.path.join(OUT, "sfx", "impact.wav"), impact())
    write(os.path.join(OUT, "sfx", "ui.wav"), ui_blip())
    write(os.path.join(OUT, "sfx", "tick.wav"), tick())
    write(os.path.join(OUT, "sfx", "ambient-rural.wav"), ambient_rural())
    write(os.path.join(OUT, "music.wav"), build_music())
