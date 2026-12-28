"""Bina bingkai 24 fps daripada bingkai kunci (warna + kedalaman) dengan unjuran semula tepat.

Babak statik: setiap piksel bingkai baharu dikira kedudukan 3D-nya, kemudian warnanya diambil daripada bingkai kunci sebelum dan selepas (dwikubik).
Kelebihan: gerakan dron licin, butiran tidak berkelip, dan hingar render dipuratakan."""
import math
import os
import sys
import cv2
import numba as nb
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender'))
import kamera as km  # noqa: E402

LANGIT = 9.0e4


@nb.njit(parallel=False, fastmath=True, cache=True)
def percik(z, R, C, f, R2, C2, f2, out):
    """Unjur kedalaman sumber (jaring segi empat piksel) ke pandangan sasaran; simpan kedalaman terdekat."""
    h, w = z.shape
    cx, cy = w / 2, h / 2
    a = np.empty((2, w, 3), np.float32)
    dx, dy, dz = C[0] - C2[0], C[1] - C2[1], C[2] - C2[2]
    M = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            M[i, j] = R2[i, 0] * R[j, 0] + R2[i, 1] * R[j, 1] + R2[i, 2] * R[j, 2]
    t = np.array([R2[i, 0] * dx + R2[i, 1] * dy + R2[i, 2] * dz for i in range(3)])
    for y in range(h):
        b = a[y & 1]
        vy = -(y + .5 - cy) / f
        for x in range(w):
            d = z[y, x]
            if d > LANGIT:
                b[x, 2] = -1
                continue
            vx = (x + .5 - cx) / f
            X = d * (M[0, 0] * vx + M[0, 1] * vy + M[0, 2]) + t[0]
            Y = d * (M[1, 0] * vx + M[1, 1] * vy + M[1, 2]) + t[1]
            Z = d * (M[2, 0] * vx + M[2, 1] * vy + M[2, 2]) + t[2]
            if Z < .05:
                b[x, 2] = -1
                continue
            b[x, 0] = X / Z * f2 + cx - .5
            b[x, 1] = -Y / Z * f2 + cy - .5
            b[x, 2] = Z
        if y == 0:
            continue
        p, q = a[(y - 1) & 1], b
        for x in range(w - 1):
            z0, z1, z2, z3 = p[x, 2], p[x + 1, 2], q[x + 1, 2], q[x, 2]
            if z0 < 0 or z1 < 0 or z2 < 0 or z3 < 0:
                continue
            lo, hi = min(z0, z1, z2, z3), max(z0, z1, z2, z3)
            if hi > lo * 1.05 + .15:                           # jangan regangkan jaring merentas tepi objek
                for k in range(4):
                    v = p[x] if k == 0 else p[x + 1] if k == 1 else q[x + 1] if k == 2 else q[x]
                    i, j = int(math.floor(v[0] + .5)), int(math.floor(v[1] + .5))
                    if 0 <= i < w and 0 <= j < h and v[2] < out[j, i]:
                        out[j, i] = v[2]
                continue
            x0, x1 = min(p[x, 0], p[x + 1, 0], q[x + 1, 0], q[x, 0]), max(p[x, 0], p[x + 1, 0], q[x + 1, 0], q[x, 0])
            y0, y1 = min(p[x, 1], p[x + 1, 1], q[x + 1, 1], q[x, 1]), max(p[x, 1], p[x + 1, 1], q[x + 1, 1], q[x, 1])
            i0, i1, j0, j1 = max(0, int(math.ceil(x0 - .02))), min(w - 1, int(math.floor(x1 + .02))), max(0, int(math.ceil(y0 - .02))), min(h - 1, int(math.floor(y1 + .02)))
            if i1 - i0 > 12 or j1 - j0 > 12:
                continue
            for j in range(j0, j1 + 1):
                for i in range(i0, i1 + 1):
                    # dalam sel (dianggar segi empat selari)
                    ux, uy, vx_, vy_ = p[x + 1, 0] - p[x, 0], p[x + 1, 1] - p[x, 1], q[x, 0] - p[x, 0], q[x, 1] - p[x, 1]
                    dt = ux * vy_ - uy * vx_
                    if abs(dt) < 1e-6:
                        continue
                    gx, gy = i - p[x, 0], j - p[x, 1]
                    s, r = (gx * vy_ - gy * vx_) / dt, (ux * gy - uy * gx) / dt
                    if s < -.06 or s > 1.06 or r < -.06 or r > 1.06:
                        continue
                    s, r = min(1., max(0., s)), min(1., max(0., r))
                    zz = 1 / ((1 / z0 * (1 - s) + 1 / z1 * s) * (1 - r) + (1 / z3 * (1 - s) + 1 / z2 * s) * r)
                    if zz < out[j, i]:
                        out[j, i] = zz


