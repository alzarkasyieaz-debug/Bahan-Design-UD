#!/usr/bin/env python3
"""Muzik asal video Studio 2027: sinematik, 96 BPM (1 bar = 2.5 s), D minor ke D major, 30 s."""
import os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000; B = 0.625; DUR = 30.0; N = int(SR * DUR)
rng = np.random.default_rng(2027)
L = np.zeros(N + SR * 5); R = np.zeros_like(L); WL = np.zeros_like(L); WR = np.zeros_like(L)
m = lambda k: 440 * 2 ** ((k - 69) / 12)
def filt(x, kind, fc, o=2): return sosfilt(butter(o, fc, kind, fs=SR, output='sos'), x)
def T(d): return np.arange(int(d * SR)) / SR
def add(x, t, g, pan=0., wet=.4):
    i = int(t * SR); x = x[:len(L) - i]; l, r = np.sqrt((1 - pan) / 2) * 1.414, np.sqrt((1 + pan) / 2) * 1.414
    L[i:i + len(x)] += x * g * l; R[i:i + len(x)] += x * g * r; WL[i:i + len(x)] += x * g * wet * l; WR[i:i + len(x)] += x * g * wet * r
def piano(k, d=3.0):
    t = T(d); f = m(k)
    x = sum(np.sin(2 * np.pi * f * h * np.sqrt(1 + .0004 * h * h) * t + h) * np.exp(-t * (1.1 + .75 * h)) / h ** 1.45 for h in range(1, 9) if f * h < 11000)
    return x * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .1)
def tali(k, d, a=.5, terang=1500):
    """Gesekan: beberapa gigi gergaji sedikit sumbang, serang perlahan"""
    t = T(d); x = np.zeros_like(t); f = m(k)
    for c in (-.006, -.002, .003, .0065):
        ph = rng.random() * 6.28; vib = 1 + .0022 * np.sin(2 * np.pi * (4.8 + c * 50) * t + ph) * np.minimum(1, t / .8)
        p = 2 * np.pi * f * (1 + c) * np.cumsum(vib) / SR + ph
        x += sum(np.sin(h * p) / h for h in range(1, 16) if f * h < 8000)
    e = np.minimum(1, t / a) ** 1.4 * np.minimum(1, (d - t) / min(.9, d * .4)); return filt(x, 'low', terang) * e / 4
def pendek(k): t = T(.42); return tali(k, .42, .012, 2600) * np.exp(-t * 7.5)
def sub(k, d): t = T(d); return np.sin(2 * np.pi * m(k) * t) * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .3)
def dentum(f0=38, d=2.6, tik=.35):
    t = T(d); return np.sin(2 * np.pi * (f0 * t + 60 * .07 * (1 - np.exp(-t / .07)))) * np.exp(-t / .62) + filt(rng.normal(size=t.size), 'low', 900) * np.exp(-t / .12) * tik
def kompang(f=96, d=.8):
    t = T(d); x = sum(a * np.sin(2 * np.pi * f * h * t) for h, a in ((1, 1), (1.59, .4), (2.14, .25), (2.65, .14)))
    return x * np.exp(-t / .19) * np.minimum(1, t / .001) + filt(rng.normal(size=t.size), 'band', (600, 2400)) * np.exp(-t / .03) * .35
def naik(d, lo=250, hi=7000):
    t = T(d); s = rng.normal(size=t.size); o = np.zeros_like(s); n = 2400; w = np.hanning(n * 2)
    for i in range(0, s.size - n * 2, n):
        p = i / s.size; o[i:i + n * 2] += filt(s[i:i + n * 2], 'band', (lo + (hi * .3 - lo) * p, lo * 3 + (hi - lo * 3) * p)) * w
    return o * (t / d) ** 2.4
def gemerlap(t0, t1, n, k0, k1, g):
    for i in range(n):
        p = i / (n - 1); k = [62, 65, 69, 72, 74, 77, 81, 84, 86, 89, 93][int((k0 + (k1 - k0) * p) * 10)] + 12
        t = T(1.1); add(np.sin(2 * np.pi * m(k) * t) * np.exp(-t * 6) * np.minimum(1, t / .002), t0 + (t1 - t0) * p ** .85, g * (.35 + .65 * p), .7 * np.sin(i * 1.7), .9)
def simbal(d=3.5):
    t = T(d); return filt(rng.normal(size=t.size), 'high', 5200) * np.exp(-t / .9) * np.minimum(1, t / .004)

bar = lambda b: b * 4 * B
# bar: (bass, kord)
K = [(38, (50, 57, 65)), (38, (50, 57, 64)), (34, (53, 58, 62)), (41, (53, 57, 60)), (43, (55, 58, 62)), (33, (52, 57, 61)), (38, (50, 57, 65)), (36, (52, 55, 60)), (34, (53, 58, 62, 65)), (36, (55, 60, 64, 67)), (38, (54, 57, 62, 66)), (38, (54, 57, 62, 69))]
for b, (bs, ch) in enumerate(K):
    t = bar(b); kuat = [.5, .5, .62, .7, .8, .9, .55, .75, 1.35, 1.4, 1.35, .9][b]; d = 4 * B + (.5 if b < 10 else .9)
    for i, k in enumerate(ch): add(tali(k, d, .55 if b < 8 else .16, 900 + 220 * b), t, .052 * kuat, (-.5, .1, .5, -.1)[i], .55)
    add(sub(bs, 4 * B + .1), t, .15 * min(kuat, 1.15), 0, 0)
    if b >= 8: add(tali(bs, d, .12, 700) + tali(bs + 12, d, .12, 900), t, .075, 0, .3)
