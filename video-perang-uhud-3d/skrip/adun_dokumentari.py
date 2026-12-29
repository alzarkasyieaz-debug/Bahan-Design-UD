"""Adunan audio gaya Dokumentari Islamik: suara kering di tengah, muzik bergerak perlahan di bawahnya, bunyi suasana kekal (48 kHz stereo, -15 LUFS).
python adun_dokumentari.py <narasi.json> <folder_stem> <keluar.wav> [--diam 87.5-100] [--suasana latar,fx,dentum]

folder_stem   satu WAV 48 kHz stereo bagi setiap kumpulan bunyi, semuanya sepanjang video. 'latar' = angin, hujan, burung; 'fx' dan 'dentum' = kesan
              bunyi (lihat --suasana). Fail lain dalam folder itu dianggap muzik.
narasi.json   rakaman (laluan dari folder fail ini) dan ayat[]: mula = saat dalam video, dari/hingga = keratan dalam rakaman, aras = LUFS (lalai -15; -16 untuk ayat).
              Tulis - jika video tanpa suara latar.
--diam a-b    masa ayat al-Quran dipaparkan: tiada muzik, hanya angin yang sangat perlahan. Boleh juga ditulis dalam narasi.json: "tanpa_muzik": [[87.5, 100]].
Keluaran lain: <keluar>.suara.wav, .latar.wav (muzik + suasana) dan .suasana.wav, untuk semak_gaya.py.

Nilai di bawah dikunci. Suara tidak diberi gema: rakaman studio yang kering terdengar dekat, manakala gema tambahan membuatnya bergaung."""
import glob
import json
import math
import os
import subprocess
import sys
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, firwin, resample_poly, sosfilt, sosfreqz
try:
    from numba import njit
except ImportError:                                         # tanpa numba hasilnya sama, cuma lebih perlahan
    njit = lambda f: f

SR = 48000
SASAR = -15.0                                               # LUFS keseluruhan
ASAS = -22.0                                                # LUFS muzik antara ayat (suara -15), supaya muzik tidak melompat naik setiap kali suara berhenti
JARAK = 12.0                                                # LU suara di atas muzik ketika bercakap
TURUN, NAIK, TAHAN = 12.0, 2.4, .30                         # dB/s muzik turun sebelum suara dan naik selepasnya; saat kekal rendah selepas ayat
JALUR = (.55, 1.28, .75)                                    # bahagian penurunan muzik: bawah 230 Hz, jalur pertuturan, atas 5.2 kHz
ANGIN = -32.0                                               # LUFS angin, hujan dan burung (17 LU di bawah suara)
NADA = ((165, -4.4, 1.1), (320, -1.6, 1.6), (650, 2.2, .7), (3000, .6, .8))      # pelaras nada untuk rakaman Shahrul: (Hz, dB, Q)
SUASANA = ('latar', 'fx', 'dentum')
# warna suara Shahrul yang diluluskan: dB setiap 1/3 oktaf berbanding jumlah 200 Hz-5 kHz. Rakaman baharu dipadankan dengannya.
OKT = np.array([160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000])
SAH = np.array([-8.3, -8.6, -8.7, -8.0, -8.2, -8.4, -10.3, -12.9, -15.4, -17.9, -15.2, -18.6, -19.2, -20.6, -21.0, -21.0, -23.6, -25.4])


# ------------------------------------------------------------------ penapis dan ukuran
def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, min(hi, SR * .49)], 'band', fs=SR, output='sos'), x, axis=0)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)


def shelf(x, f, db_):
    return x + (10 ** (db_ / 20) - 1) * hp(x, f, 1)


def db(v):
    return 20 * np.log10(np.maximum(v, 1e-9))


def kweight(x):
    a = sosfilt(np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585]]), x, axis=0)
    return sosfilt(np.array([[1, -2, 1, 1, -1.99004745483398, .99007225036621]]), a, axis=0)


def lufs(x):
    """Kelantangan bersepadu ITU-R BS.1770 (dengan pintu) bagi isyarat stereo."""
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


