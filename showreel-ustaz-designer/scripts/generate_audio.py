#!/usr/bin/env python3
"""Muzik asal showreel (tanpa hak cipta pihak ketiga): 120 BPM, D minor, 90 s."""
import os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000; BEAT = 0.5; DUR = 90.0; N = int(SR * DUR)
rng = np.random.default_rng(40)
L = np.zeros(N + SR * 4); R = np.zeros_like(L); WET = np.zeros_like(L)
SECT = [(0, 8), (8, 10), (18, 8), (26, 30), (56, 28), (84, 24), (108, 36), (144, 16), (160, 20)]  # (hentakan mula, panjang)
UMRAH, BUKU, AKHIR = 5, 7, 8  # babak dengan rentak tersendiri

def filt(x, kind, fc): return sosfilt(butter(2, fc, kind, fs=SR, output='sos'), x)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def add(x, t, g=1.0, pan=0.0, wet=0.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    x = x[: len(L) - i]
    L[i:i + len(x)] += x * g * np.sqrt((1 - pan) / 2) * 1.414
    R[i:i + len(x)] += x * g * np.sqrt((1 + pan) / 2) * 1.414
    WET[i:i + len(x)] += x * g * wet

def kick():
    n = int(.42 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (46 * t + 105 * .035 * (1 - np.exp(-t / .035)))) * env(n, .001, .13) + filt(rng.normal(size=n), 'high', 2500) * env(n, .0005, .004) * .25
def duff(f=92, d=.22):
    n = int(.7 * SR); t = np.arange(n) / SR
    b = sum(a * np.sin(2 * np.pi * f * m * t) for m, a in ((1, 1), (1.59, .45), (2.14, .3), (2.65, .16)))
    return b * env(n, .001, d) + filt(rng.normal(size=n), 'band', (700, 2600)) * env(n, .0008, .025) * .5
def clap():
    n = int(.3 * SR); x = np.zeros(n); s = filt(rng.normal(size=n), 'band', (900, 4200))
    for o in (0, .011, .023): k = int(o * SR); x[k:] += s[: n - k] * env(n - k, .0005, .012)
    return x + s * env(n, .02, .075) * .8
def shaker(d=.028):
    n = int(.12 * SR); return filt(rng.normal(size=n), 'high', 6500) * env(n, .006, d)
def saw(f, n, k=14): t = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * h * t) / h for h in range(1, k) if f * h < 9000)
def bass(f, d):
    n = int(d * SR); x = saw(f, n, 9) * .5 + np.sin(2 * np.pi * f * np.arange(n) / SR)
    e = np.minimum(1, np.arange(n) / (.006 * SR)) * np.minimum(1, (n - np.arange(n)) / (.03 * SR)); return np.tanh(filt(x, 'low', 520) * 1.3) * e
def pluck(f):
    n = int(.8 * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t) * np.exp(-t * (5 + 3.2 * h)) / h for h in range(1, 7)) * np.minimum(1, t / .002)
def pad(fs, d):
    n = int(d * SR); x = np.zeros(n)
    for f in fs:
        for c in (-.004, .0, .0045): x += saw(f * (1 + c), n, 8)
    e = np.minimum(1, np.arange(n) / (.25 * SR)) * np.minimum(1, (n - np.arange(n)) / (.35 * SR)); return filt(x, 'low', 1300) * e / len(fs)
def riser(d):
    n = int(d * SR); s = rng.normal(size=n); o = np.zeros(n); B = 2400; w = np.hanning(B * 2)
    for i in range(0, n - B * 2, B):
        p = i / n; o[i:i + B * 2] += filt(s[i:i + B * 2], 'band', (250 + 2500 * p, 900 + 8500 * p)) * w
    return o * (np.arange(n) / n) ** 2.2
def whoosh(d=.55):
    n = int(d * SR); s = rng.normal(size=n); o = np.zeros(n); B = 1000; w = np.hanning(B * 2)
    for i in range(0, n - B * 2, B):
        p = np.sin(np.pi * i / n); o[i:i + B * 2] += filt(s[i:i + B * 2], 'band', (250 + 900 * p, 900 + 5200 * p)) * w
    return o * np.sin(np.pi * np.arange(n) / n) ** 2
def impact():
    n = int(2.2 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (34 * t + 80 * .09 * (1 - np.exp(-t / .09)))) * env(n, .001, .55) + filt(rng.normal(size=n), 'low', 1800) * env(n, .001, .16) * .5

m = lambda k: 440 * 2 ** ((k - 69) / 12)
CH = [(38, (62, 65, 69)), (34, (58, 62, 65)), (41, (60, 65, 69)), (36, (60, 64, 67))]  # Dm Bb F C
ARP = [0, 2, 1, 2, 0, 2, 1, 3]
K, D1, D2, C, S = kick(), duff(), duff(140, .12), clap(), shaker()

