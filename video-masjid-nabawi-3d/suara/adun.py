"""Adun narasi dengan muzik dan kesan bunyi (60.0 s, 48 kHz stereo, -14.2 LUFS).
python suara/adun.py <folder_stem> <keluar.wav> [folder_rakaman] [--tanpa-suara]
<folder_stem> ialah keluaran suara/muzik.py. Muzik turun hanya semasa suara berbunyi, paling banyak pada jalur pertuturan."""
import glob
import json
import math
import os
import subprocess
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, firwin

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SINI)
from muzik import N, SR, bp, hp, kweight, limit, lp, lufs, shelf, tpeak  # noqa: E402

LUFS_SUARA, JARAK = -15.0, 11.5                             # aras suara; jarak suara di atas muzik (LU)
MASUK, LEPAS = .26, .46                                     # saat muzik turun sebelum suara, dan naik semula selepasnya
STEM = ('vokal', 'lagu', 'rebana', 'dram', 'bina', 'latar', 'fx')


def db(v):
    return 20 * np.log10(np.maximum(v, 1e-9))


def aras(x):
    """Kelantangan (LUFS tanpa pintu) bagi satu keratan mono atau stereo."""
    p = np.mean(kweight(x) ** 2, 0)
    return -.691 + 10 * math.log10(max(1e-12, 2 * p if x.ndim == 1 else p.sum()))


def baca(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)


def potong(x, bil):
    """Pecahkan satu ayat kepada `bil` frasa pada jeda terpanjang, buang senyap di hujung."""
    h = int(.01 * SR)
    e = db(np.sqrt(np.array([np.mean(x[i:i + h] ** 2) for i in range(0, len(x) - h, h)])))
    ada = np.flatnonzero(e > e.max() - 42)
    jeda = sorted(np.argsort(np.diff(ada))[::-1][:bil - 1]) if bil > 1 else []
    mula, tamat = [ada[0]] + [ada[j + 1] for j in jeda], [ada[j] for j in jeda] + [ada[-1]]
    out = []
    for a, b in zip(mula, tamat):
        y = x[max(0, a * h - int(.03 * SR)):(b + 1) * h + int(.09 * SR)].copy()
        k, l = int(.012 * SR), int(.06 * SR)
        y[:k] *= np.linspace(0, 1, k)
        y[-l:] *= np.cos(np.linspace(0, np.pi / 2, l)) ** 2
        out.append(y)
    return out


def proses(x):
    """Bersihkan gemuruh, cerahkan sebutan, ratakan aras (mampatan 3:1)."""
    x = hp(x, 78)
    x = shelf(x - .22 * bp(x, 220, 420), 3600, 2.5)
    e = db(np.sqrt(np.maximum(lp(x ** 2, 14, 1), 1e-12)))
    g = -np.maximum(0, e - (np.percentile(e, 92) - 9)) * (1 - 1 / 3)
    return x * 10 ** (lp(g, 18, 1) / 20)


def jalur(x):
    """Pisah tiga jalur yang apabila dijumlahkan kembali tepat kepada asal."""
    f = lambda c, n: np.stack([fftconvolve(x[:, k], firwin(n, c, fs=SR), 'same') for k in (0, 1)], 1)
    r, t = f(230, 4097), f(5200, 513)
    return r, t - r, x - t