@nb.njit(fastmath=True, cache=True)
def _cub(t):
    a = -.6
    t2, t3 = t * t, t * t * t
    return a * (t3 - 2 * t2 + t), (a + 2) * t3 - (a + 3) * t2 + 1, -(a + 2) * t3 + (2 * a + 3) * t2 - a * t, a * (t2 - t3)


@nb.njit(parallel=False, fastmath=True, cache=True)
def ambil(zt, R, C, f, src, zs, Rs, Cs, fs, wt, akum, berat):
    """Tambah warna satu bingkai kunci ke akumulator. src uint8 HxWx3 (gamma dikekalkan)."""
    h, w = zt.shape
    cx, cy = w / 2, h / 2
    M = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            M[i, j] = Rs[i, 0] * R[j, 0] + Rs[i, 1] * R[j, 1] + Rs[i, 2] * R[j, 2]
    d0, d1, d2 = C[0] - Cs[0], C[1] - Cs[1], C[2] - Cs[2]
    t = np.array([Rs[i, 0] * d0 + Rs[i, 1] * d1 + Rs[i, 2] * d2 for i in range(3)])
    for y in range(h):
        vy = -(y + .5 - cy) / f
        for x in range(w):
            z = zt[y, x]
            sky = z > LANGIT
            if sky:
                z = 1e7
            vx = (x + .5 - cx) / f
            X = z * (M[0, 0] * vx + M[0, 1] * vy + M[0, 2]) + t[0]
            Y = z * (M[1, 0] * vx + M[1, 1] * vy + M[1, 2]) + t[1]
            Z = z * (M[2, 0] * vx + M[2, 1] * vy + M[2, 2]) + t[2]
            if Z < .05:
                continue
            u, v = X / Z * fs + cx - .5, -Y / Z * fs + cy - .5
            tepi = min(u, v, w - 1 - u, h - 1 - v)
            if tepi < 0:
                if tepi < -160:
                    continue
                u, v = min(w - 1.001, max(0., u)), min(h - 1.001, max(0., v))
            i, j = int(u), int(v)
            # semakan halangan: kedalaman sumber di sekitar titik mesti sepadan
            b = 1e9
            for q in range(2):
                for p in range(2):
                    zz = zs[min(h - 1, j + q), min(w - 1, i + p)]
                    if sky:
                        e = 0. if zz > LANGIT else 1e3
                    else:
                        e = abs(zz - Z) / Z
                    if e < b:
                        b = e
            g = wt * (1. if b < .008 else math.exp(-(b - .008) * 60.) if b < .2 else 0.) + 1e-7 * wt
            if tepi < 0:
                g = 1e-7 * wt
            elif tepi < 12:
                g *= .02 + .98 * tepi / 12
            # tetingkap 4x4 yang merentas tepi objek membawa warna jiran yang salah: utamakan sumber lain
            n = 0
            for q in range(4):
                for p in range(4):
                    zz = zs[min(h - 1, max(0, j + q - 1)), min(w - 1, max(0, i + p - 1))]
                    if sky:
                        n += 1 if zz < LANGIT else 0
                    elif abs(zz - Z) > .06 * Z:
                        n += 1
            if n:
                g *= .02 if sky else 1 - .88 * min(1., n / 5)
            a0, a1, a2, a3 = _cub(u - i)
            b0, b1, b2, b3 = _cub(v - j)
            r0 = r1 = r2 = 0.
            for q in range(4):
                jj = min(h - 1, max(0, j + q - 1))
                bb = b0 if q == 0 else b1 if q == 1 else b2 if q == 2 else b3
                for p in range(4):
                    ii = min(w - 1, max(0, i + p - 1))
                    k = bb * (a0 if p == 0 else a1 if p == 1 else a2 if p == 2 else a3)
                    r0 += k * src[jj, ii, 0]; r1 += k * src[jj, ii, 1]; r2 += k * src[jj, ii, 2]
            akum[y, x, 0] += g * r0; akum[y, x, 1] += g * r1; akum[y, x, 2] += g * r2
            berat[y, x] += g


@nb.njit(fastmath=True, cache=True)
def tutup(z, lubang, cukup=2):
    """Isi lubang kecil pada peta kedalaman dengan jiran terjauh (latar belakang)."""
    h, w = z.shape
    o = z.copy()
    for y in range(h):
        for x in range(w):
            if lubang[y, x]:
                m, n = 0., 0
                for q in range(max(0, y - 1), min(h, y + 2)):
                    for p in range(max(0, x - 1), min(w, x + 2)):
                        if not lubang[q, p]:
                            n += 1
                            if z[q, p] > m:
                                m = z[q, p]
                if n >= cukup:
                    o[y, x] = m
    return o


