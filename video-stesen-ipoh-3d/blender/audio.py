"""Muzik asal + kesan bunyi, 30.0 s, 48 kHz stereo.
python audio.py acara.json keluar.wav [folder_stem]
96 BPM: 1 bar = 2.5 s, jadi setiap syot 5 s = 2 bar. Alat muzik: FluidSynth + FluidR3 GM (lesen MIT)."""
import json, math, os, subprocess, sys, tempfile
import numpy as np
import mido
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

SR, DUR, BEAT = 48000, 30.0, 0.625
N = int(SR * DUR)
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
rng = np.random.default_rng(1917)
KEY = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def m(s):
    return 12 * (int(s[-1]) + 1) + KEY[s[0]] + (1 if '#' in s else 0)


def T(b, q=0.0):
    return b * 4 * BEAT + q * BEAT


# ------------------------------------------------------------------ MIDI -> stem
def render(tracks, gain=.55, human=.006):
    mf = mido.MidiFile(ticks_per_beat=960)
    tk = lambda t: max(0, int(round(t / BEAT * 960)))
    for ch, (prog, notes, cc, pan) in tracks.items():
        ev = [(0, 0, mido.Message('program_change', channel=ch, program=prog)), (0, 0, mido.Message('control_change', channel=ch, control=10, value=pan)),
              (0, 0, mido.Message('control_change', channel=ch, control=91, value=52))]
        for t, v in cc:
            ev.append((tk(t), 1, mido.Message('control_change', channel=ch, control=11, value=int(max(0, min(127, v))))))
        for t, d, p, v in notes:
            j = rng.normal(0, human)
            v = int(max(1, min(127, v + rng.normal(0, 2.5))))
            ev.append((tk(t + j), 3, mido.Message('note_on', channel=ch, note=p, velocity=v)))
            ev.append((tk(t + j + d), 2, mido.Message('note_off', channel=ch, note=p)))
        ev.sort(key=lambda e: (e[0], e[1]))
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage('set_tempo', tempo=int(BEAT * 1e6)))
        last = 0
        for a, _, msg in ev:
            tr.append(msg.copy(time=a - last))
            last = a
        mf.tracks.append(tr)
    with tempfile.TemporaryDirectory() as td:
        mf.save(f'{td}/a.mid')
        subprocess.run(['fluidsynth', '-ni', '-q', '-g', str(gain), '-r', str(SR), '-o', 'synth.reverb.room-size=0.72', '-o', 'synth.reverb.level=0.55',
                        '-o', 'synth.chorus.active=0', '-O', 'float', '-T', 'wav', '-F', f'{td}/a.wav', SF2, f'{td}/a.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        import warnings
        warnings.simplefilter('ignore')
        sr, x = wavfile.read(f'{td}/a.wav')
    x = x.astype(np.float64)
    return np.vstack([x, np.zeros((max(0, N - len(x)), 2))])[:N]


def ramp(t0, t1, a, b, n=14):
    return [(t0 + (t1 - t0) * i / n, a + (b - a) * i / n) for i in range(n + 1)]


CH = {0: 'D3 A3 D4 F#4', 1: 'B2 F#3 B3 D4 A4', 2: 'D3 A3 D4 F#4', 3: 'C#3 A3 C#4 E4', 4: 'B2 F#3 B3 D4 F#4', 5: 'G2 D3 B3 D4 G4', 6: 'F#2 D3 A3 D4 A4'}
SEQ = [(b, 0, 4, c.split()) for b, c in CH.items()] + [
    (7, 0, 2, 'G2 D3 B3 D4 G4'.split()), (7, 2, 2, 'A2 E3 A3 C#4 E4 A4'.split()),
    (8, 0, 4, 'D3 A3 D4 F#4 A4 D5'.split()), (9, 0, 2, 'C#3 A3 E4 A4 C#5'.split()), (9, 2, 2, 'B2 F#3 D4 F#4 B4'.split()),
    (10, 0, 2, 'G2 D3 B3 D4'.split()), (10, 2, 2, 'A2 E3 C#4 E4'.split()), (11, 0, 4, 'D2 A2 D3 F#3 A3 D4 F#4'.split())]
ROOT = {0: 'D', 1: 'B', 2: 'D', 3: 'C#', 4: 'B', 5: 'G', 6: 'F#'}


def chord_at(t):
    r = SEQ[0]
    for s in SEQ:
        if T(s[0], s[1]) <= t + 1e-6:
            r = s
    return [m(x) for x in r[3]]


def music():
    lev = {0: 44, 1: 50, 2: 46, 3: 50, 4: 58, 5: 64, 6: 70, 7: 84, 8: 104, 9: 104, 10: 58, 11: 76}
    pad = [(T(b, q), n * BEAT * 1.02, m(x), lev[b]) for b, q, n, c in SEQ for x in c]
    cc = ramp(0, 2.4, 18, 84) + ramp(5, 15, 84, 100) + ramp(15, 19.66, 92, 127) + ramp(19.69, 19.92, 104, 34, 4) + [(19.98, 122)] + ramp(24.6, 25.3, 118, 74, 6) + ramp(27.4, 28.2, 80, 112, 6) + ramp(28.8, 29.9, 110, 20, 8)
    # ostinato cello/bas (8ths) dan biola (16ths)
    ost, vio, bas = [], [], []
    for b in range(2, 10):
        for i in range(8):
            if b == 7 and i == 7:
                continue                                     # hela nafas sebelum kemuncak 20.0 s
            t = T(b, i / 2)
            c = chord_at(t)
            root = c[0]
            p = [root, root, root + 7, root, root + 12, root, root + 7, root][i]
            v = (56 + 5 * (b - 2)) + (14 if i % 4 == 0 else 0)
            ost.append((t, .17, p, v))
            if i % 4 == 0:
                bas.append((t, .5, root - 12 if root - 12 >= 28 else root, v))
        if b >= 4:
            up = sorted({p + 12 for p in chord_at(T(b))[-3:]} | {p + 24 for p in chord_at(T(b))[-3:-1]})
            for i in range(14 if b == 7 else 16):
                t = T(b, i / 4)
                c = sorted({p + 12 for p in chord_at(t)[-3:]} | {p + 24 for p in chord_at(t)[-3:-1]})
                k = [0, 2, 1, 3, 2, 4, 3, 2][i % 8] % len(c)
                vio.append((t, .115, c[k], 40 + 6 * (b - 4) + (12 if i % 4 == 0 else 0)))
    trem = [(T(6), 4 * BEAT, m(x), 70) for x in ('A4', 'D5', 'F#5')] + [(T(7), 2 * BEAT, m(x), 82) for x in ('B4', 'D5', 'G5')] + [(T(7, 2), 1.5 * BEAT, m(x), 96) for x in ('C#5', 'E5', 'A5')]
    # tema: A . D | F# --- | E . C# | D B
    th = [(8, 0, 1.45, 'A4'), (8, 1.5, .5, 'D5'), (8, 2, 2, 'F#5'), (9, 0, 1.45, 'E5'), (9, 1.5, .5, 'C#5'), (9, 2, 1, 'D5'), (9, 3, 1, 'B4')]
    theme = [(T(b, q), n * BEAT * .97, m(x), 112) for b, q, n, x in th]
    gesek = {0: (48, pad, cc, 64), 1: (44, trem, ramp(15, 19.66, 26, 118) + ramp(19.69, 19.92, 90, 20, 4), 74), 2: (48, ost, [(0, 104)], 82), 3: (43, bas, [(0, 110)], 70),
             4: (48, vio, [(0, 96)], 44), 5: (48, [(t, d, p + 12, v - 6) for t, d, p, v in theme] + [(t, d, p, v - 12) for t, d, p, v in theme], [(0, 122)], 48)}
    hint = [(T(3), 2 * BEAT, m('A3'), 52), (T(3, 2), 2 * BEAT, m('C#4'), 54), (T(4), 2 * BEAT, m('D4'), 60), (T(4, 2), 2 * BEAT, m('F#4'), 62), (T(5), 2 * BEAT, m('G4'), 66), (T(5, 2), 2 * BEAT, m('D4'), 62),
            (T(6), 2 * BEAT, m('A4'), 76), (T(6, 2), 2 * BEAT, m('F#4'), 76), (T(7), 2 * BEAT, m('B4'), 88), (T(7, 2), 1.5 * BEAT, m('C#5'), 98)]
    end = [(T(11), 3.6 * BEAT, m(x), 62) for x in ('D3', 'A3', 'D4', 'F#4')]
    low = [(T(8), 4 * BEAT, m('D2'), 104), (T(8), 4 * BEAT, m('A2'), 96), (T(9), 2 * BEAT, m('C#2') + 0, 100), (T(9), 2 * BEAT, m('A2'), 94), (T(9, 2), 2 * BEAT, m('B1'), 102), (T(9, 2), 2 * BEAT, m('F#2'), 94), (T(11), 3.5 * BEAT, m('D2'), 66)]
    choir = [(T(b, q), n * BEAT, m(x) + 12, {6: 58, 7: 74, 8: 92, 9: 90, 11: 62}[b]) for b, q, n, c in SEQ if b in (6, 7, 8, 9, 11) for x in c[-3:]]
    tiup = {0: (60, hint + theme + end, [(0, 100)] + ramp(15, 19.66, 92, 124) + ramp(19.69, 19.92, 96, 30, 4) + [(19.98, 124)] + ramp(27.5, 28.1, 70, 104, 6) + ramp(28.6, 29.9, 100, 20, 8), 54),
            1: (57, low, [(0, 112)] + ramp(27.5, 28.1, 70, 100, 6) + ramp(28.6, 29.9, 96, 20, 8), 76),
            2: (52, choir, ramp(15, 19.66, 40, 112) + ramp(19.69, 19.92, 90, 30, 4) + [(19.98, 116)] + ramp(27.5, 28.3, 60, 108, 6) + ramp(28.6, 29.9, 104, 20, 8), 64),
            3: (56, [(t, d, p, 84) for t, d, p, v in theme], [(0, 88)], 78)}
    # petik: harpa, piano, marimba (rentak tukang), selesta/glokenspiel
    harp = []
    for b, ns in ((0, 'D3 A3 D4 F#4 A4 F#4 D4 A3'), (1, 'B2 F#3 B3 D4 A4 F#4 D4 B3')):
        harp += [(T(b, i / 2), 1.4, m(x), 60 + 4 * (i in (0, 4))) for i, x in enumerate(ns.split())]
    harp += [(T(10, i / 4), 1.2, m(x), 58) for i, x in enumerate('G2 D3 G3 B3 D4 G4 B4 D5 A2 E3 A3 C#4 E4 A4 C#5 E5'.split())]
    harp += [(T(11, i / 6), 2.2, m(x), 66 - i) for i, x in enumerate('D3 A3 D4 F#4 A4 D5 F#5 A5 D6'.split())]
    piano = [(T(0, 1), 1.0, m('A4'), 58), (T(0, 2.5), .4, m('D5'), 56), (T(0, 3), 1.6, m('F#5'), 62), (T(1, 1), 1.0, m('E5'), 58), (T(1, 2.5), .4, m('C#5'), 52), (T(1, 3), 1.2, m('D5'), 58),
             (T(10), .9, m('B4'), 60), (T(10, 1), .9, m('D5'), 60), (T(10, 2), .9, m('C#5'), 60), (T(10, 3), .9, m('E5'), 64)] + [(T(11), 2.4, m(x), 70) for x in ('D3', 'D5', 'F#5', 'A5')]
    mar = []
    pat = [1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1]
    for b in range(2, 8):
        for i in range(14 if b == 7 else 16):
            if pat[i]:
                t = T(b, i / 4)
                c = chord_at(t)
                sc = sorted({(p % 12) + 72 for p in c} | {(p % 12) + 60 for p in c})
                mar.append((t, .2, sc[(i * 3 + b) % len(sc)], 50 + 4 * (b - 2) + (12 if i % 4 == 0 else 0)))
    glo = [(17.35 + .2 * j, .9, m(x), 62 + 3 * j) for j, x in enumerate('D5 E5 F#5 A5 B5 D6 E6 F#6 A6 B6'.split())] + [(19.6, 1.5, m('D7'), 92)]
    glo += [(20.15 + .15 * j, .8, m(x), 70 - 2 * j) for j, x in enumerate('D7 A6 F#6 D6 A6 F#6 D6 A5'.split())]
    cel = [(25.35 + .3125 * i, 1.8, m(x), 84 - i) for i, x in enumerate('D5 F#5 A5 B5 C#6 E6 A6'.split())] + [(T(11), 2.4, m('D6'), 80), (T(11), 2.4, m('A6'), 64)]
    petik = {0: (46, harp, [(0, 112)], 40), 1: (0, piano, [(0, 104)], 64), 2: (12, mar, [(0, 104)], 88), 3: (9, glo, [(0, 84)], 80), 4: (8, cel, [(0, 120)], 58),
             5: (14, [(T(8), 3.5, m('D4'), 74), (T(11), 2.4, m('D4'), 66)], [(0, 96)], 64)}
    # gendang
    tai, tom, tim, kit = [], [], [], []
    for b in range(2, 10):
        g = 58 + 6 * (b - 2)
        for q, a in ((0, 14), (1.5, -4), (2, 6), (3, -2), (3.5, 2)):
            if b == 7 and q > 3:
                continue
            lo = q in (0, 2)
            tai.append((T(b, q), .5, 38 if lo else 60, min(122, g + a)))
            tom.append((T(b, q), .4, 45 if lo else 55, min(118, g + a - 4)))   # 109 Hz (A) & 146 Hz (D): jelas pada speaker kecil
    for i in range(16):                                      # roll menuju kemuncak
        tim.append((T(7, 1.5 + i * .125), .12, m('A2'), 40 + 4.4 * i))
    tim += [(T(8), 1.2, m('D2') + 12, 118), (T(8, 2), .6, m('A2'), 92), (T(9), .8, m('A2'), 104), (T(9, 2), .8, m('B2'), 104), (T(9, 3.5), .3, m('A2'), 84), (T(11), 2, m('D2') + 12, 66)]
    for b in range(4, 10):
        for q in (0, .75, 1, 1.5, 2, 2.75, 3, 3.25, 3.5, 3.75):
            if b == 7 and q > 3.3:
                continue
            kit.append((T(b, q), .1, 38, 26 + 5 * (b - 4) + (12 if q in (1, 3) else 0)))
    kit += [(T(7, 2 + i * .125), .08, 38, 34 + 5.6 * i) for i in range(12)]
    for b in range(2, 10):
        kit += [(T(b, i / 4), .06, 70, 30 + 3 * (b - 2) + (10 if i % 2 == 0 else 0)) for i in range(14 if b == 7 else 16)]
    kit += [(T(b), 1, 36, v) for b, v in ((2, 88), (4, 92), (6, 98), (8, 118), (9, 100), (11, 70))] + [(T(2), 2, 59, 58), (T(4), 2, 57, 56), (T(6), 2, 59, 66), (T(8), 3, 59, 112), (T(8), 3, 57, 96), (T(9, 2), 2, 57, 74), (T(11), 2.4, 59, 46)]   # 57/59 = simbal konsert (49 dalam set ini ialah timpani)
    gendang = {0: (116, tai, [(0, 100)], 60), 2: (117, tom, [(0, 112)], 68), 1: (47, tim, [(0, 118)], 68), 9: (48, kit, [(0, 98)], 64)}
    return dict(gesek=render(gesek), tiup=render(tiup), petik=render(petik, human=.004), gendang=render(gendang, human=.003))


# ------------------------------------------------------------------ kesan bunyi
def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, min(hi, SR * .49)], 'band', fs=SR, output='sos'), x, axis=0)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)


