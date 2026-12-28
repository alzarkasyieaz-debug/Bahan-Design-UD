"""Unsur bergerak yang dilukis terus ke atas bingkai 24 fps dengan unjuran tepat dan ujian kedalaman:
penanda cahaya tentera (tiada figura manusia), garis laluan, hujan dan debu."""
import math
import numba as nb
import numpy as np


def unjur(P, R, C, k, w=1920, h=1080):
    """Titik dunia (N, 3) -> (u, v, kedalaman) dalam koordinat piksel."""
    D = np.asarray(P, np.float64) - C
    z = D @ R[2]
    q = np.where(z > .05, k / np.maximum(z, .05), 0)
    return np.stack([w / 2 - .5 + (D @ R[0]) * q, h / 2 - .5 - (D @ R[1]) * q, z], 1)


@nb.njit(fastmath=True, cache=True)
def kapsul(buf, zb, P, tol, bawah):
    """P: u0, v0, z0, u1, v1, z1, jejari (px), alfa. Garis bulat anti-alias; bahagian yang terlindung tidak dilukis."""
    h, w = buf.shape
    for n in range(P.shape[0]):
        u0, v0, z0, u1, v1, z1, r, al = P[n]
        if z0 < .1 or z1 < .1 or al <= .002:
            continue
        f = 1.
        if r < .7:
            f = max(.22, r / .7)
            r = .7
        xa, xb = max(0, int(min(u0, u1) - r - 1)), min(w - 1, int(max(u0, u1) + r + 2))
        ya, yb = max(0, int(min(v0, v1) - r - 1)), min(h - 1, int(max(v0, v1) + r + 2))
        if xb - xa > 2600 or yb - ya > 1600:
            continue
        dx, dy = u1 - u0, v1 - v0
        L = dx * dx + dy * dy + 1e-9
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                s = min(1., max(0., ((x - u0) * dx + (y - v0) * dy) / L))
                a = r + .5 - math.hypot(x - (u0 + s * dx), y - (v0 + s * dy))
                if a <= 0:
                    continue
                if z0 + (z1 - z0) * s > zb[y, x] * 1.006 + tol:
                    continue
                a = min(1., a) * al * f * (bawah + (1 - bawah) * s)
                buf[y, x] = 1 - (1 - buf[y, x]) * (1 - a)


@nb.njit(fastmath=True, cache=True)
def tompok(buf, zb, P, lembut, skala):
    """P: u, v, z, rx, ry, alfa. Tompok Gauss (kolam cahaya di tanah, kepulan debu). buf boleh lebih kecil daripada zb (skala)."""
    h, w = buf.shape
    H, W = zb.shape
    for n in range(P.shape[0]):
        u, v, z, rx, ry, al = P[n]
        if z < .1 or al <= .002:
            continue
        u, v, rx, ry = u / skala, v / skala, max(.6, rx / skala), max(.45, ry / skala)
        xa, xb, ya, yb = max(0, int(u - 1.9 * rx)), min(w - 1, int(u + 1.9 * rx) + 1), max(0, int(v - 1.9 * ry)), min(h - 1, int(v + 1.9 * ry) + 1)
        for y in range(ya, yb + 1):
            ey = ((y - v) / ry) ** 2
            for x in range(xa, xb + 1):
                e = ey + ((x - u) / rx) ** 2
                if e > 3.6:
                    continue
                d = zb[min(H - 1, int(y * skala)), min(W - 1, int(x * skala))]
                q = min(1., max(0., (d - z) / lembut + 1.))
                if q <= 0:
                    continue
                a = al * q * max(0., math.exp(-1.6 * e) - .003)
                buf[y, x] = 1 - (1 - buf[y, x]) * (1 - a)


@nb.njit(fastmath=True, cache=True)
def alir(z, R, C, k, R2, C2, k2, langkah, W, H):
    """Pergerakan piksel (px) apabila kamera bertukar daripada (R, C, k) kepada (R2, C2, k2), pada grid jarang."""
    h, w = H // langkah, W // langkah
    o = np.zeros((h, w, 2), np.float32)
    for j in range(h):
        for i in range(w):
            x, y = (i + .5) * langkah, (j + .5) * langkah
            d = min(z[int(y), int(x)], 2e5)
            a, b = (x - W / 2) / k * d, -(y - H / 2) / k * d
            p0 = C[0] + a * R[0, 0] + b * R[1, 0] + d * R[2, 0] - C2[0]
            p1 = C[1] + a * R[0, 1] + b * R[1, 1] + d * R[2, 1] - C2[1]
            p2 = C[2] + a * R[0, 2] + b * R[1, 2] + d * R[2, 2] - C2[2]
            q = p0 * R2[2, 0] + p1 * R2[2, 1] + p2 * R2[2, 2]
            if q < .1:
                continue
            o[j, i, 0] = W / 2 + (p0 * R2[0, 0] + p1 * R2[0, 1] + p2 * R2[0, 2]) / q * k2 - x
            o[j, i, 1] = H / 2 - (p0 * R2[1, 0] + p1 * R2[1, 1] + p2 * R2[1, 2]) / q * k2 - y
    return o


# ------------------------------------------------------------------ dua pasukan
ISLAM, QURAISY = np.array([262.0, -1655.0]), np.array([352.0, -2015.0])      # pusat saf (sama dengan blender/badar.py)
MARA = (QURAISY - ISLAM) / np.linalg.norm(QURAISY - ISLAM)                   # arah dari tentera Islam ke Quraisy (selatan)
SISI = np.array([-MARA[1], MARA[0]])
TENGAH = (ISLAM + QURAISY) / 2


def saf(baris, jx, jy, arah, benih):
    """Kedudukan (sisi, ke hadapan) setiap penanda berbanding pusat saf hadapan."""
    q = np.random.default_rng(benih)
    o = np.array([((k - (m - 1) / 2) * jx, -b * jy) for b, m in enumerate(baris) for k in range(m)], float)
    o += q.normal(0, (.13, .20), o.shape)
    return SISI * o[:, :1] + MARA * arah * o[:, 1:], q.random(len(o)), o


SAF_I, RAWAK_I, OFS_I = saf((105, 104, 104), 2.2, 3.2, 1, 313)
SAF_Q, RAWAK_Q, OFS_Q = saf((125,) * 8, 2.2, 4.0, -1, 1000)
assert len(SAF_I) == 313 and len(SAF_Q) == 1000


def nyala(ofs, rawak, a, z):
    """Masa setiap penanda menyala: dari tengah ke hujung barisan, antara a dan z saat."""
    d = np.abs(ofs[:, 0]) / np.abs(ofs[:, 0]).max() + .10 * rawak + .10 * -ofs[:, 1] / max(1, -ofs[:, 1].min())
    s = np.argsort(np.argsort(d))
    return a + (z - a) * ((s + .5) / len(d)) ** .8


NYALA_I, NYALA_Q = nyala(OFS_I, RAWAK_I, 53.35, 56.60), nyala(OFS_Q, RAWAK_Q, 59.05, 61.90)