# piano: motif niat
for tt, k, g in [(.5, 74, .30), (.5 + 2 * B, 69, .22), (2.5, 77, .26), (2.5 + 2 * B, 76, .22), (5, 74, .32), (5 + B, 70, .2), (5 + 2 * B, 77, .28), (7.5, 81, .3), (7.5 + B, 77, .2), (7.5 + 2 * B, 72, .24),
                 (10, 79, .32), (10 + B, 74, .22), (10 + 2 * B, 82, .3), (12.5, 81, .32), (12.5 + B, 76, .22), (12.5 + 2 * B, 73, .28), (15, 74, .34), (15 + 2 * B, 69, .2), (17.5, 72, .26), (17.5 + 2 * B, 76, .24)]:
    add(piano(k), tt, g * .55, .15, .7); add(piano(k - 12), tt + .012, g * .3, -.15, .6)
# denyut gesekan bermula bar 2, senyap pada bar 6 (percikan muncul), penuh dari bar 8
for b in range(2, 11):
    if b == 6: continue
    ch = K[b][1]; pola = (0, 1, 2, 1, 0, 1, 2, 1); g = {2: .05, 3: .065, 4: .08, 5: .1, 7: .06}.get(b, .13)
    if b == 10: g = .1
    for i in range(8):
        k = ch[pola[i] % len(ch)] + 12; tt = bar(b) + i * B / 2; add(pendek(k), tt, g * (1.25 if i % 4 == 0 else .85) * (.6 + .4 * i / 7 if b == 7 else 1), .45 * (-1) ** i, .4)
        if b >= 8: add(pendek(k + 12), tt, g * .6, -.45 * (-1) ** i, .5)
# degup jantung dan kompang
add(dentum(36), .45, .42)
for b in range(2, 6): add(dentum(40, 1.6, .15), bar(b), .34); add(dentum(40, 1.2, .1), bar(b) + 2.5 * B, .18)
for b in (4, 5):
    for o, g in ((1, .16), (2, .2), (3, .16), (3.5, .12)): add(kompang(110 if o % 2 else 92), bar(b) + o * B, g, .25 if o % 2 else -.25, .5)
for i in range(6): add(kompang(100 + 6 * i), 15 - (6 - i) * B / 4, .08 + .035 * i, 0, .5)
add(dentum(34, 3.2, .5), 15, .62)
for i in range(8): add(dentum(42, .9, .1), 17.5 + i * B / 2, .08 + .028 * i, 0, .3)
for b in (8, 9):
    for o, g in ((0, .62), (1.5, .3), (2, .5), (3.5, .32)): add(dentum(40, 1.4, .3), bar(b) + o * B, g, 0, .25)
    for o, g in ((.5, .16), (1, .24), (1.5, .14), (2.5, .16), (3, .26), (3.25, .13), (3.5, .2), (3.75, .15)): add(kompang(118 if (o * 2) % 2 else 94), bar(b) + o * B, g, .35 if (o * 2) % 2 else -.35, .5)
# percikan 15.8 s -> letupan 20 s -> penutup 25 s
add(naik(4.4), 15.6, .30, 0, .5); gemerlap(15.8, 19.9, 34, 0, .95, .035)
add(naik(1.0, 400, 9000), 14.0, .16, 0, .4); add(naik(1.4, 400, 9000), 23.6, .2, 0, .5)
add(dentum(32, 3.6, .6), 20, .95, 0, .4); add(simbal(), 20, .13, .1, .5); add(dentum(33, 4, .5), 25, .85, 0, .5); add(simbal(4), 25, .11, -.1, .6)
# melodi tinggi: naik ke D major
for tt, k, d in [(20, 77, 1.25), (21.25, 79, .7), (21.875, 81, .75), (22.5, 79, 1.25), (23.75, 81, .7), (24.375, 84, .75), (25, 86, 4.6)]:
    add(tali(k, d + .35, .09, 3600), tt, .085, -.15, .6); add(tali(k - 12, d + .35, .09, 3000), tt, .07, .2, .6)
for i, k in enumerate((62, 66, 69, 74, 78, 81, 86)): add(piano(k, 4.5), 25 + i * .045, .17, (i - 3) / 5, .8)
for i, k in enumerate((74, 78, 81, 86, 90)): add(piano(k, 2.6), 27.5 + i * B / 2, .12, (-.4, .4)[i % 2], .9)

n = int(3.2 * SR); tt = np.arange(n) / SR; out = []
for dry, w, seed in ((L, WL, 5), (R, WR, 6)):
    ir = np.random.default_rng(seed).normal(size=n) * np.exp(-tt / .62); ir[:int(.018 * SR)] = 0; ir = filt(filt(ir, 'low', 5200), 'high', 260); ir /= np.sqrt((ir ** 2).sum())
    out.append(dry + fftconvolve(w, ir)[:len(dry)] * .55)
x = np.stack([filt(c, 'high', 26)[:N] for c in out]); x = np.tanh(x / np.percentile(np.abs(x), 99.8) * .95)
f = int(1.3 * SR); x[:, -f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2; x *= .84 / np.abs(x).max()
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'audio', 'studio.wav')
with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T * 32767).astype('<i2').tobytes())
print('studio.wav', N / SR, 's')
