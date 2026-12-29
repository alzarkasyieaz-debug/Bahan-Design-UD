"""Set Madinah 3 Hijrah: model masjid asal (bata lumpur, tiang batang kurma, bumbung pelepah), kebun tamar, rumah lumpur dan Gunung Uhud sebenar di utara.
Kedudukan kebun dan rumah ialah susunan ilustrasi. Asalan: Masjid Nabawi; z = 0 di aras masjid."""
import math
import os
import numpy as np
import shapely
import kamera
from asas import MB, grid, mesh
from badar import Aras, acuan, dari_acuan, gabung_tepi, lic, muat, salin, sebar, semak, unta, bongkah_batu


def bising(q, ny, nx, h, sel):
    import cv2
    return cv2.resize(q.normal(size=(int(ny * h / sel) + 3, int(nx * h / sel) + 3)).astype(np.float32), (nx, ny), interpolation=cv2.INTER_CUBIC)


def build():
    q = np.random.default_rng(622)
    f = muat('madinah')
    Z, ax, ay = f['z'].astype(np.float64), f['ax'].astype(np.float64), f['ay'].astype(np.float64)
    g = f['gunung'].astype(np.float64)
    # batuan kasar di gunung
    n = Z.shape[0]
    bk = bising(q, n, n, 10, 62) + .8 * bising(q, n, n, 10, 34) + .5 * bising(q, n, n, 10, 19)
    gy, gx = np.gradient(Z, 10.0)
    Z = Z + (.8 - 1.2 * np.abs(bk)) * 5.0 * np.clip((np.hypot(gx, gy) - .08) / .35, 0, 1) * np.clip(g * 1.4, 0, 1)
    aras = Aras(Z, ax[0], ay[0], 10.0)
    j = muat('madinah_jauh')
    fj, zj = j['f'].astype(np.float64), j['z'].astype(np.float64)
    X, Y = np.meshgrid(fj, fj)
    R = np.maximum(np.abs(X), np.abs(Y))
    d = R < 7900
    zj[d] = aras(X[d], Y[d]) - 20 * lic(7900, 7400, R[d])
    c = np.maximum(np.abs(X[:-1, :-1] + 100), np.abs(Y[:-1, :-1] + 100))
    grid('jauh', fj, fj, zj, 'bumi', c < 7500)
    a2 = ax[::3]
    Z2 = Z[::3, ::3].copy()
    A, B = np.meshgrid(a2, a2)
    u = np.maximum(np.abs(A) / 2400, np.abs(B - 1200) / 5200)
    grid('sederhana', a2, a2, Z2 - 5 * lic(1.0, .97, u), 'bumi', np.maximum(np.abs(A[:-1, :-1] + 15) / 2400, np.abs(B[:-1, :-1] + 15 - 1200) / 5200) < .96)
    ix, iy = np.abs(ax) < 2410, np.abs(ay - 1200) < 5210
    x, y = ax[ix], ay[iy]
    cx, cy = np.meshgrid(x[:-1] + 5, y[:-1] + 5)
    grid('dekat', x, y, Z[np.ix_(iy, ix)], 'bumi', (np.abs(cx) < 486) & (np.abs(cy + 40) < 486))
    px, py = np.arange(-500, 501, 2.0), np.arange(-540, 461, 2.0)
    PX, PY = np.meshgrid(px, py)
    ny, nx = PX.shape
    r = np.hypot((PX - 7) / 1.1, PY - 52)
    z = aras(PX, PY) + (.42 * bising(q, ny, nx, 2, 46) + .16 * bising(q, ny, nx, 2, 15) + .06 * bising(q, ny, nx, 2, 6)) * lic(26, 70, r)
    z = gabung_tepi(px, py, z - .04 * lic(60, 20, r), aras, 60)
    tp = np.minimum(np.minimum(PX - px[0], px[-1] - PX), np.minimum(PY - py[0], py[-1] - PY))
    grid('halaman', px, py, z - .5 * lic(14, 3, tp), 'tampal')      # tepinya menyelam di bawah tanah jauh supaya tiada garis jahitan
    np.savez(os.path.join(os.environ['BADAR_OLAH'], 'halaman.npz'), z=z.astype(np.float32), x=px, y=py)      # untuk penanda cahaya (gabung.py)
    lorong = shapely.LineString(kamera.JALAN)
    P = Aras(z, px[0], py[0], 2.0)
    zz = lambda x, y: np.where((np.abs(x) < 498) & (np.abs(np.asarray(y) + 40) < 498), P(x, y), aras(x, y))
    nb = muat('nabawi')
    dari_acuan('masjid', acuan(nb, 'masjid'))
    # ---- rumah bata lumpur berkelompok dengan halaman
    KEL = [(-62, 40, 26, 9), (-74, 96, 34, 12), (84, 92, 34, 12), (92, 30, 24, 7), (18, 128, 42, 14), (-150, 10, 40, 14), (170, 160, 60, 20), (-190, 190, 66, 22), (-40, 260, 70, 22), (120, 330, 80, 24),
           (260, 20, 60, 18), (-330, 60, 70, 20), (-300, 400, 90, 24), (330, 470, 90, 24), (40, 560, 110, 28), (-120, 820, 130, 28), (420, 900, 130, 26), (-520, 700, 120, 24), (150, 1300, 160, 30), (-420, 1350, 160, 26),
           (-210, -170, 46, 12), (235, -190, 50, 12), (-420, -330, 80, 16), (430, -360, 80, 16), (640, 260, 100, 22), (-700, 240, 110, 22)]
    b, wr, HS = MB(), [], []
    for cx_, cy_, sb, m in KEL:
        k = 0
        for _ in range(m * 12):
            if k >= m:
                break
            x, y = q.normal(cx_, sb * .6), q.normal(cy_, sb * .5)
            w, l = q.uniform(5, 9.5), q.uniform(4.5, 8)
            if -30 < x < 42 and -140 < y < 84:
                continue
            if abs(x) < 34 + .10 * max(0, 40 - y) and y < 20:        # koridor kamera
                continue
            if shapely.distance(lorong, shapely.Point(x, y)) < 16:   # lorong rombongan
                continue
            if any(abs(x - h[0]) < (w + h[2]) / 2 + 1.2 and abs(y - h[1]) < (l + h[3]) / 2 + 1.2 for h in HS):
                continue
            HS.append((x, y, w, l))
            k += 1
            z0 = float(zz(x, y))
            h = q.uniform(2.6, 3.5) + (2.4 if q.random() < .12 else 0)
            t = .32
            b.kotak(x - w / 2, x + w / 2, y - l / 2, y + l / 2, z0 - 1.5, z0 + h)
            for q_ in ((x - w / 2, x + w / 2, y - l / 2, y - l / 2 + t), (x - w / 2, x + w / 2, y + l / 2 - t, y + l / 2), (x - w / 2, x - w / 2 + t, y - l / 2, y + l / 2), (x + w / 2 - t, x + w / 2, y - l / 2, y + l / 2)):
                b.kotak(*q_, z0 + h, z0 + h + .45)
            s = 1 if q.random() < .5 else -1
            b.kotak(x - .5, x + .5, y - l / 2 - .03, y - l / 2 + .05, z0, z0 + 1.9, mi=1)
            for e in range(3):
                b.kotak(x + w * (.25 * e - .3), x + w * (.25 * e - .3) + .12, y - l / 2 - .35, y - l / 2, z0 + h - .35, z0 + h - .22, mi=2)
            if q.random() < .65:                                   # tembok halaman
                X0, X1, Y0, Y1 = x - w / 2, x + w / 2, y + s * l / 2, y + s * (l / 2 + q.uniform(4, 7))
                lo, hi = min(Y0, Y1), max(Y0, Y1)
                H = q.uniform(1.3, 1.9)
                b.kotak(X0, X0 + t, lo, hi, z0 - 1, z0 + H); b.kotak(X1 - t, X1, lo, hi, z0 - 1, z0 + H)
                b.kotak(X0, X0 + w * .35, Y1 - t / 2, Y1 + t / 2, z0 - 1, z0 + H); b.kotak(X1 - w * .4, X1, Y1 - t / 2, Y1 + t / 2, z0 - 1, z0 + H)
    b.ob('rumah', ['rumah', 'gelapkaca', 'batang'])
    print('>> rumah', len(HS), flush=True)
    HX = np.array([(h[0], h[1]) for h in HS])
    # ---- kebun tamar: baris berselang, tompok semula jadi, petak tani di bawahnya
    KM = [dari_acuan(f'kurmaM{i}', acuan(nb, f'kurma{i}')) for i in range(4)]
    for m in KM:
        m.hide_render, m.location = True, (0, 0, -9000)
    K = []
    for x, y, s in ((-41, 6, 1.05), (-36, 19, .9), (-47, 24, 1.1), (56, 27, 1.12), (62, 5, .95), (-30, 92, 1.0), (-22, 101, 1.1), (33, 96, 1.0), (44, 88, .9), (14, 108, 1.05), (-3, 104, .95), (56, 60, 1.0), (-49, 62, 1.02)):
        K.append((x, y, s))
    g_ = 7.6
    for x in np.arange(-2200, 2201, g_):
        for y in np.arange(-620, 4300, g_):
            r = math.hypot(x - 7, y - 52)
            if r < 74 or (abs(x - 7) < 44 + .16 * max(0, 40 - y) and y < 14):
                continue
            t = math.sin(x * .0105 + 1.9 + .8 * math.sin(y * .006)) + math.sin(y * .0088 + .7 + .9 * math.sin(x * .0052)) + .35 * math.sin(x * .031 + y * .027)
            had = .55 + max(0, r - 900) / 5200
            if t < had or q.random() > (.72 if r < 700 else .26 if r < 1600 else .13):
                continue
            K.append((x + q.normal(0, 1.5), y + q.normal(0, 1.5), q.uniform(.75, 1.25)))
    K = np.array(K)
    dk = np.full(len(K), 99.0)
    for i in range(0, len(K), 500):
        dk[i:i + 500] = np.hypot(K[i:i + 500, None, 0] - HX[None, :, 0], K[i:i + 500, None, 1] - HX[None, :, 1]).min(1)
    K = K[(dk > 5.6) & (shapely.distance(lorong, shapely.points(K[:, :2])) > 13)]
    k3 = K[:, :2]
    salin('kurmaM', KM, np.column_stack([k3, zz(*k3.T) - .1]), K[:, 2], q.uniform(0, 6.28, len(K)), q.integers(0, 4, len(K)))
    print('>> kurma', len(K), flush=True)
    b = MB()
    for x, y, _ in K[13::9]:
        w, l = q.uniform(6, 13), q.uniform(6, 13)
        if math.hypot(x - 7, y - 52) < 84 or np.hypot(*(HX - (x, y)).T).min() < 9 or shapely.distance(lorong, shapely.Point(x, y)) < 24:
            continue
        P4 = [(x - w, y - l), (x + w, y - l), (x + w, y + l), (x - w, y + l)]
        b.f([(u, v, float(zz(u, v)) + .12) for u, v in P4])
    b.ob('tani', 'tani')
    n = 3600
    r, t = 34 + 640 * q.random(n) ** .8, q.uniform(0, 6.28, n)
    x, y = 7 + r * np.cos(t), 40 + r * np.sin(t)
    m = n // 2
    semak(nb, 'semakMd', np.column_stack([x[:m], y[:m], zz(x[:m], y[:m]) - .05]), q, (.5, 1.4))
    x, y = x[m:], y[m:]
    kk = np.clip(.15 * q.lognormal(0, .7, m), .05, .9)
    for i in range(4):
        w = np.arange(m) % 4 == i
        sebar(f'batuMd{i}', bongkah_batu(q), np.column_stack([x[w], y[w], zz(x[w], y[w]) - .2 * kk[w]]), kk[w], q.uniform(0, 6.28, w.sum()))
    # unta berpelana menunggu di luar masjid
    U = np.array([(-22 + 5.2 * i + q.normal(0, .8), 13 - 3.5 * (i % 2) + q.normal(0, .7)) for i in range(4)] + [(33 + 4.8 * i, 11 + 3 * (i % 2)) for i in range(3)])
    sebar('untaM', unta(), np.column_stack([U, zz(*U.T) - .03]), np.ones(len(U)), q.uniform(-2.2, -.9, len(U)))
