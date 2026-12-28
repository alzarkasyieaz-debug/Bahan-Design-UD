"""Ujian penerimaan gaya Dokumentari Islamik. Semua mesti LULUS sebelum video dihantar (kira-kira setengah minit bagi video 2 minit).
python semak_gaya.py <narasi.json> <adunan.wav> [video.mp4] [--diam 87.5-100]        (narasi.json = - jika video tanpa suara latar)

adunan.wav bersama .suara.wav, .latar.wav dan .suasana.wav ialah keluaran adun_dokumentari.py. Had dalam skrip ini datang daripada video Badar al-Kubra
yang diluluskan; versi sebelumnya, yang ditolak kerana bergaung, gagal sembilan ujian audio di bawah."""
import os
import re
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, hilbert, resample_poly, sosfilt, sosfiltfilt
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adun_dokumentari import OKT, SAH, SR, aras, baca_narasi, bp, kweight, lufs, muat, spektrum, tpeak  # noqa: E402

GAGAL = []
dB = lambda v: 10 * np.log10(np.maximum(v, 1e-14))


def lapor(nama, nilai, syarat, had):
    print(f"{'LULUS' if syarat else 'GAGAL'}  {nama:60s} {nilai:>22s}   had {had}")
    if not syarat:
        GAGAL.append(nama)


