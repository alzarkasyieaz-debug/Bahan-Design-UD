"""Komposit akhir gaya Dokumentari Islamik: bingkai kunci -> 24 fps, unsur bergerak, gred, label, teks, kapsyen dan audio -> MP4 1920x1080.
python gabung.py folder_kunci folder_teks audio.wav keluar.mp4 [--cuba 60,700 folder]
Set KERJA=<bilangan proses>. Kamera sama dengan render (blender/kamera.py), jadi label dan penanda melekat tepat pada tempatnya.

Blok TUKAR berisi semua masa, gred, tempat dan kesan bagi satu video (di sini: Badar al-Kubra). Selebihnya ialah enjin gaya dan tidak perlu diubah."""
import glob
import json
import math
import os
import re
import subprocess
import sys
from multiprocessing import Pool
SINI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [SINI, os.path.join(SINI, 'blender')]
import cv2
import numpy as np
import cahaya as ch
import kamera as km
import tera

cv2.setNumThreads(1)                                           # sebelum Pool bercabang: elak buntu benang OpenCV
FPS, NF, W, H = km.FPS, km.NF, 1920, 1080
FR, TX, AU, OUT = sys.argv[1:5]
OLAH = os.environ.get('BADAR_OLAH', f'{SINI}/data/olah')
AYAT = json.load(open(f'{SINI}/suara/narasi.json', encoding='utf-8'))['ayat']
ISI = json.load(open(f'{SINI}/kandungan.json', encoding='utf-8'))
JUDUL = ISI['judul_fail']
CUT = [int(round(s['t'][0] * FPS)) for s in km.SHOTS]
E = lambda u: 1 - (1 - min(1, max(0, u))) ** 3
S = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1., max(0., u)))
EMAS, KRIM, PERAK = (np.array(v, np.float32) for v in ((.565, .824, .953), (.886, .957, .984), (.95, .906, .875)))


# ------------------------------------------------------------------ jadual teks: (nama, masuk, keluar, dx, dy, tempoh masuk, jenis: f pudar, v dedah menegak)
def bab(k, a, z, gelap='gelap_kiri', nota=False):
    r = [(gelap, a - .15, z + .05, 0, 0, .5, 'f'), (f'{k}_garis', a, z, 0, 0, .40, 'v'), (f'{k}_tajuk', a + .15, z - .02, -40, 0, .45, 'f'), (f'{k}_sub', a + .38, z - .05, -40, 0, .45, 'f')]
    return r + ([(f'{k}_nota', a + .62, z - .07, -40, 0, .45, 'f')] if nota else [])


saat = lambda n, w: next(v['mula'] + w - v['dari'] for v in AYAT if v['syot'] == n and v['dari'] - .1 <= w <= v['hingga'])      # masa rakaman -> masa video

# ================================================================== TUKAR UNTUK SETIAP VIDEO
LARUT = {240: 12, 540: 16, 900: 16, 1260: 26, 1620: 14, 1800: 12, 1980: 12, 2100: 18, 2400: 22, 2640: 14}      # bingkai potongan: panjang peralihan larut (tiada = potongan terus)
# gred setiap syot: tepu, kontras, dedahan, imbangan BGR, cahaya (ambang, kuat)
GAYA = [(1.10, .24, 1.03, (1, 1, 1), (.90, .22)), (1.12, .22, 1.04, (.98, 1, 1.01), (.92, .20)), (1.22, .34, 1.20, (.95, 1, 1.03), (.96, .10)), (1.12, .24, 1.05, (1, 1, 1), (.94, .16)),
        (1.02, .22, 1.06, (1, 1, 1), (.90, .20)), (1.08, .10, 1.24, (1.03, 1, .99), (.60, .55)), (1.10, .22, 1.06, (.98, 1, 1.01), (.88, .40)), (1.10, .18, 1.02, (1, 1, 1), (.90, .26)),
        (1.06, .16, .98, (1, 1, 1), (.90, .20)), (1.12, .24, 1.03, (1, 1, 1), (.94, .16)), (1.10, .24, 1.06, (.98, 1, 1.01), (.88, .34))]
LAY = [('gelap_buka', .25, 9.55, 0, 0, .7, 'f'), ('s1_garis', .40, 9.50, 0, 0, .55, 'v'), ('s1_tajuk', .50, 9.48, -46, 0, .7, 'f'), ('s1_kota', .95, 9.46, -40, 0, .6, 'f'), ('s1_sub', 1.40, 9.44, -40, 0, .6, 'f')]
LAY += bab('s2', 10.85, 22.0) + bab('s3', 23.15, 37.15, nota=True) + bab('s4', 38.35, 52.15) + bab('s6', 68.05, 74.75) + bab('s7', 75.45, 81.75, 'gelap_kecil') + bab('s10', 100.65, 109.65)
LAY += [('gelap_unta', 27.5, 37.1, 0, 0, .5, 'f'), ('s3_kuda', saat(3, 21.72) - .05, 37.1, 0, 22, .45, 'f'), ('s3_unta', saat(3, 23.62) - .05, 37.1, 0, 22, .45, 'f')]
LAY += [('gelap_dua', 53.0, 67.30, 0, 0, .7, 'f'), ('s5_garis', 53.2, 67.22, 0, 0, .5, 'v'), ('s5_kiri', 53.35, 67.2, -36, 0, .45, 'f'), ('s5_kiri2', 53.65, 67.18, -36, 0, .45, 'f'), ('s5_nota', 54.4, 67.16, 0, 0, .7, 'f'),
        ('s5_garis2', 58.9, 67.22, 0, 0, .5, 'v'), ('s5_kanan', 59.05, 67.2, 36, 0, .45, 'f'), ('s5_kanan2', 59.35, 67.18, 36, 0, .45, 'f'), ('s5_nisbah', saat(5, 47.40), 67.2, 0, 16, .45, 'f')]
