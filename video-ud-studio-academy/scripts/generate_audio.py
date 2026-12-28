#!/usr/bin/env python3
"""
Penjana audio asli untuk video UD Studio Academy.
100% disintesis (tiada sampel luar), jadi bebas hak cipta. Hanya perlukan numpy.

Hasil: public/audio/bunyi.wav (48 kHz stereo, 16 s, 120 BPM, D major)
       public/audio/bunyi-suara.wav (sama, tambah suara latar dan muzik diturunkan semasa suara)
Jalankan: python3 scripts/generate_audio.py

Suara latar: letak klip WAV mono 48 kHz dalam public/audio/vo/ (lihat senarai VO di bawah).
"""
import os
import wave
import numpy as np

SR, DUR = 48000, 16.0
N = int(SR * DUR)
BEAT = 0.5
rng = np.random.default_rng(2027)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "audio", "bunyi.wav")

hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR


def filt(x, lo=None, hi=None, soft=0.35):
    """Penapis FFT licin (lo = high-pass, hi = low-pass)."""
    X, f = np.fft.rfft(x), np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1e-3)
    g = np.ones_like(f)
    if hi: g *= 1 / (1 + (f / hi) ** (2 / soft))
    if lo: g *= 1 / (1 + (lo / f) ** (2 / soft))
    return np.fft.irfft(X * g, len(x))


def add(buf, s, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0: s, i = s[-i:], 0
    s = s[: max(0, N - i)]
    a = (pan + 1) * np.pi / 4
    buf[0, i:i + len(s)] += s * g * np.cos(a)
    buf[1, i:i + len(s)] += s * g * np.sin(a)


def mallet(m, d=1.1):
    t, f = tt(d), hz(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 4.6)
    s += .32 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 8) + .12 * np.sin(2 * np.pi * 4.02 * f * t) * np.exp(-t * 18)
    return s * np.minimum(1, t / .003)


def pad(ms, d):
    t = tt(d); s = np.zeros_like(t)
    for m in ms:
        for c in (-.06, .0, .07):
            f = hz(m + c); ph = rng.random() * 6.28
            for h in range(1, 7): s += np.sin(2 * np.pi * f * h * t + ph * h) / h ** 1.7
    return s * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .35) / len(ms) / 3


def bass(m, d):
    t = tt(d); f = hz(m)
    return (np.sin(2 * np.pi * f * t) + .28 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / .008) * np.exp(-t * 2.2) * np.minimum(1, (d - t) / .03)


def kick():
    t = tt(.32); return np.sin(2 * np.pi * (46 * t + 5.2 * (1 - np.exp(-t * 32)))) * np.exp(-t * 13)


def noise(d, lo, hi): return filt(rng.standard_normal(int(d * SR)), lo, hi)
def clap(): t = tt(.2); return noise(.2, 900, 5200) * (np.exp(-t * 34) + .5 * np.exp(-np.abs(t - .012) * 300))
def shaker(): t = tt(.07); return noise(.07, 6500, 14000) * np.exp(-t * 70)


def whoosh(d=.75, peak=.5, lo=250, hi=3200):
    t = tt(d); x = rng.standard_normal(len(t)); low, high = filt(x, lo, hi * .35), filt(x, lo * 3, hi)
    u = t / d; e = np.where(u < peak, (u / peak) ** 2.6, np.exp(-(u - peak) * 7.5))
    m = np.clip(u / peak, 0, 1)
    return (low * (1 - m) + high * m) * e


def popfx(f0=420):
    t = tt(.16); return np.sin(2 * np.pi * (f0 * t + f0 * .9 * t * t / .16)) * np.exp(-t * 32) * np.minimum(1, t / .002)


def tick(f=2100): t = tt(.03); return np.sin(2 * np.pi * f * t) * np.exp(-t * 190)


def ding(m=86, d=1.7):
    t = tt(d); f = hz(m)
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for a, r, k in ((1, 1, 3.6), (.45, 2.01, 5.5), (.25, 3.0, 8), (.12, 5.2, 14))) * np.minimum(1, t / .002)


