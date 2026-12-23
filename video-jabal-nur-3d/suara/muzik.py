"""Muzik asal (koir vokal tanpa kata + rebana) dan kesan bunyi, 60.0 s, 48 kHz stereo.
python suara/muzik.py data/jejak.json folder_stem
96 BPM: 1 bar = 2.5 s, 24 bar. Koir: FluidSynth + FluidR3 GM (lesen MIT). Rebana dan kesan bunyi disintesis di sini.
Warna maqam Hijaz pada D, bertukar D major ketika matahari terbit. Muzik berhenti sepenuhnya semasa ayat dipaparkan (47.9-52.4 s).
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
rng = np.random.default_rng(610)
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
    return 20 * math.log10(max(1e-9, max(np.abs(resample_poly(x[:, c].astype(np.float32), 4, 1)).max() for c in (0, 1))))


def limit(x, ceil_db=-1.6):
    c = 10 ** (ceil_db / 20)
    pk = np.maximum(*(np.abs(resample_poly(x[:, c].astype(np.float32), 4, 1))[:len(x) * 4].reshape(-1, 4).max(1) for c in (0, 1)))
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
    x = x.astype(np.float32)
    out = np.zeros_like(x)
    for c in (0, 1):
        a = r.normal(size=len(q)).astype(np.float32)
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


# (bar, ketukan mula, panjang, kord). D Hijaz: D Eb F# G A Bb C; bar 21 (matahari terbit) bertukar D major.
SEQ = [(b, q, n, c.split()) for b, q, n, c in (
    (0, 0, 4, 'D2 A2 D3 A3'), (1, 0, 4, 'D2 A2 D3 F#3 A3 D4'), (2, 0, 2, 'Eb2 Bb2 Eb3 G3 Bb3 Eb4'), (2, 2, 2, 'D2 A2 D3 F#3 A3 D4'),
    (3, 0, 4, 'G2 D3 G3 Bb3 D4 G4'), (4, 0, 2, 'C2 G2 C3 Eb3 G3 C4'), (4, 2, 2, 'D2 A2 D3 F#3 A3 D4'),
    (5, 0, 4, 'G2 D3 G3 Bb3 D4'), (6, 0, 2, 'Bb1 F2 Bb2 F3 Bb3 D4'), (6, 2, 2, 'C2 G2 C3 G3 C4 Eb4'), (7, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4'),
    (8, 0, 4, 'D2 A2 D3 F#3 A3 D4'), (9, 0, 4, 'Eb2 Bb2 Eb3 G3 Bb3 Eb4'), (10, 0, 2, 'C2 G2 C3 Eb3 G3 C4'), (10, 2, 2, 'D2 A2 D3 F#3 A3 C4 D4'),
    (11, 0, 4, 'G2 D3 G3 Bb3 D4 G4'), (12, 0, 2, 'Eb2 Bb2 Eb3 G3 Bb3 Eb4 G4'), (12, 2, 2, 'F2 C3 F3 A3 C4 F4'), (13, 0, 4, 'D2 A2 D3 F#3 A3 D4'),
    (14, 0, 4, 'Bb1 F2 Bb2 D3 F3 Bb3 D4'), (15, 0, 4, 'G2 D3 G3 Bb3 D4'), (16, 0, 2, 'C2 G2 Eb3 G3 C4'), (16, 2, 2, 'D2 A2 D3 G3 A3 D4'),
    (17, 0, 4, 'D2 A2 D3'), (18, 0, 3.2, 'D2 A2 D3'),
    (21, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4'), (22, 0, 2, 'G2 D3 G3 B3 D4 G4'), (22, 2, 2, 'A2 E3 A3 C#4 E4 A4'), (23, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4'))]
LAGU = [(b, q, n, x) for b, q, n, x in (
    (0, 2, 2, 'D4'), (1, 0, 1.5, 'A4'), (1, 1.5, .5, 'G4'), (1, 2, 1, 'F#4'), (1, 3, 1, 'A4'), (2, 0, 1.5, 'Bb4'), (2, 1.5, .5, 'G4'), (2, 2, 2, 'A4'),
    (3, 0, 1.5, 'D5'), (3, 1.5, .5, 'C5'), (3, 2, 1, 'Bb4'), (3, 3, 1, 'A4'), (4, 0, 1, 'G4'), (4, 1, 1, 'C5'), (4, 2, 2, 'A4'),
    (5, 0, 1, 'D4'), (5, 1, 1, 'G4'), (5, 2, 1.5, 'Bb4'), (5, 3.5, .5, 'A4'), (6, 0, 1, 'Bb4'), (6, 1, 1, 'D5'), (6, 2, 1, 'C5'), (6, 3, 1, 'Eb5'),
    (7, 0, 2.5, 'D5'), (7, 2.5, .5, 'C5'), (7, 3, 1, 'A4'), (8, 0, 1.5, 'F#4'), (8, 1.5, .5, 'G4'), (8, 2, 1, 'A4'), (8, 3, 1, 'D5'),
    (9, 0, 1.5, 'Bb4'), (9, 1.5, .5, 'A4'), (9, 2, 1, 'G4'), (9, 3, 1, 'Bb4'), (10, 0, 1, 'C5'), (10, 1, 1, 'G4'), (10, 2, .5, 'A4'), (10, 2.5, .5, 'Bb4'), (10, 3, 1, 'C5'),
    (11, 0, 2, 'D5'), (11, 2, 1, 'Bb4'), (11, 3, 1, 'G4'), (12, 0, 1, 'Bb4'), (12, 1, 1, 'Eb5'), (12, 2, 1, 'C5'), (12, 3, 1, 'A4'), (13, 0, 3, 'A4'), (13, 3, 1, 'F#4'),
    (14, 0, 1.5, 'F4'), (14, 1.5, .5, 'G4'), (14, 2, 2, 'F4'), (15, 0, 1.5, 'G4'), (15, 1.5, .5, 'A4'), (15, 2, 2, 'Bb4'), (16, 0, 1, 'G4'), (16, 1, 1, 'Eb4'), (16, 2, 2, 'D4'),
    (21, 0, 1.5, 'A4'), (21, 1.5, .5, 'G4'), (21, 2, 1, 'F#4'), (21, 3, 1, 'A4'), (22, 0, 1.5, 'B4'), (22, 1.5, .5, 'D5'), (22, 2, 1, 'C#5'), (22, 3, 1, 'E5'), (23, 0, 3.4, 'D5'))]


def koir():
    dyn = [50, 58, 62, 76, 74, 62, 70, 84, 80, 80, 84, 100, 98, 82, 60, 60, 58, 46, 40, 40, 40, 92, 98, 88]
    cc = []
    for b, q, n, _ in SEQ:                                   # setiap kord bernafas: mengembang lalu surut sedikit
        for u in np.linspace(0, 1, 9):
            naik = .80 + .20 * math.sin(math.pi * min(1, u * 1.15) * .62) / math.sin(math.pi * .62) if b != 21 else .55 + .45 * min(1, u * 1.6)
            cc.append((T(b, q) + u * n * BEAT * .985, 112 * naik))
    kord = lambda lo, hi, k=1.0, bars=range(NB): [(T(b, q), n * BEAT * 1.03, m(x), dyn[b] * k) for b, q, n, c in SEQ if b in bars for x in c if m(lo) <= m(x) <= m(hi)]
    vokal = {0: (52, kord('D3', 'A4', .92, range(1, NB)), cc, 38, -5), 1: (53, kord('D3', 'A4', 1.0), cc, 92, 6), 2: (91, kord('C2', 'A4', .8), cc, 64, 0),
             3: (52, kord('A1', 'E3', 1.0), cc, 58, 4),
             4: (52, [(t, d, p + 12, v * .70) for t, d, p, v in kord('A3', 'F#4', 1.0, (7, 11, 12, 21, 22, 23))], cc, 84, 8),
             5: (53, [(t, d, p + 12, v * .6) for t, d, p, v in kord('A3', 'D4', 1.0, (3, 11, 12, 21, 22, 23))], cc, 46, -8)}
    nota = [(T(b, q), n * BEAT * .98, m(x), dyn[b]) for b, q, n, x in LAGU]
    pilih = lambda v, bars: [e for e in v if int((e[0] + .02) / 2.5 + 1e-6) in bars]
    lcc = []
    for t, d, p, v in nota:
        lcc += [(t, 92), (t + d * .45, 118), (t + d * .92, 100)]
    lead = {0: (53, nota, lcc, 60, 3), 1: (52, pilih(nota, (*range(3, 14), 21, 22, 23)), lcc, 70, -4),
            2: (52, [(t, d, p - 12, v * .9) for t, d, p, v in pilih(nota, (*range(6, 14), 21, 22, 23))], lcc, 50, 6),
            3: (52, [(t, d, p + 12, v * .5) for t, d, p, v in pilih(nota, (11, 21)) if p <= 74], lcc, 78, -7)}
    tt = np.arange(N) / SR                                   # diam sepenuhnya ketika ayat dipaparkan
    diam = np.interp(tt, (46.4, 47.9, 52.42, 54.6), (1, 0, 0, 1))[:, None] ** 1.5
    return dict(vokal=gema(lp(render(vokal), 9000), 3.6, 4200, .62, .030, 11) * diam, lagu=gema(lp(render(lead), 9500), 3.2, 4800, .54, .025, 12) * diam)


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
    'r': [(0, 'dum', .8), (1.5, 'tak', .35), (2, 'tak', .5)],
    'a': [(0, 'dum', 1), (1, 'tak', .55), (1.5, 'dum', .5), (2, 'dum', .8), (3, 'tak', .7), (3.5, 'ka', .3)],
    # maqsum: dum tak - tak dum - tak, diisi ketukan halus
    'b': [(0, 'dum', 1), (.5, 'tak', .7), (1, 'ka', .28), (1.5, 'tak', .75), (2, 'dum', .95), (2.5, 'ka', .30), (3, 'tak', .8), (3.5, 'ka', .36)],
    'c': [(0, 'dum', 1), (.25, 'ka', .26), (.5, 'tak', .8), (.75, 'ka', .30), (1, 'ka', .34), (1.25, 'ka', .24), (1.5, 'tak', .85), (1.75, 'ka', .32), (2, 'dum', 1), (2.25, 'ka', .26), (2.5, 'dum', .5), (2.75, 'ka', .34),
          (3, 'tak', .95), (3.25, 'ka', .32), (3.5, 'tak', .5), (3.75, 'ka', .42)]}
BAR = {3: 'r', 4: 'r', 5: 'a', 6: 'b', 7: 'b', 8: 'c', 9: 'c', 10: 'c', 11: 'b', 12: 'b', 13: 'a', 14: 'r', 15: 'r', 22: 'r'}
DRAM = [(T(3), 1.0), (T(4), .45), (T(5), .75), (T(6), .5), (T(7), 1.0), (T(8), 1.1), (T(8, 2), .5), (T(9), .7), (T(10), .7), (T(10, 2), .5), (T(11), 1.25), (T(11, 2), .55), (T(12), .75), (T(12, 2), .55), (T(13), .8),
        (T(14), .55), (T(15), .4), (T(16), .35), (T(21, 2), .45), (T(22), .55), (T(22, 2), .5), (T(23), .8)]


def gendang():
    bank = {k: [rebana(k, v) for v in range(5)] for k in ('dum', 'tak', 'ka', 'gelang', 'dram')}
    mix, dram = np.zeros((N, 2)), np.zeros((N, 2))
    pemain = ((-.50, .006, .9), (.12, -.003, 1.0), (.55, .009, .85))
    acara = [(T(b, q), k, a) for b, p in BAR.items() for q, k, a in POLA[p] if not (b in (4, 7, 10) and q >= 3)]
    for b, q0, n in ((4, 3, 4), (7, 3, 4), (10, 3, 4)):      # isian menuju potongan babak
        acara += [(T(b, q0 + i * .25), 'tak' if i % 2 == 0 else 'ka', .34 + .56 * i / n) for i in range(n)]
    for t, k, a in acara:
        for pan, dt, g in pemain:
            place(mix, bank[k][int(rng.integers(5))], max(0, t + dt + rng.normal(0, .0035)), a * g * rng.uniform(.88, 1.1) * {'dum': .55, 'tak': .34, 'ka': .30}[k], pan)
        if k in ('dum', 'tak') and a > .6:
            place(mix, bank['gelang'][int(rng.integers(5))], t, .055 * a, .3)
    for t, a in DRAM:
        place(dram, bank['dram'][int(rng.integers(5))], t, .8 * a, 0)
    return dict(rebana=gema(mix, 1.5, 5200, .30, .012, 13), dram=gema(dram, 1.8, 2200, .26, .015, 14))


# ------------------------------------------------------------------ kesan bunyi
def loceng(f, d=1.1, lembut=.012):
    q = np.arange(int(SR * d * 3.2)) / SR
    return (np.sin(2 * np.pi * f * q) + .26 * np.sin(4 * np.pi * f * q) * np.exp(-q / (d * .5)) + .10 * np.sin(2 * np.pi * 3.01 * f * q) * np.exp(-q / (d * .25))) * np.clip(q / lembut, 0, 1) * np.exp(-q / d)


def hingar(saluran=2):
    """Hingar putih float32 (jimat memori)."""
    x = rng.standard_normal((N, saluran), dtype=np.float32)
    return x if saluran > 1 else x[:, 0]


def latar(J):
    """Angin, deru bandar, gumam jemaah dari jauh dan burung."""
    amb = np.zeros((N, 2), np.float32)
    tt = np.arange(N, dtype=np.float32) / SR
    # angin: rendah di bandar, lebih kuat di puncak, perlahan pada malam 610 M
    kuat = np.interp(tt, (0, 7, 8, 12, 13, 19.5, 20.5, 27, 28.5, 35, 36, 42, 43, 47, 48, 52, 53, 60), (.9, .8, .45, .45, 1.7, 2.0, 1.6, 1.6, 2.0, 2.2, 2.4, 2.5, 2.2, 2.6, 3.0, 3.0, 2.0, 1.2))[:, None]
    ayun = (.62 + .24 * np.sin(2 * np.pi * tt / 7.3) + .14 * np.sin(2 * np.pi * tt / 3.1 + 1))[:, None]
    amb += (lp(hingar(), 420) * .058 * ayun * kuat).astype(np.float32)
    amb += (bp(hingar(), 480, 1100) * .019 * (1 + np.sin(2 * np.pi * tt / 5.1))[:, None] * ayun * kuat).astype(np.float32)
    del ayun, kuat
    # bandar dari jauh: deru jalan raya yang lembut
    amb += bp(hingar(), 90, 420) * np.float32(.040) * np.interp(tt, (0, 1, 7.4, 8.5, 12, 13.5, 19, 21, 26, 29, 42, 43), (.6, 1, 1, .35, .35, .5, .3, .8, .7, .25, .15, 0)).astype(np.float32)[:, None]
    # gumam jemaah dari jauh: suku kata rawak, tidak membawa sebarang perkataan atau lagu
    gumam = np.zeros((N, 2), np.float32)
    for _ in range(46):
        f0, pan, t = rng.uniform(95, 215), rng.uniform(-.9, .9), 7.1 + rng.uniform(0, .6)
        while t < 12.6:
            d = rng.uniform(.10, .24)
            q = np.arange(int(SR * d)) / SR
            s = 2 * ((f0 * rng.uniform(.94, 1.06) * q + rng.uniform()) % 1) - 1
            x = (bp(s, *(lambda c: (c * .8, c * 1.25))(rng.uniform(320, 720))) + .5 * bp(s, *(lambda c: (c * .85, c * 1.18))(rng.uniform(1000, 1900)))) * np.hanning(len(q))
            place(gumam, x, t, .05 * rng.uniform(.4, 1), pan)
            t += d + (rng.uniform(.02, .10) if rng.uniform() < .8 else rng.uniform(.3, .9))
    amb += lp(gumam, 1500) * np.interp(tt, (7.2, 8.3, 11.6, 12.7), (0, 1, 1, 0)).astype(np.float32)[:, None]
    del gumam
    # burung: pagi di bandar, fajar di Jabal Nur
    for awal, tamat, n, w in ((.3, 6.6, 8, .75), (53.2, 58.8, 13, 1.0)):
        for _ in range(n):
            q = np.arange(int(SR * rng.uniform(.07, .15)))
            q = q / len(q)
            f = rng.uniform(2700, 4300) * (1 + rng.uniform(-.2, .24) * q + .05 * np.sin(2 * np.pi * rng.uniform(2, 5) * q))
            c = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q) ** 1.5
            t, p, k = rng.uniform(awal, tamat), rng.uniform(-.9, .9), w * rng.uniform(.008, .018)
            for r in range(int(rng.integers(2, 5))):
                place(amb, c, t + r * .17, k, p)
    return dict(latar=gema(amb, 1.6, 5000, .15, .02, 16))


def kesan(J):
    """Bunyi garis kedudukan, pin gua dan desir pertukaran babak."""
    fx = np.zeros((N, 2), np.float32)
    tt = np.arange(N) / SR
    H = lambda s: 440 * 2 ** ((m(s) - 69) / 12)
    # garis kedudukan: desir meninggi sepanjang garis dilukis, satu nada lembut setiap kilometer, loceng ketika sampai
    g = np.interp(tt, np.arange(len(J['garis'])) / 24, J['garis'])
    g[(tt < 12.5) | (tt >= 20)] = 0
    v = uniform_filter1d(np.maximum(np.gradient(g), 0), 2 * SR // 24)
    v /= v.max()
    a = hingar(1)
    fx += ((bp(a, 900, 2200) * (1 - g) + bp(a, 2200, 6500) * g) * v * .032)[:, None]
    ph = 2 * np.pi * np.cumsum(146.8 * 2 ** (g * 2)) / SR
    fx += ((np.sin(ph) + .4 * np.sin(2 * ph)) * v ** .7 * .020)[:, None]
    tiba = lambda km: float(tt[np.argmax(g * J['km'] >= km)])
    for k, s in enumerate(('D5', 'F#5', 'G5', 'A5', 'C6')):
        place(fx, loceng(H(s), .35), tiba(k + 1), .040, -.5 + .22 * k)
    for s, w, p in (('D5', .05, -.3), ('A5', .045, .3), ('D6', .05, 0), ('F#6', .022, .1)):
        place(fx, loceng(H(s), 1.5), tiba(J['km'] * .999), w, p)
    for i, s in enumerate(('A5', 'D6')):                     # pin Gua Hira'
        place(fx, loceng(H(s), 1.2), 30.55 + .12 * i, .040, -.35)
    # desir sebelum pertukaran babak
    for t, d, k in ((7.5, .8, .036), (12.5, 1.0, .046), (20, .9, .046), (27.5, 1.0, .050), (35, .8, .034), (52.5, 1.6, .034)):
        q = np.arange(int(SR * d))
        q = q / len(q)
        a = rng.normal(size=len(q))
        place(fx, (bp(a, 350, 1500) * (1 - q) + bp(a, 1500, 6000) * q) * q ** 2.4 * np.clip((1 - q) * 25, 0, 1), t - d, k * 1.5)
    # Makkah kini -> 610 M: tarikan nafas panjang, kemudian satu dentuman dalam yang mereda
    q = np.arange(int(SR * 2.4))
    q = q / len(q)
    a = rng.normal(size=len(q))
    place(fx, (lp(a, 500) * 2.2 * (1 - q) + bp(a, 500, 2600) * q) * q ** 3 * np.clip((1 - q) * 14, 0, 1), 42.5 - 2.4, .085)
    return dict(fx=gema(fx, 2.2, 5600, .30, .015, 17))


def dentuman(J):
    x = np.zeros((N, 2), np.float32)
    q = np.arange(int(SR * 3.2)) / SR
    f = 41 * (1 + .9 * np.exp(-q / .05))
    place(x, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q / .75) + .5 * lp(rng.normal(size=len(q)), 120, 3) * 3 * np.exp(-q / .5)) * np.clip(q / .006, 0, 1), 42.5, .50, 0)
    return dict(dentum=gema(x, 4.2, 900, .40, .02, 18))


# sasaran RMS (dB) setiap bar; None = diam
_ = None
SASARAN = dict(
    vokal=[-24, -22, -21.5, -19.5, -20, -22, -20.5, -18.5, -19.5, -19.5, -19, -17, -17.2, -19, -23, -22.5, -23, -27, -31, _, _, -17.8, -17.2, -18.8],
    lagu=[-28, -24, -23.5, -21, -21.8, -24, -22, -20, -21, -21.2, -20.6, -18.6, -18.8, -21, -25, -24.5, -25.5, _, _, _, _, -19.6, -19, -20.5],
    rebana=[_, _, _, -30, -29.5, -25.5, -23.5, -22, -20.5, -20.5, -20.5, -20.8, -20.8, -24, -31, -31, _, _, _, _, _, _, -30, _])
GAIN = dict(dram=.44, latar=1.5, fx=.95, dentum=.62)
STEM = ('vokal', 'lagu', 'rebana', 'dram', 'latar', 'fx', 'dentum')


def ride(x, target):
    r = [20 * math.log10(max(1e-7, math.sqrt(np.mean(x[int(i * 2.5 * SR):int((i + 1) * 2.5 * SR)] ** 2)))) for i in range(NB)]
    pts = [(i * 2.5 + 1.25, max(-28, min(28, t - q))) for i, (t, q) in enumerate(zip(target, r)) if t is not None and q > -66]
    return x * (10 ** (np.interp(np.arange(N) / SR, *zip(*pts)) / 20))[:, None]


def main():
    """Setiap kumpulan stem dibuat berasingan (jimat memori), kemudian diukur bersama."""
    global rng
    J, keluar = json.load(open(sys.argv[1])), sys.argv[2]
    os.makedirs(keluar, exist_ok=True)
    kumpulan = dict(koir=koir, gendang=gendang, latar=lambda: latar(J), kesan=lambda: kesan(J), dentuman=lambda: dentuman(J))
    for i, k in enumerate(sys.argv[3:] or (*kumpulan, 'ukur')):
        rng = np.random.default_rng(610 + i if len(sys.argv) < 4 else 610 + (*kumpulan, 'ukur').index(k))
        if k in kumpulan:
            for n, v in kumpulan[k]().items():
                v = ride(shelf(v, 3600, 2.5) if n in ('vokal', 'lagu') else v, SASARAN[n]) if n in SASARAN else GAIN[n] * v
                wavfile.write(f'{keluar}/{n}.wav', SR, v.astype(np.float32))
            continue
        rms = lambda v, a: 20 * math.log10(max(1e-6, math.sqrt(np.mean(v[int(a * 2.5 * SR):int((a + 1) * 2.5 * SR)] ** 2))))
        print('>> bar     ' + ' '.join(f'{b:>5}' for b in range(NB)))
        x = np.zeros((N, 2), np.float32)
        for n in STEM:
            v = wavfile.read(f'{keluar}/{n}.wav')[1]
            print(f'>> {n:7s} ' + ' '.join(f'{rms(v, a):5.0f}' for a in range(NB)))
            x += v
        print('>> JUMLAH  ' + ' '.join(f'{rms(x, a):5.0f}' for a in range(NB)))


if __name__ == '__main__':
    main()