LAY += [('gelap_kapsyen', 82.6, 87.4, 0, 0, .5, 'f'), ('s8_ruj', 82.9, 87.3, 0, 8, .5, 'f')]
LAY += [('gelap_ayat', 87.75, 100.15, 0, 0, .8, 'f'), ('ayat_ar', 88.30, 99.70, 0, 0, .9, 'f'), ('ayat_ms', 89.65, 99.66, 0, 0, .7, 'f'), ('ayat_ru', 90.25, 99.62, 0, 0, .7, 'f')]
LAY += [('gelap_kad', 100.15, 109.7, 0, 0, .8, 'f'), ('s10_a', saat(10, 74.90), 109.6, 0, 22, .45, 'f'), ('s10_b', saat(10, 78.40), 109.6, 0, 22, .45, 'f'), ('s10_c', saat(10, 80.10), 109.6, 0, 22, .45, 'f')]
LAY += [('gelap_tajuk', 109.95, 999, 0, 0, .9, 'f'), ('s11_garis', 110.80, 999, 0, 0, .6, 'v'), ('s11_tajuk', 110.85, 999, -46, 0, .8, 'f'), ('s11_sub', 111.45, 999, -40, 0, .7, 'f')]
LAY += [(f's11_k{i}', v['mula'] + s - v['dari'] + .05, 999, 0, 14, .5, 'f') for v in AYAT for i, (s, _) in enumerate(v.get('penutup', []), 1)]
LAY += [('gelap_nota', 115.9, 999, 0, 0, .8, 'f'), ('s11_nota', 116.1, 999, 0, 0, .7, 'f')]

# data tempat: garis laluan (untuk 'laluan') dan ketinggian tanah medan (untuk 'tentera', 'bertemu', 'hujan'). Buang baris yang tidak dipakai
_l = np.load(f'{OLAH}/laluan.npz')
LP = np.c_[_l['P'] / 1000, _l['zp'] / 1000 * 1.8]               # laluan Madinah -> Badar (km, ketinggian ditegaskan seperti blender/laluan.py)
LD = _l['d'] / _l['d'][-1]
_q = np.linspace(0, 1, 2600)
LP = np.stack([np.interp(_q, LD, LP[:, i]) for i in range(3)], 1)
for i in range(3):
    LP[:, i] = np.convolve(np.pad(LP[:, i], 9, 'edge'), np.hanning(21)[1:-1] / np.hanning(21).sum(), 'valid')
LP[:, 2] += .16
_g = np.load(f'{OLAH}/medan.npz')
MZ, MX, MY = _g['z'].astype(np.float32), float(_g['x'][0]), float(_g['y'][0])
TEMPAT = dict(nabawi=(20, 40, 5.5), madinah=tuple(LP[0]), badar=tuple(LP[-1]), malaikat=(-2250, 1867, 349), medan=(113, -1797, 112), bandar=(150, -600, 128), arish=(502, -1473, 128), medan0=(113, -1797, 112), rabung=(-2205, 1350, 288))
TEMPAT['uhud'] = tuple(json.load(open(f'{SINI}/data/tempat.json'))['uhud'])
# label: (nama PNG, titik, masuk, keluar, anjakan sudut plat dari titik, sudut plat yang disambung garis)
LABEL = [('l_nabawi', 'nabawi', 11.9, 16.6, (96, -120), 'kiri_bawah'), ('l_uhud', 'uhud', 17.3, 22.0, (-70, -84), 'kanan_bawah'),
         ('l_madinah', 'madinah', 23.5, 37.1, (84, -29), 'kiri_atas'), ('l_badar', 'badar', 25.3, 37.1, (60, -72), 'kiri_bawah'),
         ('l_bandar', 'bandar', 39.1, 42.9, (90, -110), 'kiri_bawah'), ('l_malaikat', 'malaikat', saat(4, 30.90), 52.1, (-70, -96), 'kanan_bawah'), ('l_medan', 'medan', saat(4, 34.60), 52.1, (84, 74), 'kiri_atas'),
         ('l_arish', 'arish', 107.7, 109.7, (84, -90), 'kiri_bawah')]
KM = (24.1, 35.2, 37.1)                                        # garis laluan mula dilukis, tiba, kiraan km hilang (jumlah km daripada kandungan.json). None jika tiada
GARIS4 = (saat(4, 35.3), saat(4, 35.3) + 1.7)                    # garis Medan Badar -> Jabal Malaikat
KOMPAS = (23.0, 52.15, 1792, 138)                              # masuk, keluar, x, y. None jika tiada
KIRAAN = [(ch.NYALA_I, 67.2, 'dg', 0), (ch.NYALA_Q, 67.2, 'dp', 1806)]      # angka mengira naik: masa setiap unit, saat hilang, digit (dg emas, dp perak), tepi kanan (0 = rapat ke garis kiri). [] jika tiada
EFEK = {2: 'laluan', 3: 'sambung', 4: 'tentera', 5: 'hujan', 6: 'bertemu'}      # nombor syot (dari 0): fungsi unsur bergerak. {} jika tiada
# ================================================================== KEKAL: enjin gaya
# blok teks kiri bawah dinaikkan supaya tidak rapat dengan kapsyen: 60 px, atau 84 px jika ada nota
NAIK = {'s1': 60, **{k: 84 if b.get('nota') else 60 for k, b in ISI.get('bab', {}).items() if not b.get('atas')}}
KAP = [[v['mula'] + s - v['dari'] - .05, v['mula'] + v['hingga'] - v['dari'] + .40] for v in AYAT for s, _ in v.get('kapsyen', [])]
for a, b in zip(KAP, KAP[1:]):
    a[1] = min(a[1], b[0])                                     # kapsyen kekal hingga frasa berikutnya bermula