music, fx = np.zeros((2, N)), np.zeros((2, N))

# --- Muzik: D | Bm7 | G | A | D/F# | G | A | D ---
BARS = [(38, [62, 66, 69, 73]), (35, [62, 66, 69, 71]), (31, [59, 62, 66, 69]), (33, [61, 64, 69, 71]),
        (30, [62, 66, 69, 74]), (31, [59, 62, 67, 71]), (33, [61, 64, 69, 73]), (38, [62, 66, 69, 74])]
ARP = [0, 2, 1, 3, 2, 1, 3, 2]
gap = lambda t: any(c - .26 <= t < c - .01 for c in (5.0, 11.0))  # senyap sekejap sebelum potongan babak
for b, (root, ch) in enumerate(BARS):
    t0 = b * 2.0
    add(music, pad(ch, 2.25 if b < 7 else 2.0), t0, .30)
    for i in range(4):
        t = t0 + i * BEAT
        if b == 7 and i > 0: break
        if not gap(t): add(music, bass(root + (12 if i == 3 else 0), .46 if b < 7 else 1.9), t, .42)
    for i in range(8):
        t = t0 + i * BEAT / 2
        if b == 7 and i > 3: break
        if gap(t): continue
        n = ch[ARP[i]] + (12 if i % 4 == 3 else 0)
        add(music, mallet(n + 12), t, .20 if i % 2 else .27, -.35 if i % 2 else .35)
        if i % 4 == 0: add(music, mallet(ch[0]), t, .2)
for k in range(28):                                   # kick lembut, 0–14 s
    t = k * BEAT
    if not gap(t): add(music, kick(), t, .52 if t < 5 else .66)
for k in range(1, 28, 2):                             # clap & shaker masuk pada babak 2
    if 5 <= k * BEAT < 14: add(music, clap(), k * BEAT, .13)
for k in range(56):
    t = k * .25
    if 5 <= t < 14 and not gap(t): add(music, shaker(), t, .09 if k % 2 else .05, .4 if k % 2 else -.4)

# --- Kesan bunyi, dipadankan dengan frame animasi (frame / 30) ---
fr = lambda f: f / 30
add(fx, whoosh(.55, .35, 200, 2200), 0.0, .16)
for f, p in ((18, 440), (23, 520), (28, 620)): add(fx, popfx(p), fr(f), .26, -.4 if f == 18 else .4)
add(fx, whoosh(.4, .45, 500, 4000), fr(70), .10, .4)
add(fx, whoosh(.45, .45, 400, 3000), fr(97), .09, -.4)
for c in (5.0, 11.0): add(fx, whoosh(.95, .56, 180, 4200), c - .53, .42)
for i in range(11): add(fx, tick(1500 + i * 90), 5.12 + i * .074, .12, .1)
add(fx, ding(86), fr(150 + 27), .15)
for i, m in ((1, 81), (2, 83), (3, 88)):
    c = fr(150 + 45 * i); add(fx, whoosh(.36, .5, 500, 5000), c - .2, .13); add(fx, ding(m, 1.2), c + .14, .11)
add(fx, tick(1300), fr(150 + 90 + 15), .3); add(fx, popfx(700), fr(150 + 90 + 16), .22)
for i in range(3): add(fx, popfx(430 + i * 90), fr(330 + 13 + i * 5), .24, (i - 1) * .5)
add(fx, popfx(330), fr(330 + 31), .3, .4)
for i, m in enumerate((86, 90, 93, 98)): add(fx, ding(m, 2.4), fr(330 + 49) + i * .065, .14, (i - 1.5) * .3)
add(fx, whoosh(.7, .5, 2500, 9000), fr(330 + 70), .07)