def lengkung(frasa, dalam):
    """Keluk turun muzik (dB, negatif) bagi setiap sampel."""
    t, g = np.arange(N) / SR, np.zeros(N)
    for (a, b), d in zip(frasa, dalam):
        u = np.clip((t - (a - MASUK)) / MASUK, 0, 1) * np.clip(((b + LEPAS) - t) / LEPAS, 0, 1)
        g = np.minimum(g, -d * (.5 - .5 * np.cos(np.pi * u)))
    return g


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith('--')]
    stem, keluar = arg[0], arg[1]
    rakaman = arg[2] if len(arg) > 2 else f'{SINI}/rakaman'
    D = json.load(open(f'{SINI}/narasi.json', encoding='utf-8'))
    latar = shelf(hp(sum(wavfile.read(f'{stem}/{k}.wav')[1].astype(np.float64) for k in STEM), 30), 3200, 1.6)
    pudar, k = np.ones(N), int(1.5 * SR)
    pudar[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.5
    latar *= pudar[:, None]
    latar *= 10 ** ((-14.2 - lufs(latar)) / 20)
    vo, F, nama, dalam = np.zeros(N), [], [], []
    if '--tanpa-suara' not in sys.argv:
        for i, a in enumerate(D['ayat'], 1):
            fail = sorted(glob.glob(f'{rakaman}/ayat-{i}.*'))    # mp3, wav atau m4a
            for fr, y in zip(a['frasa'], potong(proses(baca(fail[0])), len(a['frasa']))):
                y = y * 10 ** ((LUFS_SUARA - aras(y)) / 20)
                s = int((fr['mula'] - .03) * SR)
                y = y[:N - s]
                vo[s:s + len(y)] += y
                F.append((fr['mula'], fr['mula'] + (len(y) - .12 * SR) / SR))
                nama.append(fr['teks'])
        for (_, b), (a, _), n in zip(F, F[1:] + [(59.8, 0)], nama):
            if b > a - .1:
                print(f'>> AMARAN: "{n}" tamat {b:.2f}s, bertindih dengan frasa seterusnya atau penghujung video ({a:.2f}s)')
        dalam = [float(np.clip(aras(latar[int(a * SR):int(b * SR)]) - (LUFS_SUARA - JARAK), 4, 14.5)) for a, b in F]
        r, t, a = jalur(latar)
        G = lengkung(F, dalam)
        turun = lambda x, p: x * 10 ** (np.maximum(G * p, -20) / 20)[:, None]
        latar = turun(r, .55) + turun(t, 1.12) + turun(a, .75)
    # gema dewan yang sangat halus supaya suara duduk dalam ruang yang sama dengan koir
    q = np.arange(int(1.1 * SR)) / SR
    rng = np.random.default_rng(622)
    gema = np.stack([fftconvolve(vo, hp(lp(rng.normal(size=len(q)), 4600), 320) * np.exp(-q / .19) * (q > .018) * .0145)[:N] for _ in (0, 1)], 1)
    suara = vo[:, None] + gema
    x = latar + suara
    g = 1.0
    for _ in range(4):
        g *= 10 ** ((-14.2 - lufs(limit(x * g))) / 20)
    y = limit(x * g)
    assert len(y) == N
    wavfile.write(keluar, SR, (np.clip(y, -1, 1) * 32767 + rng.uniform(-.5, .5, y.shape)).astype(np.int16))
    print(f'>> LUFS {lufs(y):.2f}  puncak {tpeak(y):.2f} dBTP  gain {float(db(g)):+.1f} dB  penghad menurunkan paling banyak {float(db(np.min(np.abs(y).max(1)[np.abs(x).max(1) > .3] / (np.abs(x * g).max(1)[np.abs(x).max(1) > .3])))):.1f} dB')
    for i, (f, n) in enumerate(zip(F, nama)):
        lu = [aras(v[int(f[0] * SR):int(f[1] * SR)]) + float(db(g)) for v in (suara, latar)]
        print(f'>> {f[0]:5.2f}-{f[1]:5.2f}s  suara {lu[0]:6.1f}  latar {lu[1]:6.1f}  jarak {lu[0] - lu[1]:4.1f} LU  (turun {dalam[i]:4.1f} dB)  {n}')
    if F:
        for nm, v in (('suara', suara), ('latar', latar)):
            wavfile.write(keluar.replace('.wav', f'.{nm}.wav'), SR, (np.clip(v * g, -1, 1) * 32767).astype(np.int16))


if __name__ == '__main__':
    main()