def isi(z, lub):
    """Isi baki lubang (contohnya jalur di tepi bingkai) daripada purata 1/z pada piramid yang lebih kasar."""
    v = np.where(lub, 0, 1 / np.maximum(z, .05)).astype(np.float32)
    w = (~lub).astype(np.float32)
    P = [(v, w)]
    while min(P[-1][0].shape) > 4:
        a, b = P[-1]
        n = (max(1, a.shape[1] // 2), max(1, a.shape[0] // 2))
        P.append((cv2.resize(a, n, interpolation=cv2.INTER_AREA), cv2.resize(b, n, interpolation=cv2.INTER_AREA)))
    q = P[-1][0] / np.maximum(P[-1][1], 1e-6)
    for a, b in P[-2::-1]:
        q = cv2.resize(q, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
        q = np.where(b > 1e-3, a / np.maximum(b, 1e-3), q)
    return np.where(lub, 1 / np.maximum(q, 1e-7), z).astype(np.float32)


class Kunci:
    """Bingkai kunci satu syot: masa, kamera, dan (dimuat apabila perlu) warna BGR uint8 serta kedalaman."""
    simpan, HAD = [], 7

    def __init__(s, t, kam, warna, dalam):
        s.t, (s.R, s.C, s.f), s.fail, s.isi = t, kam, (warna, dalam), None

    def muat(s):
        if s.isi is None:
            z = np.exp(np.load(s.fail[1]).astype(np.float32))
            s.isi = cv2.imread(s.fail[0]), np.where(z > LANGIT, np.float32(1e7), z)
            Kunci.simpan.append(s)
            if len(Kunci.simpan) > Kunci.HAD:
                Kunci.simpan.pop(0).isi = None
        return s.isi

    rgb = property(lambda s: s.muat()[0])
    z = property(lambda s: s.muat()[1])


def kam_np(loc, tgt, lensa):
    r, u, f, k = km.paksi(loc, tgt, lensa)
    return np.array([r, u, f], np.float64), np.array(loc, np.float64), float(k)


def bina(t, K, kam):
    """Bingkai pada masa t daripada senarai bingkai kunci K (disusun ikut masa). Pulangkan (BGR float32 0-255, kedalaman)."""
    R, C, f = kam
    T = [k.t for k in K]
    i = int(np.searchsorted(T, t))
    a, b = K[max(0, i - 1)], K[min(len(K) - 1, i)]
    h, w = a.z.shape
    u = 0. if a is b else min(1., max(0., (t - a.t) / (b.t - a.t)))
    dekat = [(a, 1.)] if a is b else [(a, 1 - u), (b, u)]
    z = np.full((h, w), 1e9, np.float32)
    for k, _ in dekat:
        percik(k.z, k.R, k.C, k.f, R, C, f, z)
    lub = z > 1e8
    if lub.any():                                              # retak halus diisi dahulu; baki lubang ialah langit jika mana-mana sumber melihat langit di arah itu
        z = tutup(z, lub, 5)
        lub = z > 1e8
        lg = np.zeros((h, w), np.float32)
        for k, _ in dekat:
            arah_langit(R, f, k.z, k.R, k.f, lg)
        z[lub & (lg > .5)] = 1e7
        for _ in range(4):
            lub = z > 1e8
            if not lub.any():
                break
            z = tutup(z, lub)
        lub = z > 1e8
        if lub.any():
            z = isi(z, lub)
            z[z > LANGIT] = 1e7
    ak, br = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
    for k, q in dekat:
        ambil(z, R, C, f, k.rgb, k.z, k.R, k.C, k.f, .12 + q, ak, br)
    if a is not b:                                             # jiran kedua: tambah sampel supaya hingar dan kelipan berkurang
        for j, q in ((i - 2, .20 * (1 - u)), (i + 1, .20 * u)):
            if 0 <= j < len(K) and q > .01:
                ambil(z, R, C, f, K[j].rgb, K[j].z, K[j].R, K[j].C, K[j].f, q, ak, br)
    return ak / np.maximum(br, 1e-12)[..., None], z


@nb.njit(fastmath=True, cache=True)
def arah_langit(R, f, zs, Rs, fs, out):
    h, w = zs.shape
    cx, cy = w / 2, h / 2
    M = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            M[i, j] = Rs[i, 0] * R[j, 0] + Rs[i, 1] * R[j, 1] + Rs[i, 2] * R[j, 2]
    for y in range(h):
        vy = -(y + .5 - cy) / f
        for x in range(w):
            vx = (x + .5 - cx) / f
            Z = M[2, 0] * vx + M[2, 1] * vy + M[2, 2]
            if Z <= .01:
                out[y, x] += 1
                continue
            u, v = (M[0, 0] * vx + M[0, 1] * vy + M[0, 2]) / Z * fs + cx - .5, -(M[1, 0] * vx + M[1, 1] * vy + M[1, 2]) / Z * fs + cy - .5
            i, j = int(round(u)), int(round(v))
            if i < 0 or j < 0 or i >= w or j >= h:
                out[y, x] += 1 if zs[min(h - 1, max(0, j)), min(w - 1, max(0, i))] > LANGIT else 0
            elif zs[j, i] > LANGIT:
                out[y, x] += 1
