"""Adunan akhir muzik dan kesan bunyi (60.0 s, 48 kHz stereo, -14.2 LUFS, puncak bawah -1.5 dBTP). Tiada suara latar.
python suara/adun.py <folder_stem> <keluar.wav>
<folder_stem> ialah keluaran suara/muzik.py."""
import os
import sys
import numpy as np
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from muzik import N, SR, hp, limit, lufs, shelf, tpeak  # noqa: E402

STEM = ('vokal', 'lagu', 'rebana', 'dram', 'bina', 'latar', 'fx')


def main():
    stem, keluar = sys.argv[1:3]
    x = shelf(hp(sum(wavfile.read(f'{stem}/{k}.wav')[1].astype(np.float64) for k in STEM), 30), 3200, 1.6)
    pudar, k = np.ones(N), int(1.5 * SR)
    pudar[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.5
    x *= pudar[:, None]
    g = 10 ** ((-14.2 - lufs(x)) / 20)
    for _ in range(4):
        g *= 10 ** ((-14.2 - lufs(limit(x * g))) / 20)
    y = limit(x * g)
    assert len(y) == N
    rng = np.random.default_rng(622)
    wavfile.write(keluar, SR, (np.clip(y, -1, 1) * 32767 + rng.uniform(-.5, .5, y.shape)).astype(np.int16))
    print(f'>> LUFS {lufs(y):.2f}  puncak {tpeak(y):.2f} dBTP  gain {20 * np.log10(g):+.1f} dB')


if __name__ == '__main__':
    main()
