"""Adunan akhir suara, muzik, bunyi pembinaan dan suasana (60.0 s, 48 kHz stereo, puncak bawah -1.5 dBTP).
python suara/adun.py <folder_stem> <keluar.wav> [folder_rakaman] [--tanpa-suara]
<folder_stem> ialah keluaran suara/muzik.py. Dengan suara: -15 LUFS, diadun oleh adun_dokumentari.py (salinan enjin gaya "Dokumentari Islamik").
Suara kekal KERING seperti rakaman asal: tiada gema ditambah. Ia sebati dengan video kerana muzik sentiasa di bawahnya dan bergerak perlahan,
manakala angin dan bunyi pembinaan kekal sepanjang babak. Tanpa suara: semua stem pada -14.2 LUFS."""
import glob
import json
import os
import re
import sys
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SINI)
import adun_dokumentari as A  # noqa: E402

SUASANA, BINA = 'latar,fx,bina', -4.0                       # kumpulan bunyi yang bukan muzik; dB bunyi pembinaan, supaya suara 10 LU atau lebih di atas latar
NADA = ((1080, -2.4, 1.3), (5500, 2.6, .6))                 # suara Osman: kurangkan bunyi sengau, jelaskan sebutan (Hz, dB, Q). Warna suaranya sendiri dikekalkan
LANTAI = -40.0                                              # LUFS: angin asal hampir senyap dalam beberapa syot, jadi ia dinaikkan ke paras ini sebelum diratakan


def loceng(f):
    """Lengkung pelaras nada NADA (dB) pada frekuensi f."""
    w, H = 2 * np.pi * np.asarray(f) / A.SR, 0
    for c0, g, q in NADA:
        a, c = 10 ** (g / 40), 2 * np.pi * c0 / A.SR
        al, k = np.sin(c) / (2 * q), -2 * np.cos(c)
        b = np.array([1 + al * a, k, 1 - al * a, 1 + al / a, k, 1 - al / a])
        H = H + A.db(np.abs(A.sosfreqz((b / b[3])[None], w)[1]))
    return H


def angin(x):
    """Naikkan bahagian angin yang hampir senyap ke LANTAI (paling banyak 22 dB) supaya udara babak tidak hilang di bawah suara."""
    L = -.691 + 10 * np.log10(np.maximum(uniform_filter1d((A.kweight(x) ** 2).sum(1), int(2.5 * A.SR)), 1e-12))
    return x * 10 ** (A.lp(np.clip(LANTAI - L, 0, 22), .5, 1) / 20)[:, None]


def narasi(rakaman, keluar):
    """Sambung ayat-1, ayat-2, ... menjadi satu rakaman dan cari mula serta hujung setiap frasa (dipisah pada jeda terpanjang). Pulangkan suara tanpa jeda."""
    x, F, t = [], [], 0.0
    for i, a in enumerate(json.load(open(f'{SINI}/narasi.json', encoding='utf-8'))['ayat'], 1):
        y, n = A.muat(sorted(glob.glob(f'{rakaman}/ayat-{i}.*'))[0]), len(a['frasa'])      # mp3, wav atau m4a
        e = A.db(np.sqrt(np.mean(y[:len(y) // 480 * 480].reshape(-1, 480) ** 2, 1)))        # aras setiap 10 ms
        ada = np.flatnonzero(e > e.max() - 42)
        j = sorted(np.argsort(np.diff(ada))[::-1][:n - 1])
        u = re.split(r'(?<=\.)\s+', a['ucapan'])
        for k, (f, p, q) in enumerate(zip(a['frasa'], ada[[0] + [v + 1 for v in j]], ada[j + [-1]])):
            F.append(dict(syot=a['syot'], mula=f['mula'], dari=round(t + p / 100, 2), hingga=round(t + (q + 1) / 100, 2), ucapan=u[k] if len(u) == n else f['teks']))
        x += [y, np.zeros(A.SR // 2)]
        t += len(y) / A.SR + .5
    x = np.concatenate(x)
    wavfile.write(f'{keluar[:-4]}.rakaman.wav', A.SR, (x * 32767).astype(np.int16))
    json.dump(dict(rakaman=os.path.basename(keluar)[:-4] + '.rakaman.wav', ayat=F), open(f'{keluar[:-4]}.narasi.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return np.concatenate([x[int(v['dari'] * A.SR):int(v['hingga'] * A.SR)] for v in F])


def tanpa_suara(stem, keluar):
    x = sum(wavfile.read(f)[1].astype(np.float64) for f in sorted(glob.glob(f'{stem}/*.wav')))
    x = A.shelf(A.hp(x, 30), 3200, 1.6)
    pudar, k = np.ones(len(x)), int(1.5 * A.SR)
    pudar[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.5
    x *= pudar[:, None]
    g = 10 ** ((-14.2 - A.lufs(x)) / 20)
    for _ in range(4):
        g *= 10 ** ((-14.2 - A.lufs(A.limit(x * g))) / 20)
    y = A.limit(x * g)
    wavfile.write(keluar, A.SR, (np.clip(y, -1, 1) * 32767 + np.random.default_rng(622).uniform(-.5, .5, y.shape)).astype(np.int16))
    print(f'>> LUFS {A.lufs(y):.2f}  puncak {A.tpeak(y):.2f} dBTP')


def main():
    stem, keluar, *rakaman = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--tanpa-suara' in sys.argv:
        return tanpa_suara(stem, keluar)
    sah = A.spektrum(narasi(rakaman[0] if rakaman else f'{SINI}/rakaman', keluar)) + loceng(A.OKT)
    A.NADA, A.SAH, ratakan = NADA, sah - 10 * np.log10((10 ** (sah[1:16] / 10)).sum()), A.suasana      # rujukan warna = Osman sendiri, bukan Shahrul
    A.suasana = lambda X, diam: ratakan({**X, 'latar': angin(X['latar']), 'bina': X['bina'] * 10 ** (BINA / 20)}, diam)
    sys.argv = [sys.argv[0], f'{keluar[:-4]}.narasi.json', stem, keluar, '--suasana', SUASANA]
    A.main()


if __name__ == '__main__':
    main()