def hit(kind, v):
    q = np.random.default_rng(hash_(kind, v))
    n = int(SR * .4)
    t = np.arange(n) / SR
    ns = q.normal(size=n)
    k = q.uniform(.88, 1.14)
    e = lambda d: np.exp(-t / d)
    if kind == 'bata':
        x = 1.1 * bp(ns, 900, 4200) * e(.018) + .32 * np.sin(2 * np.pi * 640 * k * t) * e(.016) + .2 * np.sin(2 * np.pi * 1170 * k * t) * e(.011)
    elif kind == 'batu':
        x = .85 * np.sin(2 * np.pi * (92 * k * t + 5 * (1 - e(.03)))) * e(.085) + 1.0 * bp(ns, 220, 1500) * e(.035) + .35 * bp(ns, 1500, 4000) * e(.010)
    elif kind == 'kayu':
        x = .5 * np.sin(2 * np.pi * 392 * k * t) * e(.04) + .34 * np.sin(2 * np.pi * 815 * k * t) * e(.026) + .16 * np.sin(2 * np.pi * 1370 * k * t) * e(.015) + .5 * bp(ns, 600, 3200) * e(.007)
    elif kind == 'genting':
        x = 1.0 * bp(ns, 1700, 6500) * e(.022) + .25 * np.sin(2 * np.pi * 2150 * k * t) * e(.02)
    elif kind == 'ketik':
        x = .9 * bp(ns, 2600, 8000) * e(.007)
    elif kind == 'kapur':
        x = .8 * bp(ns, 2400, 7600) * (1 - e(.02)) * e(.07)
    else:                                                    # besi: tukul
        x = sum(a * np.sin(2 * np.pi * f * k * t + p) * e(d) for f, a, d, p in ((1240, .5, .12, 0), (2710, .34, .07, 1), (4390, .2, .045, 2), (6120, .1, .03, 3))) + .6 * bp(ns, 2000, 7000) * e(.004)
    x[-400:] *= np.linspace(1, 0, 400)
    return x


