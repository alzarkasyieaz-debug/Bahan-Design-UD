#!/usr/bin/env python3
"""
Muzik latar & kesan bunyi ASLI — 100% disintesis secara prosedur (tiada sampel/lagu berhak cipta).
  public/audio/music.wav : sinematik-inspirasi moden, 120 s, mengikut babak dalam src/data/timeline.json
  public/audio/sfx.wav   : impact, whoosh, click, notifikasi, pop, riser, shimmer pada masa 'sfx' timeline
Tiada vokal/nyanyian. Keperluan: numpy, scipy.
"""
import json, os
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TL = json.load(open(os.path.join(ROOT, "src/data/timeline.json")))
SR = 48000
DUR = float(TL["duration"])
N = int(SR * DUR)
rng = np.random.default_rng(7)
OUT = os.path.join(ROOT, "public/audio")
os.makedirs(OUT, exist_ok=True)

midi = lambda n: 440.0 * 2 ** ((n - 69) / 12)
lp = lambda x, f, o=2: sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
hp = lambda x, f, o=2: sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), x)


def add(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    s = sig[: N - i]
    buf[0, i:i + len(s)] += s * np.cos((pan + 1) * np.pi / 4) * gain
    buf[1, i:i + len(s)] += s * np.sin((pan + 1) * np.pi / 4) * gain


def curve(points):
    xs, ys = zip(*points)
    return np.interp(np.arange(N) / SR, xs, ys)


def reverb(st, sec=2.8, wet=0.3, seed=1):
    r = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR
    out = np.zeros_like(st)
    for ch in range(2):
        ir = lp(r.standard_normal(n) * np.exp(-t * 6.9 / sec), 6000); ir /= np.sqrt(np.sum(ir ** 2))
        out[ch] = fftconvolve(st[ch], ir)[: st.shape[1]]
    return st * (1 - wet) + out * wet


def piano(note, dur, vel=0.5):
    f = midi(note); t = np.arange(int((dur + 2) * SR)) / SR; s = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > SR / 2.3: break
        s += np.exp(-t * (0.6 + 0.4 * k + f / 1000)) * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6)) / k ** 1.3
    rel = np.where(t > dur, np.exp(-(t - dur) * 5), 1.0)
    return lp(s * rel * np.minimum(1, t / 0.004) * vel, 1500 + 5000 * vel)


def pad(note, dur, bright=1800):
    f = midi(note); t = np.arange(int((dur + 1.5) * SR)) / SR; s = np.zeros_like(t)
    for det in (-0.12, -0.04, 0.05, 0.11):
        ph = 2 * np.pi * f * 2 ** (det / 12) * t + rng.uniform(0, 6)
        s += 2 / np.pi * np.arctan(4 * np.sin(ph)) * 0.6 + np.sin(ph * 2) * 0.15
    env = (1 - np.exp(-t / 0.7)) * np.where(t > dur, np.exp(-(t - dur) / 0.6), 1)
    return lp(s * env, bright) * 0.05


def sub(note, dur):
    f = midi(note); t = np.arange(int((dur + 0.3) * SR)) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) * np.minimum(1, t / 0.01) * 0.5


def kick():
    t = np.arange(int(0.5 * SR)) / SR
    f = 48 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.9


def shaker():
    t = np.arange(int(0.09 * SR)) / SR
    return hp(rng.standard_normal(len(t)), 6000) * np.exp(-t * 60) * 0.12


def clap():
    t = np.arange(int(0.3 * SR)) / SR
    e = sum(np.exp(-np.maximum(t - d, 0) * 80) * (t >= d) for d in (0, 0.011, 0.022))
    return bp(rng.standard_normal(len(t)), 900, 4000) * e * 0.25


# Progresi (D minor moden): Dm - Bb - F - C | Gm - Bb - F - A
CH = {"Dm": [38, 50, 53, 57, 62], "Bb": [34, 46, 50, 53, 58], "F": [41, 48, 53, 57, 60], "C": [36, 48, 52, 55, 60],
      "Gm": [43, 50, 55, 58, 62], "A": [45, 49, 52, 57, 61], "Dsus": [38, 50, 55, 57, 62]}
PROG = ["Dm", "Bb", "F", "C", "Gm", "Bb", "F", "A"]
BPM = 96; BEAT = 60 / BPM; BAR = BEAT * 4


def section(t):
    for s in TL["scenes"]:
        if s["start"] <= t < s["end"]:
            return s["id"]
    return 8


