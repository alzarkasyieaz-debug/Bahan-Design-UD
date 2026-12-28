"""Muzik asal (koir vokal tanpa kata + rebana dan dram bingkai) dan kesan bunyi, 120.0 s, 48 kHz stereo.
python suara/muzik.py folder_stem [kumpulan ...]
96 BPM: 1 bar = 2.5 s, 48 bar; setiap potongan babak jatuh tepat pada bar. Koir: FluidSynth + FluidR3 GM (lesen MIT). Rebana dan semua kesan bunyi disintesis di sini.
Warna maqam Hijaz pada D; D major untuk Madinah, bantuan Allah dan penutup. Muzik berhenti sepenuhnya semasa ayat al-Quran dipaparkan (87.5-100 s).
Tiada azan, bacaan al-Quran atau tiruannya digunakan sebagai muzik.

Lagu di bawah ialah milik video Badar al-Kubra. Bagi video lain, gubah yang baharu dengan alat bunyi yang sama. Tukar: DUR, NB, KM, DIAM (tiada ayat: letak selepas hujung video), SEQ, LAGU, DENYUT, BAR, ISIAN, DRAM, HENTAM,
SASARAN (satu nilai setiap bar), nombor bar dalam koir() (dyn, naik, puncak, pilih) dan semua masa dalam latar() serta kesan(). Kekalkan: render, gema, rebana, POLA, loceng, dentuman, ride."""
import json
import math
import os
import subprocess
import sys
import tempfile
import warnings
import mido
import numba as nb
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR, DUR, BEAT = 48000, 120.0, 0.625
N, NB = int(SR * DUR), 48
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
SINI = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(624)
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
    y = np.cumsum(np.vstack([np.zeros((1, 2)), kweight(x) ** 2]), 0)
    b, h = int(.4 * SR), int(.1 * SR)
    i = np.arange(0, len(x) - b + 1, h)
    p = ((y[i + b] - y[i]) / b).sum(1)
    L = -.691 + 10 * np.log10(np.maximum(p, 1e-12))
    g = p[L > -70]
    if not len(g):
        return -99.0
    r = -.691 + 10 * np.log10(g.mean()) - 10
    return -.691 + 10 * np.log10(p[(L > -70) & (L > r)].mean())


def tpeak(x):
    return 20 * math.log10(max(1e-9, max(np.abs(resample_poly(x[:, c].astype(np.float32), 4, 1)).max() for c in (0, 1))))


@nb.njit(cache=True)
def _lepas(g, rel):
    out, s = np.empty_like(g), 1.0
    for i in range(len(g)):                                  # lepas perlahan supaya tidak mengepam
        r = 1 - (1 - s) * rel
        s = g[i] if g[i] < s else min(r, g[i])
        out[i] = s
    return out


def limit(x, ceil_db=-1.6):
    c = 10 ** (ceil_db / 20)
    pk = np.maximum(*(np.abs(resample_poly(x[:, k].astype(np.float32), 4, 1))[:len(x) * 4].reshape(-1, 4).max(1) for k in (0, 1)))
    need = np.minimum(1, c / np.maximum(pk, 1e-9)).astype(np.float64)
    w = int(.004 * SR)
    return x * _lepas(uniform_filter1d(minimum_filter1d(need, 2 * w + 1), w), math.exp(-1 / (.09 * SR)))[:, None]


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
        out[:, c] = fftconvolve(hp(x[:, c], 150), ir.astype(np.float32))[:len(x)]
    return x * (1 - .35 * basah) + out * basah


