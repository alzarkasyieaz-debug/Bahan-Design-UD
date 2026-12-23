"""Muzik asal (koir vokal tanpa kata + rebana) dan kesan bunyi, 60.0 s, 48 kHz stereo.
python suara/muzik.py acara.json folder_stem
96 BPM: 1 bar = 2.5 s, 24 bar. Koir: FluidSynth + FluidR3 GM (lesen MIT). Rebana dan kesan bunyi disintesis di sini.
Tiada azan, bacaan al-Quran atau tiruannya digunakan sebagai muzik."""
import json
import math
import os
import subprocess
import sys
import tempfile
import warnings
import numpy as np
import mido
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR, DUR, BEAT = 48000, 60.0, 0.625
N, NB = int(SR * DUR), 24
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
rng = np.random.default_rng(622)
KEY = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def m(s):
    return 12 * (int(s[-1]) + 1) + KEY[s[0]] + (1 if '#' in s else -1 if 'b' in s else 0)


def T(b, q=0.0):
    return b * 4 * BEAT + q * BEAT


# ------------------------------------------------------------------ penapis dan ukuran
def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, min(hi, SR * .49)], 'band', fs=SR, output='sos'), x, axis=0)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)


def shelf(x, f=4200, db=4.0):
    return x + (10 ** (db / 20) - 1) * hp(x, f, 1)


def kweight(x):
    a = sosfilt(np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585]]), x, axis=0)
    return sosfilt(np.array([[1, -2, 1, 1, -1.99004745483398, .99007225036621]]), a, axis=0)


def lufs(x):
    y = kweight(x)
    b, h = int(.4 * SR), int(.1 * SR)
    p = np.array([np.mean(y[i:i + b] ** 2, 0).sum() for i in range(0, len(y) - b + 1, h)])
    L = -.691 + 10 * np.log10(np.maximum(p, 1e-12))
    g = p[L > -70]
    if not len(g):
        return -99.0
    r = -.691 + 10 * np.log10(g.mean()) - 10
    return -.691 + 10 * np.log10(p[(L > -70) & (L > r)].mean())


def tpeak(x):
    return 20 * math.log10(max(1e-9, np.abs(resample_poly(x, 4, 1, axis=0)).max()))


def limit(x, ceil_db=-1.6):
    c = 10 ** (ceil_db / 20)
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[:len(x) * 4].reshape(-1, 4).max(1)
    need = np.minimum(1, c / np.maximum(pk, 1e-9))
    w = int(.004 * SR)
    g = uniform_filter1d(minimum_filter1d(need, 2 * w + 1), w)
    rel = math.exp(-1 / (.09 * SR))
    out, s = np.empty_like(g), 1.0
    for i, v in enumerate(g):                                # lepas perlahan supaya tidak mengepam
        r = 1 - (1 - s) * rel
        s = v if v < s else min(r, v)
        out[i] = s
    return x * out[:, None]


def gema(x, rt, tinggi, basah, pra=.02, benih=1):
    """Gema ruang besar: hingar menyusut dengan frekuensi tinggi hilang lebih cepat."""
    q = np.arange(int(SR * rt * 1.15)) / SR
    r = np.random.default_rng(benih)
    out = np.zeros_like(x)
    for c in (0, 1):
        a = r.normal(size=len(q))
        ir = lp(a, tinggi) * np.exp(-6.9 * q / rt) * .6 + lp(a, tinggi * .45) * np.exp(-6.9 * q / (rt * 1.1)) * .7
        ir *= np.clip((q - pra) / .012, 0, 1)
        ir /= math.sqrt(np.sum(ir ** 2))
        out[:, c] = fftconvolve(hp(x[:, c], 150), ir)[:len(x)]
    return x * (1 - .35 * basah) + out * basah