def aras(x):
    """Kelantangan (LUFS tanpa pintu) bagi satu keratan mono atau stereo."""
    p = np.mean(kweight(x) ** 2, 0)
    return -.691 + 10 * math.log10(max(1e-12, 2 * p if x.ndim == 1 else p.sum()))


def tpeak(x):
    return 20 * math.log10(max(1e-9, max(np.abs(resample_poly(x[:, c].astype(np.float32), 4, 1)).max() for c in (0, 1))))


def muat(f, ch=1):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:a:0', '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).astype(np.float64)
    return x if ch == 1 else x.reshape(-1, ch)


@njit
def _lepas(g, rel):
    out, s = np.empty_like(g), 1.0
    for i in range(len(g)):                                  # lepas perlahan supaya tidak mengepam
        r = 1 - (1 - s) * rel
        s = g[i] if g[i] < s else min(r, g[i])
        out[i] = s
    return out


@njit
def _ikut(v, naik, turun):
    """Pengikut paras pemampat: cepat menekan, perlahan melepas (suku kata tidak bergetar)."""
    out, s = np.empty_like(v), 0.0
    for i in range(len(v)):
        s += (v[i] - s) * (naik if v[i] > s else turun)
        out[i] = s
    return out


def limit(x, ceil_db=-1.6):
    c = 10 ** (ceil_db / 20)
    pk = np.maximum(*(np.abs(resample_poly(x[:, k].astype(np.float32), 4, 1))[:len(x) * 4].reshape(-1, 4).max(1) for k in (0, 1)))
    need = np.minimum(1, c / np.maximum(pk, 1e-9)).astype(np.float64)
    w = int(.004 * SR)
    return x * _lepas(uniform_filter1d(minimum_filter1d(need, 2 * w + 1), w), math.exp(-1 / (.09 * SR)))[:, None]