LAY.sort(key=lambda v: not v[0].startswith('gelap'))           # bayang dahulu, kemudian teks (isihan stabil)
_T = {}


def tex(n):
    if n not in _T:
        im = cv2.imread(f'{TX}/{n}.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
        a = im[..., 3]
        ys, xs = np.where(a > .002)
        b = (max(0, ys.min() - 2), min(a.shape[0], ys.max() + 3), max(0, xs.min() - 2), min(a.shape[1], xs.max() + 3))
        _T[n] = (im[b[0]:b[1], b[2]:b[3], :3] * a[b[0]:b[1], b[2]:b[3], None], a[b[0]:b[1], b[2]:b[3], None], b)
    return _T[n]


def tampal(x, rgb, al, py, px, op):
    """Letak tampalan (warna sudah didarab alfa) pada kedudukan sub-piksel (px, py)."""
    iy, ix = int(np.floor(py)), int(np.floor(px))
    fy, fx = py - iy, px - ix
    if fx > .02 or fy > .02:
        M = np.float32([[1, 0, fx], [0, 1, fy]])
        rgb, al = (cv2.copyMakeBorder(v, 0, 1, 0, 1, cv2.BORDER_CONSTANT) for v in (rgb, al))
        sz = (rgb.shape[1], rgb.shape[0])
        rgb, al = cv2.warpAffine(rgb, M, sz), cv2.warpAffine(al, M, sz)[..., None]
    if al.ndim == 2:
        al = al[..., None]
    h, w = al.shape[:2]
    y0, y1, x0, x1 = max(0, iy), min(H, iy + h), max(0, ix), min(W, ix + w)
    if y0 < y1 and x0 < x1:
        q = np.s_[y0 - iy:y1 - iy, x0 - ix:x1 - ix]
        x[y0:y1, x0:x1] = x[y0:y1, x0:x1] * (1 - al[q] * op) + rgb[q] * op


GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
VIG = (1 - .15 * np.clip((((GX - W / 2) / (W / 2)) ** 2 + ((GY - H / 2) / (H / 2)) ** 2 - .35) / 1.65, 0, 1) ** 1.2)[..., None].astype(np.float32)


# ------------------------------------------------------------------ unsur bergerak (hanya yang disebut dalam EFEK dipakai; masa dan tempatnya milik Badar, jadikan contoh)
def tanah(p):
    """Ketinggian tanah medan (bilinear) pada titik (N, 2)."""
    u, v = np.clip((p[:, 0] - MX) / 2, 0, MZ.shape[1] - 1.01), np.clip((p[:, 1] - MY) / 2, 0, MZ.shape[0] - 1.01)
    i, j = u.astype(int), v.astype(int)
    a, b = u - i, v - j
    return (MZ[j, i] * (1 - a) + MZ[j, i + 1] * a) * (1 - b) + (MZ[j + 1, i] * (1 - a) + MZ[j + 1, i + 1] * a) * b


def sinar(x, buf, teras, silau, kuat=1.0, s=(3.2, 11)):
    """Teras terang + silau lembut di sekeliling sesuatu bentuk cahaya."""
    b = cv2.resize(buf, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    g = sum(k * cv2.GaussianBlur(b, (0, 0), v) for k, v in zip((1.15, 1.9), s))
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * kuat
    x = 1 - (1 - x) * (1 - np.clip(g * silau, 0, .92))
    a = buf[..., None]
    return x * (1 - a) + teras * a


def pasukan(x, z, kam, P, hidup, matahari, teras, silau, tenaga=1.0):
    """Satu pasukan: P kedudukan (N, 2), hidup 0..1 setiap penanda, matahari (azimut, dongakan)."""
    n = hidup > .003
    if not n.any():
        return x
    R, C, k = kam
    P, h = P[n], hidup[n]
    g = tanah(P)
    A = ch.unjur(np.c_[P, g], *kam)
    B = ch.unjur(np.c_[P, g + 1.9 * h], *kam)
    v = (A[:, 2] > 1) & (A[:, 0] > -400) & (A[:, 0] < W + 400) & (A[:, 1] > -200) & (A[:, 1] < H + 500)
    if not v.any():
        return x
    P, h, g, A, B = P[v], h[v], g[v], A[v], B[v]
    r = k / A[:, 2]
    az, el = math.radians(matahari[0]), math.radians(matahari[1])
    L = min(9.0, 1.9 / math.tan(el))
    hu = P + np.array([-math.sin(az), math.cos(az)]) * L * h[:, None]
    D = ch.unjur(np.c_[hu, tanah(hu)], *kam)
    by = np.zeros((H, W), np.float32)
    ch.kapsul(by, z, np.c_[A, D, .20 * r, .40 * h].astype(np.float64), 1.2, 1.0)
    x = x * (1 - by[..., None] * np.float32([.80, .92, 1.0]))
    condong = np.clip((C[2] - g) / A[:, 2], .06, 1)             # tompok di tanah kelihatan leper mengikut sudut pandangan
    kl = np.zeros((H, W), np.float32)
    ch.tompok(kl, z, np.c_[A, 1.7 * r, 1.7 * r * condong, .34 * h * tenaga].astype(np.float64), 2.5, 1.0)
    x = x + kl[..., None] * silau * (.10 + .75 * x)
    t = np.zeros((H, W), np.float32)
    ch.kapsul(t, z, np.c_[A, B, .17 * r, np.minimum(1, h * 1.2)].astype(np.float64), .30, .55)
    return sinar(x, t, teras, silau, .62 * tenaga)


WI, WQ = (np.float32((.66, .90, 1.0)), np.float32((.16, .50, .95))), (np.float32((1.0, .965, .93)), np.float32((.95, .66, .46)))


def tentera(x, z, t, kam):
    """Syot 5: penanda menyala dari tengah ke hujung barisan. Tepat 313 dan 1,000."""
    sh = km.SHOTS[4]
    u = (t - sh['t'][0]) / (sh['t'][1] - sh['t'][0])
    m = [a + (b - a) * u for a, b in zip(sh['s0'][:2], sh['s1'][:2])]
    for asal, ofs, ny, (c, g) in ((ch.QURAISY, ch.SAF_Q, ch.NYALA_Q, WQ), (ch.ISLAM, ch.SAF_I, ch.NYALA_I, WI)):
        v = np.clip((t - ny) / .40, 0, 1)
        x = pasukan(x, z, kam, asal + ofs, v * (1 + .22 * np.sin(np.pi * v)), m, c, g)
    return x


def bertemu(x, z, t, kam):
    """Syot 7: dua barisan mara dan bertemu; penanda padam sebelum babak langit."""
    sh = km.SHOTS[6]
    u = (t - sh['t'][0]) / (sh['t'][1] - sh['t'][0])
    m = [a + (b - a) * u for a, b in zip(sh['s0'][:2], sh['s1'][:2])]
    p = min(1., max(0., (t - 75.0) / 6.6))
    s = 58 - 55 * (.55 * p + .45 * p * p)
    padam = 1 - S((t - 80.9) / .95)
    for arah, ofs, rw, (c, g) in ((1, ch.SAF_Q, ch.RAWAK_Q, WQ), (-1, ch.SAF_I, ch.RAWAK_I, WI)):
        q = rw * 2 * np.pi
        P = ch.TENGAH + ofs + ch.MARA * (arah * s + (.8 * np.sin(1.3 * t + q) * p)[:, None]) + ch.SISI * (.35 * np.sin(1.7 * t + 2 * q) * p)[:, None]
        x = pasukan(x, z, kam, P, np.full(len(P), padam) * (.94 + .06 * np.sin(7 * t + q)), m, c, g)
    return debu(x, z, t, kam)


_rd = np.random.default_rng(17)
_n = 1700
DEBU = np.c_[_rd.uniform(-126, 126, _n), _rd.normal(0, 11, _n), 75.4 + 6.0 * _rd.uniform(0, 1, _n) ** .8, _rd.uniform(1.3, 4.4, _n), _rd.uniform(.35, 1, _n) ** 1.5, _rd.uniform(-1, 1, _n)]
_g = _rd.normal(size=(9, 34))                                              # kepekatan berubah sepanjang barisan supaya debu bergumpal lembut
_g = cv2.resize(_g.astype(np.float32), (256, 64), interpolation=cv2.INTER_CUBIC)
DEBU[:, 4] *= np.clip(.62 + .55 * _g[np.clip(((DEBU[:, 2] - 75.4) / 6.1 * 63).astype(int), 0, 63), np.clip((DEBU[:, 0] + 128).astype(int), 0, 255)], .12, 1.6)


def debu(x, z, t, kam):
    """Debu halus yang naik di antara dua barisan, lalu menipis sebelum ayat seterusnya dibaca (82.0 s)."""
    umur = t - DEBU[:, 2]
    n = umur > 0
    if not n.any():
        return x
    d, u = DEBU[n], umur[n]
    p = min(1., max(0., (t - 75.0) / 6.6))
    lebar = 58 - 55 * (.55 * p + .45 * p * p)
    ke = d[:, 1] + np.sign(d[:, 5]) * lebar * .8 * (np.abs(d[:, 5]) > .35)   # sebahagian mengikut barisan, selebihnya di tengah
    P = ch.TENGAH + ch.SISI * (d[:, 0] - 1.3 * u)[:, None] + ch.MARA * ke[:, None]
    r = d[:, 3] * (.7 + .62 * u)
    Q = ch.unjur(np.c_[P, tanah(P) + .45 * r + .42 * u], *kam)
    a = d[:, 4] * np.clip(u / .9, 0, 1) * np.clip((6.2 - u) / 3.2, 0, 1) * (.090 + .160 * S((t - 78.4) / 2.0))
    b = np.zeros((H // 2, W // 2), np.float32)
    q = kam[2] / np.maximum(Q[:, 2], 1)
    ch.tompok(b, z, np.c_[Q, 1.3 * r * q, .72 * r * q, a * np.clip((Q[:, 2] - 14) / 30, 0, 1)].astype(np.float64), 8.0, 2.0)
    b = .56 * (1 - np.exp(-1.5 * b)) * (1 - .92 * S((t - 80.7) / 1.4))
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return x * (1 - b) + b * np.float32((.42, .57, .80))


def laluan(x, z, t, kam):
    """Garis laluan Madinah -> Badar yang dilukis beransur; bahagian di sebalik gunung lebih malap."""
    A = ch.unjur(LP, *kam)
    j, i = np.clip(np.rint(A[:, 1]).astype(int), 0, H - 1), np.clip(np.rint(A[:, 0]).astype(int), 0, W - 1)
    nampak = np.convolve(np.pad((A[:, 2] < z[j, i] * 1.012 + .35).astype(float), 12, 'edge'), np.ones(25) / 25, 'valid')
    p = maju(t)
    ada = min(1., max(0., (t - 23.3) / .8))
    titik = (np.floor(_q * 150 / .9) % 2 == 0)
    n = np.arange(len(LP) - 1)
    b = np.zeros((H, W), np.float32)
    Z = np.c_[A[:-1, :2], np.ones(len(n)), A[1:, :2], np.ones(len(n))]
    ch.kapsul(b, z, np.c_[Z, np.full(len(n), 1.5), .55 * ada * titik[:-1] * (.45 + .55 * nampak[:-1]) * (_q[:-1] > p)].astype(np.float64), 1e9, 1.0)
    x = x * (1 - b[..., None]) + b[..., None] * KRIM
    if p > 0:
        g = np.zeros((H, W), np.float32)
        ch.kapsul(g, z, np.c_[Z, np.full(len(n), 5.0), .55 * (_q[:-1] <= p) * nampak[:-1]].astype(np.float64), 1e9, 1.0)
        x = x * (1 - g[..., None] * .55)                       # garis luar gelap supaya jelas di atas gunung
        g[:] = 0
        ch.kapsul(g, z, np.c_[Z, np.full(len(n), 2.7), (_q[:-1] <= p) * (.38 + .62 * nampak[:-1])].astype(np.float64), 1e9, 1.0)
        kp = kepala(t, kam)
        ch.kapsul(g, z, np.array([[kp[0], kp[1], 1, kp[0] + .01, kp[1], 1, 7.5, 1.0]]), 1e9, 1.0)
        x = sinar(x, g, np.float32((.55, .86, 1.0)), np.float32((.12, .50, .95)), .60, (3, 9))
    for n_, a in (('madinah', 23.4), ('badar', 25.2)):         # denyut di dua tempat
        u = ch.unjur([TEMPAT[n_]], *kam)[0]
        for k in range(2):
            f = ((t - a) / 2.5 + k / 2) % 1
            if t > a:
                gelang(x, u[:2], 9 + 30 * f, (1 - f) * .8 * min(1, (t - a) / .4))
        if t > a:
            cv2.circle(x, tuple(int(round(v * 16)) for v in u[:2]), 7 * 16, tuple(float(v) for v in KRIM), -1, cv2.LINE_AA, 4)
    return x


def gelang(x, c, r, op):
    y0, y1, x0, x1 = max(0, int(c[1] - r - 4)), min(H, int(c[1] + r + 5)), max(0, int(c[0] - r - 4)), min(W, int(c[0] + r + 5))
    if y0 < y1 and x0 < x1:
        d = np.abs(np.hypot(GX[y0:y1, x0:x1] - c[0], GY[y0:y1, x0:x1] - c[1]) - r)
        a = (np.clip(1.8 - d, 0, 1) * op)[..., None]
        x[y0:y1, x0:x1] = x[y0:y1, x0:x1] * (1 - a) + EMAS * a


maju = lambda t: (lambda u: .55 * u + .45 * u * u * (3 - 2 * u))(min(1., max(0., (t - KM[0]) / (KM[1] - KM[0]))))


def kepala(t, kam):
    p = maju(t)
    return ch.unjur([[np.interp(p, _q, LP[:, i]) for i in range(3)]], *kam)[0]


def sambung(x, z, t, kam):
    """Syot 4: garis dari Medan Badar ke Jabal Malaikat."""
    p = E((t - GARIS4[0]) / (GARIS4[1] - GARIS4[0]))
    if t < GARIS4[0]:
        return x
    a, b, u = np.array(TEMPAT['medan0'], float), np.array(TEMPAT['malaikat'], float), np.linspace(0, 1, 160)[:, None]
    A = ch.unjur(a + (b - a) * u + np.array([0, 0, 1]) * 4 * 210 * u * (1 - u), *kam)
    Z = np.c_[A[:-1], A[1:]]
    al = (u[:-1, 0] <= p) * min(1., max(0., (52.2 - t) / .3))
    g = np.zeros((H, W), np.float32)
    ch.kapsul(g, z, np.c_[Z, np.full(len(Z), 4.2), .5 * al].astype(np.float64), 60., 1.0)
    x = x * (1 - g[..., None] * .5)
    g[:] = 0
    ch.kapsul(g, z, np.c_[Z, np.full(len(Z), 1.9), .96 * al].astype(np.float64), 60., 1.0)
    return sinar(x, g, np.float32((.55, .86, 1.0)), np.float32((.12, .50, .95)), .40, (2.5, 8))


_rh = np.random.default_rng(8)
TITIS = _rh.random((5200, 3)) * (30, 30, 14)
KELAM = np.stack([cv2.GaussianBlur(_rh.normal(size=(1080 + 720, 1920)).astype(np.float32), (0, 0), sigmaX=1.0, sigmaY=26) * 7 for _ in range(2)])


def hujan(x, z, t, kam):
    """Syot 6: titisan hujan 3D di sekitar kamera, tirai hujan jauh, percikan di tanah dan kelip pelita."""
    R, C, k = kam
    api = np.clip((x[..., 2:3] - x[..., :1] - .10) * 3, 0, 1)
    f = .5 * math.sin(9.1 * t) + .3 * math.sin(14.7 * t + 1) + .2 * math.sin(23.3 * t + 2)
    x = x * (1 + .055 * f * api)
    jauh = np.clip(z / 60, 0, 1)
    for m, laju, k_ in ((0, 900, .016), (1, 1300, .012)):
        o = int(t * laju) % 720
        x = x + (np.maximum(0, KELAM[m][720 - o:1800 - o]) * k_ * jauh)[..., None] * np.float32((1.0, .92, .82))
    v = np.array([1.5, -.8, -9.0])
    b0 = np.floor(C[None] - (15, 15, 6))
    p = b0 + (TITIS + v * t - b0) % (30, 30, 14)
    A, B = ch.unjur(p, *kam), ch.unjur(p - v * .55 / FPS, *kam)
    n = (A[:, 2] > 2.2) & (B[:, 2] > 2.2)
    g = np.zeros((H, W), np.float32)
    ch.kapsul(g, z, np.c_[A[n], B[n], np.minimum(1.25, .0030 * k / A[n, 2]), np.clip(.50 - A[n, 2] * .012, .20, .5) * np.clip((A[n, 2] - 1.6) / 4, .25, 1)].astype(np.float64), .1, .55)
    x = x + g[..., None] * (.13 + 1.1 * cv2.resize(cv2.GaussianBlur(cv2.resize(x, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 6), (W, H), interpolation=cv2.INTER_LINEAR)) * np.float32((1.05, 1, .95))
    q = np.zeros((H, W), np.float32)                           # percikan: titik kecil yang hidup 3 bingkai
    fr = int(round(t * FPS))
    for umur in range(3):
        r = np.random.default_rng(9000 + fr - umur)
        d, a = 2.5 + 26 * r.random(260) ** .7, r.uniform(-.62, .62, 260)
        ar = math.atan2(R[2][0], R[2][1])
        s = np.c_[C[0] + d * np.sin(ar + a), C[1] + d * np.cos(ar + a)]
        U = ch.unjur(np.c_[s, tanah(s) + .02 + .03 * umur], *kam)
        rr = (.02 + .022 * umur) * k / np.maximum(U[:, 2], .5)
        ch.tompok(q, z, np.c_[U, rr * 1.5, rr * .55, np.full(260, (.34, .24, .12)[umur])].astype(np.float64), .5, 1.0)
    return x + q[..., None] * (.10 + .8 * x)


# ------------------------------------------------------------------ satu syot
_K = {}


def senarai(i):
    """Bingkai kunci syot i yang sudah siap."""
    if i not in _K:
        o = []
        for p in glob.glob(f'{FR}/s{i + 1:02d}_*.png'):
            m = re.search(r'_(-?[\d.]+)\.png$', p)
            if m and 'tmp' not in os.path.basename(p) and os.path.exists(p[:-4] + '.npy'):
                t = float(m[1]) / FPS
                _, _, l, c, n = km.kamera(t, i)
                o.append(tera.Kunci(t, tera.kam_np(l, c, n), p, p[:-4] + '.npy'))
        _K[i] = sorted(o, key=lambda k: k.t)
    return _K[i]


def kabur(x, z, t, i, kam, rana=.4):
    """Kabur gerakan rana 144 darjah, dikira tepat daripada kedalaman dan gerakan kamera."""
    _, _, l, c, n = km.kamera(t + .5 / FPS, i)
    k2 = tera.kam_np(l, c, n)
    _, _, l, c, n = km.kamera(t - .5 / FPS, i)
    k1 = tera.kam_np(l, c, n)
    v = (ch.alir(z, *kam, *k2, 8, W, H) - ch.alir(z, *kam, *k1, 8, W, H)) * rana
    m = float(np.percentile(np.linalg.norm(v, axis=2), 98))
    if m < .8:
        return x
    v = cv2.resize(cv2.GaussianBlur(v, (0, 0), 1.0), (W, H), interpolation=cv2.INTER_LINEAR)
    n = 5 if m < 5 else 9
    o = np.zeros_like(x)
    for s in ((np.arange(n) - (n - 1) / 2) / n).astype(np.float32):
        o += cv2.remap(x, GX + v[..., 0] * s, GY + v[..., 1] * s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return o / n


def adegan(i, t):
    """Syot i pada masa t (tanpa teks): kunci -> bingkai, unsur bergerak, kabur gerakan, gred."""
    _, _, l, c, n = km.kamera(t, i)
    kam = tera.kam_np(l, c, n)
    x, z = tera.bina(t, senarai(i), kam)
    x = np.clip(x, 0, 255) / 255
    T = [k.t for k in senarai(i)]
    j = min(len(T) - 1, max(1, int(np.searchsorted(T, t))))
    u = min(1, max(0, (t - T[j - 1]) / (T[j] - T[j - 1]))) if len(T) > 1 else 0      # satu kunci sahaja semasa mencuba bingkai
    x = np.clip(x + (.49 + .40 * u * (1 - u)) * (x - cv2.GaussianBlur(x, (0, 0), 1.1)), 0, 1)     # pulihkan ketajaman selepas persampelan semula; lebih sedikit di antara dua kunci supaya sekata
    if i in EFEK:
        x = globals()[EFEK[i]](x, z, t, kam).astype(np.float32)
    x = kabur(x, z, t, i, kam)
    tepu, kon, dedah, wb, (thr, amt) = GAYA[i]
    s = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b = s * np.clip((s.max(2, keepdims=True) - thr) / (1 - thr), 0, 1)
    g = .55 * cv2.GaussianBlur(b, (0, 0), 5) + .45 * cv2.GaussianBlur(b, (0, 0), 18)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * np.array([.50, .78, 1.0], np.float32)
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(g * amt * 1.5, 0, 1))
    x = 1 - (1 - x) ** dedah if dedah < 1.12 else 1 - (1 - x) ** dedah
    x = x * np.array(wb, np.float32)
    y = x.mean(2, keepdims=True)
    x = np.clip(y + (x - y) * tepu, 0, 1)
    x = x + kon * (x * x * (3 - 2 * x) - x)
    return x * VIG


# ------------------------------------------------------------------ grafik
def garis(x, a, b, u, op, warna, jejari=0):
    """Garis penunjuk anti-alias dari titik a ke b (dilukis sebanyak u) dengan gelang kecil pada a."""
    p = np.array([a, a + (b - a) * u], float)
    y0, y1 = max(0, int(p[:, 1].min()) - 16), min(H, int(p[:, 1].max()) + 17)
    x0, x1 = max(0, int(p[:, 0].min()) - 16), min(W, int(p[:, 0].max()) + 17)
    if y0 >= y1 or x0 >= x1:
        return
    q = [tuple(int(round(v)) for v in (r - (x0, y0)) * 16) for r in p]
    for tebal, c, k in ((5, np.zeros(3, np.float32), .34), (2, warna, 1.0)):
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        if np.linalg.norm(p[1] - p[0]) > jejari + 1:
            d = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0]) * jejari
            cv2.line(m, tuple(int(round(v)) for v in (p[0] + d - (x0, y0)) * 16), q[1], 255, tebal, cv2.LINE_AA, 4)
        if jejari:
            cv2.circle(m, q[0], jejari * 16, 255, tebal, cv2.LINE_AA, 4)
        m = (m.astype(np.float32) / 255 * k * op)[..., None]
        x[y0:y1, x0:x1] = x[y0:y1, x0:x1] * (1 - m) + c * m


def label(x, t, kam):
    for n, titik, a, z, (dx, dy), sudut in LABEL:
        if not a <= t < z:
            continue
        p = ch.unjur([TEMPAT[titik]], *kam)[0]
        if p[2] <= 0 or not (-60 < p[0] < W + 60 and -60 < p[1] < H + 60):
            continue
        p, o = p[:2], min(1, max(0, (z - t) / .28))
        rgb, al, _ = tex(n)
        h, w = al.shape[:2]
        c = p + (dx, dy)
        c[0] = min(W - 60 - (0 if 'kanan' in sudut else w), max(60 + (w if 'kanan' in sudut else 0), c[0]))      # plat kekal dalam bingkai
        garis(x, p, c, E((t - a) / .35), min(1, (t - a) / .15) * o, EMAS, 7)
        u = E((t - a - .22) / .40)
        if u > 0:
            tampal(x, rgb, al, c[1] - (h if 'bawah' in sudut else 0), c[0] - (w if 'kanan' in sudut else 0) + (10 if 'kanan' in sudut else -10) * (1 - u), u * o)
    if KM and KM[0] <= t < KM[2]:                              # kiraan kilometer di hadapan garis
        p = kepala(t, kam)
        rgb, al, _ = tex(f'km_{int(round(maju(t) * ISI["km"])):03d}')
        d = S((t - KM[1] + .6) / 1.0)                           # di Badar, angka turun ke bawah titik supaya tidak bertindih dengan label
        h, w = al.shape[:2]                                    # di sebelah kiri hujung garis; di Badar, tepat di bawah titik
        tampal(x, rgb, al, p[1] - h / 2 * (1 - d) + 28 * d, p[0] - (24 + w) * (1 - d) - w / 2 * d, min(1, (t - KM[0]) / .3) * min(1, max(0, (KM[2] - t) / .28)))


def kompas(x, t, kam):
    """Dail berputar supaya anak panah emas sentiasa menunjuk utara sebenar; huruf kekal tegak."""
    if not KOMPAS or not KOMPAS[0] <= t < KOMPAS[1]:
        return
    a, z, cx, cy = KOMPAS
    h = math.degrees(math.atan2(kam[0][2][0], kam[0][2][1]))
    i = km.syot(t)
    c = km.SHOTS[i]['t'][0]
    if a < c <= t < c + .7:                                    # potongan syot: putar licin dari arah lama ke arah baharu
        _, _, l, g, n = km.kamera(c - 1 / FPS, i - 1)
        r = tera.kam_np(l, g, n)[0]
        h0 = math.degrees(math.atan2(r[2][0], r[2][1]))
        h = h0 + ((h - h0 + 180) % 360 - 180) * S((t - c) / .7)
    op = min(1, (t - a) / .5) * min(1, max(0, (z - t) / .28))
    rgb, al, (y0, y1, x0, x1) = tex('kompas')
    pad = 12
    rgb, al = (cv2.copyMakeBorder(v, pad, pad, pad, pad, cv2.BORDER_CONSTANT) for v in (rgb, al))
    M = cv2.getRotationMatrix2D((float(150 - x0 + pad), float(150 - y0 + pad)), h, 1.0)
    sz = (rgb.shape[1], rgb.shape[0])
    tampal(x, cv2.warpAffine(rgb, M, sz, flags=cv2.INTER_LINEAR), cv2.warpAffine(al, M, sz, flags=cv2.INTER_LINEAR), cy - (150 - y0 + pad), cx - (150 - x0 + pad), op)
    for n, b in (('U', 0), ('T', 90), ('S', 180), ('B', 270)):
        rgb, al, (y0, y1, x0, x1) = tex(f'arah_{n}')
        q = np.radians(b - h)
        tampal(x, rgb, al, cy - 50 * np.cos(q) - (y1 - y0) / 2, cx + 50 * np.sin(q) - (x1 - x0) / 2, op)


def angka(x, n, kanan, atas, op, jenis):
    """Nombor besar dengan lebar digit tetap, hujung kanan di `kanan`."""
    for c in reversed(f'{n:,}'):
        lebar = 46 if c == ',' else 100
        kanan -= lebar
        rgb, al, (y0, _, x0, _) = tex(f"{jenis}_{'koma' if c == ',' else c}")
        tampal(x, rgb, al, atas + y0 - 100, kanan + x0 - 100 - (118 - 100) / 2 * (c != ',') - 2 * (c == ','), op)


def kiraan(x, t):
    for ny, z, jenis, kanan in KIRAAN:
        n = int((t >= ny).sum())
        kanan = kanan or 108 + 100 * len(str(n))               # kiri: rapat ke garis; kanan: rapat ke garis kanan
        if n and t < z:
            angka(x, n, kanan, 122, min(1, (t - ny.min()) / .2) * min(1, max(0, (z - t) / .28)), jenis)


def kapsyen(x, t):
    for i, (a, z) in enumerate(KAP, 1):
        if a <= t < z:
            rgb, al, (y0, _, x0, _) = tex(f'kap_{i:02d}')
            tampal(x, rgb, al, y0 + 8 * (1 - E((t - a) / .2)), x0, min(1, (t - a + 1 / FPS) / .13) * min(1, (z - t) / .13))


def bingkai(f):
    t = f / FPS
    i = km.syot(t)
    x = adegan(i, t)
    c = CUT[i]
    if c and f - c < LARUT.get(c, 0):                                 # peralihan larut; kedua-dua syot terus bergerak
        x += (adegan(i - 1, t) - x) * (1 - S((f - c + 1) / (LARUT[c] + 1)))
    _, _, l, g, n = km.kamera(t, i)
    kam = tera.kam_np(l, g, n)
    siap = False
    for n, a, z, dx, dy, d, kind in LAY + [('', 0, 999, 0, 0, 1, '')]:
        if not n.startswith('gelap') and not siap:             # selepas bayang, sebelum teks
            label(x, t, kam)
            kompas(x, t, kam)
            kiraan(x, t)
            siap = True
        ekor = .47 if n.startswith('gelap') else 0             # bayang pudar perlahan merentas potongan syot supaya langit tidak berkelip
        if not n or not a <= t < z + ekor:
            continue
        u, o = E((t - a) / d), 1 - S((t - z + .28) / (.28 + ekor)) if ekor else min(1, max(0, (z - t) / .28))
        rgb, al, (y0, y1, x0, x1) = tex(n)
        if kind == 'v':
            m = np.arange(y1 - y0) >= (1 - u) * (y1 - y0)
            rgb, al = rgb * m[:, None, None], al * m[:, None, None]
        b, _, u_ = n.partition('_')
        naik = NAIK.get(b, 0) if u_ in ('garis', 'tajuk', 'kota', 'sub', 'nota') else 0
        tampal(x, rgb, al, y0 - naik + dy * (1 - u), x0 + dx * (1 - u), min(1, (t - a) / (d * .7)) * o)
    kapsyen(x, t)
    x *= min(1, max(0, (NF - 1 - f) / 16))                     # keluar ke hitam; bingkai pertama kekal cerah untuk gambar kecil
    r = np.random.default_rng(f).normal(0, .6 / 255, (H, W, 1)).astype(np.float32)   # dither: elak jalur pada langit
    return (np.clip(x + r, 0, 1) * 255 + .5).astype(np.uint8)


def main():
    if '--cuba' in sys.argv:
        k = sys.argv.index('--cuba')
        os.makedirs(sys.argv[k + 2], exist_ok=True)
        F = [int(v) for v in sys.argv[k + 1].split(',')]
        with Pool(int(os.environ.get('KERJA', '2'))) as p:
            for f, im in zip(F, p.imap(bingkai, F)):
                cv2.imwrite(f'{sys.argv[k + 2]}/g{f:04d}.png', im)
        return
    bh = sys.argv[sys.argv.index('--bahagian') + 1].split(',') if '--bahagian' in sys.argv else None      # satu julat bingkai sahaja, tanpa audio (disambung oleh sambung.sh)
    a, z = (int(v) for v in bh) if bh else (0, NF)
    perlu = {i for i, c in enumerate(CUT) if c < z and (CUT + [NF])[i + 1] + LARUT.get((CUT + [NF])[i + 1], 0) > a}      # termasuk syot sebelumnya semasa peralihan larut
    for i, s in enumerate(km.SHOTS):                           # semua kunci dalam jadual mesti sudah ada
        if i not in perlu:
            continue
        ada = {round(k.t * FPS, 1) for k in senarai(i)}
        kurang = [f for j, f in km.giliran(s['set'], 0) if j == i and round(f, 1) not in ada]
        if kurang:
            sys.exit(f">> syot {i + 1} ({s['n']}): bingkai kunci belum lengkap, tinggal {len(kurang)}")
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *(['-an'] if bh else ['-i', AU]),
           '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slower', '-crf', '19', '-profile:v', 'high', '-level', '4.1', '-g', '48',
           '-maxrate', '5900k', '-bufsize', '12M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
           *([] if bh else ['-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-t', str(km.DUR), '-metadata:s:a:0', 'language=msa']), '-movflags', '+faststart', '-metadata', f'title={JUDUL}', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(int(os.environ.get('KERJA', '4'))) as pool:
        for i, fr in enumerate(pool.imap(bingkai, range(a, z), chunksize=6 if bh else 12)):
            p.stdin.write(fr.tobytes())
            if i % 120 == 119:
                print(f'>> {i + 1}/{z - a}', flush=True)
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == '__main__':
    main()