def place(mix, x, t, g, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= N:
        return
    x = x[:N - i]
    a = (pan + 1) * math.pi / 4
    mix[i:i + len(x), 0] += g * math.cos(a) * 1.41 * x
    mix[i:i + len(x), 1] += g * math.sin(a) * 1.41 * x


# ------------------------------------------------------------------ masa peristiwa (sama dengan gabung.py)
AYAT = json.load(open(f'{SINI}/narasi.json', encoding='utf-8'))['ayat']
saat = lambda n, w: next(v['mula'] + w - v['dari'] for v in AYAT if v['syot'] == n and v['dari'] - .1 <= w <= v['hingga'])
KM = (24.1, 35.2)
DIAM = (86.2, 87.5, 100.0, 101.6)                             # muzik surut, senyap ketika ayat, kembali perlahan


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
    x = x.astype(np.float32)
    return np.vstack([x, np.zeros((max(0, N - len(x)), 2), np.float32)])[:N]


# (bar, ketukan mula, panjang, kord). D Hijaz: D Eb F# G A Bb C
SEQ = [(b, q, n, c.split()) for b, q, n, c in (
    # pembukaan
    (0, 0, 4, 'D2 A2 D3 A3'), (1, 0, 4, 'D2 A2 D3 F#3 A3 D4'), (2, 0, 2, 'Eb2 Bb2 Eb3 G3 Bb3 Eb4'), (2, 2, 2, 'D2 A2 D3 F#3 A3 D4'), (3, 0, 2, 'G2 D3 G3 Bb3 D4 G4'), (3, 2, 2, 'A2 E3 A3 C#4 E4'),
    # Madinah: hangat, D major
    (4, 0, 4, 'D2 A2 D3 F#3 A3 D4'), (5, 0, 4, 'G2 D3 G3 B3 D4 G4'), (6, 0, 2, 'B1 F#2 B2 D3 F#3 B3 D4'), (6, 2, 2, 'A2 E3 A3 C#4 E4'), (7, 0, 2, 'G2 D3 G3 B3 D4'), (7, 2, 2, 'A2 E3 A3 C#4 E4'), (8, 0, 4, 'D2 A2 D3 F#3 A3 D4'),
    # perjalanan
    (9, 0, 4, 'D2 A2 D3 F#3 A3 D4'), (10, 0, 4, 'Eb2 Bb2 Eb3 G3 Bb3 Eb4'), (11, 0, 2, 'C2 G2 C3 Eb3 G3 C4'), (11, 2, 2, 'D2 A2 D3 F#3 A3 D4'), (12, 0, 4, 'G2 D3 G3 Bb3 D4 G4'),
    (13, 0, 2, 'Eb2 Bb2 Eb3 G3 Bb3 Eb4 G4'), (13, 2, 2, 'F2 C3 F3 A3 C4 F4'), (14, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4'),
    # Badar hari ini: lapang
    (15, 0, 4, 'Bb1 F2 Bb2 D3 F3 Bb3 D4'), (16, 0, 4, 'F2 C3 F3 A3 C4'), (17, 0, 4, 'G2 D3 G3 Bb3 D4'), (18, 0, 2, 'Bb1 F2 Bb2 D3 F3 Bb3 D4'), (18, 2, 2, 'C2 G2 C3 E3 G3 C4'),
    (19, 0, 4, 'G2 D3 G3 Bb3 D4'), (20, 0, 2, 'Eb2 Bb2 Eb3 G3 Bb3'), (20, 2, 2, 'D2 A2 D3 G3 A3'),
    # dua pasukan: tegang, memuncak, lalu kosong pada "Seorang, berdepan tiga"
    (21, 0, 4, 'D2 A2 D3 A3'), (22, 0, 4, 'D2 A2 D3 F#3 A3 D4'), (23, 0, 2, 'Eb2 Bb2 Eb3 G3 Bb3'), (23, 2, 2, 'D2 A2 D3 F#3 A3'), (24, 0, 4, 'Eb2 Bb2 Eb3 G3 Bb3 Eb4'),
    (25, 0, 2, 'C2 G2 C3 Eb3 G3 C4 Eb4'), (25, 2, 2, 'D2 A2 D3 F#3 A3 D4 F#4'), (26, 0, 4, 'D2 A2 D3'),
    # malam hujan
    (27, 0, 4, 'D2 A2 D3 A3'), (28, 0, 4, 'Bb1 F2 Bb2 D3 F3'), (29, 0, 2, 'G2 D3 G3 Bb3'), (29, 2, 2, 'A2 E3 A3 C#4'),
    # fajar dan pertempuran; A major pada ketukan 81.25 s, lalu D major: bantuan Allah
    (30, 0, 4, 'D2 A2 D3 F#3 A3 D4'), (31, 0, 4, 'Eb2 Bb2 Eb3 G3 Bb3 Eb4'), (32, 0, 2, 'G2 D3 G3 Bb3 D4 G4'), (32, 2, 2, 'A2 E3 A3 C#4 E4 A4'), (33, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4'), (34, 0, 3.4, 'G2 D3 G3 B3 D4'),
    # makam syuhada
    (40, 0, 4, 'G2 D3 G3 Bb3 D4'), (41, 0, 4, 'Bb1 F2 Bb2 D3 F3 Bb3'), (42, 0, 4, 'Eb2 Bb2 Eb3 G3 Bb3'), (43, 0, 2, 'C2 G2 C3 Eb3 G3'), (43, 2, 2, 'A2 E3 A3 C#4'),
    # penutup
    (44, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4'), (45, 0, 4, 'G2 D3 G3 B3 D4 G4'), (46, 0, 2, 'B1 F#2 B2 D3 F#3 B3 D4'), (46, 2, 2, 'A2 E3 A3 C#4 E4 A4'), (47, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4'))]
LAGU = [(b, q, n, x) for b, q, n, x in (
    (0, 1, 3, 'D4'), (1, 0, 1.5, 'A4'), (1, 1.5, .5, 'Bb4'), (1, 2, 1, 'A4'), (1, 3, 1, 'G4'), (2, 0, 1.5, 'Bb4'), (2, 1.5, .5, 'G4'), (2, 2, 2, 'A4'), (3, 0, 1, 'G4'), (3, 1, 1, 'Bb4'), (3, 2, 2, 'C#5'),
    (4, 0, 2, 'D5'), (4, 2, 1, 'A4'), (4, 3, 1, 'F#4'), (5, 0, 1.5, 'B4'), (5, 1.5, .5, 'A4'), (5, 2, 2, 'G4'), (6, 0, 1, 'F#4'), (6, 1, 1, 'B4'), (6, 2, 1, 'C#5'), (6, 3, 1, 'E5'),
    (7, 0, 1.5, 'D5'), (7, 1.5, .5, 'B4'), (7, 2, 1, 'A4'), (7, 3, 1, 'C#5'), (8, 0, 3.4, 'D5'),
    (9, 0, 1, 'D4'), (9, 1, 1, 'A4'), (9, 2, 1.5, 'Bb4'), (9, 3.5, .5, 'A4'), (10, 0, 1, 'Bb4'), (10, 1, 1, 'Eb5'), (10, 2, 1, 'D5'), (10, 3, 1, 'Bb4'), (11, 0, 1.5, 'C5'), (11, 1.5, .5, 'Bb4'), (11, 2, 2, 'A4'),
    (12, 0, 1.5, 'D5'), (12, 1.5, .5, 'C5'), (12, 2, 1, 'Bb4'), (12, 3, 1, 'G4'), (13, 0, 1, 'Bb4'), (13, 1, 1, 'Eb5'), (13, 2, 1, 'C5'), (13, 3, 1, 'A4'), (14, 0, 3.6, 'D5'),
    (15, 0, 2, 'F4'), (15, 2, 1, 'Bb4'), (15, 3, 1, 'D5'), (16, 0, 1.5, 'C5'), (16, 1.5, .5, 'Bb4'), (16, 2, 2, 'A4'), (17, 0, 1.5, 'Bb4'), (17, 1.5, .5, 'A4'), (17, 2, 2, 'G4'), (18, 0, 1, 'F4'), (18, 1, 1, 'Bb4'), (18, 2, 2, 'C5'),
    (19, 0, 1.5, 'D5'), (19, 1.5, .5, 'C5'), (19, 2, 2, 'Bb4'), (20, 0, 2, 'G4'), (20, 2, 2, 'A4'),
    (21, 0, 4, 'D4'), (22, 0, 2, 'F#4'), (22, 2, 2, 'A4'), (23, 0, 2, 'Bb4'), (23, 2, 2, 'A4'), (24, 0, 2, 'Bb4'), (24, 2, 2, 'Eb5'), (25, 0, 2, 'C5'), (25, 2, 1.8, 'D5'),
    (27, 0, 3, 'D4'), (28, 0, 1.5, 'F4'), (28, 1.5, .5, 'G4'), (28, 2, 2, 'F4'), (29, 0, 2, 'G4'), (29, 2, 2, 'A4'),
    (30, 0, 2, 'D4'), (30, 2, 2, 'A4'), (31, 0, 1.5, 'Bb4'), (31, 1.5, .5, 'C5'), (31, 2, 2, 'Eb5'), (32, 0, 1, 'D5'), (32, 1, 1, 'Bb4'), (32, 2, 2, 'C#5'), (33, 0, 2, 'D5'), (33, 2, 2, 'A4'), (34, 0, 3, 'B4'),
    (40, 0, 2, 'D4'), (40, 2, 2, 'G4'), (41, 0, 1.5, 'F4'), (41, 1.5, .5, 'G4'), (41, 2, 2, 'F4'), (42, 0, 2, 'G4'), (42, 2, 1, 'Bb4'), (42, 3, 1, 'G4'), (43, 0, 2, 'Eb4'), (43, 2, 2, 'E4'),
    (44, 0, 1.5, 'A4'), (44, 1.5, .5, 'G4'), (44, 2, 1, 'F#4'), (44, 3, 1, 'A4'), (45, 0, 1.5, 'B4'), (45, 1.5, .5, 'D5'), (45, 2, 1, 'C#5'), (45, 3, 1, 'B4'), (46, 0, 1, 'D5'), (46, 1, 1, 'B4'), (46, 2, 1, 'C#5'), (46, 3, 1, 'E5'), (47, 0, 3.6, 'D5'))]
DENYUT = (*range(9, 15), *range(21, 26), 30, 31, 32)          # bar dengan denyut vokal rendah (lapan pendek)


def koir():
    dyn = [66, 66, 68, 76, 68, 70, 74, 76, 72, 74, 78, 82, 88, 96, 90, 62, 62, 62, 66, 66, 62, 58, 68, 74, 88, 98, 46, 44, 44, 48, 72, 90, 106, 96, 70, 40, 40, 40, 40, 40, 50, 52, 52, 50, 88, 94, 102, 92]
    cc = []
    for b, q, n, _ in SEQ:                                   # setiap kord bernafas: mengembang lalu surut sedikit
        for u in np.linspace(0, 1, 9):
            naik = .80 + .20 * math.sin(math.pi * min(1, u * 1.15) * .62) / math.sin(math.pi * .62)
            naik = naik if b not in (4, 30, 44) else .55 + .45 * min(1, u * 1.6)
            cc.append((T(b, q) + u * n * BEAT * .985, 112 * naik * (1 - .55 * u if b == 34 else 1)))
    kord = lambda lo, hi, k=1.0, bars=range(NB): [(T(b, q), n * BEAT * 1.03, m(x), dyn[b] * k) for b, q, n, c in SEQ if b in bars for x in c if m(lo) <= m(x) <= m(hi)]
    puncak = (12, 13, 14, 24, 25, 32, 33, 44, 45, 46, 47)
    vokal = {0: (52, kord('D3', 'A4', .92), cc, 38, -5), 1: (53, kord('D3', 'A4', 1.0), cc, 92, 6), 2: (91, kord('C2', 'A4', .8), cc, 64, 0), 3: (52, kord('A1', 'E3', 1.0), cc, 58, 4),
             4: (52, [(t, d, p + 12, v * .70) for t, d, p, v in kord('A3', 'F#4', 1.0, puncak)], cc, 84, 8), 5: (53, [(t, d, p + 12, v * .6) for t, d, p, v in kord('A3', 'D4', 1.0, (7, *puncak))], cc, 46, -8)}
    nota = [(T(b, q), n * BEAT * .98, m(x), dyn[b]) for b, q, n, x in LAGU]
    pilih = lambda v, bars: [e for e in v if int((e[0] + .02) / 2.5 + 1e-6) in bars]
    lcc = []
    for t, d, p, v in nota:
        lcc += [(t, 92), (t + d * .45, 118), (t + d * .92, 100)]
    lead = {0: (53, nota, lcc, 60, 3), 1: (52, pilih(nota, (*range(2, 15), *range(22, 26), 31, 32, 33, 44, 45, 46, 47)), lcc, 70, -4),
            2: (52, [(t, d, p - 12, v * .9) for t, d, p, v in pilih(nota, (*range(9, 15), 24, 25, 31, 32, 33, 44, 45, 46, 47))], lcc, 50, 6),
            3: (52, [(t, d, p + 12, v * .5) for t, d, p, v in pilih(nota, (13, 25, 32, 45)) if p <= 74], lcc, 78, -7)}
    ost, occ = [], [(0, 118)]
    for b, q, n, c in SEQ:
        if b in DENYUT:
            a, k = m(c[0]) + 12, m(c[1]) + 12                # punca dan kuin kord
            for i in range(int(n * 2)):
                w = q * 2 + i
                ost.append((T(b, w / 2), BEAT * (.34 if w % 2 else .40), k if w % 8 in (2, 6) else a, dyn[b] * (1.0 if w % 4 == 0 else .72 if w % 2 == 0 else .58)))
    denyut = {0: (52, ost, occ, 52, -4), 1: (53, ost, occ, 78, 5), 2: (91, [(t, d, p - 12, v) for t, d, p, v in ost], occ, 64, 0)}
    tt = np.arange(N) / SR                                   # diam sepenuhnya ketika ayat dipaparkan
    diam = (np.interp(tt, DIAM, (1, 0, 0, 1))[:, None] ** 1.5).astype(np.float32)
    return dict(vokal=gema(lp(render(vokal), 9000), 3.6, 4200, .62, .030, 11) * diam, lagu=gema(lp(render(lead), 9500), 3.2, 4800, .54, .025, 12) * diam,
                denyut=gema(lp(render(denyut, human=.004), 7000), 1.7, 3600, .34, .015, 19) * diam)


# ------------------------------------------------------------------ rebana (sintesis membran)
def rebana(kind, v):
    q = np.random.default_rng(sum(map(ord, kind)) * 100 + v)
    n = int(SR * (1.3 if kind in ('dram', 'besar') else .55))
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
    else:                                                    # dram bingkai besar; 'besar' lebih dalam dan lebih panjang
        d = 1.0 if kind == 'dram' else 1.45
        f = (52 if kind == 'dram' else 43) * k * (1 + .55 * np.exp(-t / .028))
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) * e(.30 * d) + .50 * np.sin(1.594 * ph) * e(.17 * d) + .30 * np.sin(2.136 * ph + .7) * e(.11 * d) + .36 * bp(ns, 120, 700) * e(.03) + .16 * bp(ns, 700, 2600) * e(.012)
    x[-600:] *= np.linspace(1, 0, 600)
    return x


POLA = {
    'r': [(0, 'dum', .8), (1.5, 'tak', .35), (2, 'tak', .5)],
    'a': [(0, 'dum', 1), (1, 'tak', .55), (1.5, 'dum', .5), (2, 'dum', .8), (3, 'tak', .7), (3.5, 'ka', .3)],
    # maqsum: dum tak - tak dum - tak, diisi ketukan halus
    'b': [(0, 'dum', 1), (.5, 'tak', .7), (1, 'ka', .28), (1.5, 'tak', .75), (2, 'dum', .95), (2.5, 'ka', .30), (3, 'tak', .8), (3.5, 'ka', .36)],
    'c': [(0, 'dum', 1), (.25, 'ka', .26), (.5, 'tak', .8), (.75, 'ka', .30), (1, 'ka', .34), (1.25, 'ka', .24), (1.5, 'tak', .85), (1.75, 'ka', .32), (2, 'dum', 1), (2.25, 'ka', .26), (2.5, 'dum', .5), (2.75, 'ka', .34),
          (3, 'tak', .95), (3.25, 'ka', .32), (3.5, 'tak', .5), (3.75, 'ka', .42)]}
BAR = {9: 'r', 10: 'a', 11: 'b', 12: 'b', 13: 'c', 14: 'a', 17: 'r', 18: 'r', 19: 'r', 22: 'a', 23: 'a', 24: 'b', 25: 'c', 30: 'a', 31: 'b', 32: 'c', 45: 'r', 46: 'r'}
ISIAN = ((12, 3, 4), (14, 3, 2), (23, 3, 4), (24, 3, 4), (31, 3, 4), (32, 1, 4))      # gulungan: bar, ketukan, bilangan
DRAM = [(T(0), .8), (T(4), .35), (T(9), 1.0), (T(10), .6), (T(11), .7), (T(11, 2), .5), (T(12), .8), (T(12, 2), .5), (T(13), 1.0), (T(13, 2), .7), (T(14), 1.05), (T(15), .7), (T(17), .4), (T(19), .4),
        (T(21), 1.0), (T(22), .6), (T(23), .75), (T(23, 2), .5), (T(24), 1.0), (T(24, 2), .6), (T(25), 1.05), (T(25, 1), .45), (T(25, 2), .8), (T(25, 3), .6),
        (T(30), 1.1), (T(30, 2), .6), (T(31), .95), (T(31, 1), .5), (T(31, 2), .8), (T(31, 3), .6), (T(32), 1.1), (T(32, .5), .55), (T(32, 1), .8), (T(32, 1.5), .75), (T(32, 2), 1.4),
        (T(44), .9), (T(45), .5), (T(46), .55), (T(46, 2), .6), (T(47), .9)]
HENTAM = [(.42, .75), (52.5, .55), (57.90, .60), (63.62, .75), (66.86, 1.05), (75.0, .85), (81.25, 1.35), (110.0, .70)]      # dentuman dalam, semuanya di celah ayat


def gendang():
    bank = {k: [rebana(k, v) for v in range(5)] for k in ('dum', 'tak', 'ka', 'gelang', 'dram', 'besar')}
    mix, dram = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32)
    pemain = ((-.50, .006, .9), (.12, -.003, 1.0), (.55, .009, .85))
    tutup = {b: q for b, q, _ in ISIAN}
    acara = [(T(b, q), k, a) for b, p in BAR.items() for q, k, a in POLA[p] if q < tutup.get(b, 9)]
    for b, q0, n in ISIAN:                                   # isian menuju potongan babak
        acara += [(T(b, q0 + i * .25), 'tak' if i % 2 == 0 else 'ka', .34 + .56 * i / n) for i in range(n)]
    for t, k, a in acara:
        for pan, dt, g in pemain:
            place(mix, bank[k][int(rng.integers(5))], max(0, t + dt + rng.normal(0, .0035)), a * g * rng.uniform(.88, 1.1) * {'dum': .55, 'tak': .34, 'ka': .30}[k], pan)
        if k in ('dum', 'tak') and a > .6:
            place(mix, bank['gelang'][int(rng.integers(5))], t, .055 * a, .3)
    for t, a in DRAM:
        place(dram, bank['dram'][int(rng.integers(5))], t, .8 * a, 0)
        if a > .9:                                           # pukulan besar dimainkan tiga orang
            for pan, dt in ((-.6, .009), (.6, .014)):
                place(dram, bank['dram'][int(rng.integers(5))], t + dt, .34 * a, pan)
    for t, a in HENTAM:
        place(dram, bank['besar'][int(rng.integers(5))], t, .75 * a, 0)
    return dict(rebana=gema(mix, 1.5, 5200, .30, .012, 13), dram=gema(dram, 2.2, 2200, .30, .015, 14))


# ------------------------------------------------------------------ kesan bunyi
def loceng(f, d=1.1, lembut=.012):
    q = np.arange(int(SR * d * 3.2)) / SR
    return (np.sin(2 * np.pi * f * q) + .26 * np.sin(4 * np.pi * f * q) * np.exp(-q / (d * .5)) + .10 * np.sin(2 * np.pi * 3.01 * f * q) * np.exp(-q / (d * .25))) * np.clip(q / lembut, 0, 1) * np.exp(-q / d)


def hingar(saluran=2):
    x = rng.standard_normal((N, saluran), dtype=np.float32)
    return x if saluran > 1 else x[:, 0]


def latar():
    """Angin gurun, burung, deru bandar, hujan malam dan guruh jauh."""
    amb = np.zeros((N, 2), np.float32)
    tt = np.arange(N, dtype=np.float32) / SR
    L = lambda t, v: np.interp(tt, t, v).astype(np.float32)[:, None]
    ayun = (.62 + .24 * np.sin(2 * np.pi * tt / 7.3) + .14 * np.sin(2 * np.pi * tt / 3.1 + 1))[:, None]
    kuat = L((0, 9, 10.5, 22, 23.5, 37, 38.5, 51.5, 53, 64, 67, 67.8, 74.6, 75.6, 80, 82.2, 83.5, 87, 88.5, 99, 101, 109, 111, 120), (2.4, 2.2, .8, .9, .35, .35, 1.0, 1.0, 1.8, 2.2, 2.4, 1.6, 1.6, 2.6, 3.0, 1.8, 1.3, .9, .32, .32, 1.0, 1.0, 1.8, 1.6))
    amb += (lp(hingar(), 420) * .058 * ayun * kuat).astype(np.float32)
    amb += (bp(hingar(), 480, 1100) * .019 * (1 + np.sin(2 * np.pi * tt / 5.1))[:, None] * ayun * kuat).astype(np.float32)
    pasir = L((0, 8.5, 10, 52, 54, 66.5, 67.4, 75, 76.5, 81, 82.4), (1, .9, 0, 0, .5, .6, 0, 0, 1.0, 1.3, 0))      # desis pasir
    amb += (bp(hingar(), 2600, 7000) * .0062 * ayun ** 2 * pasir).astype(np.float32)
    del ayun, kuat, pasir
    amb += (bp(hingar(), 90, 420) * .032 * L((0, 37.2, 38.5, 51.5, 52.6, 99.5, 101, 109, 110.5, 120), (0, 0, 1, 1, 0, 0, .8, .8, .5, .4))).astype(np.float32)      # bandar dari jauh
    # hujan: desis lebar, gemuruh rendah, titisan pada bumbung pelepah dan lopak
    h = L((66.9, 67.9, 74.2, 75.25), (0, 1, 1, 0))
    amb += (bp(hingar(), 900, 9000) * .026 * h).astype(np.float32) + (lp(hingar(), 260) * .040 * h).astype(np.float32)
    for _ in range(1500):
        t, d = rng.uniform(67.2, 74.9), rng.uniform(.006, .022)
        q = np.arange(int(SR * .05)) / SR
        f = rng.uniform(500, 1500) if rng.uniform() < .45 else rng.uniform(1800, 5200)
        x = (np.sin(2 * np.pi * f * q * (1 + 2.5 * q)) + .5 * rng.normal(size=len(q))) * np.exp(-q / d) * np.clip(q / .0006, 0, 1)
        place(amb, x, t, .020 * rng.uniform(.15, 1) ** 2 * float(np.interp(t, (67.2, 68, 74.2, 75), (0, 1, 1, 0))), rng.uniform(-1, 1))
    for t, g, d in ((67.35, .30, 2.6), (73.88, .20, 2.2)):     # guruh jauh, di celah ayat
        q = np.arange(int(SR * d * 1.6)) / SR
        gulung = np.clip(.45 + .55 * np.interp(q, np.arange(0, d * 1.6 + .2, .14), rng.uniform(0, 1.3, int((d * 1.6 + .2) / .14) + 2)[:len(np.arange(0, d * 1.6 + .2, .14))]), 0, 1.4)
        place(amb, lp(rng.normal(size=len(q)), 130, 3) * 6 * gulung * np.clip(q / .10, 0, 1) * np.exp(-q / (d * .42)), t, g * .55, rng.uniform(-.3, .3))
    # burung: Madinah pagi, dan Badar hari ini
    for awal, tamat, n, w in ((10.6, 22.0, 15, .9), (38.2, 46, 6, .55), (100.8, 109.4, 9, .7), (111, 118, 5, .5)):
        for _ in range(n):
            q = np.arange(int(SR * rng.uniform(.07, .15)))
            q = q / len(q)
            f = rng.uniform(2700, 4300) * (1 + rng.uniform(-.2, .24) * q + .05 * np.sin(2 * np.pi * rng.uniform(2, 5) * q))
            c = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q) ** 1.5
            t, p, k = rng.uniform(awal, tamat), rng.uniform(-.9, .9), w * rng.uniform(.008, .018)
            for r in range(int(rng.integers(2, 5))):
                place(amb, c, t + r * .17, k, p)
    return dict(latar=gema(amb, 1.6, 5000, .15, .02, 16))


def kesan():
    """Garis laluan, kiraan tentera, label, kad angka dan desir pertukaran babak."""
    fx = np.zeros((N, 2), np.float32)
    tt = np.arange(N) / SR
    H = lambda s: 440 * 2 ** ((m(s) - 69) / 12)
    # garis laluan Madinah -> Badar: desir meninggi, satu nada lembut setiap 30 km, loceng ketika tiba
    u = np.clip((tt - KM[0]) / (KM[1] - KM[0]), 0, 1)
    g = .55 * u + .45 * u * u * (3 - 2 * u)                  # sama dengan maju() dalam gabung.py
    v = np.maximum(np.gradient(g), 0)
    v = uniform_filter1d(v / v.max(), SR // 4)
    a = hingar(1)
    fx += ((bp(a, 900, 2200) * (1 - g) + bp(a, 2200, 6500) * g) * v * .022)[:, None].astype(np.float32)
    ph = 2 * np.pi * np.cumsum(146.8 * 2 ** (g * 1.5)) / SR
    fx += ((np.sin(ph) + .4 * np.sin(2 * ph)) * v ** .7 * .014)[:, None].astype(np.float32)
    for k, s in enumerate(('D5', 'F#5', 'G5', 'A5')):
        place(fx, loceng(H(s), .4), float(tt[np.argmax(g >= (k + 1) / 5)]), .034, -.5 + .25 * k)
    for s, w, p in (('D5', .05, -.3), ('A5', .045, .3), ('D6', .05, 0), ('F#6', .022, .1)):
        place(fx, loceng(H(s), 1.6), KM[1], w, p)
    # kiraan: butiran nada kecil ketika penanda menyala; 313 terang, 1,000 lebih rendah dan lebih padat
    for (a0, z0), n, nada, w, d in (((53.35, 56.60), 26, ('D5', 'F#5', 'A5', 'D6'), .017, .16), ((59.05, 61.90), 34, ('D4', 'Eb4', 'G4', 'Bb4'), .022, .14)):
        for i in range(n):
            place(fx, loceng(H(nada[i % 4]), d), a0 + (z0 - a0) * (i / n) ** .8, w * (.5 + .5 * i / n), .75 * math.sin(i * 2.4))
    q = np.arange(int(SR * 3.6)) / SR
    place(fx, lp(rng.normal(size=len(q)), 190, 3) * 3 * np.sin(np.pi * np.clip(q / 3.6, 0, 1)) ** 1.4, 58.75, .13, 0)      # gemuruh jauh ketika barisan Quraisy muncul
    # label dan kad
    for t, p, k in ((11.9, 0, 1), (17.3, .5, .8), (23.5, .6, 1), (25.3, -.4, 1), (39.1, .1, 1), (saat(4, 30.90), -.5, 1.2), (saat(4, 34.60), .1, 1.2), (107.7, .4, 1)):
        for i, s in enumerate(('A5', 'D6')):
            place(fx, loceng(H(s), 1.0), t + .02 + .10 * i, .024 * k, p)
    for t, s in ((saat(10, 74.90), 'G4'), (saat(10, 78.40), 'Bb4'), (saat(10, 80.10), 'D5')):
        place(fx, loceng(H(s), 1.5, .02), t, .036, 0)
    # desir sebelum pertukaran babak (tamat tepat pada potongan)
    for t, d, k in ((10, 1.3, .046), (22.5, 1.2, .050), (37.5, 1.3, .052), (52.5, 1.3, .052), (67.5, .8, .034), (100, 1.4, .020), (110, 1.4, .044)):
        q = np.arange(int(SR * d))
        q = q / len(q)
        a = rng.normal(size=len(q))
        place(fx, (bp(a, 350, 1500) * (1 - q) + bp(a, 1500, 6000) * q) * q ** 2.4 * np.clip((1 - q) * 25, 0, 1), t - d, k * 1.4)
    for t, d, k in ((75.0, 1.1, .060), (81.25, 2.6, .100)):    # tarikan nafas panjang sebelum fajar dan sebelum bantuan Allah
        q = np.arange(int(SR * d))
        q = q / len(q)
        a = rng.normal(size=len(q))
        place(fx, (lp(a, 500) * 2.2 * (1 - q) + bp(a, 500, 2600) * q) * q ** 3 * np.clip((1 - q) * 14, 0, 1), t - d, k)
    return dict(fx=gema(fx, 2.2, 5600, .30, .015, 17) * np.interp(tt, (86.6, 87.5, 98.4, 98.6), (1, 0, 0, 1))[:, None].astype(np.float32))


def dentuman():
    x = np.zeros((N, 2), np.float32)
    q = np.arange(int(SR * 3.4)) / SR
    f = 41 * (1 + .9 * np.exp(-q / .05))
    for t, a in HENTAM:
        place(x, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q / .75) + .5 * lp(rng.normal(size=len(q)), 120, 3) * 3 * np.exp(-q / .5)) * np.clip(q / .006, 0, 1), t, .42 * a, 0)
    return dict(dentum=gema(x, 4.2, 900, .40, .02, 18))


# sasaran RMS (dB) setiap bar; None = diam
_ = None
SASARAN = dict(
    vokal=[-20.5, -21, -20.5, -19, -20.5, -20, -19.5, -19, -19.5, -20.5, -19.5, -19, -18.5, -17.5, -17.5, -21, -21, -21, -20.5, -20.5, -20.5, -21.5, -20.5, -19.5, -18.5, -17.5, -25,
           -26, -26, -25, -20.5, -18.5, -16.8, -17.5, -21.5, _, _, _, _, _, -24, -23.5, -23.5, -23.5, -18.8, -18, -17.2, -18.2],
    lagu=[-25, -24, -23, -21.5, -22, -21.5, -21.5, -21, -21.5, -23.5, -22, -21.5, -21, -19.5, -19.5, -24, -23.5, -23.5, -23, -23, -23.5, -27, -25, -23.5, -21.5, -20.5, _,
          -30, -29, -28, -25, -21.5, -19.5, -19.5, -24, _, _, _, _, _, -26.5, -26, -26, -26.5, -20.5, -19.8, -19, -20],
    denyut=[_] * 9 + [-29, -27, -26, -25.5, -24.5, -26] + [_] * 6 + [-28, -27, -26, -24.5, -23.5, _] + [_] * 3 + [-27, -24.5, -23] + [_] * 15,
    rebana=[_] * 9 + [-29, -25.5, -23, -22.5, -21, -23] + [_, _, -32, -31, -31, _, _] + [-27, -25, -22.5, -21, _] + [_] * 3 + [-25, -21.5, -20.5] + [_] * 12 + [-31, -30, _])
GAIN = dict(dram=.40, latar=1.45, fx=.95, dentum=.62)
STEM = ('vokal', 'lagu', 'denyut', 'rebana', 'dram', 'latar', 'fx', 'dentum')
assert all(len(v) == NB for v in SASARAN.values()), {k: len(v) for k, v in SASARAN.items()}


def rms(v, a):
    return 20 * math.log10(max(1e-6, math.sqrt(np.mean(v[int(a * 2.5 * SR):int((a + 1) * 2.5 * SR)].astype(np.float64) ** 2))))


def ride(x, target):
    r = [rms(x, i) for i in range(NB)]
    pts = [(i * 2.5 + 1.25, max(-28, min(28, t - q))) for i, (t, q) in enumerate(zip(target, r)) if t is not None and q > -66]
    if not pts:                                                # kumpulan ini tidak dimainkan dalam lagu ini
        return x
    return x * (10 ** (np.interp(np.arange(N) / SR, *zip(*pts)) / 20))[:, None].astype(np.float32)


def main():
    """Setiap kumpulan stem dibuat berasingan (boleh dijalankan serentak dalam proses lain), kemudian 'ukur'."""
    global rng
    keluar = sys.argv[1]
    os.makedirs(keluar, exist_ok=True)
    kumpulan = dict(koir=koir, gendang=gendang, latar=latar, kesan=kesan, dentuman=dentuman)
    for k in sys.argv[2:] or (*kumpulan, 'ukur'):
        rng = np.random.default_rng(624 + (*kumpulan, 'ukur').index(k))
        if k in kumpulan:
            for n, v in kumpulan[k]().items():
                v = ride(shelf(v, 3600, 2.5) if n in ('vokal', 'lagu') else v, SASARAN[n]) if n in SASARAN else GAIN[n] * v
                wavfile.write(f'{keluar}/{n}.wav', SR, v.astype(np.float32))
            continue
        x = np.zeros((N, 2), np.float32)
        for a0 in (0, 24):
            print('>> bar     ' + ' '.join(f'{b:>4}' for b in range(a0, a0 + 24)))
            for n in STEM:
                v = wavfile.read(f'{keluar}/{n}.wav')[1]
                print(f'>> {n:7s} ' + ' '.join(f'{rms(v, a):4.0f}' for a in range(a0, a0 + 24)))
                x += v if a0 == 0 else 0
            print('>> JUMLAH  ' + ' '.join(f'{rms(x, a):4.0f}' for a in range(a0, a0 + 24)))


if __name__ == '__main__':
    main()