for si, (b0, nb) in enumerate(SECT):
    t0 = b0 * BEAT
    if si: add(whoosh(), t0 - .33, .55, 0, .3)
    add(impact(), t0, .75 if si in (0, 2, BUKU) else .95, 0, .35)
    if si < AKHIR: add(riser(1.0), t0 + nb * BEAT - 1.0, .32, 0, .3)
    for b in range(nb):
        t = t0 + b * BEAT; bar = (b // 4) % 4; q = b % 4; last = b >= nb - 2 and si < AKHIR
        root, tri = CH[bar]
        full = si in (3, 4, UMRAH, 6); chapter = full and b < 3
        if q == 0:
            d = min(4, nb - b) * BEAT + .3; add(pad([m(k) for k in tri] + [m(root + 12)], d), t, .055 if full else .085, 0, .5)
        if si == 0:
            add(D1 if q in (0, 2) else D2, t, .55, -.2 if q % 2 else .2, .2); add(K, t, .5 if b >= 2 else .0)
        elif si == 1:
            if q in (0,): add(K, t, .85)
            if q == 2: add(C, t, .4, 0, .3)
            add(D2, t + .25, .22, .3, .2)
        elif si == 2:
            add(K, t, .8); add(C, t + (.25 if b > 5 else 0), .3, 0, .3)
        elif si == UMRAH and not chapter:  # kompang berlapis
            if q in (0, 2): add(K, t, .8)
            add(D1, t, .5 if q % 2 == 0 else .3, -.3, .2); add(D2, t + .25, .34, .35, .2); add(D2, t + .375, .2, .15, .2)
            if q == 3: add(D1, t + .25, .42, -.2, .2)
            if q == 2: add(C, t, .3, 0, .35)
        elif full:
            if not chapter:
                add(K, t, .95)
                if q in (1, 3): add(C, t, .5, 0, .25)
                add(D2, t + .375, .26, .35, .15)
                if q in (0, 2): add(D1, t + .25, .34, -.3, .15)
            else: add(D1, t, .6, 0, .3)
        elif si == BUKU:
            if q in (0, 2): add(K, t, .8)
            if q in (1, 3): add(C, t, .32, 0, .3)
            add(D2, t + .25, .24, .3, .2)
        else:
            if b < 12:
                if q in (0,): add(K, t, .85)
                if q == 2: add(C, t, .3, 0, .4)
                add(D2, t + .25, .2, .3, .3)
        if si not in (0,) and not (si == AKHIR and b >= 12) and not chapter:
            for k in range(4): add(S, t + k * .125, (.16 if k % 2 == 0 else .09) * (1 if full else .6), .4 if k % 2 else -.4)
        if last:
            for k in range(4): add(C, t + k * .125, .14 + .05 * (k + 4 * (b - nb + 2)) / 2, 0, .3)
        if si > 0 and not (si == AKHIR and b >= 12):
            f = m(root)
            if full and not chapter:
                for o, d in ((0, .2), (.25, .11), (.375, .11)): add(bass(f, d), t + o, .30)
            else: add(bass(f, .44), t, .24)
        if si >= 1 and not (si == AKHIR and b >= 14):
            sc = list(tri) + [tri[0] + 12]
            for k in range(2):
                add(pluck(m(sc[ARP[(b * 2 + k) % 8]] + (12 if si in (4, 5, 6, AKHIR) else 0))), t + k * .25, .17 if full else .2, (-.45, .45)[k], .55)
# penamat: kord akhir berdering
tf = 160 * BEAT + 14 * BEAT
for k in (50, 57, 62, 65, 69, 74): add(pluck(m(k)), tf, .3, (k % 5 - 2) / 5, .9)
add(impact(), tf, .6, 0, .5); add(pad([m(k) for k in (50, 57, 62, 65)], 3.0), tf, .1, 0, .6)

n = int(2.2 * SR); tt = np.arange(n) / SR
for ch, seed in ((L, 1), (R, 2)):
    ir = np.random.default_rng(seed).normal(size=n) * np.exp(-tt / .45); ir = filt(filt(ir, 'low', 6500), 'high', 250); ir /= np.sqrt((ir ** 2).sum())
    ch += fftconvolve(WET, ir)[: len(ch)] * .35
x = np.stack([L, R])[:, :N]; x = np.stack([filt(c, 'high', 28) for c in x])
x = np.tanh(x / np.percentile(np.abs(x), 99.7) * .85)
f = int(.6 * SR); x[:, -f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
x *= .84 / np.abs(x).max()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'audio'); os.makedirs(out, exist_ok=True)
with wave.open(os.path.join(out, 'music.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T * 32767).astype('<i2').tobytes())
print('music.wav', x.shape[1] / SR, 's, puncak', round(float(np.abs(x).max()), 3))
