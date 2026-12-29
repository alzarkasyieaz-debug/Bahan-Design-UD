"""Komposit akhir gaya Dokumentari Islamik: bingkai kunci -> 24 fps, unsur bergerak, gred, label, teks, kapsyen dan audio -> MP4 1920x1080.
python gabung.py folder_kunci folder_teks audio.wav keluar.mp4 [--cuba 60,700 folder]
Set KERJA=<bilangan proses>. Kamera sama dengan render (blender/kamera.py), jadi label dan penanda melekat tepat pada tempatnya.

Blok TUKAR berisi semua masa, gred, tempat dan kesan bagi satu video (di sini: Perang Uhud). Selebihnya ialah enjin gaya dan tidak perlu diubah."""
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


def kata(n, frasa):
    """Masa video apabila satu frasa mula disebut dalam syot n (daripada 'kata' dalam narasi.json, atau anggaran mengikut kedudukan huruf)."""
    for v in AYAT:
        if v['syot'] == n and frasa.lower() in v['ucapan'].lower():
            k = v['ucapan'].lower().index(frasa.lower())
            return v['mula'] + (v['kata'][len(v['ucapan'][:k].split())] - v['dari'] if 'kata' in v else (v['hingga'] - v['dari']) * k / len(v['ucapan']))
    raise KeyError((n, frasa))


saat = lambda n, w: next(v['mula'] + w - v['dari'] for v in AYAT if v['syot'] == n and v['dari'] - .1 <= w <= v['hingga'])      # masa rakaman -> masa video

# ================================================================== TUKAR UNTUK SETIAP VIDEO
LARUT = {240: 14, 480: 14, 780: 16, 1020: 36, 1260: 14, 1500: 12, 1680: 12, 1860: 20, 2100: 22, 2400: 22, 2640: 14}      # bingkai potongan: panjang peralihan larut (tiada = potongan terus)
# gred setiap syot: tepu, kontras, dedahan, imbangan BGR, cahaya (ambang, kuat)
GAYA = [(1.10, .24, 1.03, (1, 1, 1), (.90, .22)), (1.22, .34, 1.20, (.95, 1, 1.03), (.96, .10)), (1.12, .22, 1.04, (.98, 1, 1.01), (.92, .20)), (1.12, .24, 1.05, (1, 1, 1), (.94, .16)),
        (1.10, .24, 1.06, (.99, 1, 1.01), (.90, .20)), (1.10, .24, 1.05, (.99, 1, 1.01), (.90, .20)), (1.10, .24, 1.03, (.99, 1, 1.01), (.92, .18)), (1.10, .24, 1.02, (.98, 1, 1.02), (.90, .24)),
        (1.10, .20, 1.02, (1, 1, 1.01), (.86, .36)), (1.06, .16, .98, (1, 1, 1), (.90, .20)), (1.12, .24, 1.03, (1, 1, 1), (.94, .16)), (1.10, .24, 1.06, (.98, 1, 1.01), (.88, .34))]