# ------------------------------------------------------------------ suara
def ekor(x, mula, akhir):
    """Aras 60-120, 120-200 dan 200-300 ms selepas perkataan terakhir berbanding aras ayat (jalur 300-5000 Hz)."""
    y = bp(x, 300, 5000)
    n = SR // 100
    E = (y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1)
    k, R = lambda t: int(round(t * 100)), []
    for a, b in zip(mula, akhir):
        q = E[k(a):k(b)]
        kuat = dB(np.mean(np.sort(q)[len(q) // 2:]))
        q = np.flatnonzero(dB(E[k(b) - 40:k(b) + 12]) > kuat - 12)      # hujung sebenar perkataan
        h = k(b) - 40 + (q[-1] if len(q) else 40)
        R.append([dB(E[h + u:h + v].mean()) - kuat for u, v in ((6, 12), (12, 20), (20, 30))])
    return np.median(R, 0)


def srmr(x):
    """Nisbah modulasi pertuturan (3-18 Hz) lawan gema (24-140 Hz), setiap jalur dinormalkan supaya EQ tidak mengubahnya. Tinggi = kering."""
    y, fs = resample_poly(x, 1, 3), SR // 3
    f, num, den = np.geomspace(125, 6800, 20), 0, 0
    for a, b in zip(f[:-1], f[1:]):
        e = resample_poly(np.abs(hilbert(sosfilt(butter(2, [a, b], 'band', fs=fs, output='sos'), y))), 1, 40)
        p = lambda u, v: np.mean(sosfiltfilt(butter(1, [u, v], 'band', fs=fs / 40, output='sos'), e) ** 2) / np.mean(e ** 2)
        num, den = num + p(3.2, 18), den + p(24, 140)
    return num / den


def narasi(rakaman, F, diam, W, la, su):
    """Suara mesti kering, di tengah, semula jadi dan sebati dengan latar."""
    P = ThreadPoolExecutor(4)
    vo, asal = P.map(lambda a: muat(*a), ((W[:-4] + '.suara.wav', 2), (rakaman, 1)))
    mono, c = vo.mean(1), lambda x, a, b: aras(x[int(a * SR):int(b * SR)])
    kering = np.zeros(len(mono) + SR)                        # ayat yang sama daripada rakaman asal, pada masa yang sama dalam video, supaya perbandingan SRMR setanding
    for a, _, v in F:
        y = asal[int(v['dari'] * SR):int((v['hingga'] + .40) * SR)]
        kering[int(a * SR):int(a * SR) + len(y)] = y[:len(kering) - int(a * SR)]
    j = [P.submit(*v) for v in ((ekor, mono, [a for a, _, _ in F], [b for _, b, _ in F]), (ekor, np.pad(asal, (0, SR)), [v['dari'] for _, _, v in F], [v['hingga'] for _, _, v in F]),
                                (srmr, mono), (srmr, kering[:len(mono)]))]
    e, e0, s, s0 = (v.result() for v in j)
    lapor('gaung 120-200 ms selepas ayat (dB bawah suara)', f'{e[1]:.1f}', e[1] <= max(-26, e0[1] + 3), f'<= {max(-26, e0[1] + 3):.0f} (rakaman asal {e0[1]:.1f})')
    lapor('gaung 200-300 ms selepas ayat (dB bawah suara)', f'{e[2]:.1f}', e[2] <= max(-34, e0[2] + 4), f'<= {max(-34, e0[2] + 4):.0f} (rakaman asal {e0[2]:.1f})')
    lapor('kekeringan suara (SRMR)', f'{s:.1f}', s > .8 * s0, f'> {.8 * s0:.1f} (ayat yang sama, rakaman asal {s0:.1f})')
    d = dB(np.mean((vo[:, 0] - vo[:, 1]) ** 2) / np.mean(vo ** 2))
    lapor('suara tepat di tengah (beza kiri-kanan)', f'{d:.0f} dB', d < -40, '< -40 dB')
    d = spektrum(np.concatenate([mono[int(a * SR):int(b * SR)] for a, b, _ in F])) - SAH
    i = int(np.abs(d).argmax())
    lapor('warna suara berbanding suara yang diluluskan', f'{d[i]:+.1f} dB @{OKT[i]} Hz', abs(d[i]) <= 2, '<= 2 dB')
    # latar berbanding suara
    dalam = lambda t, kiri, kanan: any(p - kiri < t < q + kanan for p, q in diam)
    S = [c(vo, a, b) for a, b, _ in F]
    r = [k - c(la, a, b) for k, (a, b, _) in zip(S, F) if not dalam(a, 1.5, 0)]
    lapor('suara di atas latar setiap ayat', f'{min(r):.1f} - {max(r):.1f} LU', min(r) >= 9 and max(r) <= 16, '9 - 16 LU')
    m = (-.691 + dB(uniform_filter1d((kweight(la) ** 2).sum(1), int(.4 * SR))))[::SR // 20]
    T = np.arange(len(m)) / 20
    J = [(b, a) for (_, b, _), (a, _, _) in zip(F, F[1:])]
    n = [m[(T >= b) & (T <= a)].max() - np.median(m[(T >= max(b - 1.5, 0)) & (T < b - .1)]) for b, a in J if a - b > .5 and not dalam(b, 1.5, 1) and not dalam(a, 1.5, 1)]
    lapor('lonjakan latar antara ayat, median / maks', f'{np.median(n):.1f} / {max(n):.1f} dB', np.median(n) <= 5 and max(n) <= 10, '<= 5 / <= 10 dB')
    g = np.array([any(b + .1 <= t <= a - .1 for b, a in J) and not dalam(t, 1.5, 1.6) for t in T])
    k = m[g].max() - np.median(S)
    lapor('latar paling kuat dalam jeda berbanding suara', f'{k:+.1f} LU', k <= -1.5, '<= -1.5 LU')
    if su is not None:
        r = [c(su, a, b) - k for k, (a, b, _) in zip(S, F) if not dalam(a, 1.5, 0)]
        lapor('bunyi suasana di bawah suara', f'{min(r):.0f} hingga {max(r):.0f} LU', min(r) >= -26 and max(r) <= -12, '-26 hingga -12 LU')


def audio(rakaman, F, diam, W):
    y, la, su = ThreadPoolExecutor(3).map(lambda f: muat(f, 2) if os.path.exists(f) else None, (W, W[:-4] + '.latar.wav', W[:-4] + '.suasana.wav'))
    if F:
        narasi(rakaman, F, diam, W, la, su)
    if su is None:
        lapor('bunyi suasana diasingkan (.suasana.wav)', 'tiada', False, 'mesti ada')
    for p, q in diam if su is not None else ():
        k = aras((la - su)[int(p * SR):int(q * SR)])
        lapor(f'tiada muzik ketika ayat dipaparkan ({p:g}-{q:g} s)', f'{k:.0f} LUFS', k < -60, '< -60 LUFS')
    L, tp = lufs(y), tpeak(y)
    lapor('kelantangan keseluruhan', f'{L:.1f} LUFS', abs(L + 15) <= .3, '-15 +/- 0.3 LUFS')
    lapor('puncak sebenar', f'{tp:.1f} dBTP', tp <= -1.4, '<= -1.4 dBTP')
    return y


# ------------------------------------------------------------------ skrip dan kapsyen
def skrip(F, tempoh):
    K = []
    for a, b, v in F:
        k = [(a + s - v['dari'], t) for s, t in v.get('kapsyen', [])]
        K += [(t.replace('*', ''), z - s) for (s, t), z in zip(k, [s for s, _ in k[1:]] + [b + .4])]
    w = sum(len(v['ucapan'].split()) for _, _, v in F) / tempoh * 60
    lapor('kadar narasi (perkataan seminit video)', f'{w:.0f}', 70 <= w <= 95, '70 - 95')
    j = min(a - b for (_, b, _), (a, _, _) in zip(F, F[1:]))
    lapor('jeda paling pendek antara ayat', f'{j:.2f} s', j >= .5, '>= 0.5 s')
    if K:
        p, l = max(K, key=lambda v: len(v[0])), max(K, key=lambda v: len(v[0]) / v[1])
        lapor('kapsyen sebaris dan pendek (paling panjang)', f'{len(p[0])} aksara', len(p[0]) <= 42, '<= 42 aksara')
        lapor('kapsyen sempat dibaca (paling laju)', f'{len(l[0]) / l[1]:.0f} aksara/s', len(l[0]) / l[1] <= 17, '<= 17 aksara/s')
    t = [x for _, _, v in F for x in [k[1] for k in v.get('kapsyen', []) + v.get('penutup', [])]]
    x = [k for k in t if re.search(r'Nabi Muhammad|Rasulullah', k) and 'ﷺ' not in k]
    x += [v['ucapan'][:40] for _, _, v in F if re.search(r'Nabi Muhammad|Rasulullah', v['ucapan']) and 'sallallahu' not in v['ucapan'].lower()]
    lapor('selawat bersama nama Rasulullah (teks dan suara)', 'lengkap' if not x else x[0], not x, 'setiap kali disebut')


# ------------------------------------------------------------------ video
def video(f, y):
    P = ThreadPoolExecutor(3)
    lari = lambda *a: subprocess.run(a, capture_output=True, text=True)
    j = (P.submit(lari, 'ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,color_space,sample_rate,channels,nb_frames', '-of', 'default=nw=1', f),
         P.submit(lari, 'ffmpeg', '-hide_banner', '-nostats', '-i', f, '-map', '0:v', '-vf', 'scale=640:-2,blackdetect=d=0.05:pix_th=0.06,freezedetect=n=0.0004:d=0.25', '-f', 'null', '-'), P.submit(muat, f, 2))
    q, h, a = (v.result() for v in j)
    M = dict(re.findall(r'^(\w+)=(.*)$', q.stdout, re.M)[::-1])      # aliran pertama (gambar) menang jika nama sama
    n, d = int(M.get('nb_frames', 0)), len(y) / SR
    lapor('gambar', f"{M.get('width')}x{M.get('height')} {M.get('r_frame_rate')}", (M.get('width'), M.get('height'), M.get('r_frame_rate')) == ('1920', '1080', '24/1'), '1920x1080, 24 fps')
    lapor('kod gambar', f"{M.get('codec_name')} {M.get('pix_fmt')} {M.get('color_space')}", (M.get('codec_name'), M.get('pix_fmt'), M.get('color_space')) == ('h264', 'yuv420p', 'bt709'), 'h264 yuv420p bt709')
    lapor('panjang gambar sama dengan audio', f'{n / 24:.2f} / {d:.2f} s', abs(n / 24 - d) < .05, 'beza < 0.05 s')
    u, p = [], 0
    with open(f, 'rb') as b:
        while True:
            b.seek(p)
            k = b.read(16)
            if len(k) < 8:
                break
            z, nama = struct.unpack('>I4s', k[:8])
            u.append(nama)
            p += struct.unpack('>Q', k[8:16])[0] if z == 1 else z or 1 << 60
    lapor('boleh dimainkan semasa dimuat turun', 'ya' if u.index(b'moov') < u.index(b'mdat') else 'tidak', u.index(b'moov') < u.index(b'mdat'), 'moov di hadapan')
    z = os.path.getsize(f) / 1e6
    lapor('saiz fail', f'{z:.0f} MB', z < 95, '< 95 MB')
    k = re.findall(r'black_start:[\d.]+|freeze_start: [\d.]+', h.stderr)
    lapor('bingkai hitam atau beku', k[0] if k else 'tiada', not k and h.returncode == 0, 'tiada')
    n = min(len(a), len(y))
    r = dB(np.mean((a[:n] - y[:n]) ** 2) / np.mean(y[:n] ** 2))
    lapor('audio dalam MP4 ialah adunan yang diuji', f'baki {r:.0f} dB', r < -25, '< -25 dB')


def main():
    A, d = [], ()
    i = iter(sys.argv[1:])
    for a in i:
        if a == '--diam':
            d = [v.split('-') for v in next(i).split(',')]
        else:
            A.append(a)
    rakaman, F, diam = baca_narasi(A[0], d)
    y = audio(rakaman, F, diam, A[1])
    if F:
        skrip(F, len(y) / SR)
    if len(A) > 2:
        video(A[2], y)
    print('\nSEMUA LULUS' if not GAGAL else f'\n{len(GAGAL)} UJIAN GAGAL: ' + '; '.join(GAGAL))
    sys.exit(bool(GAGAL))


if __name__ == '__main__':
    main()
