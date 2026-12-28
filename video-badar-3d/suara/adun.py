"""Adunan akhir suara, muzik dan kesan bunyi (120.0 s, 48 kHz stereo, -14.2 LUFS, puncak bawah -1.5 dBTP).
python suara/adun.py <folder_stem> <keluar.wav> [--tanpa-suara]
<folder_stem> ialah keluaran suara/muzik.py. Suara diproses seperti narasi siaran (bersih, hangat, mampat, jelas), kemudian muzik diturunkan
hanya semasa suara berbunyi, paling banyak pada jalur pertuturan, supaya setiap perkataan jelas pada pembesar telefon."""
import json
import math
import os
import subprocess
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, firwin, sosfilt

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SINI)
from muzik import DUR, N, SR, STEM, bp, hp, kweight, limit, lp, lufs, shelf, tpeak  # noqa: E402

JARAK = 12.5                                                # LU suara di atas muzik
MASUK, TAHAN, LEPAS = .28, .22, .55                         # saat muzik turun sebelum suara, kekal rendah selepasnya, dan naik semula


def db(v):
    return 20 * np.log10(np.maximum(v, 1e-9))


def aras(x):
    """Kelantangan (LUFS tanpa pintu) bagi satu keratan mono atau stereo."""
    p = np.mean(kweight(x) ** 2, 0)
    return -.691 + 10 * math.log10(max(1e-12, 2 * p if x.ndim == 1 else p.sum()))


def puncak(x, f, g, q):
    """Penapis loceng (RBJ) pada frekuensi f, g dB."""
    a, w = 10 ** (g / 40), 2 * math.pi * f / SR
    al = math.sin(w) / (2 * q)
    b = np.array([1 + al * a, -2 * math.cos(w), 1 - al * a, 1 + al / a, -2 * math.cos(w), 1 - al / a])
    return sosfilt((b / b[3])[None], x)


def proses(x):
    """Rantaian narasi siaran: buang gemuruh, hangatkan dada suara, kurangkan bunyi kotak, jelaskan konsonan, mampat 2.6:1, jinakkan desis."""
    x = hp(x, 62, 2)
    x = puncak(puncak(puncak(x, 135, 1.6, .8), 380, -1.6, 1.0), 3300, 2.0, .9)
    x = shelf(x, 7000, 1.2)
    e = db(np.sqrt(np.maximum(lp(x ** 2, 22, 1), 1e-12)))
    lebih = np.maximum(0, e - (np.percentile(e, 92) - 9))
    x = x * 10 ** (lp(-lebih * (1 - 1 / 2.6), 16, 1) / 20)
    s = bp(x, 5200, 9500)                                    # desis: rendahkan jalur 5-9.5 kHz hanya apabila menonjol
    es, ex = (db(np.sqrt(np.maximum(lp(v ** 2, 40, 1), 1e-12))) for v in (s, x))
    k = np.clip(es - ex + 11, 0, 7)
    return x - s * (1 - 10 ** (-lp(k, 60, 1) / 20))


def jalur(x):
    """Pisah tiga jalur yang apabila dijumlahkan kembali tepat kepada asal."""
    f = lambda c, n: np.stack([fftconvolve(x[:, k], firwin(n, c, fs=SR), 'same') for k in (0, 1)], 1)
    r, t = f(230, 4097), f(5200, 513)
    return r, t - r, x - t


def suara(latar):
    """Letak setiap ayat pada masanya, rendahkan muzik di bawahnya. Pulangkan (latar, suara, senarai masa)."""
    D = json.load(open(f'{SINI}/narasi.json', encoding='utf-8'))
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{SINI}/{D['rakaman']}", '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    asal, vo, F, t = np.frombuffer(r.stdout, np.float32).astype(np.float64), np.zeros(N), [], np.arange(N) / SR
    for v in D['ayat']:
        y = proses(asal[max(0, int((v['dari'] - .03) * SR)):int((v['hingga'] + .40) * SR)])
        k, l = int(.012 * SR), int(.07 * SR)
        y[:k] *= np.linspace(0, 1, k)
        y[-l:] *= np.cos(np.linspace(0, np.pi / 2, l)) ** 2
        s = int((v['mula'] - min(.03, v['dari'])) * SR)
        y *= 10 ** ((v['aras'] - aras(y[:int((v['hingga'] - v['dari']) * SR)])) / 20)
        vo[s:s + len(y)] += y
        F.append((v['mula'], v['mula'] + v['hingga'] - v['dari'], v))
    for (_, b, v), (a, _, _) in zip(F, F[1:] + [(DUR - .4, 0, 0)]):
        assert b < a - .2, f"ayat bertindih atau terlalu hujung: {v['ucapan']}"
    G = np.zeros(N)
    for a, b, v in F:
        d = np.clip(aras(latar[int(a * SR):int(b * SR)]) - (v['aras'] - JARAK), 0, 19)
        u = np.clip((t - (a - MASUK)) / MASUK, 0, 1) * np.clip((b + TAHAN + LEPAS - t) / LEPAS, 0, 1)
        G = np.minimum(G, -d * (.5 - .5 * np.cos(np.pi * u)))
    r, m, a = jalur(latar)
    latar = sum(x * 10 ** (np.maximum(G * p, -22) / 20)[:, None] for x, p in ((r, .55), (m, 1.12), (a, .75)))
    q, rng = np.arange(int(1.2 * SR)) / SR, np.random.default_rng(625)   # gema sangat halus supaya suara duduk dalam ruang yang sama dengan koir
    basah = [fftconvolve(vo, hp(lp(rng.normal(size=len(q)), 4600), 320) * np.exp(-q / .20) * (q > .020) * .0140)[:N] for _ in (0, 1)]
    return latar, vo[:, None] + np.stack(basah, 1), F


def main():
    stem, keluar = [a for a in sys.argv[1:] if not a.startswith('--')]
    x = shelf(hp(sum(wavfile.read(f'{stem}/{k}.wav')[1].astype(np.float64) for k in STEM), 30), 3200, 1.6)
    pudar, k = np.ones(N), int(1.6 * SR)
    pudar[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.5
    x *= pudar[:, None]
    F = []
    if '--tanpa-suara' not in sys.argv:
        latar, vo, F = suara(x * 10 ** ((-14.2 - lufs(x)) / 20))
        x = latar + vo
    g = 10 ** ((-14.2 - lufs(x)) / 20)
    for _ in range(4):
        g *= 10 ** ((-14.2 - lufs(limit(x * g))) / 20)
    y = limit(x * g)
    assert len(y) == N
    rng = np.random.default_rng(624)
    wavfile.write(keluar, SR, (np.clip(y, -1, 1) * 32767 + rng.uniform(-.5, .5, y.shape)).astype(np.int16))
    print(f'>> LUFS {lufs(y):.2f}  puncak {tpeak(y):.2f} dBTP  gain {20 * np.log10(g):+.1f} dB')
    for a, b, v in F:
        s, l = (aras(z[int(a * SR):int(b * SR)]) + 20 * math.log10(g) for z in (vo, latar))
        print(f">> {a:6.2f}-{b:6.2f}s  suara {s:6.1f}  latar {l:6.1f}  jarak {s - l:4.1f} LU  {v['ucapan'][:70]}")
    if F:
        for n, z in (('suara', vo), ('latar', latar)):
            wavfile.write(keluar.replace('.wav', f'.{n}.wav'), SR, (np.clip(z * g, -1, 1) * 32767).astype(np.int16))


if __name__ == '__main__':
    main()