LAY = [('gelap_buka', .25, 9.55, 0, 0, .7, 'f'), ('s1_garis', .40, 9.50, 0, 0, .55, 'v'), ('s1_tajuk', .50, 9.48, -46, 0, .7, 'f'), ('s1_kota', .95, 9.46, -40, 0, .6, 'f'), ('s1_sub', 1.40, 9.44, -40, 0, .6, 'f')]
LAY += bab('s2', 10.75, 19.85, nota=True) + bab('s3', 20.85, 32.35, nota=True) + bab('s4', 33.25, 42.25) + bab('s5', 44.10, kata(5, 'jangan') - .35) + bab('s7', 63.10, 69.85) + bab('s8', 70.45, 77.30, nota=True) + bab('s9', 78.15, 87.15, nota=True) + bab('mk', 100.65, kata(11, 'Uhud, gunung') - .35)
LAY += [('gelap_laluan', 14.9, 19.85, 0, 0, .6, 'f'), ('s2_a', kata(2, 'tiga ribu') - .05, 19.85, 0, 22, .45, 'f'), ('s2_b', kata(2, 'mara') + .30, 19.85, 0, 22, .45, 'f')]
LAY += [('gelap_kad', 22.6, 32.35, 0, 0, .8, 'f'), ('s3_a', kata(3, 'seribu') - .05, 32.25, 0, 22, .45, 'f'), ('s3_b', kata(3, 'tiga ratus') - .05, 32.25, 0, 22, .45, 'f'), ('s3_c', kata(3, 'tujuh ratus') - .05, 32.25, 0, 22, .45, 'f')]
LAY += [('gelap_unta', 43.0, 52.35, 0, 0, .5, 'f'), ('s5_a', kata(5, 'Lima puluh') - .05, 52.35, 0, 22, .45, 'f'), ('gelap_kapsyen', 46.6, 52.30, 0, 0, .5, 'f'), ('s5_ruj', kata(5, 'jangan') - .1, 52.30, 0, 8, .5, 'f')]
LAY += [('gelap_dua', 52.7, 62.35, 0, 0, .7, 'f'), ('s6_garis2', 52.95, 62.27, 0, 0, .5, 'v'), ('s6_kanan', 53.05, 62.25, 36, 0, .45, 'f'), ('s6_kanan2', 53.35, 62.23, 36, 0, .45, 'f'), ('s6_nota', 54.0, 62.21, 0, 0, .7, 'f'),
        ('s6_garis', 54.15, 62.27, 0, 0, .5, 'v'), ('s6_kiri', 54.25, 62.25, -36, 0, .45, 'f'), ('s6_kiri2', 54.55, 62.23, -36, 0, .45, 'f')]
LAY += [('gelap_syahid', 81.9, 87.15, 0, 0, .8, 'f'), ('s9_a', kata(9, 'Tujuh puluh') - .05, 87.1, 0, 22, .45, 'f')]
LAY += [('gelap_ayat', 87.75, 100.15, 0, 0, .8, 'f'), ('ayat_ar', 88.30, 99.70, 0, 0, .9, 'f'), ('ayat_ms', 89.65, 99.66, 0, 0, .7, 'f'), ('ayat_ru', 90.25, 99.62, 0, 0, .7, 'f')]
LAY += [('gelap_kapsyen', kata(11, 'Uhud, gunung') - .5, 109.70, 0, 0, .5, 'f'), ('mk_ruj', kata(11, 'Uhud, gunung') - .1, 109.65, 0, 8, .5, 'f')]
LAY += [('gelap_tajuk', 109.95, 999, 0, 0, .9, 'f'), ('s11_garis', 110.80, 999, 0, 0, .6, 'v'), ('s11_tajuk', 110.85, 999, -46, 0, .8, 'f'), ('s11_sub', 111.45, 999, -40, 0, .7, 'f')]
LAY += [(f's11_k{i}', v['mula'] + s - v['dari'] + .05, 999, 0, 14, .5, 'f') for v in AYAT for i, (s, _) in enumerate(v.get('penutup', []), 1)]
LAY += [('gelap_nota', 115.9, 999, 0, 0, .8, 'f'), ('s11_nota', 116.1, 999, 0, 0, .7, 'f')]

# garis laluan Makkah -> Uhud (km, ketinggian ditegaskan seperti blender/laluan.py)
_l = np.load(f'{OLAH}/laluan.npz')
LP = np.c_[_l['P'] / 1000, _l['zp'] / 1000 * 2.2]
LD = _l['d'] / _l['d'][-1]
_q = np.linspace(0, 1, 2600)
LP = np.stack([np.interp(_q, LD, LP[:, i]) for i in range(3)], 1)
for i in range(3):
    LP[:, i] = np.convolve(np.pad(LP[:, i], 9, 'edge'), np.hanning(21)[1:-1] / np.hanning(21).sum(), 'valid')
