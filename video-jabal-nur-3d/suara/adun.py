"""Adunan akhir suara, muzik dan bunyi suasana (60.0 s, 48 kHz stereo, puncak bawah -1.5 dBTP).
python suara/adun.py <folder_stem> <keluar.wav> [--suara]
<folder_stem> ialah keluaran suara/muzik.py. --suara: pasang suara latar mengikut narasi.json pada -15 LUFS, diadun oleh adun_dokumentari.py (salinan enjin
gaya "Dokumentari Islamik"). Suara kekal KERING seperti rakaman asal: tiada gema ditambah. Ia sebati dengan video kerana muzik sentiasa di bawahnya dan
bergerak perlahan, manakala bunyi suasana kekal sepanjang babak. Tanpa --suara: semua stem pada -14.2 LUFS."""
import os
import sys
import numpy as np
from scipy.io import wavfile

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SINI)
import adun_dokumentari  # noqa: E402
from muzik import N, SR, STEM, hp, limit, lufs, shelf, tpeak  # noqa: E402


def main():
    stem, keluar = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--suara' in sys.argv:
        sys.argv = [sys.argv[0], f'{SINI}/narasi.json', stem, keluar]
        return adun_dokumentari.main()
    x = shelf(hp(sum(wavfile.read(f'{stem}/{k}.wav')[1].astype(np.float64) for k in STEM), 30), 3200, 1.6)
    pudar, k = np.ones(N), int(1.5 * SR)
    pudar[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.5
    x *= pudar[:, None]
    g = 10 ** ((-14.2 - lufs(x)) / 20)
    for _ in range(4):
        g *= 10 ** ((-14.2 - lufs(limit(x * g))) / 20)
    y = limit(x * g)
    assert len(y) == N
    rng = np.random.default_rng(610)
    wavfile.write(keluar, SR, (np.clip(y, -1, 1) * 32767 + rng.uniform(-.5, .5, y.shape)).astype(np.int16))
    print(f'>> LUFS {lufs(y):.2f}  puncak {tpeak(y):.2f} dBTP  gain {20 * np.log10(g):+.1f} dB')


if __name__ == '__main__':
    main()