# --- Gema ringkas & pelunakan akhir ---
t = tt(1.5)
def verb(x, wet):
    L = N + len(t); y = np.empty_like(x)
    for c in range(2):
        ir = filt(rng.standard_normal(len(t)), 300, 5200) * np.exp(-t * 4.2); ir /= np.sqrt((ir ** 2).sum())
        y[c] = np.fft.irfft(np.fft.rfft(x[c], L) * np.fft.rfft(ir, L), L)[:N]
    return x + wet * y
T = np.arange(N) / SR
fade = np.minimum(1, T / .01) * np.clip((DUR - T) / .9, 0, 1) ** 1.4
clean = lambda x: np.array([filt(c, 28, None) for c in x])
music, fx = verb(music, .20), verb(fx, .26) * 1.15


def save(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1).T * 32767).astype("<i2").tobytes())
    print("OK", path)


def soft(x, peak): return np.tanh(x * 1.15) / np.tanh(1.15) * peak


mix = clean(music + fx) * fade
ref = np.abs(mix).max()
save(OUT, soft(mix / ref, .74))

# --- Suara latar ---
# (fail, mula dalam video, [(dari, hingga) dalam klip]); setiap petikan disambung rapat dengan jeda 'GAP'.
VO_DIR = os.path.join(os.path.dirname(OUT), "vo")
VO = [
    ("1-hook.wav", .06, [(.04, 1.17), (1.27, 2.47), (2.72, 4.93)]),
    ("2-ciri.wav", 5.12, [(.04, 1.39)]),     # satu frasa bagi setiap kad (5.0, 6.5, 8.0, 9.5 s)
    ("2-ciri.wav", 6.56, [(1.64, 2.76)]),
    ("2-ciri.wav", 8.06, [(3.00, 4.12)]),
    ("2-ciri.wav", 9.56, [(4.44, 5.47)]),
    ("3-tutup.wav", 11.12, [(.07, 1.14), (1.24, 2.90), (3.13, 4.69)]),
]


def read(path):
    with wave.open(path) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (SR, 1, 2), path
        return np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768


def level(x):
    """Ratakan suara: buang dengung rendah, mampat 3:1, tambah sedikit kejelasan."""
    x = filt(x, 85, None); x = x + .35 * filt(x, 2600, 9000)
    k = int(.02 * SR); env = np.sqrt(np.convolve(x * x, np.ones(k) / k, "same")) + 1e-6
    thr = np.percentile(env, 95) * .45
    g = np.minimum(1, (env / thr) ** (1 / 3 - 1)); g = np.convolve(g, np.ones(k) / k, "same")
    x = x * g; loud = env * g
    return x / np.sqrt(np.mean(x[loud > loud.max() * .2] ** 2)) * .20   # RMS suara sebenar


voice, duck, used = np.zeros(N), np.zeros(N), 0
for name, t0, cuts in VO:
    path = os.path.join(VO_DIR, name)
    if not os.path.exists(path): print("Tiada:", path); continue
    src, at, used = level(read(path)), t0, used + 1
    for a, b in cuts:
        c = src[int(a * SR):int(b * SR)].copy(); e = np.linspace(0, 1, int(.012 * SR))
        c[:len(e)] *= e; c[-len(e):] *= e[::-1]
        i = int(at * SR); c = c[: N - i]; voice[i:i + len(c)] += c
        duck[max(0, i - int(.08 * SR)):i + len(c)] = 1; at += b - a
    print(f"{name}: {t0:.2f}-{at:.2f} s")
if used:
    k = int(.16 * SR); duck = np.convolve(duck, np.hanning(k) / np.hanning(k).sum(), "same")
    bed = clean(music * (1 - .62 * duck) + fx * (1 - .45 * duck)) * fade / ref * .74
    out = (bed + voice) * .74                                    # sasaran sekitar -14.5 LUFS
    a = np.abs(out); out = np.where(a > .6, np.sign(out) * (.6 + .25 * np.tanh((a - .6) / .25)), out)   # had lembut 0.85
    save(OUT.replace("bunyi.wav", "bunyi-suara.wav"), out)