LP[:, 2] += .16


class Muka:
    """Ketinggian tanah (bilinear) daripada satu grid sekata, disambung kepada permukaan lain di luar tepinya."""

    def __init__(s, z, x, y, luar=None, tepi=0.0):
        s.z, s.x0, s.y0, s.d, s.luar = z.astype(np.float32), float(x[0]), float(y[0]), float(x[1] - x[0]), luar
        s.had = (float(x[0]) + tepi, float(x[-1]) - tepi, float(y[0]) + tepi, float(y[-1]) - tepi)

    def __call__(s, p):
        u, v = np.clip((p[:, 0] - s.x0) / s.d, 0, s.z.shape[1] - 1.01), np.clip((p[:, 1] - s.y0) / s.d, 0, s.z.shape[0] - 1.01)
        i, j = u.astype(int), v.astype(int)
        a, b, z = u - i, v - j, s.z
        h = (z[j, i] * (1 - a) + z[j, i + 1] * a) * (1 - b) + (z[j + 1, i] * (1 - a) + z[j + 1, i + 1] * a) * b
        if s.luar is None:
            return h
        x0, x1, y0, y1 = s.had
        return np.where((p[:, 0] > x0) & (p[:, 0] < x1) & (p[:, 1] > y0) & (p[:, 1] < y1), h, s.luar(p))


_g, _b, _m, _h = (np.load(f'{OLAH}/{n}.npz') for n in ('medan', 'bukit', 'madinah', 'halaman'))
tanah = Muka(_b['lama'], _b['x'], _b['y'], Muka(_g['z'], _g['x'], _g['y']), 8)      # medan Uhud 3 Hijrah, termasuk Bukit Pemanah
tanahM = Muka(_h['z'], _h['x'], _h['y'], Muka(_m['z'], _m['ax'], _m['ay']), 14)     # Madinah 3 Hijrah
TEMPAT = dict(makkah=tuple(LP[0]), uhudp=tuple(LP[-1]), nabawi=(20, 40, 5.5), uhud=(260, 960, 176), bukit=(12, -12, 11), makam=(-40, 168, 2.5), masjid=(62, 132, 32))
TEMPAT['uhudm'] = tuple(json.load(open(f'{SINI}/data/tempat.json', encoding='utf-8'))['uhud'])
# label: (nama PNG, titik, masuk, keluar, anjakan sudut plat dari titik, sudut plat yang disambung garis)
LABEL = [('l_makkah', 'makkah', 10.9, 13.4, (84, 60), 'kiri_atas'), ('l_uhudp', 'uhudp', 14.6, 19.85, (96, -48), 'kiri_bawah'),
         ('l_nabawi', 'nabawi', 20.9, 25.4, (-206, -120), 'kanan_bawah'), ('l_uhudm', 'uhudm', 24.2, 32.3, (-92, -36), 'kanan_bawah'),
         ('l_uhud', 'uhud', kata(4, 'Uhud') - .1, 38.4, (-80, -100), 'kanan_bawah'), ('l_makam', 'makam', 39.0, 42.2, (-84, -92), 'kanan_bawah'), ('l_bukit', 'bukit', kata(4, 'Bukit Pemanah') - .1, 42.2, (92, -84), 'kiri_bawah'),
         ('l_masjid', 'masjid', 101.6, 109.6, (70, -236), 'kiri_bawah')]
KM = (11.7, 18.7, 19.85)                                        # garis laluan mula dilukis, tiba, kiraan km hilang (jumlah km daripada kandungan.json). None jika tiada
KOMPAS = [(10.4, 19.85, 1792, 138), (32.9, 42.25, 1792, 138)]   # masuk, keluar, x, y. [] jika tiada
KIRAAN = [(ch.NYALA_Q, 62.25, 'dp', 0), (ch.NYALA_I, 62.25, 'dg', 1806)]      # angka mengira naik: masa setiap unit, saat hilang, digit (dg emas, dp perak), tepi kanan (0 = rapat ke garis kiri). [] jika tiada
EFEK = {1: 'laluan', 2: 'rombongan', 4: 'pemanah', 5: 'tentera', 6: 'turun', 7: 'berkuda', 8: 'syahid'}      # nombor syot (dari 0): fungsi unsur bergerak. {} jika tiada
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