# ------------------------------------------------------------------ suara
def spektrum(u):
    """Warna suara: dB setiap 1/3 oktaf (OKT) berbanding jumlah 200 Hz-5 kHz."""
    n = 8192
    s = np.mean([np.abs(np.fft.rfft(u[i:i + n] * np.hanning(n))) ** 2 for i in range(0, len(u) - n, n // 2)], 0)
    q = np.fft.rfftfreq(n, 1 / SR)
    r = np.array([s[(q >= c * 2 ** (-1 / 6)) & (q < c * 2 ** (1 / 6))].sum() for c in OKT])
    return 10 * np.log10(r / r[1:16].sum())


def nada(x, jambatan, padan):
    """Pelaras nada fasa sifar: hanya kuasa setiap frekuensi berubah, bentuk gelombang (dan puncaknya) tidak dipusing. padan = pembetulan dB pada OKT."""
    n = len(x) + SR
    w = 2 * np.pi * np.fft.rfftfreq(n, 1 / SR) / SR
    H = np.abs(sosfreqz(butter(2, 70, 'high', fs=SR, output='sos'), w)[1]) * 10 ** (np.interp(np.log(np.maximum(w * SR / 2 / np.pi, 1)), np.log(OKT), padan) / 20)
    for f, g, q in jambatan:                                 # penapis loceng RBJ
        a, c = 10 ** (g / 40), 2 * math.pi * f / SR
        al = math.sin(c) / (2 * q)
        b = np.array([1 + al * a, -2 * math.cos(c), 1 - al * a, 1 + al / a, -2 * math.cos(c), 1 - al / a])
        H *= np.abs(sosfreqz((b / b[3])[None], w)[1])
    return np.fft.irfft(np.fft.rfft(np.pad(x, (SR // 2, SR - SR // 2))) * H, n)[SR // 2:SR // 2 + len(x)]


def proses(x, padan):
    """Narasi yang semula jadi: kurangkan dengung dada, isi bahagian tengah supaya tidak kopong, mampat lembut 1.5:1, jinakkan desis, kemudian had puncak
    suara sendiri supaya pembatas akhir tidak menekan muzik. Tiada gema."""
    x = nada(x, NADA, padan)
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


def baca_narasi(f, diam=()):
    """(rakaman, ayat[(mula, tamat, butiran)], julat tanpa muzik). f = - bermaksud tanpa suara latar."""
    D = json.load(open(f, encoding='utf-8')) if f != '-' else dict(rakaman='', ayat=[])
    diam = [tuple(map(float, d)) for d in (diam or D.get('tanpa_muzik', []))]
    F = [(v['mula'], v['mula'] + v['hingga'] - v['dari'], v) for v in D['ayat']]
    for a, _, v in F:
        v.setdefault('aras', -16.0 if any(p <= a <= q for p, q in diam) else -15.0)
    return os.path.join(os.path.dirname(os.path.abspath(f)), D['rakaman']), F, diam


# ------------------------------------------------------------------ muzik dan suasana
def jalur(x):
    """Pisah tiga jalur yang apabila dijumlahkan kembali tepat kepada asal."""
    f = lambda c, n: np.stack([fftconvolve(x[:, k], firwin(n, c, fs=SR), 'same') for k in (0, 1)], 1)
    r, t = f(230, 4097), f(5200, 513)
    return r, t - r, x - t


def lengkung(F, dalam, N):
    """Lengkung penurunan (dB): sampai ke bawah sebelum perkataan pertama, kekal, kemudian naik perlahan. Jeda pendek tidak sempat naik jauh."""
    R = 200
    n = int(N / SR * R)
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


def suasana(X, diam):
    """Angin, hujan, burung: paras diratakan perlahan ke sasaran supaya sentiasa ada udara babak di bawah suara; 6 dB lebih perlahan ketika ayat dipaparkan."""
    x = X['latar']
    t = np.arange(len(x)) / SR
    L = -.691 + 10 * np.log10(np.maximum(uniform_filter1d((kweight(x) ** 2).sum(1), int(2.5 * SR)), 1e-12))
    m = np.full(len(x), ANGIN)
    for p, q in diam:
        m = np.minimum(m, np.interp(t, (p - 1.5, p + 1, q - 1.5, q + 1), (ANGIN, ANGIN - 6, ANGIN - 6, ANGIN)))
    x = x * 10 ** (lp(np.clip((m - L) * .75, -8, 9), .5, 1) / 20)[:, None]
    lain = [v for k, v in X.items() if k != 'latar']
    return x + rata(sum(lain) * 10 ** (-2.0 / 20), -28, .8) if lain else x


def senyap(muzik, diam):
    """Pastikan muzik berhenti sepenuhnya ketika ayat dipaparkan. Muzik yang sudah digubah dengan ruang senyap tidak diubah."""
    t = np.arange(len(muzik)) / SR
    for p, q in diam:
        if aras(muzik[int(p * SR):int(q * SR)]) > -60:
            muzik = muzik * (np.interp(t, (p - 1.3, p, q, q + 1.6), (1, 0, 0, 1)) ** 1.5)[:, None]
    return muzik


def suara(rakaman, F, muzik, udara):
    """Letak setiap ayat pada masanya, rendahkan muzik di bawahnya. Pulangkan (muzik, suasana, suara)."""
    asal, N = muat(rakaman), len(muzik)
    vo, padan, n = np.zeros(N), np.zeros(len(OKT)), [int((v['hingga'] - v['dari']) * SR) for _, _, v in F]

    def ayat(v, n):
        y = proses(asal[max(0, int((v['dari'] - .03) * SR)):int((v['hingga'] + .40) * SR)], padan)
        k, l = int(.012 * SR), int(.07 * SR)
        y[:k] *= np.linspace(0, 1, k)
        y[-l:] *= np.cos(np.linspace(0, np.pi / 2, l)) ** 2
        return y * 10 ** ((v['aras'] - aras(y[:n])) / 20)

    for _ in range(4):                                       # padankan warna suara dengan suara yang diluluskan; beza di bawah 1 dB dibiarkan
        S = [ayat(v, k) for (_, _, v), k in zip(F, n)]
        d = SAH - spektrum(np.concatenate([y[:k] for y, k in zip(S, n)]))
        if np.abs(d).max() < 1:
            break
        padan = np.clip(padan + d, -6, 6)
    print(f'>> warna suara: sisihan {np.abs(d).max():.1f} dB daripada suara yang diluluskan, pembetulan terbesar {np.abs(padan).max():.1f} dB')
    for (a, _, v), y in zip(F, S):
        s = int((a - min(.03, v['dari'])) * SR)
        y = y[:N - s]
        vo[s:s + len(y)] += y
    for (_, b, v), (a, _, _) in zip(F, F[1:] + [(N / SR - .4, 0, 0)]):
        assert b < a - .2, f"ayat bertindih atau terlalu hujung: {v['ucapan']}"
    G = lengkung(F, [float(np.clip(aras(muzik[int(a * SR):int(b * SR)]) - (v['aras'] - JARAK), 0, 11)) for a, b, v in F], N)
    muzik = sum(x * 10 ** (G * p / 20)[:, None] for x, p in zip(jalur(muzik), JALUR))
    udara = udara * 10 ** (np.maximum(G * .25, -2) / 20)[:, None]
    return muzik, udara, np.stack([vo, vo], 1)


def main():
    A, o = [], {}
    i = iter(sys.argv[1:])
    for a in i:
        if a in ('--diam', '--suasana'):
            o[a] = next(i)
        else:
            A.append(a)
    narasi, stem, keluar = A
    rakaman, F, diam = baca_narasi(narasi, [d.split('-') for d in o['--diam'].split(',')] if '--diam' in o else ())
    X = {}
    for f in sorted(glob.glob(f'{stem}/*.wav')):
        r, x = wavfile.read(f)
        assert r == SR and x.ndim == 2, f'{f}: perlu 48 kHz stereo'
        X[os.path.basename(f)[:-4]] = x.astype(np.float64) / (np.iinfo(x.dtype).max if x.dtype.kind == 'i' else 1)
    N, nama = len(next(iter(X.values()))), o.get('--suasana', ','.join(SUASANA)).split(',')
    assert 'latar' in X and all(len(v) == N for v in X.values()), 'perlu latar.wav, dan semua stem sama panjang'
    X = {k: shelf(hp(v, 30), 3200, 1.6) for k, v in X.items()}
    g0 = 10 ** ((-14.2 - lufs(sum(X.values()))) / 20)        # paras asal semua stem, supaya imbangan antara stem kekal
    X = {k: v * g0 for k, v in X.items()}
    muzik = senyap(sum(v for k, v in X.items() if k not in nama), diam)
    muzik = rata(muzik * 10 ** ((ASAS - lufs(muzik)) / 20), ASAS)
    udara, vo = suasana({k: v for k, v in X.items() if k in nama}, diam), np.zeros((N, 2))
    if F:
        muzik, udara, vo = suara(rakaman, F, muzik, udara)
    pudar, k = np.ones(N), int(1.6 * SR)
    pudar[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.5
    muzik, udara = muzik * pudar[:, None], udara * pudar[:, None]
    x = muzik + udara + vo
    g = 10 ** ((SASAR - lufs(x)) / 20)
    for _ in range(4):
        g *= 10 ** ((SASAR - lufs(limit(x * g))) / 20)
    y = limit(x * g)
    rng = np.random.default_rng(624)
    wavfile.write(keluar, SR, (np.clip(y, -1, 1) * 32767 + rng.uniform(-.5, .5, y.shape)).astype(np.int16))
    for n, z in (('suara', vo), ('latar', muzik + udara), ('suasana', udara)):
        wavfile.write(keluar[:-4] + f'.{n}.wav', SR, (np.clip(z * g, -1, 1) * 32767).astype(np.int16))
    tekan = 20 * np.log10(np.maximum(np.abs(x * g).max(1), 1e-9) / np.maximum(np.abs(y).max(1), 1e-9))[np.abs(x).max(1) > .05]
    print(f'>> {N / SR:.1f} s  LUFS {lufs(y):.2f}  puncak {tpeak(y):.2f} dBTP  pembatas maks {tekan.max():.1f} dB, aktif {100 * np.mean(tekan > .5):.1f}% masa')
    for a, b, v in F:
        s, l = (aras(z[int(a * SR):int(b * SR)]) + 20 * math.log10(g) for z in (vo, muzik + udara))
        print(f">> {a:6.2f}-{b:6.2f}s  suara {s:6.1f}  latar {l:6.1f}  jarak {s - l:4.1f} LU  {v['ucapan'][:70]}")


if __name__ == '__main__':
    main()
