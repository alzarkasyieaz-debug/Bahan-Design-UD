"""Adunan akhir suara, muzik dan kesan bunyi (120.0 s, 48 kHz stereo, -15 LUFS, puncak bawah -1.5 dBTP).
python suara/adun.py <folder_stem> <keluar.wav> [--tanpa-suara]
<folder_stem> ialah keluaran suara/muzik.py. Suara kekal KERING seperti rakaman studio: tiada gema ditambah. Suara sebati dengan video kerana
muzik sentiasa di bawahnya dan bergerak perlahan, manakala bunyi suasana (angin, hujan, burung) kekal hampir tetap sepanjang babak."""
import json
import math
import os
import subprocess
import sys
import numba as nb
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, firwin, sosfreqz

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SINI)
from muzik import DUR, N, SR, STEM, bp, hp, kweight, limit, lp, lufs, shelf, tpeak  # noqa: E402

MUZIK, SUASANA = ('vokal', 'lagu', 'denyut', 'rebana', 'dram'), ('latar', 'fx', 'dentum')
assert set(MUZIK + SUASANA) == set(STEM)
SASAR = -15.0                                               # LUFS keseluruhan
ASAS = -22.0                                                # LUFS muzik antara ayat (suara -15), supaya muzik tidak melompat naik setiap kali suara berhenti
JARAK = 12.0                                                # LU suara di atas muzik ketika bercakap
TURUN, NAIK, TAHAN = 12.0, 2.4, .30                         # dB/s muzik turun sebelum suara dan naik selepasnya; saat kekal rendah selepas ayat
ANGIN = -32.0                                               # LUFS sasaran angin, hujan dan burung (17 LU di bawah suara)


def db(v):
    return 20 * np.log10(np.maximum(v, 1e-9))


def aras(x):
    """Kelantangan (LUFS tanpa pintu) bagi satu keratan mono atau stereo."""
    p = np.mean(kweight(x) ** 2, 0)
    return -.691 + 10 * math.log10(max(1e-12, 2 * p if x.ndim == 1 else p.sum()))