# ------------------------------------------------------------------ unsur bergerak (hanya yang disebut dalam EFEK dipakai)
def sinar(x, buf, teras, silau, kuat=1.0, s=(3.2, 11)):
    """Teras terang + silau lembut di sekeliling sesuatu bentuk cahaya."""
    b = cv2.resize(buf, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    g = sum(k * cv2.GaussianBlur(b, (0, 0), v) for k, v in zip((1.15, 1.9), s))
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * kuat
    x = 1 - (1 - x) * (1 - np.clip(g * silau, 0, .92))
    a = buf[..., None]
    return x * (1 - a) + teras * a


def pasukan(x, z, kam, P, hidup, matahari, teras, silau, tenaga=1.0, tanah=tanah):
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


KELABU = np.float32((.72, .76, .80)), np.float32((.42, .46, .50))


def matahari(i, t):
    """Azimut dan dongakan matahari syot i pada masa t (sama dengan render)."""
    sh = km.SHOTS[i]
    u = min(1., max(0., (t - sh['t'][0]) / (sh['t'][1] - sh['t'][0])))
    return [a + (b - a) * u for a, b in zip(sh['s0'][:2], sh['s1'][:2])]


def luncur(t, a, v0, v1, d):
    """Jarak (m) sejak saat a apabila laju bertukar licin daripada v0 kepada v1 dalam d saat."""
    x = np.maximum(0, np.asarray(t, float) - a)
    u = np.minimum(1, x / d)
    return v0 * x + (v1 - v0) * (d * (u ** 3 - u ** 4 / 2) + np.maximum(0, x - d))


def kepul(x, z, kam, P, r, a, warna=(.66, .77, .88), padat=.60):
    """Kepulan debu lembut: kedudukan 3D (N, 3), jejari (m), kepekatan."""
    Q = ch.unjur(P, *kam)
    q = kam[2] / np.maximum(Q[:, 2], 1)
    b = np.zeros((H // 2, W // 2), np.float32)
    ch.tompok(b, z, np.c_[Q, 1.3 * r * q, .72 * r * q, a * np.clip((Q[:, 2] - 14) / 30, 0, 1)].astype(np.float64), 8.0, 2.0)
    b = cv2.resize(padat * (1 - np.exp(-1.5 * b)), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return x * (1 - b) + b * np.float32(warna)


JLN, _ = ch.lengkung(km.JALAN)


def rombongan(x, z, t, kam):
    """Syot 3: 1,000 cahaya keluar dari Madinah; 300 di belakang berpatah balik dan malap, 700 terus ke arah Uhud."""
    m = matahari(2, t)
    ny = 20.15 + 2.6 * ch.ROM_S / ch.ROM_S.max() + .25 * ch.ROM_R
    v = np.clip((t - ny) / .45, 0, 1) * (.95 + .05 * np.sin(5 * t + 6.28 * ch.ROM_R))
    s = 372 + 40 * (t - 20) - ch.ROM_S
    b = ch.KEMBALI
    s = np.where(b, s - 40 * np.maximum(0, t - 27.1) + luncur(t, 27.1 + .5 * ch.ROM_R, 40, -24, 1.5), s)
    P, u = JLN(s, ch.ROM_X), S((t - 27.4) / 1.8)
    x = pasukan(x, z, kam, P[b], v[b] * (1 - .55 * u), m, WI[0] + (KELABU[0] - WI[0]) * u, WI[1] + (KELABU[1] - WI[1]) * u, 1 - .5 * u, tanahM)
    return pasukan(x, z, kam, P[~b], v[~b], m, *WI, tanah=tanahM)


def _bukit():
    """50 kedudukan pemanah di permatang Bukit Pemanah: tempat tinggi yang landai, berjarak sekurang-kurangnya 4 m."""
    r, o = np.random.default_rng(3039), []
    p = np.c_[r.uniform(-20, 70, 60000), r.uniform(-90, 50, 60000)]
    h = tanah(p)
    d = np.max([np.abs(tanah(p + e) - h) for e in ((1, 0), (-1, 0), (0, 1), (0, -1))], 0)
    for q in p[(h > 12.5) & (d < .75)]:
        if all(np.hypot(*(q - k)) > 4.0 for k in o):
            o.append(q)
        if len(o) == 50:
            return np.array(o)
    raise SystemExit(f'>> pemanah: hanya {len(o)} tempat')


PM = _bukit()
_r = np.random.default_rng(51)
PM_R = _r.random(50)
PM_N = 43.35 + 2.5 * np.argsort(np.argsort(PM[:, 1] + 6 * PM_R)) / 50          # menyala dari satu hujung permatang ke hujung lain
KEKAL = np.argsort(np.hypot(PM[:, 0] - 14, PM[:, 1] + 14))[:10]                 # kira-kira sepuluh yang kekal di puncak
TURUN = np.setdiff1d(np.arange(50), KEKAL)
PM_T = 63.35 + 3.3 * _r.random(50) ** 1.1
PM_A = np.c_[_r.normal(-205, 26, 50), _r.normal(-6, 40, 50)]                    # arah medan di barat bukit
_d = np.hypot(*(PM_A - PM).T)


def pemanah(x, z, t, kam):
    """Syot 5: 50 cahaya di atas Bukit Pemanah."""
    v = np.clip((t - PM_N) / .45, 0, 1)
    return pasukan(x, z, kam, PM, v * (1 + .20 * np.sin(np.pi * v)) * (.96 + .04 * np.sin(4 * t + 6.28 * PM_R)), matahari(4, t), *WI, 1.6)


def turun(x, z, t, kam):
    """Syot 7: kebanyakan cahaya turun ke medan; kira-kira sepuluh kekal di puncak."""
    j = luncur(t, PM_T, 0, 15 + 5 * PM_R, 1.3)
    P = PM + (PM_A - PM) * np.minimum(1, j / _d)[:, None] + np.c_[-(PM_A - PM)[:, 1], (PM_A - PM)[:, 0]] / _d[:, None] * (3.5 * np.sin(j / 17 + 6.28 * PM_R) * np.minimum(1, j / 20))[:, None]
    P[KEKAL] = PM[KEKAL]
    e = [(P[TURUN] - (PM_A - PM)[TURUN] / _d[TURUN, None] * k, k) for k in (2.5, 6.0, 10.0)]      # debu halus di belakang yang bergerak
    g_ = np.minimum(1, j[TURUN] / 12)
    Q, r, a = np.concatenate([np.c_[p, tanah(p) + .5 + .06 * k] for p, k in e]), np.concatenate([np.full(len(TURUN), .7 + .16 * k) for _, k in e]), np.concatenate([.11 * g_ / (1 + .12 * k) for _, k in e])
    return pasukan(kepul(x, z, kam, Q, r, a), z, kam, P, .96 + .04 * np.sin(4 * t + 6.28 * PM_R), matahari(6, t), *WI, 1.6)


_n = 1500
DEBU = np.c_[_r.uniform(-150, 150, _n), _r.normal(0, 9, _n), 57.15 + 4.6 * _r.uniform(0, 1, _n) ** .9, _r.uniform(1.6, 5.0, _n), _r.uniform(.35, 1, _n) ** 1.5, _r.uniform(-1, 1, _n)]


def tentera(x, z, t, kam):
    """Syot 6: 700 dan 3,000 penanda menyala, bertembung, kemudian barisan Quraisy berundur ke barat daya."""
    m, a = matahari(5, t), S((t - 55.55) / 2.05)
    depanI, depanQ = 48 * a + luncur(t, 58.3, 0, 17, 1.4), ch.JARAK - 78 * a + luncur(t, 58.1, 0, 38, 1.3)
    kacau, qi, qq = S((t - 58.2) / 3.2), 6.28 * ch.RAWAK_I, 6.28 * ch.RAWAK_Q
    e, h = t - DEBU[:, 2], 60 + luncur(DEBU[:, 2], 58.3, 0, 26, 1.4)
    n = e > 0
    Q = ch.ISLAM + ch.SISI * DEBU[n, :1] + ch.MARA * (h + DEBU[:, 1] + 16 * DEBU[:, 5])[n, None]
    r, w = DEBU[n, 3] * (.8 + .75 * e[n]), DEBU[n, 4] * np.clip(e[n] / .8, 0, 1) * np.clip((5.6 - e[n]) / 3, 0, 1) * .17
    v = np.clip((t - ch.NYALA_Q) / .40, 0, 1)
    P = ch.ISLAM + ch.MARA * depanQ + ch.SAF_Q * (1 + .16 * kacau) + ch.MARA * ((1.1 * np.sin(1.3 * t + qq) * a + 26 * (ch.RAWAK_Q - .35) * kacau))[:, None] + ch.SISI * ((.4 * np.sin(1.7 * t + 2 * qq) * a + 9 * np.sin(3 * qq) * kacau))[:, None]
    x = pasukan(x, z, kam, P, v * (1 + .22 * np.sin(np.pi * v)), m, *WQ)
    v = np.clip((t - ch.NYALA_I) / .40, 0, 1)
    P = ch.ISLAM + ch.MARA * depanI + ch.SAF_I + ch.MARA * ((.9 * np.sin(1.3 * t + qi) * a + 7 * (ch.RAWAK_I - .5) * kacau))[:, None] + ch.SISI * (.35 * np.sin(1.7 * t + 2 * qi) * a)[:, None]
    x = pasukan(x, z, kam, P, v * (1 + .22 * np.sin(np.pi * v)), m, *WI)
    if n.any():
        x = kepul(x, z, kam, np.c_[Q, tanah(Q) + .45 * r + .4 * e[n]], r, w)
    return pasukan(x, z, kam, PM, .96 + .04 * np.sin(4 * t + 6.28 * PM_R), m, *WI, 1.4)


KDA, _ = ch.lengkung(ch.KUDA)
MED = ch.ISLAM + ch.MARA * 105 + np.c_[_r.normal(0, 46, 700), _r.normal(0, 34, 700)]      # tentera Islam yang sudah bertaburan di medan
MED_A = MED + np.c_[_r.normal(-40, 60, 700), _r.normal(150, 60, 700)]                      # berundur ke arah lereng Uhud
KDB = np.c_[_r.uniform(-14, 330, 2200), _r.normal(0, 7.5, 2200), _r.uniform(1.6, 4.2, 2200), _r.uniform(.3, 1, 2200) ** 1.4]


def berkuda(x, z, t, kam):
    """Syot 8: 200 cahaya perak memusing belakang bukit dan menghala ke belakang barisan; sepuluh cahaya di puncak padam satu demi satu."""
    m, j = matahari(7, t), 410 + 82 * (t - 70)
    u = S((t - 74.9) / 2.6)
    x = pasukan(x, z, kam, MED + (MED_A - MED) * (.55 * u * (.6 + .4 * ch.RAWAK_I))[:, None], (.90 + .10 * np.sin(3 * t + 6.28 * ch.RAWAK_I)) * (1 - .25 * u), m, *WI)
    d = KDB[:, 0] + 8 * np.sin(2 * t + KDB[:, 1])
    Q = KDA(j - d, KDB[:, 1])
    umur = np.clip(d / 82, 0, 4.6)
    x = kepul(x, z, kam, np.c_[Q, tanah(Q) + .7 + 1.1 * umur], KDB[:, 2] * (.8 + .75 * umur), KDB[:, 3] * .22 * np.clip((d + 14) / 25, 0, 1) * np.clip((4.6 - umur) / 3.6, 0, 1))
    x = pasukan(x, z, kam, KDA(j - ch.KUD_S, ch.KUD_X + .5 * np.sin(2.1 * t + 6.28 * ch.KUD_R)), .94 + .06 * np.sin(6 * t + 6.28 * ch.KUD_R), m, *WQ, 1.7)
    p = np.clip(1 - (t - 73.4 - .22 * np.arange(10)) / .7, 0, 1)
    return pasukan(x, z, kam, PM[KEKAL], p, m, *WI)


def _syahid():
    """70 pelita bertaburan di medan di kaki Uhud."""
    r, o = np.random.default_rng(70), []
    while len(o) < 70:
        q = np.array([r.normal(-70, 62), r.normal(205, 62)])
        if all(np.hypot(*(q - k)) > 9 for k in o) and np.hypot(q[0] + 230, q[1] - 30) > 62 and q[1] < 350:
            o.append(q)
    return np.array(o), r.random(70)


SY, SY_R = _syahid()
SY_N = 78.9 + 5.2 * np.argsort(np.argsort(np.hypot(SY[:, 0] + 60, SY[:, 1] - 190) + 30 * SY_R)) / 70


def syahid(x, z, t, kam):
    """Syot 9: 70 pelita menyala perlahan di medan. Tiada figura."""
    R, C, k = kam
    v = np.clip((t - SY_N) / 1.3, 0, 1)
    v = v * v * (3 - 2 * v)
    f = v * (1 + .10 * np.sin(6.1 * t + 6.28 * SY_R) + .06 * np.sin(13.7 * t + 12 * SY_R))
    g_ = tanah(SY)
    A, B = ch.unjur(np.c_[SY, g_ + .10], *kam), ch.unjur(np.c_[SY, g_ + .10 + 1.15 * v], *kam)
    r = k / np.maximum(A[:, 2], 1)
    condong = np.clip((C[2] - g_) / np.maximum(A[:, 2], 1), .05, 1)
    kl = np.zeros((H, W), np.float32)
    ch.tompok(kl, z, np.c_[A, 9.0 * r, 9.0 * r * condong, .55 * f].astype(np.float64), 3.0, 1.0)
    ch.tompok(kl, z, np.c_[A, 3.0 * r, 3.0 * r * condong, .60 * f].astype(np.float64), 3.0, 1.0)
    x = x + kl[..., None] * np.float32((.10, .42, .92)) * (.16 + 1.15 * x)
    b = np.zeros((H, W), np.float32)
    ch.kapsul(b, z, np.c_[A, B, np.maximum(1.5, .24 * r), np.minimum(1, f)].astype(np.float64), .6, .9)
    return sinar(x, b, np.float32((.62, .88, 1.0)), np.float32((.12, .48, .98)), 1.15, (4.5, 16))


def laluan(x, z, t, kam):
    """Garis laluan Makkah -> Uhud yang dilukis beransur (perak); bahagian di sebalik gunung lebih malap."""
    A = ch.unjur(LP, *kam)
    j, i = np.clip(np.rint(A[:, 1]).astype(int), 0, H - 1), np.clip(np.rint(A[:, 0]).astype(int), 0, W - 1)
    nampak = np.convolve(np.pad((A[:, 2] < z[j, i] * 1.012 + .35).astype(float), 12, 'edge'), np.ones(25) / 25, 'valid')
    p = maju(t)
    ada = min(1., max(0., (t - KM[0] + .8) / .8))
    titik = (np.floor(_q * 150 / .9) % 2 == 0)
    n = np.arange(len(LP) - 1)
    b = np.zeros((H, W), np.float32)
    depan = (A[:, 2] > .1).astype(float)                       # titik di belakang kamera (0) dilangkau oleh kapsul(); jika tidak, garis ditarik ke tengah bingkai
    Z = np.c_[A[:-1, :2], depan[:-1], A[1:, :2], depan[1:]]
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
        x = sinar(x, g, np.float32((1.0, .975, .95)), np.float32((.95, .70, .48)), .60, (3, 9))
    for n_, a in (('makkah', KM[0] - .7), ('uhudp', KM[0] + 1.0)):         # denyut di dua tempat
        u = ch.unjur([TEMPAT[n_]], *kam)[0]
        if u[2] <= .1:                                         # di belakang kamera
            continue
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
        if p[2] <= .1 or not (-60 < p[0] < W + 60 and -60 < p[1] < H + 60):
            continue
        p, o = p[:2], min(1, max(0, (z - t) / .28))
        rgb, al, _ = tex(n)
        h, w = al.shape[:2]
        c = p + (dx, dy)
        c[0] = min(W - 60 - (0 if 'kanan' in sudut else w), max(60 + (w if 'kanan' in sudut else 0), c[0]))      # plat kekal dalam bingkai
        atas = c[1] - (h if 'bawah' in sudut else 0)
        o *= S((atas + 4) / 28) * S((H + 4 - atas - h) / 28)    # pudar sebelum plat terpotong di tepi atas atau bawah bingkai
        if o <= 0:
            continue
        garis(x, p, c, E((t - a) / .35), min(1, (t - a) / .15) * o, EMAS, 7)
        u = E((t - a - .22) / .40)
        if u > 0:
            tampal(x, rgb, al, atas, c[0] - (w if 'kanan' in sudut else 0) + (10 if 'kanan' in sudut else -10) * (1 - u), u * o)
    if KM and KM[0] <= t < KM[2]:                              # kiraan kilometer di hadapan garis
        p = kepala(t, kam)
        rgb, al, _ = tex(f'km_{int(round(maju(t) * ISI["km"])):03d}')
        d = S((t - KM[1] + .6) / 1.0)                           # di hujung laluan, angka turun ke bawah titik supaya tidak bertindih dengan label
        h, w = al.shape[:2]                                    # di sebelah kiri hujung garis; di hujung laluan, tepat di bawah titik
        px, py = p[0] - (24 + w) * (1 - d) - w / 2 * d, p[1] - h / 2 * (1 - d) + 28 * d
        bawah = 760 + 165 * S((px - 800) / 90)                  # tersembunyi selagi hujung garis berada di belakang blok tajuk atau kapsyen
        op = min(1, (t - KM[0]) / .3) * min(1, max(0, (KM[2] - t) / .28)) * S((bawah - py - h) / 50)
        if op > 0:
            tampal(x, rgb, al, py, px, op)


def kompas(x, t, kam):
    """Dail berputar supaya anak panah emas sentiasa menunjuk utara sebenar; huruf kekal tegak."""
    sel = [k for k in KOMPAS if k[0] <= t < k[1]]
    if not sel:
        return
    a, z, cx, cy = sel[0]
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
        kanan = kanan or 108 + 100 * len(str(n)) + 46 * (n > 999)               # kiri: rapat ke garis; kanan: rapat ke garis kanan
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
    with Pool(int(os.environ.get('KERJA', '4')), maxtasksperchild=12) as pool:      # pekerja diganti berkala: ingatannya membesar hingga ±3.7 GB selepas ±330 bingkai
        for i, fr in enumerate(pool.imap(bingkai, range(a, z), chunksize=6 if bh else 12)):
            p.stdin.write(fr.tobytes())
            if i % 120 == 119:
                print(f'>> {i + 1}/{z - a}', flush=True)
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == '__main__':
    main()
