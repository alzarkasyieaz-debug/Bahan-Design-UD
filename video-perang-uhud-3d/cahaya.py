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


# ------------------------------------------------------------------ susunan pasukan (tafsiran; meter, asalan puncak Bukit Pemanah)
ISLAM = np.array([-210.0, 130.0])                             # pusat saf hadapan tentera Islam: Uhud di belakang, bukit di sayap kiri
MARA = np.array([-1.0, -1.0]) / math.sqrt(2)                   # arah hadap tentera Islam (barat daya)
SISI = np.array([1.0, -1.0]) / math.sqrt(2)                    # ke arah Bukit Pemanah
JARAK = 150.0                                                  # jarak dua saf hadapan sebelum bertembung


def saf(baris, jx, jy, arah, benih, sisi0=0.0, dalam0=0.0):
    """Kedudukan (sisi, ke hadapan) setiap penanda berbanding pusat saf hadapan."""
    q = np.random.default_rng(benih)
    o = np.array([((k - (m - 1) / 2) * jx + sisi0, -b * jy - dalam0) for b, m in enumerate(baris) for k in range(m)], float)
    o += q.normal(0, (.13, .20), o.shape)
    return SISI * o[:, :1] + MARA * arah * o[:, 1:], q.random(len(o)), o


def nyala(ofs, rawak, a, z):
    """Masa setiap penanda menyala: dari tengah ke hujung barisan, antara a dan z saat."""
    d = np.abs(ofs[:, 0]) / np.abs(ofs[:, 0]).max() + .10 * rawak + .10 * -ofs[:, 1] / max(1, -ofs[:, 1].min())
    s = np.argsort(np.argsort(d))
    return a + (z - a) * ((s + .5) / len(d)) ** .8


SAF_I, RAWAK_I, OFS_I = saf((234, 233, 233), 1.15, 2.6, 1, 700)
_a = saf((280,) * 10, 1.2, 3.0, -1, 2800)                      # 2,800 berjalan kaki, 200 berkuda di dua sayap
_b, _c = (saf((10,) * 10, 2.4, 3.4, -1, 200 + i, s) for i, s in enumerate((184, -184)))
SAF_Q, RAWAK_Q, OFS_Q = (np.concatenate(v) for v in zip(_a, _b, _c))
assert len(SAF_I) == 700 and len(SAF_Q) == 3000
NYALA_I, NYALA_Q = nyala(OFS_I, RAWAK_I, 53.15, 54.30), nyala(OFS_Q, RAWAK_Q, 54.35, 56.20)


def lengkung(titik, langkah=.5):
    """Laluan licin (Catmull-Rom) melalui titik; pulangan: fungsi (jarak sepanjang laluan, anjakan sisi) -> kedudukan, dan panjang laluan."""
    p = np.asarray(titik, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    u = np.linspace(0, 1, 60, endpoint=False)[:, None]
    C = np.vstack([.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * u + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * u ** 2 + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * u ** 3) for i in range(1, len(p))] + [p[-1:]])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
    t = np.gradient(C, axis=0)
    t /= np.hypot(*t.T)[:, None]

    def di(d, sisi=0.0):
        d = np.asarray(d, float)
        P, T = (np.stack([np.interp(d, s, a[:, k]) for k in (0, 1)], -1) for a in (C, t))
        T /= np.maximum(np.hypot(T[..., 0], T[..., 1]), 1e-6)[..., None]
        lebih = np.where(d < 0, d, np.maximum(d - s[-1], 0))[..., None]      # luar hujung: terus lurus
        return P + T * lebih + np.stack([-T[..., 1], T[..., 0]], -1) * np.asarray(sisi)[..., None]
    return di, float(s[-1])


def lajur(n, lebar, jx, jy, benih, acak=.12):
    """Rombongan berbaris: jarak di belakang kepala rombongan, anjakan sisi, dan nombor rawak setiap penanda."""
    q, i = np.random.default_rng(benih), np.arange(n)
    return (i // lebar) * jy + q.normal(0, acak * jy, n), (i % lebar - (lebar - 1) / 2) * jx + q.normal(0, acak * jx, n), q.random(n)


# 1,000 orang keluar dari Madinah: 700 di hadapan, 300 di belakang yang kemudian berpatah balik
ROM_S, ROM_X, ROM_R = lajur(1000, 8, 1.5, 2.2, 1000)
KEMBALI = np.arange(1000) >= 700
# 200 berkuda memusing belakang Bukit Pemanah
KUDA = [(-420, -330), (-250, -262), (-110, -212), (20, -176), (118, -104), (152, 0), (124, 102), (40, 172), (-70, 196), (-180, 176), (-290, 140), (-400, 110)]
KUD_S, KUD_X, KUD_R = lajur(200, 5, 3.4, 4.4, 77, .38)