def build_music():
    buf = np.zeros((2, N)); drums = np.zeros((2, N))
    nbars = int(DUR / BAR) + 1
    for b in range(nbars):
        t0 = b * BAR
        if t0 >= DUR: break
        sc = section(t0 + 0.01)
        ch = CH[PROG[b % len(PROG)]] if t0 < 116 else CH["Dsus"]
        # pad sentiasa
        for j, n in enumerate(ch[1:]):
            add(buf, pad(n, BAR + 0.2, 1400 if sc in (1, 2, 8) else 2400), t0, 0.9, -0.5 + j * 0.33)
        # sub bass
        if sc >= 3:
            add(buf, sub(ch[0] - 12 if ch[0] > 40 else ch[0], BAR), t0, 0.7)
            if sc in (4, 5, 7):
                add(buf, sub(ch[0] - 12 if ch[0] > 40 else ch[0], BEAT * 2), t0 + BEAT * 2.5, 0.45)
        # piano arpeggio (lebih padat ketika showcase & harga)
        steps = {1: 4, 2: 8, 3: 8, 4: 8, 5: 16, 6: 8, 7: 16, 8: 4}[sc]
        pat = [1, 2, 3, 4, 3, 2, 4, 3]
        for k in range(steps):
            n = ch[pat[k % len(pat)]] + 12
            vel = 0.2 + (0.06 if k % 4 == 0 else 0) + (0.05 if sc in (5, 7) else 0)
            add(buf, piano(n, BAR / steps * 1.7, vel), t0 + k * BAR / steps, 0.7, 0.4 * np.sin(k))
        # dram lembut (tiada dram di hook/penutup emosi)
        if sc in (4, 5, 7) or (sc == 6 and t0 > 85):
            for k in range(4):
                add(drums, kick(), t0 + k * BEAT, 0.55 if k % 2 == 0 else 0.35)
                if k % 2 == 1: add(drums, clap(), t0 + k * BEAT, 0.5, 0.1)
            for k in range(8):
                add(drums, shaker(), t0 + k * BEAT / 2 + BEAT / 4, 0.9, 0.5 * (-1) ** k)
    # melodi piano penutup (emosi)
    for i, (n, d) in enumerate([(74, 1.2), (72, 0.6), (69, 1.8), (65, 1.2), (67, 0.6), (69, 2.4), (74, 1.2), (76, 0.6), (77, 2.8)]):
        add(buf, piano(n, d, 0.32), 105.5 + sum(x[1] for x in [(74, 1.2), (72, 0.6), (69, 1.8), (65, 1.2), (67, 0.6), (69, 2.4), (74, 1.2), (76, 0.6), (77, 2.8)][:i]), 0.65, 0.15)
    # akord akhir
    for j, n in enumerate([50, 57, 62, 65, 69, 74]):
        add(buf, piano(n, 3.5, 0.34), 116.2 + j * 0.07, 0.6, -0.3 + j * 0.12)
    buf = reverb(buf, 3.0, 0.32, 3) + reverb(drums, 1.0, 0.12, 4)
    env = curve([(0, 0.55), (1.0, 0.8), (9.4, 0.8), (9.6, 0.9), (20.6, 1.0), (21.0, 1.05), (52.4, 1.05), (52.6, 1.2), (79.5, 1.2),
                 (80.1, 1.0), (104.8, 1.0), (105.2, 0.85), (119.2, 0.9), (120, 0)])
    buf *= env
    buf = hp(buf, 30)
    return buf / (np.max(np.abs(buf)) + 1e-9) * 0.8


# ------------------------------------------------------------ SFX
def s_impact(soft=False):
    t = np.arange(int(2.2 * SR)) / SR
    f = 38 + 70 * np.exp(-t * 14)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (2.6 if not soft else 4))
    noise = lp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 9) * 0.35
    return (boom + noise) * (0.9 if not soft else 0.45)


def s_whoosh(d=0.7):
    t = np.arange(int(d * SR)) / SR; x = rng.standard_normal(len(t))
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    lo = bp(x, 300, 1200) * (1 - t / d); hi = bp(x, 1800, 7000) * (t / d)
    return (lo + hi) * env * 0.45


def s_click():
    t = np.arange(int(0.05 * SR)) / SR
    return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 220) + bp(rng.standard_normal(len(t)), 2000, 8000) * np.exp(-t * 400) * 0.4) * 0.35


def s_tick():
    return s_click() * 0.7


def s_notif():
    t = np.arange(int(0.6 * SR)) / SR; s = np.zeros_like(t)
    for i, n in enumerate([84, 91]):
        tt = np.clip(t - i * 0.09, 0, None)
        s += np.sin(2 * np.pi * midi(n) * tt) * np.exp(-tt * 9) * (t >= i * 0.09)
    return s * 0.28


def s_pop():
    t = np.arange(int(0.18 * SR)) / SR
    f = 500 + 900 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) * 0.3


def s_riser(d=2.2):
    t = np.arange(int(d * SR)) / SR; x = rng.standard_normal(len(t))
    sweep = np.sin(2 * np.pi * np.cumsum(200 + 1600 * (t / d) ** 2) / SR) * 0.15
    return (bp(x, 1500, 6000) * 0.4 + sweep) * (t / d) ** 2.2 * 0.6


def s_shimmer():
    t = np.arange(int(1.6 * SR)) / SR; s = np.zeros_like(t)
    for i, n in enumerate([86, 89, 93, 98, 101]):
        tt = np.clip(t - i * 0.05, 0, None)
        s += np.sin(2 * np.pi * midi(n) * tt) * np.exp(-tt * 3.5) * (t >= i * 0.05)
    return s * 0.08


GEN = {"impact": lambda: s_impact(False), "impact_soft": lambda: s_impact(True), "whoosh": s_whoosh, "click": s_click,
       "tick": s_tick, "notif": s_notif, "pop": s_pop, "riser": s_riser, "shimmer": s_shimmer}
PRE = {"riser": 2.2, "whoosh": 0.35}  # bunyi yang memuncak PADA masa cue


def build_sfx():
    buf = np.zeros((2, N))
    for i, (kind, at) in enumerate(TL["sfx"]):
        sig = GEN[kind]()
        add(buf, sig, max(0, at - PRE.get(kind, 0)), 1.0, 0.25 * np.sin(i))
    buf = reverb(buf, 1.6, 0.2, 9)
    return buf / (np.max(np.abs(buf)) + 1e-9) * 0.7


def save(name, st):
    wavfile.write(os.path.join(OUT, name), SR, (np.clip(st.T, -1, 1) * 32767).astype(np.int16))
    print("ditulis", name)


save("music.wav", build_music())
save("sfx.wav", build_sfx())