def hash_(k, v):
    return sum(ord(c) * (i + 7) for i, c in enumerate(k)) * 100 + v


KIND = dict(dinding='bata', gendang='bata', cengkerang='bata', longgokbata='bata', batu='batu', kornis='batu', blok='batu', turet='batu', cucur='batu', cucur8='batu', lengkung='batu', pedimen='batu', alas='batu', tiang='batu',
            kubah='batu', chattri='batu', asas='batu', serlian='batu', pendakap='ketik', perancah='kayu', kekuda='kayu', acuan='kayu', rusuk='kayu', gelang='kayu', kayu='kayu', pancang='kayu', derik='kayu', pondok='kayu',
            genting='genting', perabung='genting', tingkap='ketik', susur='ketik', hias='ketik', kapur='kapur', timbunan='kapur', tianglampu='ketik')
LEV = dict(bata=.30, batu=.42, kayu=.30, genting=.26, ketik=.16, kapur=.22, besi=.12)


def place(mix, x, t, g, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= N:
        return
    x = x[:N - i]
    a = (pan + 1) * math.pi / 4
    mix[i:i + len(x), 0] += g * math.cos(a) * 1.41 * x
    mix[i:i + len(x), 1] += g * math.sin(a) * 1.41 * x


def sfx(D):
    bina, amb = np.zeros((N, 2)), np.zeros((N, 2))
    bank = {k: [hit(k, v) for v in range(8)] for k in LEV}
    ev = [e for e in D['acara'] if e[1] in KIND and not (e[2] == 'buang' and e[1] in ('cengkerang', 'kapur', 'rusuk', 'gelang', 'pancang'))]
    times = {k: np.array([e[0] for e in ev if KIND[e[1]] == k]) for k in LEV}
    for t, nm, act, az, dist, z in ev:
        k = KIND[nm]
        dens = np.sum(np.abs(times[k] - t) < .08)
        g = LEV[k] / (1 + (dist / 34) ** 1.3) / (dens ** .62) * (1 if abs(az) < 55 else .45) * (.7 if act == 'buang' else 1)
        place(bina, bank[k][int(rng.integers(8))], t, g * rng.uniform(.75, 1.15), max(-.85, min(.85, az / 42)))
    for b in range(2, 8):                                    # tukul besi pada ketukan luar
        for q, a in ((.5, .8), (1.5, 1), (2.75, .6), (3.5, 1)):
            place(bina, bank['besi'][(b * 3 + int(q * 4)) % 8], T(b, q), LEV['besi'] * a * (.8 if b < 4 else 1), .55 if (b + int(q)) % 2 else -.5)
    # kereta api wap
    tr = np.array([(t, x, az, d) for t, x, az, d in D['keretapi']])
    for lo, hi, lvl in ((0, 5, .20), (20.5, 25, .10)):
        s = tr[(tr[:, 0] >= lo) & (tr[:, 0] < hi)]
        if not len(s):
            continue
        k0, k1 = sorted((s[0, 1] / 4.5, s[-1, 1] / 4.5))
        for i, k in enumerate(np.arange(math.ceil(k0), math.floor(k1))):
            j = np.argmin(np.abs(s[:, 1] - k * 4.5))
            t, _, az, d = s[j]
            n = int(SR * .26)
            q = np.arange(n) / SR
            c = bp(rng.normal(size=n), 180, 1700) * (1 - np.exp(-q / .012)) * np.exp(-q / (.075 if i % 4 else .10))
            place(amb, c, t, lvl * (1.25 if i % 4 == 0 else .8) / (1 + (d / 85) ** 1.5) * 1.6, max(-.8, min(.8, az / 40)))
        rm = lp(rng.normal(size=int((hi - lo) * SR)), 190) * np.hanning(int((hi - lo) * SR))
        place(amb, rm, lo, lvl * 1.1, 0)

    def whistle(t, d, g, pan):
        n = int(SR * (d + .25))
        q = np.arange(n) / SR
        env = np.minimum(1, q / .05) * np.where(q < d, 1, np.exp(-(q - d) / .06))
        vib = 1 + .004 * np.sin(2 * np.pi * 5.2 * q) - .03 * np.exp(-q / .04)
        ph = lambda f: 2 * np.pi * np.cumsum(f * vib) / SR
        x = sum(a * (np.sin(ph(f)) + .28 * np.sin(2 * ph(f)) + .1 * np.sin(3 * ph(f))) for f, a in ((370, .8), (440, .9), (587.3, .7)))
        x = (x + .5 * bp(rng.normal(size=n), 500, 3000)) * env
        place(amb, lp(x, 2600), t, g, pan)
    whistle(.95, .95, .050, -.55)
    whistle(2.15, .32, .042, -.40)
    whistle(23.75, .22, .030, .5)
    whistle(24.06, .55, .032, .45)
    for i in range(15):                                      # burung waktu subuh
        n = int(SR * rng.uniform(.07, .15))
        q = np.arange(n) / n
        f = rng.uniform(2900, 4600) * (1 + rng.uniform(-.22, .26) * q + .05 * np.sin(2 * np.pi * rng.uniform(2, 5) * q))
        c = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q) ** 1.5
        t, p, g = rng.uniform(.1, 4.6), rng.uniform(-.9, .9), rng.uniform(.012, .026)
        for r in range(int(rng.integers(2, 5))):
            place(amb, c, t + r * .17, g, p)
    n = int(5.2 * SR)                                        # cengkerik senja
    q = np.arange(n) / SR
    for f, p, r in ((4180, -.6, 17.0), (4460, .65, 15.2)):
        a = np.clip(np.sin(2 * np.pi * r * q), 0, 1) ** 2 * (np.sin(2 * np.pi * 1.25 * q + p) > -.2) * np.minimum(1, q / 1.5)
        place(amb, np.sin(2 * np.pi * f * q) * lp(a, 90), 24.8, .016, p)
    w = lp(rng.normal(size=(N, 2)), 420) * .05
    tt = np.arange(N) / SR
    amb += w * (.35 + .25 * np.sin(2 * np.pi * tt / 7.3))[:, None] * np.where(tt < 5, 1, np.where(tt > 25, .8, .35))[:, None]
    # hentakan pada pertukaran syot, desir, riser, sapuan putih
    fx = np.zeros((N, 2))
    for t, g in ((5, .40), (10, .34), (15, .34), (20, .62), (27.5, .34)):
        n = int(SR * 1.3)
        q = np.arange(n) / SR
        x = np.sin(2 * np.pi * (41 * q + 1.9 * (1 - np.exp(-q / .05)))) * np.exp(-q / .30) + .25 * lp(rng.normal(size=n), 260) * np.exp(-q / .09)
        place(fx, x, t, g)
    for t, g in ((5, .05), (10, .05), (15, .05), (25, .035)):
        n = int(SR * .55)
        q = np.arange(n) / n
        a = rng.normal(size=n)
        x = bp(a, 400, 1600) * (1 - q) + bp(a, 1600, 6000) * q
        place(fx, x * q ** 2.4, t - .55, g * 2.4)
    n = int(SR * 2.28)
    q = np.arange(n) / n
    a = rng.normal(size=n)
    place(fx, (bp(a, 700, 2400) * (1 - q) + bp(a, 2400, 9000) * q) * q ** 2.6 * np.minimum(1, (1 - q) * 30), 17.6, .15)
    n = int(SR * 3.0)
    q = np.arange(n) / n
    for s in (-1, 1):                                        # sapuan putih bergerak dari tengah ke tepi
        x = bp(rng.normal(size=n), 3200, 9500) * np.sin(np.pi * q) ** 1.4
        for part in range(12):
            i0, i1 = n * part // 12, n * (part + 1) // 12
            place(fx, x[i0:i1], 20.05 + i0 / SR, .045, s * part / 12 * .9)
    for on in D['lampu'][:14]:
        place(bina, bank['ketik'][int(on * 100) % 8], on, .05, 0)
    ir = np.zeros((int(SR * 1.1), 2))                        # gema luar ringkas
    q = np.arange(len(ir)) / SR
    for c in (0, 1):
        ir[:, c] = lp(rng.normal(size=len(ir)), 3800) * np.exp(-q / .22) * (q > .012) * .035
    wet = np.stack([fftconvolve(bina[:, c] + .8 * amb[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
    return dict(bina=bina + wet, latar=amb, fx=fx)


# ------------------------------------------------------------------ adunan & master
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
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = uniform_filter1d(minimum_filter1d(need, 2 * w + 1), w)
    rel = math.exp(-1 / (.09 * SR))
    out, s = np.empty_like(g), 1.0
    for i, v in enumerate(g):                                # lepas perlahan supaya tidak mengepam
        s = v if v < s else 1 - (1 - s) * rel if 1 - (1 - s) * rel < v else v
        out[i] = s
    return x * out[:, None]


# sasaran RMS (dB) bagi setiap bar: muzik di hadapan, bunyi pembinaan sebagai tekstur di belakang
_ = None
TARGET = dict(
    gesek=[-27, -25, -23, -22.5, -21.5, -21, -20, -18.5, -16.5, -16.5, -23, -21],
    tiup=[_, _, _, -27, -26, -25, -23.5, -21, -17.5, -17.5, _, -22.5],
    petik=[-22, -22, -25, -25, -25.5, -25.5, -25.5, -24, _, _, -21.5, -22.5],
    gendang=[_, _, -24.5, -24.5, -24, -24, -23, -21.5, -20.5, -21, _, -31],
    bina=[-29, -28, -25.5, -25.5, -27, -27, -26.5, -27.5, -30, -29, _, _])
GAIN = dict(latar=1.2, fx=.8)


def ride(x, target):
    """Automasi aras: lengkung gain licin (dB) supaya RMS setiap bar menghampiri sasaran."""
    r = [20 * math.log10(max(1e-7, math.sqrt(np.mean(x[int(i * 2.5 * SR):int((i + 1) * 2.5 * SR)] ** 2)))) for i in range(12)]
    pts = [(i * 2.5 + 1.25, max(-26, min(26, t - q))) for i, (t, q) in enumerate(zip(target, r)) if t is not None and q > -62]
    g = np.interp(np.arange(N) / SR, *zip(*pts))
    return x * (10 ** (g / 20))[:, None]


def shelf(x, f=4200, db=4.0):
    """Cerahkan frekuensi tinggi (FluidR3 agak pudar)."""
    return x + (10 ** (db / 20) - 1) * hp(x, f, 1)



def main():
    D = json.load(open(sys.argv[1]))
    st = {**music(), **sfx(D)}
    st = {k: ride(shelf(v) if k in ('gesek', 'petik', 'tiup') else v, TARGET[k]) if k in TARGET else GAIN[k] * v for k, v in st.items()}
    x = sum(st.values())
    x = shelf(hp(x, 28), 3200, 1.6)
    fo = np.ones(N)
    k = int(.95 * SR)
    fo[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.6
    x *= fo[:, None]
    g = 1.0
    for _ in range(4):
        y = limit(x * g)
        L = lufs(y)
        g *= 10 ** ((-14.2 - L) / 20)
    y = limit(x * g)
    assert len(y) == N
    wavfile.write(sys.argv[2], SR, (np.clip(y, -1, 1) * 32767 + rng.uniform(-.5, .5, y.shape)).astype(np.int16))
    print(f'>> LUFS {lufs(y):.2f}  true peak {tpeak(y):.2f} dBTP  panjang {len(y) / SR:.3f} s  gain {20 * math.log10(g):.1f} dB')
    sec = [(i * 2.5, (i + 1) * 2.5) for i in range(12)]
    rms = lambda v, a, b: 20 * math.log10(max(1e-6, math.sqrt(np.mean(v[int(a * SR):int(b * SR)] ** 2))))
    print('>> bar      ' + ' '.join(f'{i + 1:>6}' for i in range(12)))
    for k, v in st.items():
        print(f'>> {k:8s} ' + ' '.join(f'{rms(g * v, a, b):6.1f}' for a, b in sec))
    print(f'>> {"MASTER":8s} ' + ' '.join(f'{rms(y, a, b):6.1f}' for a, b in sec))
    c = np.corrcoef(y[:, 0], y[:, 1])[0, 1]
    mono = np.repeat(y.mean(1, keepdims=True), 2, 1)
    print(f'>> jatuh apabila mono: {lufs(y) - lufs(mono):.1f} LU')
    F = np.abs(np.fft.rfft(y.mean(1))) ** 2
    fq = np.fft.rfftfreq(N, 1 / SR)
    bands = ((28, 80), (80, 250), (250, 800), (800, 2500), (2500, 6000), (6000, 16000))
    tot = F.sum()
    print(f'>> korelasi L/R {c:.2f}  tenaga jalur % ' + ' '.join(f'{a}-{b}:{100 * F[(fq >= a) & (fq < b)].sum() / tot:.1f}' for a, b in bands))
    if len(sys.argv) > 3:
        os.makedirs(sys.argv[3], exist_ok=True)
        for k, v in st.items():
            wavfile.write(f'{sys.argv[3]}/{k}.wav', SR, (np.clip(g * v, -1, 1) * 32767).astype(np.int16))


if __name__ == '__main__':
    main()
