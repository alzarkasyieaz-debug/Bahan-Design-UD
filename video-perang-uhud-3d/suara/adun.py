"""Adunan akhir suara, muzik dan suasana (120.0 s, 48 kHz stereo, -15 LUFS, puncak bawah -1.4 dBTP).
python suara/adun.py <folder_stem> <keluar.wav>
<folder_stem> ialah keluaran suara/muzik.py. Semua nilai adunan datang daripada skrip/adun_dokumentari.py (gaya "Dokumentari Islamik"): suara kering di tengah, tiada gema.
Rakaman sementara ini memakai suara Osman, jadi warna suara dipadankan dengan rakaman Osman sendiri, bukan dengan Shahrul. Apabila rakaman ElevenLabs (Shahrul) menggantikannya,
narasi.json tidak lagi bertanda "enjin": "edge-tts" dan adun_dokumentari.py dipakai terus tanpa perubahan."""
import json
import os
import sys
import numpy as np
from scipy.io import wavfile

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f'{SINI}/../skrip')
import adun_dokumentari as A  # noqa: E402

NADA = ((1080, -2.4, 1.3), (5500, 2.6, .6))                 # suara Osman: kurangkan bunyi sengau, jelaskan sebutan (Hz, dB, Q)


def loceng(f):
    """Lengkung pelaras nada NADA (dB) pada frekuensi f."""
    w, H = 2 * np.pi * np.asarray(f) / A.SR, 0
    for c0, g, q in NADA:
        a, c = 10 ** (g / 40), 2 * np.pi * c0 / A.SR
        al, k = np.sin(c) / (2 * q), -2 * np.cos(c)
        b = np.array([1 + al * a, k, 1 - al * a, 1 + al / a, k, 1 - al / a])
        H = H + A.db(np.abs(A.sosfreqz((b / b[3])[None], w)[1]))
    return H


def main():
    stem, keluar = sys.argv[1:3]
    D = json.load(open(f'{SINI}/narasi.json', encoding='utf-8'))
    narasi = f'{SINI}/narasi.json'
    if D.get('enjin') == 'edge-tts':
        x = A.muat(f"{SINI}/{D['rakaman']}")
        wavfile.write(f'{keluar[:-4]}.rakaman.wav', A.SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        narasi = f'{keluar[:-4]}.narasi.json'
        json.dump({**D, 'rakaman': os.path.basename(keluar)[:-4] + '.rakaman.wav'}, open(narasi, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        sah = A.spektrum(np.concatenate([x[int(v['dari'] * A.SR):int(v['hingga'] * A.SR)] for v in D['ayat']])) + loceng(A.OKT)
        A.NADA, A.SAH = NADA, sah - 10 * np.log10((10 ** (sah[1:16] / 10)).sum())
    sys.argv = [sys.argv[0], narasi, stem, keluar]
    A.main()


if __name__ == '__main__':
    main()
