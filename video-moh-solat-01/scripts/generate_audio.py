#!/usr/bin/env python3
"""
Penjana audio asli (100% disintesis secara prosedur — tiada sampel berhak cipta).

  public/audio/latar.wav – pad ambien lembut (tanpa melodi/perkusi), 65 s
  public/audio/sfx-NN.wav – whoosh & kilauan (chime) pada setiap peralihan babak, satu fail bagi setiap poster

Keperluan: pip install numpy scipy      Jalankan: python3 scripts/generate_audio.py
"""
import os
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 48000
DUR = 65.0
OFF = 5.0  # babak pembukaan watak (0–5 s)
N = int(SR * DUR)
rng = np.random.default_rng(1)
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "audio")
os.makedirs(OUT, exist_ok=True)
t = np.arange(N) / SR


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def filt(x, f, kind):
    return sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)


def add(buf, sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    s = sig[: max(0, N - i)]
    buf[0, i:i + len(s)] += s * gain * np.cos((pan + 1) * np.pi / 4)
    buf[1, i:i + len(s)] += s * gain * np.sin((pan + 1) * np.pi / 4)


# ---------- Pad ambien: akord lembut bertukar perlahan ----------
pad = np.zeros((2, N))
chords = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]  # D, Bm, G, A
seg = 7.5
for k in range(int(DUR / seg) + 1):
    ch = chords[k % len(chords)]
    start = k * seg
    L = int((seg + 3.0) * SR)
    tt = np.arange(L) / SR
    env = np.minimum(1, tt / 2.5) * np.minimum(1, np.maximum(0, (seg + 3.0 - tt) / 3.0))
    for j, n in enumerate(ch):
        for det, pan in ((-0.07, -0.6), (0.07, 0.6)):
            fr = midi(n) * 2 ** (det / 12)
            ph = rng.uniform(0, 2 * np.pi)
            sig = np.sin(2 * np.pi * fr * tt + ph) + 0.25 * np.sin(4 * np.pi * fr * tt + ph)
            sig *= env * (1 + 0.15 * np.sin(2 * np.pi * 0.2 * tt + j))
            add(pad, sig, start, 0.05, pan)
# udara lembut
air = filt(filt(rng.standard_normal(N), 3000, "low"), 400, "high") * 0.012
pad += np.vstack([air, np.roll(air, 2000)])
pad[0] = filt(pad[0], 2500, "low"); pad[1] = filt(pad[1], 2500, "low")

# ---------- SFX ----------
sfx = np.zeros((2, N))


def whoosh(length=0.9):
    L = int(length * SR)
    n = rng.standard_normal(L)
    out = np.zeros(L)
    # sapuan band-pass naik
    for c in range(8):
        a, b = c * L // 8, (c + 1) * L // 8
        f0 = 300 + 3000 * (c / 8) ** 1.5
        out[a:b] = filt(n[a:b], [f0, f0 * 2.2], "band")
    env = np.sin(np.pi * np.linspace(0, 1, L)) ** 2
    return out * env * 0.9


def chime(base=84, length=2.5):
    L = int(length * SR)
    tt = np.arange(L) / SR
    out = np.zeros(L)
    for k, (mul, amp) in enumerate(((1, 1), (2.76, 0.5), (5.4, 0.25), (1.5, 0.4))):
        out += amp * np.sin(2 * np.pi * midi(base) * mul * tt) * np.exp(-tt * (2.5 + k))
    return out * 0.25


def boom(length=2.0):
    L = int(length * SR)
    tt = np.arange(L) / SR
    return np.sin(2 * np.pi * (55 + 30 * np.exp(-tt * 6)) * tt) * np.exp(-tt * 2.2) * 0.5


# pembukaan watak: kilauan lembut + "pop" belon dialog
add(sfx, chime(91, 2.0), 0.3, 0.35, -0.2)
add(sfx, chime(86, 1.5), 1.0, 0.3, 0.2)
add(sfx, chime(89, 1.5), 2.6, 0.3, -0.1)
add(sfx, whoosh(), 4.6, 0.5)
add(sfx, boom(), OFF + 0.12, 0.8)
add(sfx, chime(86), OFF + 0.15, 0.8)
add(sfx, chime(90), OFF + 1.5, 0.5, 0.3)
for at in (5.6, 10.6, 23.6, 31.6, 49.6, 55.6):
    add(sfx, whoosh(), OFF + at, 0.5, rng.uniform(-0.3, 0.3))
for at in (6.6, 11.8, 24.3, 32.2, 50.3, 56.1):
    add(sfx, chime(84 + int(rng.integers(0, 5))), OFF + at, 0.45, rng.uniform(-0.4, 0.4))
for at in (36.3, 40.8, 45.3):  # pertukaran kad nasihat
    add(sfx, whoosh(0.6), OFF + at, 0.35, 0.4)
    add(sfx, chime(88), OFF + at + 0.3, 0.3, -0.3)
def save(name, x):
    x = x / max(1e-9, np.max(np.abs(x))) * 0.89  # ~ -1 dBFS puncak
    wavfile.write(os.path.join(OUT, name), SR, (x.T * 32767).astype(np.int16))
    print("ditulis", name)


save("latar.wav", pad * 0.6)

# Satu fail SFX bagi setiap poster: kilauan kecil ikut bilangan perkataan ayat
# (babak ayat bermula OFF + 11 s; perkataan ke-n muncul pada (22 + n*26)/30 s)
WORDS = {1: 7, 2: 8}
for no, count in WORDS.items():
    buf = sfx.copy()
    for i in range(count):
        add(buf, chime(93 + (i % 3) * 2, 1.2), OFF + 11 + (22 + i * 26) / 30, 0.15, -0.5 + i / max(1, count - 1))
    save(f"sfx-{no:02d}.wav", buf)