def nada(x, jambatan):
    """Pelaras nada fasa sifar: hanya kuasa setiap frekuensi berubah, bentuk gelombang (dan puncaknya) tidak dipusing. jambatan = [(Hz, dB, Q), ...]."""
    n = len(x) + SR
    w = 2 * np.pi * np.fft.rfftfreq(n, 1 / SR) / SR
    H = np.abs(sosfreqz(butter(2, 70, 'high', fs=SR, output='sos'), w)[1])
    for f, g, q in jambatan:                                 # penapis loceng RBJ
        a, c = 10 ** (g / 40), 2 * math.pi * f / SR
        al = math.sin(c) / (2 * q)
        b = np.array([1 + al * a, -2 * math.cos(c), 1 - al * a, 1 + al / a, -2 * math.cos(c), 1 - al / a])
        H *= np.abs(sosfreqz((b / b[3])[None], w)[1])
    return np.fft.irfft(np.fft.rfft(np.pad(x, (SR // 2, SR - SR // 2))) * H, n)[SR // 2:SR // 2 + len(x)]


@nb.njit(cache=True)
def _ikut(v, naik, turun):
    """Pengikut paras pemampat: cepat menekan, perlahan melepas (suku kata tidak bergetar)."""
    out, s = np.empty_like(v), 0.0
    for i in range(len(v)):
        s += (v[i] - s) * (naik if v[i] > s else turun)
        out[i] = s
    return out


def proses(x):
    """Narasi siaran yang semula jadi: kurangkan dengung dada 165 dan 320 Hz, isi bahagian tengah supaya suara dekat dan tidak kopong, mampat lembut 1.5:1,
    jinakkan desis, kemudian had puncak suara sendiri supaya pembatas akhir tidak menekan muzik. Tiada gema."""
    x = nada(x, ((165, -4.4, 1.1), (320, -1.6, 1.6), (650, 2.2, .7), (3000, .6, .8)))
    e = db(np.sqrt(np.maximum(lp(x ** 2, 30, 1), 1e-12)))
    lebih = np.maximum(0, e - (np.percentile(e, 92) - 6)) * (1 - 1 / 1.5)
    x = x * 10 ** (-_ikut(lebih, 1 - math.exp(-1 / (.015 * SR)), 1 - math.exp(-1 / (.300 * SR))) / 20)
    s = bp(x, 5200, 9500)                                    # desis: rendahkan jalur 5-9.5 kHz hanya apabila menonjol
    es, ex = (db(np.sqrt(np.maximum(lp(v ** 2, 40, 1), 1e-12))) for v in (s, x))
    k = np.clip(es - ex + 11, 0, 7)
    x = x - s * (1 - 10 ** (-lp(k, 60, 1) / 20))
    w = int(.003 * SR)
    g = uniform_filter1d(minimum_filter1d(np.minimum(1, 10 ** ((aras(x) + 12) / 20) / np.maximum(np.abs(x), 1e-9)), 2 * w + 1), w)
    return x * 10 ** (-_ikut(-db(g), 1.0, 1 - math.exp(-1 / (.050 * SR))) / 20)


def jalur(x):
    """Pisah tiga jalur yang apabila dijumlahkan kembali tepat kepada asal."""
    f = lambda c, n: np.stack([fftconvolve(x[:, k], firwin(n, c, fs=SR), 'same') for k in (0, 1)], 1)
    r, t = f(230, 4097), f(5200, 513)
    return r, t - r, x - t


def lengkung(F, dalam):
    """Lengkung penurunan (dB): sampai ke bawah sebelum perkataan pertama, kekal, kemudian naik perlahan. Jeda pendek tidak sempat naik jauh."""
    R = 200
    n = int(DUR * R)
    t, g = np.arange(n) / R, np.zeros(n)
    for (a, b, _), d in zip(F, dalam):
        g[(t >= a - .14) & (t <= b + TAHAN)] = -d
    for i in range(1, n):
        g[i] = min(g[i], g[i - 1] + (NAIK if t[i] < F[-1][1] else 9) / R)      # selepas ayat terakhir muzik mekar semula sebelum pudar
    for i in range(n - 2, -1, -1):
        g[i] = min(g[i], g[i + 1] + TURUN / R)
    w = np.hanning(int(.26 * R) | 1)
    return np.interp(np.arange(N) / SR, t, np.convolve(np.pad(g, len(w) // 2, 'edge'), w / w.sum(), 'valid'))


def rata(x, had, tempoh=2.0):
    """Kemaskan naik turun: bahagian melebihi had (LUFS) direndahkan supaya tidak menandingi suara, bentuk crescendo dikekalkan separuh."""
    L = -.691 + 10 * np.log10(np.maximum(uniform_filter1d((kweight(x) ** 2).sum(1), int(tempoh * SR)), 1e-12))
    return x * 10 ** (-lp(np.maximum(0, L - had) * .55, 1.6 / tempoh, 1) / 20)[:, None]


def suasana(X):
    """Angin, hujan, burung: paras diratakan perlahan ke sasaran supaya sentiasa ada udara babak di bawah suara. Syot ayat al-Quran: tiada muzik, hanya angin yang sangat perlahan."""
    x, t = X['latar'], np.arange(N) / SR
    L = -.691 + 10 * np.log10(np.maximum(uniform_filter1d((kweight(x) ** 2).sum(1), int(2.5 * SR)), 1e-12))
    g = lp(np.clip((np.interp(t, (86, 88.5, 98.5, 101), (ANGIN, ANGIN - 6, ANGIN - 6, ANGIN)) - L) * .75, -8, 9), .5, 1)
    return x * 10 ** (g / 20)[:, None] + rata((X['fx'] + X['dentum']) * 10 ** (-2.0 / 20), -28, .8)


def suara(muzik, udara):
    """Letak setiap ayat pada masanya, rendahkan muzik di bawahnya. Pulangkan (muzik, suasana, suara, senarai masa)."""
    D = json.load(open(f'{SINI}/narasi.json', encoding='utf-8'))
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{SINI}/{D['rakaman']}", '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    asal, vo, F = np.frombuffer(r.stdout, np.float32).astype(np.float64), np.zeros(N), []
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
    G = lengkung(F, [float(np.clip(aras(muzik[int(a * SR):int(b * SR)]) - (v['aras'] - JARAK), 0, 11)) for a, b, v in F])
    muzik = sum(x * 10 ** (G * p / 20)[:, None] for x, p in zip(jalur(muzik), (.55, 1.28, .75)))      # paling banyak pada jalur pertuturan, supaya koir tidak menjadi bayang suara
    udara = udara * 10 ** (np.maximum(G * .25, -2) / 20)[:, None]
    return muzik, udara, np.stack([vo, vo], 1), F            # suara kering, tepat di tengah


def main():
    stem, keluar = [a for a in sys.argv[1:] if not a.startswith('--')]
    X = {k: shelf(hp(wavfile.read(f'{stem}/{k}.wav')[1].astype(np.float64), 30), 3200, 1.6) for k in STEM}
    g0 = 10 ** ((-14.2 - lufs(sum(X.values()))) / 20)        # paras asal semua stem, supaya imbangan antara stem kekal
    X = {k: v * g0 for k, v in X.items()}
    muzik = sum(X[k] for k in MUZIK)
    muzik, udara, vo, F = rata(muzik * 10 ** ((ASAS - lufs(muzik)) / 20), ASAS), suasana(X), np.zeros((N, 2)), []
    if '--tanpa-suara' not in sys.argv:
        muzik, udara, vo, F = suara(muzik, udara)
    pudar, k = np.ones(N), int(1.6 * SR)
    pudar[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.5
    muzik, udara = muzik * pudar[:, None], udara * pudar[:, None]
    x = muzik + udara + vo
    g = 10 ** ((SASAR - lufs(x)) / 20)
    for _ in range(4):
        g *= 10 ** ((SASAR - lufs(limit(x * g))) / 20)
    y = limit(x * g)
    assert len(y) == N
    rng = np.random.default_rng(624)
    wavfile.write(keluar, SR, (np.clip(y, -1, 1) * 32767 + rng.uniform(-.5, .5, y.shape)).astype(np.int16))
    tekan = 20 * np.log10(np.maximum(np.abs(x * g).max(1), 1e-9) / np.maximum(np.abs(y).max(1), 1e-9))[np.abs(x).max(1) > .05]
    print(f'>> LUFS {lufs(y):.2f}  puncak {tpeak(y):.2f} dBTP  gain {20 * np.log10(g):+.1f} dB  pembatas maks {tekan.max():.1f} dB, aktif {100 * np.mean(tekan > .5):.1f}% masa')
    for a, b, v in F:
        s, l, u = (aras(z[int(a * SR):int(b * SR)]) + 20 * math.log10(g) for z in (vo, muzik + udara, udara))
        print(f">> {a:6.2f}-{b:6.2f}s  suara {s:6.1f}  latar {l:6.1f}  jarak {s - l:4.1f} LU  suasana {u - s:5.1f} LU  {v['ucapan'][:60]}")
    if F:
        for n, z in (('suara', vo), ('latar', muzik + udara), ('suasana', udara)):
            wavfile.write(keluar.replace('.wav', f'.{n}.wav'), SR, (np.clip(z * g, -1, 1) * 32767).astype(np.int16))


if __name__ == '__main__':
    main()