def place(mix, x, t, g, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= N:
        return
    x = x[:N - i]
    a = (pan + 1) * math.pi / 4
    mix[i:i + len(x), 0] += g * math.cos(a) * 1.41 * x
    mix[i:i + len(x), 1] += g * math.sin(a) * 1.41 * x


# ------------------------------------------------------------------ koir (MIDI -> stem)
def render(tracks, gain=.6, human=.008):
    mf = mido.MidiFile(ticks_per_beat=960)
    tk = lambda t: max(0, int(round(t / BEAT * 960)))
    for ch, (prog, notes, cc, pan, cents) in tracks.items():
        C = lambda n, v: mido.Message('control_change', channel=ch, control=n, value=int(v))
        ev = [(0, 0, mido.Message('program_change', channel=ch, program=prog)), (0, 0, C(10, pan)), (0, 0, C(91, 40)),
              (0, 0, mido.Message('pitchwheel', channel=ch, pitch=int(cents / 200 * 8192)))]
        ev += [(tk(t), 1, C(11, max(0, min(127, v)))) for t, v in cc]
        for t, d, p, v in notes:
            j = rng.normal(0, human)
            ev.append((tk(t + j), 3, mido.Message('note_on', channel=ch, note=p, velocity=int(max(1, min(127, v + rng.normal(0, 2)))))))
            ev.append((tk(t + j + d), 2, mido.Message('note_off', channel=ch, note=p)))
        ev.sort(key=lambda e: (e[0], e[1]))
        tr = mido.MidiTrack([mido.MetaMessage('set_tempo', tempo=int(BEAT * 1e6))])
        last = 0
        for a, _, msg in ev:
            tr.append(msg.copy(time=a - last))
            last = a
        mf.tracks.append(tr)
    with tempfile.TemporaryDirectory() as td:
        mf.save(f'{td}/a.mid')
        subprocess.run(['fluidsynth', '-ni', '-q', '-g', str(gain), '-r', str(SR), '-o', 'synth.reverb.active=0', '-o', 'synth.chorus.active=0',
                        '-O', 'float', '-T', 'wav', '-F', f'{td}/a.wav', SF2, f'{td}/a.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        warnings.simplefilter('ignore')
        _, x = wavfile.read(f'{td}/a.wav')
    x = x.astype(np.float64)
    return np.vstack([x, np.zeros((max(0, N - len(x)), 2))])[:N]


# (bar, ketukan mula, panjang, kord). D minor pada zaman awal; bertukar cerah (D major) ketika kubah menjadi hijau.
SEQ = [(b, q, n, c.split()) for b, q, n, c in (
    (0, 0, 4, 'D2 A2 D3 A3'), (1, 0, 4, 'D2 A2 D3 A3 E4'), (2, 0, 4, 'D2 A2 D3 F3 A3 D4'),
    (3, 0, 4, 'D2 A2 D3 F3 A3 D4'), (4, 0, 4, 'Bb1 F2 D3 F3 Bb3 D4'), (5, 0, 4, 'C2 G2 E3 G3 C4 E4'),
    (6, 0, 4, 'F2 C3 F3 A3 C4 F4'), (7, 0, 2, 'G2 D3 G3 Bb3 D4'), (7, 2, 2, 'A2 E3 A3 C#4 E4'),
    (8, 0, 4, 'D2 A2 D3 F3 A3 D4 F4'), (9, 0, 4, 'Bb1 F2 Bb2 F3 Bb3 D4 F4'), (10, 0, 2, 'C2 G2 E3 G3 C4 E4'), (10, 2, 2, 'A1 E2 A2 E3 A3 C#4 E4'),
    (11, 0, 4, 'D2 A2 D3 F3 A3 D4'), (12, 0, 2, 'G2 D3 G3 Bb3 D4 G4'), (12, 2, 2, 'A2 E3 A3 C#4 E4 A4'),
    (13, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4 A4'),
    (14, 0, 4, 'B1 F#2 B2 F#3 B3 D4 F#4'), (15, 0, 2, 'G2 D3 G3 B3 D4 G4'), (15, 2, 2, 'A2 E3 A3 C#4 E4'),
    (16, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4'), (17, 0, 4, 'C#2 A2 E3 A3 C#4 E4 A4'), (18, 0, 4, 'B1 F#2 B2 F#3 B3 D4 F#4'), (19, 0, 2, 'G2 D3 G3 B3 D4 G4'), (19, 2, 2, 'A2 E3 A3 C#4 E4 A4'),
    (20, 0, 2, 'G2 D3 B3 D4 A4'), (20, 2, 1.7, 'A2 E3 A3 D4 E4 A4'),
    (21, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4 A4 D5'), (22, 0, 2, 'G2 D3 G3 B3 D4'), (22, 2, 2, 'A2 D3 E3 A3 D4'), (23, 0, 4, 'D2 A2 D3 F#3 A3 D4'))]
LAGU = [(b, q, n, x) for b, q, n, x in (
    (0, 2, 2, 'A3'), (1, 0, 1.5, 'D4'), (1, 1.5, .5, 'E4'), (1, 2, 2, 'F4'), (2, 0, 1, 'E4'), (2, 1, 1, 'D4'), (2, 2, .5, 'C4'), (2, 2.5, 1.5, 'D4'),
    (3, 0, 2, 'D4'), (3, 2, 1, 'F4'), (3, 3, 1, 'G4'), (4, 0, 1.5, 'F4'), (4, 1.5, .5, 'E4'), (4, 2, 2, 'D4'), (5, 0, 1, 'C4'), (5, 1, 1, 'D4'), (5, 2, 2, 'E4'),
    (6, 0, 1.5, 'F4'), (6, 1.5, .5, 'G4'), (6, 2, 2, 'A4'), (7, 0, 1, 'Bb4'), (7, 1, .5, 'A4'), (7, 1.5, .5, 'G4'), (7, 2, 2, 'A4'),
    (8, 0, 1.5, 'A4'), (8, 1.5, .5, 'G4'), (8, 2, 1, 'F4'), (8, 3, 1, 'G4'), (9, 0, 1, 'F4'), (9, 1, 1, 'D4'), (9, 2, 2, 'F4'),
    (10, 0, 1, 'G4'), (10, 1, 1, 'E4'), (10, 2, .5, 'C#4'), (10, 2.5, .5, 'D4'), (10, 3, 1, 'E4'), (11, 0, 2, 'D4'), (11, 2, 2, 'A4'),
    (12, 0, 1, 'Bb4'), (12, 1, .5, 'A4'), (12, 1.5, .5, 'G4'), (12, 2, 1, 'A4'), (12, 3, 1, 'C#5'), (13, 0, 3, 'D5'), (13, 3, 1, 'A4'),
    (14, 0, 1.5, 'F#4'), (14, 1.5, .5, 'G4'), (14, 2, 1, 'F#4'), (14, 3, 1, 'D4'), (15, 0, 1, 'D4'), (15, 1, 1, 'G4'), (15, 2, .5, 'F#4'), (15, 2.5, 1.5, 'E4'),
    (16, 0, 1, 'D4'), (16, 1, 1, 'F#4'), (16, 2, 2, 'A4'), (17, 0, 1.5, 'A4'), (17, 1.5, .5, 'B4'), (17, 2, 1, 'C#5'), (17, 3, 1, 'A4'),
    (18, 0, 1.5, 'B4'), (18, 1.5, .5, 'A4'), (18, 2, 2, 'F#4'), (19, 0, 1, 'G4'), (19, 1, 1, 'B4'), (19, 2, .5, 'A4'), (19, 2.5, .5, 'B4'), (19, 3, 1, 'C#5'),
    (20, 0, 2, 'B4'), (20, 2, 1, 'A4'), (20, 3, .8, 'C#5'), (21, 0, 2.5, 'D5'), (21, 2.5, .5, 'C#5'), (21, 3, 1, 'D5'),
    (22, 0, 1.5, 'B4'), (22, 1.5, .5, 'A4'), (22, 2, 1, 'G4'), (22, 3, 1, 'E4'), (23, 0, 3.6, 'F#4'))]


def koir():
    dyn = [42, 46, 50, 54, 56, 58, 62, 66, 74, 74, 78, 66, 78, 98, 76, 80, 88, 90, 94, 100, 72, 112, 62, 58]
    cc = []
    for b, q, n, _ in SEQ:                                   # setiap kord bernafas: mengembang lalu surut sedikit
        for u in np.linspace(0, 1, 9):
            naik = .80 + .20 * math.sin(math.pi * min(1, u * 1.15) * .62) / math.sin(math.pi * .62) if b not in (13, 21) else .92 + .08 * u
            cc.append((T(b, q) + u * n * BEAT * .985, 112 * naik))
    kord = lambda lo, hi, k=1.0, bars=range(NB): [(T(b, q), n * BEAT * 1.03, m(x), dyn[b] * k) for b, q, n, c in SEQ if b in bars for x in c if m(lo) <= m(x) <= m(hi)]
    vokal = {0: (52, kord('D3', 'A4', .92, range(2, NB)), cc, 38, -5), 1: (53, kord('D3', 'A4', 1.0), cc, 92, 6), 2: (91, kord('C2', 'A4', .8), cc, 64, 0),
             3: (52, kord('A1', 'E3', 1.0, range(3, NB)), cc, 58, 4),
             4: (52, [(t, d, p + 12, v * .72) for t, d, p, v in kord('A3', 'F#4', 1.0, (12, 13, 16, 17, 18, 19, 20, 21))], cc, 84, 8),
             5: (53, [(t, d, p + 12, v * .6) for t, d, p, v in kord('A3', 'D4', 1.0, (13, 21, 22, 23))], cc, 46, -8)}
    nota = [(T(b, q), n * BEAT * .98, m(x), dyn[b]) for b, q, n, x in LAGU]
    hias = []                                                # nota hiasan pendek sebelum beberapa nota panjang
    for b, q, n, x in LAGU:
        if n >= 2 and b in (1, 4, 6, 9, 11, 13, 16, 18, 21):
            hias.append((T(b, q) - .10, .11, m(x) + (2 if b not in (6, 9) else 1), dyn[b] * .72))
    pilih = lambda v, bars: [e for e in v if int((e[0] + .11) / 2.5 + 1e-6) in bars]
    lcc = []
    for t, d, p, v in nota:
        lcc += [(t, 92), (t + d * .45, 118), (t + d * .92, 100)]
    lead = {0: (53, nota + hias, lcc, 60, 3), 1: (52, pilih(nota + hias, range(6, 22)), lcc, 70, -4),
            2: (52, [(t, d, p - 12, v * .9) for t, d, p, v in pilih(nota, (*range(8, 11), *range(14, 20), 21))], lcc, 50, 6),
            3: (52, [(t, d, p + 12, v * .55) for t, d, p, v in pilih(nota, (13, 21)) if p <= 74], lcc, 78, -7)}
    return dict(vokal=gema(lp(render(vokal), 9000), 3.4, 4200, .62, .030, 11), lagu=gema(lp(render(lead), 9500), 3.0, 4800, .52, .025, 12))


# ------------------------------------------------------------------ rebana (sintesis membran)
def rebana(kind, v):
    q = np.random.default_rng(sum(map(ord, kind)) * 100 + v)
    n = int(SR * (.9 if kind == 'dram' else .55))
    t = np.arange(n) / SR
    e = lambda d: np.exp(-t / d)
    ns, k = q.normal(size=n), q.uniform(.97, 1.03)
    if kind == 'dum':
        f = 92 * k * (1 + .42 * np.exp(-t / .016))
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) * e(.17) + .42 * np.sin(1.594 * ph + .4) * e(.10) + .22 * np.sin(2.136 * ph + 1) * e(.07) + .13 * np.sin(2.653 * ph) * e(.05) + .42 * bp(ns, 260, 1300) * e(.013)
    elif kind == 'tak':
        x = sum(a * np.sin(2 * np.pi * f * k * t + p) * e(d) for f, a, d, p in ((318, .55, .055, 0), (507, .42, .042, 1), (679, .30, .032, 2), (930, .20, .024, .5))) + 1.0 * bp(ns, 1300, 5200) * e(.011)
    elif kind == 'ka':
        x = sum(a * np.sin(2 * np.pi * f * k * t + p) * e(d) for f, a, d, p in ((352, .4, .03, 0), (561, .3, .024, 1), (1010, .2, .015, 2))) + .8 * bp(ns, 1900, 6500) * e(.007)
    elif kind == 'gelang':                                   # gelang logam kecil pada bingkai
        x = bp(ns, 5200, 11000) * (e(.045) + .35 * e(.13)) * (1 + .5 * np.sin(2 * np.pi * 37 * k * t))
    else:                                                    # dram bingkai besar
        f = 52 * k * (1 + .55 * np.exp(-t / .028))
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) * e(.30) + .50 * np.sin(1.594 * ph) * e(.17) + .30 * np.sin(2.136 * ph + .7) * e(.11) + .36 * bp(ns, 120, 700) * e(.03)
    x[-600:] *= np.linspace(1, 0, 600)
    return x


POLA = {
    'r': [(0, 'dum', .8), (2, 'tak', .5)],
    'a': [(0, 'dum', 1), (.5, 'tak', .55), (1.5, 'tak', .6), (2, 'dum', .8), (3, 'tak', .7)],
    'b': [(0, 'dum', 1), (.5, 'tak', .7), (.75, 'ka', .3), (1.5, 'tak', .75), (2, 'dum', .9), (2.5, 'ka', .35), (3, 'tak', .85), (3.5, 'ka', .4)],
    'c': [(0, 'dum', 1), (.25, 'ka', .28), (.5, 'tak', .8), (.75, 'ka', .36), (1, 'ka', .30), (1.5, 'tak', .85), (1.75, 'ka', .38), (2, 'dum', .95), (2.25, 'ka', .28), (2.5, 'ka', .42), (2.75, 'ka', .32), (3, 'tak', .95), (3.25, 'ka', .34),
          (3.5, 'tak', .5), (3.75, 'ka', .42)]}
BAR = {3: 'r', 4: 'r', 5: 'r', 6: 'a', 7: 'a', 8: 'b', 9: 'b', 10: 'b', 11: 'r', 12: 'r', 14: 'a', 15: 'b', 16: 'b', 17: 'c', 18: 'c', 19: 'c', 21: 'c'}
DRAM = [(T(8), 1.0), (T(9), .5), (T(10), .55), (T(13), .55), (T(14), .5), (T(16), 1.05), (T(17), .6), (T(18), .65), (T(18, 2), .4), (T(19), .7), (T(19, 2), .5), (T(21), 1.25), (T(21, 2), .6), (T(22), .45)]


def gendang():
    bank = {k: [rebana(k, v) for v in range(5)] for k in ('dum', 'tak', 'ka', 'gelang', 'dram')}
    mix, dram = np.zeros((N, 2)), np.zeros((N, 2))
    pemain = ((-.50, .006, .9), (.12, -.003, 1.0), (.55, .009, .85))
    acara = []
    for b, p in BAR.items():
        for q, k, a in POLA[p]:
            if b == 10 and q >= 2.5 or b == 19 and q >= 2:
                continue
            acara.append((T(b, q), k, a))
    for b, q0, n in ((10, 2.5, 6), (19, 2, 8), (20, 3.0, 3.2)):   # isian menuju bahagian baharu
        for i in range(int(n)):
            u = i / n
            acara.append((T(b, q0 + i * .25), 'tak' if i % 2 == 0 else 'ka', .30 + .62 * u))
    for i in range(24):                                      # getaran gelang halus ketika kubah menjadi hijau dan payung terbuka
        acara.append((32.55 + i * .078, 'gelang', .10 + .42 * math.sin(math.pi * i / 23)))
        acara.append((51.0 + i * .062, 'gelang', .06 + .42 * (i / 23) ** 1.6))
    for t, k, a in acara:
        for pan, dt, g in pemain if k != 'gelang' else pemain[::2]:
            x = bank[k][int(rng.integers(5))]
            place(mix, x, max(0, t + dt + rng.normal(0, .0035)), a * g * rng.uniform(.88, 1.1) * {'dum': .55, 'tak': .34, 'ka': .30, 'gelang': .10}[k], pan)
        if k in ('dum', 'tak') and a > .6:
            place(mix, bank['gelang'][int(rng.integers(5))], t, .055 * a, .3)
    for t, a in DRAM:
        place(dram, bank['dram'][int(rng.integers(5))], t, .8 * a, 0)
    return dict(rebana=gema(mix, 1.5, 5200, .30, .012, 13), dram=gema(dram, 1.8, 2200, .26, .015, 14))


# ------------------------------------------------------------------ kesan bunyi
def hit(kind, v):
    q = np.random.default_rng(sum(ord(c) * (i + 7) for i, c in enumerate(kind)) * 100 + v)
    n = int(SR * .4)
    t = np.arange(n) / SR
    ns, k = q.normal(size=n), q.uniform(.88, 1.14)
    e = lambda d: np.exp(-t / d)
    s = lambda f, d, p=0: np.sin(2 * np.pi * f * k * t + p) * e(d)
    if kind == 'batu':
        x = .85 * np.sin(2 * np.pi * (92 * k * t + 5 * (1 - e(.03)))) * e(.085) + 1.0 * bp(ns, 220, 1500) * e(.035) + .35 * bp(ns, 1500, 4000) * e(.010)
    elif kind == 'lumpur':                                   # bata lumpur kering: pejal, sedikit pasir
        x = .7 * np.sin(2 * np.pi * (128 * k * t + 3 * (1 - e(.02)))) * e(.045) + 1.0 * bp(ns, 300, 1700) * e(.022) + .30 * bp(ns, 2200, 6000) * (e(.03) - e(.004))
    elif kind == 'balak':
        x = .8 * s(148, .09) + .5 * s(296, .055, 1) + .3 * s(471, .035, 2) + .8 * bp(ns, 300, 1800) * e(.014)
    elif kind == 'kayu':
        x = .5 * s(392, .04) + .34 * s(815, .026) + .16 * s(1370, .015) + .5 * bp(ns, 600, 3200) * e(.007)
    elif kind == 'pelepah':
        x = bp(ns, 1500, 6800) * (1 - e(.012)) * e(.055) * (1 + .7 * np.sin(2 * np.pi * 58 * k * t + q.uniform(0, 6)))
    elif kind == 'plumbum':
        x = .5 * s(410, .055) + .36 * s(905, .04, 1) + .22 * s(1560, .028, 2) + .10 * s(2480, .02) + .6 * bp(ns, 500, 3500) * e(.009)
    elif kind == 'besi':
        x = .5 * s(1240, .12) + .34 * s(2710, .07, 1) + .2 * s(4390, .045, 2) + .5 * bp(ns, 2000, 7000) * e(.004)
    else:
        x = .9 * bp(ns, 2600, 8000) * e(.007)
    x[-400:] *= np.linspace(1, 0, 400)
    return x


KIND = dict(bata='batu', kotak='kayu', balak='balak', batang='balak', rasuk='balak', kasau='kayu', tikar='pelepah', lepalumpur='pelepah', bilik='lumpur', tiang='batu', gerbang='batu', papak='batu', gerigi='batu', menara707='batu',
            tapakkayu='balak', lapansegi='balak', rusuk='kayu', gelang='kayu', plumbum='plumbum', mahkotakayu='plumbum', batakubah='lumpur', menara='batu', kubahhijau='batu', mahkotahijau='plumbum', relief='batu', dinding='batu',
            arkedselatan='batu', hujung='batu', kubahkecil='plumbum', kornis='batu', kubahperak='plumbum', panel='batu', bumbung='batu', kepala='batu', tiang4='batu', fasad='batu', lantai='batu', rangka27='plumbum', kubah27='plumbum', pintu='kayu', kiosk='batu')
LEV = dict(batu=.42, lumpur=.36, balak=.40, kayu=.30, pelepah=.26, plumbum=.26, besi=.10)


def bunyi(ev):
    bina, amb, fx = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))
    bank = {k: [hit(k, v) for v in range(8)] for k in LEV}
    L = []
    for t, n, act, az, dist, z in ev:
        if act == 'pasang' and n in KIND:
            k = KIND[n]
            if n == 'bata' and 2.3 < t < 19.5:
                k = 'lumpur'
            L.append((t, k, az, dist))
    times = {k: np.sort([e[0] for e in L if e[1] == k]) for k in LEV}
    for t, k, az, dist in L:
        i, j = np.searchsorted(times[k], (t - .08, t + .08))
        g = LEV[k] / (1 + (dist / 40) ** 1.15) / ((j - i) ** .62) * (1 if abs(az) < 55 else .5)
        place(bina, bank[k][int(rng.integers(8))], t, g * rng.uniform(.75, 1.15), max(-.85, min(.85, az / 42)))
    for b in (17, 18):                                       # tukul besi jauh di tapak moden
        for q, a in ((.5, .7), (1.5, 1), (2.75, .6), (3.5, .9)):
            place(bina, bank['besi'][(b * 3 + int(q * 4)) % 8], T(b, q), LEV['besi'] * a * .5, .55 if int(q) % 2 else -.5)
    # payung: desir kain mengikut arah dan jarak setiap satu
    kain = []
    for v in range(6):
        n = int(SR * 1.5)
        q = np.arange(n) / n
        a = rng.normal(size=n)
        kain.append((bp(a, 240, 1100) * (1 - q) + .8 * bp(a, 900, 3600) * q) * np.sin(np.pi * q) ** 1.6 * (1 + .35 * np.sin(2 * np.pi * (5 + v) * q * 1.5 + v)))
    for i, (t, n, act, az, dist, z) in enumerate(e for e in ev if e[1] == 'payung'):
        place(fx, kain[i % 6], t + .05, .30 / (1 + (dist / 24) ** 1.35) * (1 if abs(az) < 60 else .45), max(-.8, min(.8, az / 50)))
    # kubah gelongsor: dengung motor perlahan
    n = int(SR * 2.3)
    q = np.arange(n) / SR
    d = (.5 * np.sin(2 * np.pi * 98 * q) + .3 * np.sin(2 * np.pi * 147.5 * q) + .5 * bp(rng.normal(size=n), 180, 800)) * np.clip(q / .35, 0, 1) * np.clip((2.3 - q) / .5, 0, 1)
    place(fx, d, 47.55, .055, .1)
    # kota lama surut: gemuruh rendah
    n = int(SR * 3.4)
    q = np.arange(n) / n
    place(fx, lp(rng.normal(size=n), 150, 3) * np.sin(np.pi * q) ** 1.2, 40.35, .55, 0)
    # merpati: kepak sekawan
    for t0, t1, pk, lv in ((.6, 7.2, 2.6, .030), (50.3, 54.8, 51.6, .034)):
        n = int(SR * (t1 - t0))
        q = np.arange(n) / SR
        for b in range(14):
            f, ph, s = rng.uniform(8.4, 10.6), rng.uniform(0, 1), rng.uniform(-.5, .5)
            env = np.clip(np.sin(2 * np.pi * (f * q + ph)), 0, 1) ** 5
            lok = np.exp(-((q + t0 - pk - s) / 1.5) ** 2) * np.clip(q / .3, 0, 1) * np.clip((q[-1] - q) / .5, 0, 1)
            place(amb, bp(rng.normal(size=n), 520, 2600) * env * lok, t0, lv, rng.uniform(-.8, .8))
    for i in range(16):                                      # burung waktu fajar
        n = int(SR * rng.uniform(.07, .15))
        q = np.arange(n) / n
        f = rng.uniform(2700, 4300) * (1 + rng.uniform(-.2, .24) * q + .05 * np.sin(2 * np.pi * rng.uniform(2, 5) * q))
        c = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q) ** 1.5
        t, p, g = rng.uniform(.1, 6.8), rng.uniform(-.9, .9), rng.uniform(.009, .020)
        for r in range(int(rng.integers(2, 5))):
            place(amb, c, t + r * .17, g, p)
    tt = np.arange(N) / SR                                   # angin padang pasir
    w = lp(rng.normal(size=(N, 2)), 420) * .055 + bp(rng.normal(size=(N, 2)), 700, 1500) * .010 * (1 + np.sin(2 * np.pi * tt / 5.1))[:, None]
    amb += w * (.55 + .30 * np.sin(2 * np.pi * tt / 7.3))[:, None] * np.interp(tt, (0, 6, 9, 15, 20, 40, 52, 55, 60), (1, .9, .55, .8, .7, .8, .8, .6, .5))[:, None]
    # desir sebelum pertukaran babak besar
    for t, d, g in ((7.5, .6, .030), (15, .7, .040), (20, 1.0, .060), (27.5, .7, .035), (35, .7, .040), (40, 1.1, .065), (50, .7, .035), (52.5, 1.6, .085), (55, .8, .030)):
        n = int(SR * d)
        q = np.arange(n) / n
        a = rng.normal(size=n)
        place(fx, (bp(a, 350, 1500) * (1 - q) + bp(a, 1500, 6000) * q) * q ** 2.4 * np.clip((1 - q) * 25, 0, 1), t - d, g * 1.5)
    n = int(SR * 1.7)                                        # sapuan hijau turun dari puncak kubah
    q = np.arange(n) / n
    place(fx, bp(rng.normal(size=n), 2600, 8200) * np.sin(np.pi * q) ** 1.4, 32.66, .045, 0)
    for i, p in enumerate('D5 A5 D6 F#6 A5 D6 A6'.split()):  # lampu menyala
        n = int(SR * 2.4)
        q = np.arange(n) / SR
        f = 440 * 2 ** ((m(p) - 69) / 12)
        x = (np.sin(2 * np.pi * f * q) + .22 * np.sin(4 * np.pi * f * q) * np.exp(-q / .4)) * np.clip(q / .02, 0, 1) * np.exp(-q / .75)
        place(fx, x, 55.15 + .19 * i, .020, (-.5, .4, -.2, .6, .1, -.6, .3)[i])
    return dict(bina=gema(bina, 1.3, 3800, .22, .014, 15), latar=gema(amb, 1.6, 5000, .15, .02, 16), fx=gema(fx, 1.6, 5200, .22, .015, 17))


# sasaran RMS (dB) setiap bar; None = diam
_ = None
SASARAN = dict(
    vokal=[-25, -24, -23.5, -23.5, -23, -22.5, -22, -21.5, -20.5, -20.5, -20, -22, -20, -17.2, -20.5, -20, -19, -18.6, -18.2, -17.8, -20.5, -15.8, -20.5, -20.5],
    lagu=[-28, -26, -25.5, -25.5, -25, -25, -24, -23.5, -23, -23, -22.5, -24, -21.5, -18.5, -22.5, -22, -20.5, -20, -20, -19, -22.5, -17, -22, -22],
    rebana=[_, _, _, -31, -30, -29, -26.5, -26, -23, -23, -22.5, -29, -28, -31, -25, -24, -22, -21, -20.5, -20, -27, -18.8, _, _],
    bina=[-30, -27.5, -27.5, -28, -27.5, -33.5, -29, -31.5, -26.5, -27, -29, -28, -29, _, -28.5, -29, -28.5, -28.5, -28.5, -31, _, _, _, _])
GAIN = dict(dram=.44, latar=1.0, fx=.8)


def ride(x, target):
    r = [20 * math.log10(max(1e-7, math.sqrt(np.mean(x[int(i * 2.5 * SR):int((i + 1) * 2.5 * SR)] ** 2)))) for i in range(NB)]
    pts = [(i * 2.5 + 1.25, max(-28, min(28, t - q))) for i, (t, q) in enumerate(zip(target, r)) if t is not None and q > -66]
    return x * (10 ** (np.interp(np.arange(N) / SR, *zip(*pts)) / 20))[:, None]


def main():
    ev = json.load(open(sys.argv[1]))
    keluar = sys.argv[2]
    os.makedirs(keluar, exist_ok=True)
    st = {**koir(), **gendang(), **bunyi(ev)}
    st = {k: ride(shelf(v, 3600, 2.5) if k in ('vokal', 'lagu') else v, SASARAN[k]) if k in SASARAN else GAIN[k] * v for k, v in st.items()}
    x = sum(st.values())
    print(f'>> campuran mentah: LUFS {lufs(x):.1f}  puncak {tpeak(x):.1f} dBTP')
    rms = lambda v, a: 20 * math.log10(max(1e-6, math.sqrt(np.mean(v[int(a * 2.5 * SR):int((a + 1) * 2.5 * SR)] ** 2))))
    print('>> bar     ' + ' '.join(f'{i:>5}' for i in range(NB)))
    for k, v in (*st.items(), ('JUMLAH', x)):
        print(f'>> {k:7s} ' + ' '.join(f'{rms(v, a):5.0f}' for a in range(NB)))
    for k, v in st.items():
        wavfile.write(f'{keluar}/{k}.wav', SR, v.astype(np.float32))


if __name__ == '__main__':
    main()
