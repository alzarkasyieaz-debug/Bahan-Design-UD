"""Pembesaran 1951-1955 dan 1985-1994, dataran, 250 payung, kota Madinah sebenar (jejak bangunan OpenStreetMap),
rupa bumi sebenar (Gunung Uhud), oasis kurma, kota lama, jemaah umum dari jauh dan burung merpati."""
import json
import math
import os
import numpy as np
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from geo import *
from bahan import M
from zaman import T, RZ, RX, RY, S3, KUBAH, O, tiang, petak_gerbang, gerigi, _mb
import kubah as kb

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
PETA = json.load(open(os.path.join(DATA, 'peta.json')))
MAS = Polygon(PETA['masjid']).buffer(0)
LAMA = sbox(-50.8, 14.0, 48.0, 194.5)                    # Uthmaniyah + Saudi pertama
FAHD = MAS.difference(sbox(-50.8, -20, 48.2, 194.6)).buffer(-.05).buffer(.05)
DAT = Polygon(PETA['dataran']).buffer(0)
KUBAH27, PAYUNG, JEMAAH, KREN, BURUNG, TAHAP = [], [], [], [], [], []


def slab(b, poly, z0, z1, mat=0):
    for p in polys(poly):
        P = [tuple(c) for c in orient(p, 1.0).exterior.coords[:-1]]
        n = len(P)
        b.add([(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], False, mat)
    return b


# ------------------------------------------------------------------ bumi dan tumbuhan
def bumi():
    d = np.load(os.path.join(DATA, 'bumi.npz'))
    E, gx, gy = d['E'].astype(float), d['gx'], d['gy']
    X, Y = np.meshgrid(gx, gy)
    r = np.hypot(X, Y - 60)
    k = np.clip((r - 1300) / 1900, 0, 1)
    k = k * k * (3 - 2 * k)
    gyv, gxv = np.gradient(E, gy, gx)
    sl = np.clip(np.hypot(gxv, gyv) / .35, 0, 1)
    q = np.random.default_rng(3)
    nz = q.normal(size=E.shape)
    nz = (nz + np.roll(nz, 1, 0) + np.roll(nz, 1, 1) + np.roll(nz, (1, 1), (0, 1))) / 2
    Z = E * k * 1.12 + nz * 13 * sl * k
    ny, nx = Z.shape
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel()
    F = np.stack([i, i + 1, i + nx + 1, i + nx], 1)
    me = bpy.data.meshes.new('bumi')
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    me.materials.append(M['bumi'])
    me.update(calc_edges=True)
    put(me)
    put(MB().box(-40000, 40000, -40000, 40000, -62, -60).mesh('ufuk', [M['bumi']]))


def kurma(seed, h, mat):
    """Pokok kurma: batang berparut, mahkota pelepah melengkung, tandan buah."""
    q = np.random.default_rng(seed)
    b = MB()
    prof = [(.34, -.2)]
    n = int(h / .42)
    for i in range(n):
        z = h * i / n
        r = .26 - .05 * i / n
        prof += [(r * 1.12, z), (r * .94, z + h / n * .9)]
    b.lathe(prof + [(.24, h), (.30, h + .25), (.10, h + .7)], 8, cap=False, smooth=False)
    m = 34
    for i in range(m):
        a = 2.39996 * i + q.uniform(-.12, .12)
        up = 1.25 - 1.55 * (i / m) ** .9 + q.uniform(-.08, .08)
        L = 3.5 * q.uniform(.88, 1.1)
        pts = [Vector((math.cos(a) * L * (u * .96), math.sin(a) * L * (u * .96), h + .35 + L * (up * .75 * u - (.34 + .42 * max(0, .7 + up * .4)) * u * u))) for u in np.linspace(0, 1, 8)]
        side = Vector((-math.sin(a), math.cos(a), 0))
        for j in range(7):
            e = (pts[j + 1] - pts[j]).normalized()
            for s in (-1, 1):
                for f in (0, .34, .67):
                    p = pts[j].lerp(pts[j + 1], f)
                    v = (j + f) / 7
                    w = L * .17 * (math.sin(math.pi * min(1, v * .92 + .10)) + .15)
                    tip = p + side * s * w + e * w * .75 + Vector((0, 0, w * (.25 - .7 * v)))
                    b.add([p - e * .05, p + e * .06, tip], [(0, 1, 2)], False, 1)
    for i in range(5):
        a = 1.3 * i + q.uniform(0, .5)
        b.merge(MB().lathe([(.05, -.6), (.20, -.35), (.16, .1), (.03, .3)], 6, .62 * math.cos(a), .62 * math.sin(a), 2), T((0, 0, h - .30)))
    return b.mesh(nm('kurma'), [M['batang'], M[mat], M['buah']])


def semak(seed):
    """Semak gurun rendah."""
    q = np.random.default_rng(seed)
    b = MB()
    for i in range(70):
        a, e = q.uniform(0, 6.283), q.uniform(.25, 1.35)
        L = q.uniform(.35, .75)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        o = d * .08
        s = Vector((-math.sin(a), math.cos(a), 0)) * .055
        b.add([o - s, o + s, d * L * .6 + s * 1.3, d * L, d * L * .6 - s * 1.3], [(0, 1, 2, 3, 4)], False, 0)
    return b.mesh(nm('semak'), [M['kurma2']])


def batuan(seed):
    q = np.random.default_rng(seed)
    b = MB()
    for i in range(9):
        a, d, r = q.uniform(0, 6.283), q.uniform(0, 1.1), q.uniform(.05, .2)
        b.lathe([(r * .8, -.03), (r, r * .35), (r * .7, r * .75), (r * .2, r * .9)], 6, d * math.cos(a), d * math.sin(a), smooth=False, phase=a)
    return b.mesh(nm('batuan'), [M['asasbatu']])


def oasis():
    SM, BT = [semak(i) for i in range(4)], [batuan(i) for i in range(4)]
    q = np.random.default_rng(44)
    n = 0
    while n < 460:
        x, y = q.uniform(-95, 95), q.uniform(-42, 165)
        if -30 < x < 30 and 31 < y < 86:
            continue
        k = SM if n % 5 < 2 else BT
        put(k[n % 4], T((x, y, 0)) @ RZ(q.uniform(0, 6.28)) @ S3(q.uniform(.7, 1.6)), t1=19.97, d1=.01)
        n += 1
    P = [kurma(1, 8.5, 'kurma'), kurma(2, 6.8, 'kurma2'), kurma(3, 10.4, 'kurma'), kurma(4, 5.2, 'kurma2')]
    q = np.random.default_rng(12)

    def tanam(x, y, s, **k):
        put(P[int(q.integers(4))], T((x, y, 0)) @ RZ(q.uniform(0, 6.28)) @ RX(q.uniform(-.06, .06)) @ S3(s, s, s * q.uniform(.88, 1.15)), **k)
    # kumpulan yang membingkai babak pembukaan
    for x, y, s in ((-41, 6, 1.05), (-36, 19, .9), (-47, 24, 1.1), (44, 14, 1.0), (50, 27, 1.12), (41, 5.5, .85), (-30, 88, 1.0), (-22, 97, 1.1), (33, 93, 1.0), (40, 84, .9), (14, 104, 1.05), (-3, 101, .95), (52, 58, 1.0), (-49, 62, 1.02), (-55, 48, .95), (57, 74, 1.1)):
        tanam(x, y, s, t1=19.97, d1=.01)
    n = 0
    while n < 300:
        a, r = q.uniform(0, 6.283), 62 + 280 * q.uniform() ** .75
        x, y = 7 + r * math.cos(a), 55 + r * math.sin(a)
        if y < 14 and abs(x) < 60 + .3 * (14 - y):       # koridor kamera
            continue
        if math.sin(x * .021 + 1.3) + math.sin(y * .026 + .4) < -.35 and q.uniform() < .8:
            continue
        tanam(x, y, q.uniform(.75, 1.25), t1=19.97, d1=.01)
        n += 1
    n = 0
    while n < 620:                                       # kebun di luar kota lama: kekal hingga zaman moden
        a, r = q.uniform(0, 6.283), 345 + 700 * q.uniform() ** .8
        x, y = 7 + r * math.cos(a), 55 + r * math.sin(a)
        if math.sin(x * .012 + 2.0) + math.sin(y * .015 + .9) < -.1:
            continue
        tanam(x, y, q.uniform(.8, 1.35), t1=41.2 + 2.2 * (r - 345) / 700 + .3 * q.uniform(), d1=.5)
        n += 1
    for _ in range(46):                                  # pokok dalam kota lama
        a, r = q.uniform(0, 6.283), q.uniform(95, 320)
        tanam(7 + r * math.cos(a), 65 + r * math.sin(a), q.uniform(.8, 1.2), t0=19.97, d=.01, t1=40.6 + r / 160, d1=.4)


def kota_lama():
    """Kota berbumbung rata di sekeliling masjid, 707 hingga 1950 (susun atur umum, bukan pelan sebenar)."""
    q = np.random.default_rng(21)
    ruang = sbox(-60, 2, 62, 146)
    G = {}
    y = -265
    while y < 420:
        dy = q.uniform(9, 13.5)
        x = -335 + q.uniform(-5, 5)
        while x < 345:
            dx = q.uniform(8, 14)
            c = (x + dx / 2, y + dy / 2)
            r = math.hypot(c[0] - 3, (c[1] - 75) * .98)
            gap = q.uniform() < .10
            if r < 318 + 22 * math.sin(c[0] * .03) and not gap and not ruang.intersects(sbox(x, y, x + dx, y + dy)):
                h = 3.6 + 5.6 * q.uniform() ** 1.3 + (1.8 if r < 160 else 0)
                key = int(r // 42), int((math.atan2(c[1] - 75, c[0]) + math.pi) / 6.284 * 8)
                b, w = G.setdefault(key, (MB(), []))
                n0 = len(b.v)
                m = q.uniform(.2, .8)
                X0, X1, Y0, Y1 = x + m, x + dx - q.uniform(0, .7), y + m, y + dy - q.uniform(.2, 1.4)
                b.box(X0, X1, Y0, Y1, -.2, h)
                p = .35                                  # tembok tepi bumbung
                for bx in ((X0, X1, Y0, Y0 + p), (X0, X1, Y1 - p, Y1), (X0, X0 + p, Y0 + p, Y1 - p), (X1 - p, X1, Y0 + p, Y1 - p)):
                    b.box(*bx, h, h + .8)
                if q.uniform() < .38:
                    b.box(X0 + p, X0 + (X1 - X0) * .55, Y0 + p, Y0 + (Y1 - Y0) * .6, h, h + 2.9)
                w += [q.uniform()] * (len(b.v) - n0)
            x += dx + (q.uniform(2.4, 4.0) if q.uniform() < .34 else .4)
        y += dy + (q.uniform(3.0, 5.0) if q.uniform() < .55 else .5)
    for (r, a), (b, w) in G.items():
        put(b.mesh(nm('kotalama'), [M['rumah']], warna=w), Matrix.Identity(4), Vector((0, 75, 0)), t0=19.97, d=.01, t1=40.35 + .33 * r + .05 * a, d1=.8)


# ------------------------------------------------------------------ 1951-1955
def saudi1():
    x0, x1, y0, y1 = -49.4, 48.0, 70.5, 194.5
    hal = [tuple(h) for h in PETA['halaman']]
    lam = lambda x, y, z: .85 * math.exp(-z / 4.5) + .08
    h = 11.4
    zs = 5.0
    bw = 5.4
    tg = tiang(.42, zs, 'krim', '', 12).mesh(nm('tiang'), [M['krim'], M['marmarputih'], M['krimgelap']], lampu=lam)
    n = 0

    def deret(ox, oy, dg, L, t, luar=False):
        nonlocal n
        m = max(1, round(L / bw))
        w = L / m
        key = round(w, 2)
        if key not in G:
            G[key] = petak_gerbang(w, zs, w / 2 - .55, (w / 2 - .55) * 1.25, h - .6, .8, ('krim', 'marmarputih', 'batuhitam'), 2, .45)
        F = FR(ox, oy, dg)
        for i in range(m):
            put(tg, F @ T((w * i, 0, 0)), t0=t + .03 * i, d=.4, mode='rise')
            put(G[key], F @ T((w * (i + .5), 0, 0)), t0=t + .18 + .03 * i, d=.42, mode='drop', amp=5)
            if luar:
                put(PN, F @ T((w * (i + .5), .35, 0)) @ S3(w / bw, 1, 1), t0=t + .18 + .03 * i, d=.42, mode='grow')
        n += 1
        g = MB().box(0, L, -.55, .55, -.6, 0).merge(_ge(L)).mesh(nm('kepala'), [M['krim']], lampu=lambda x, y, z: .30)
        put(g, F @ T((0, 0, h)), t0=t + .55, d=.4, mode='drop', amp=4)
    G = {}
    PN = MB().box(-bw / 2, bw / 2, 0, .3, 0, h - .6).mesh(nm('panel'), [M['granitpucat']], lampu=lam)
    deret(x0, y1, 270, y1 - y0, 40.35, True)
    deret(x1, y0, 90, y1 - y0, 40.35, True)
    deret(x1, y1, 180, x1 - x0, 40.9, True)
    for k, (a0, b0, a1, b1) in enumerate(sorted(hal, key=lambda r: r[1])):
        deret(a1, b0, 180, a1 - a0, 40.5 + .3 * k)
        deret(a0, b1, 0, a1 - a0, 40.6 + .3 * k)
        deret(a0, b0, 90, b1 - b0, 40.55 + .3 * k)
        deret(a1, b1, 270, b1 - b0, 40.55 + .3 * k)
        put(MB().box(a0, a1, b0, b1, -.1, .08).mesh(nm('halaman'), [M['marmar']]), t0=40.4, d=.4, mode='larut')
    R = sbox(x0 + .3, y0 + .5, x1 - .3, y1 - .3).difference(unary_union([sbox(a0 - .3, b0 - .3, a1 + .3, b1 + .3) for a0, b0, a1, b1 in hal]))
    y = y0
    while y < y1:
        for a, b in ((x0, -27.4), (-27.4, 26.2), (26.2, x1)):
            c = R.intersection(sbox(a, y, b, y + 6.2))
            if c.area > 2:
                put(slab(MB(), c, h - .9, h - .35).mesh(nm('bumbung'), [M['atapmarmar']], lampu=lambda x, y, z: .26), t0=40.85 + (y - y0) / 124 * .9 + .03 * (a > 0), d=.42, mode='drop', amp=5)
        y += 6.2
    for x, yy, t in ((-45.4, 190.5, 41.0), (43.9, 190.3, 41.18)):
        kb.pasang(kb.menara_moden(72), x, yy, t, .17, 14, .42)


def _ge(L):
    b = MB()
    n = max(1, round(L / 1.0))
    for i in range(n):
        x = L * (i + .5) / n
        b.prism(Polygon([(x - .32, 0), (x + .32, 0), (x + .37, .42), (x + .2, .7), (x, 1.0), (x - .2, .7), (x - .37, .42)]), -.5, -.28)
    return b


# ------------------------------------------------------------------ 1985-1994
def petak_fasad(w=6.3, h=13.0):
    b = MB()
    r = 1.55
    zs = 6.0
    P = rect(-w / 2, w / 2, 0, h).difference(arch_poly(0, r, 1.0, zs, 12))
    for z0 in (10.2, ):
        for x in (-1.0, 1.0):
            P = P.difference(arch_poly(x, .45, z0, z0 + .9, 8))
    b.prism(P, 0, .7, 0, 0)
    b.box(-w / 2, w / 2, .66, .74, 0, h, 3)
    n = 11
    for i in range(n):                                   # batu gerbang belang hitam putih
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        q = [(math.cos(a0), math.sin(a0)), (math.cos(a1), math.sin(a1))]
        b.prism(Polygon([(q[0][0] * r, zs + q[0][1] * r), (q[1][0] * r, zs + q[1][1] * r), (q[1][0] * (r + .75), zs + q[1][1] * (r + .75)), (q[0][0] * (r + .75), zs + q[0][1] * (r + .75))]), -.08, .4, 0, 1 + i % 2)
    for x in (-r - .28, r + .28):
        b.box(x - .28, x + .28, -.12, .2, 1.0, zs, 1)
    for i in range(5):                                   # kekisi
        b.box(-r + r * 2 * (i + .5) / 5 - .05, -r + r * 2 * (i + .5) / 5 + .05, .34, .42, 1, zs + r * .8, 4)
    for i in range(7):
        b.box(-r, r, .34, .42, 1.2 + i * .82, 1.28 + i * .82, 4)
    b.box(-w / 2, w / 2, -.10, .1, 0, .9, 1).box(-w / 2, w / 2, -.12, .1, 9.2, 9.5, 1).box(-w / 2, w / 2, -.35, .5, h - .7, h - .25, 1)
    b.merge(_gerigi_daun(w, h - .25), T((-w / 2, -.25, 0)))
    return b.mesh(nm('fasad'), [M['granit'], M['marmarputih'], M['batuhitam'], M['gelap'], M['emas']], lampu=lambda x, y, z: .95 * math.exp(-z / 4.2) + .5 * math.exp(-abs(z - 9.6) / 1.2) + .06)


def _gerigi_daun(L, z):
    b = MB()
    n = round(L / 1.05)
    for i in range(n):
        x = L * (i + .5) / n
        b.prism(Polygon([(x - .34, z), (x + .34, z), (x + .40, z + .45), (x + .2, z + .75), (x, z + 1.1), (x - .2, z + .75), (x - .40, z + .45)]), 0, .25)
    return b


def saudi2():
    """Dinding, bumbung, 27 kubah gelongsor dan enam menara 104 m."""
    t0 = 41.95
    jar = lambda x, y: math.hypot(x, (y - 60) * .95) / 330   # gelombang dari masjid lama ke luar
    f = petak_fasad()
    P = [tuple(p) for p in orient(MAS, 1.0).exterior.coords[:-1]]
    for a, b in zip(P, P[1:] + P[:1]):
        if min(a[1], b[1]) < 70 and max(abs(a[0]), abs(b[0])) < 66 and max(a[1], b[1]) < 73:
            continue
        L = math.dist(a, b)
        if L < .5:
            continue
        m = max(1, round(L / 6.3))
        F = FR(a[0], a[1], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        for i in range(m):
            w = F @ Vector((L * (i + .5) / m, 0, 0))
            put(f, F @ T((L * (i + .5) / m, 0, 0)) @ S3(L / m / 6.3, 1, 1), t0=t0 + .25 + 1.9 * jar(w.x, w.y) + .08 * rnd(i, L), d=.55, mode='rise')
    lub = unary_union([sbox(x - 9, y - 9, x + 9, y + 9) for x, y in PETA['kubah']])
    R = FAHD.buffer(-.4).difference(lub)
    x0, y0, x1, y1 = FAHD.bounds
    s = 12.5
    b4 = MB()
    for u in (-3.125, 3.125):
        for v in (-3.125, 3.125):
            b4.lathe([(.62, 0), (.62, .8), (.42, 1.0), (.40, 7.2), (.75, 8.2), (.75, 8.6)], 8, u, v)
        b4.box(-6.25, 6.25, u - .3, u + .3, 8.6, 10.2, 1).box(u - .3, u + .3, -6.25, 6.25, 8.6, 10.2, 1)
    b4 = b4.mesh('tiang4', [M['marmarputih'], M['krim']])
    dalam = FAHD.buffer(-6.0)
    for i in range(int((x1 - x0) / s) + 1):
        for j in range(int((y1 - y0) / s) + 1):
            cx, cy = x0 + s * (i + .5), y0 + s * (j + .5)
            if dalam.contains(Point(cx, cy)):
                put(b4, T((cx, cy, 0)), t0=t0 + .1 + 1.9 * jar(cx, cy) + .1 * rnd(i, j), d=.5, mode='rise')
            c = R.intersection(sbox(x0 + s * i, y0 + s * j, x0 + s * (i + 1), y0 + s * (j + 1)))
            for p in polys(c):
                if p.area > 1:
                    u = p.centroid
                    put(slab(MB(), p, 11.9, 12.6).mesh(nm('bumbung'), [M['atapmarmar']], lampu=lambda x, y, z: .26), t0=t0 + .95 + 1.9 * jar(u.x, u.y), d=.45, mode='drop', amp=9)
    inti = sbox(-194.0, 72.2, 196.0, 293.8)
    for p in polys(FAHD.difference(inti)):               # menara tangga dan pintu di tepi: lebih tinggi
        if p.area > 55:
            u = p.centroid
            put(slab(MB(), p.buffer(-.3), 12.6, 16.4).mesh(nm('pintu'), [M['granit']], lampu=lambda x, y, z: .22), t0=t0 + 1.0 + 1.9 * jar(u.x, u.y), d=.5, mode='grow')
    q = [(8.4, 1.1), (8.4, 2.1), (8.25, 3.1), (7.7, 4.5), (6.7, 5.9), (5.2, 7.2), (3.4, 8.2), (1.7, 8.9), (.2, 9.35)]
    g = MB()
    kb.mahkota(g, 9.2, .9, False)
    dm = MB().lathe(q, 40).box(-9.4, 9.4, -9.4, 9.4, .55, 1.15, 1).merge(kb._ubah(g, 2)).mesh('kubah27', [M['kubah27'], M['marmarputih'], M['emas']], lampu=lambda x, y, z: .10 + (.42 - .30 * y / 8.4) * math.exp(-z / 7))
    fr = MB()
    for f4 in range(4):
        fr.merge(MB().box(-9.6, 9.6, -9.6, -9.0, 0, .9), RZ(f4 * math.pi / 2))
    for yy in (-8.6, 8.6):
        fr.box(yy - .2, yy + .2, -28, 28, 0, .25)
    fr = fr.mesh('rangka27', [M['marmarputih']], lampu=lambda x, y, z: .10)
    order = sorted(PETA['kubah'], key=lambda c: jar(*c))
    for i, (x, y) in enumerate(order):
        t = t0 + 1.35 + 1.75 * jar(x, y) + .02 * i
        put(fr, T((x, y, 12.6)), t0=t - .1, d=.4, mode='drop', amp=8)
        ob = put(dm, T((x, y, 12.6)), t0=t, d=.55, mode='drop', amp=22)
        KUBAH27.append((PIECES[-1], Vector((x, y, 12.6)), 1 if y > 170 or 90 < y < 100 else -1, 47.6 + .5 * jar(x, y)))
    for i, (x, y, h) in enumerate([m for m in PETA['menara'] if m[2] > 100]):
        kb.pasang(MEN[0], x, y, t0 + .75 + .26 * i, .30, 30, .55)


MEN = [None]


def fasad_selatan():
    """Arked rendah di hadapan dinding kiblat, dan panel relief di dinding timur serta barat."""
    x0, x1, y0, y1 = O
    n = 17
    w = (x1 - x0) / n
    lam = lambda x, y, z: 1.05 * math.exp(-z / 3.4) + .06
    b = MB()
    r, zs = w / 2 - .62, 3.3
    P = rect(-w / 2, w / 2, 0, 6.6).difference(arch_poly(0, r, 0, zs, 14))
    b.prism(P, 0, .6, 0, 0)
    ring = arch_poly(0, r + .38, zs, zs, 14).difference(arch_poly(0, r, zs - .1, zs, 14))
    for p in polys(ring):
        b.prism(p, -.12, .3, 0, 1)
    b.box(-w / 2, w / 2, .8, .9, 0, 5.6, 2)
    for i in range(6):                                   # panel menegak
        b.box(-r + 2 * r * i / 6 + .06, -r + 2 * r * (i + 1) / 6 - .06, .66, .82, .1, zs - .15, 0)
    b.box(-r, r, .5, .8, zs - .12, zs + .06, 1)
    for i in range(-7, 8):                               # kekisi bintang ringkas pada timpanum
        for sg in (-1, 1):
            x = i * .36
            pts = []
            for u in np.linspace(-r, r, 40):
                z = zs + (u - x) * sg
                if zs + .06 <= z <= zs + math.sqrt(max(0, r * r - u * u)):
                    pts.append((u, z))
            if len(pts) > 1:
                b.beam((pts[0][0], .62, pts[0][1]), (pts[-1][0], .62, pts[-1][1]), .05, 4, 1)
    for x in (-w / 2, w / 2):
        b.lathe([(.30, 0), (.30, .3), (.21, .4), (.20, zs - .5), (.32, zs - .2), (.32, zs)], 10, x, -.05, 1)
    b.box(-w / 2, w / 2, -.18, .3, 6.2, 6.6, 1).box(-w / 2, w / 2, 0, 6.6, 6.5, 6.75, 1)
    for i in range(5):
        x = -w / 2 + w * (i + .5) / 5
        b.prism(Polygon([(x - .32, 6.75), (x + .32, 6.75), (x + .38, 7.15), (x, 7.7), (x - .38, 7.15)]), 0, .22, 0, 1)
    me = b.mesh('arkedselatan', [M['granitpucat'], M['krim'], M['gelap']], lampu=lam)
    for i in range(n):
        put(me, T((x0 + w * (i + .5), y0 - 7.4, 0)), t0=35.2, d=.5, mode='rise')
    for x in (x0, x1 - .5):
        put(MB().box(x, x + .5, y0 - 7.4, y0 - .9, 0, 6.6).mesh(nm('hujung'), [M['granitpucat']], lampu=lam), t0=35.2, d=.5, mode='rise')
    b = MB()                                             # relief rozet
    L = 5.55
    b.box(-L / 2 + .2, -L / 2 + .5, -.14, .1, 2, 10.6, 1).box(-L / 2, L / 2, -.16, .1, 10.4, 10.8, 1).box(-L / 2, L / 2, -.16, .1, 3.6, 3.9, 1)
    for p in polys(arch_poly(0, 1.7, 5.6, 5.6, 16).difference(arch_poly(0, 1.35, 5.5, 5.6, 16))):
        b.prism(p, -.16, .1, 0, 1)
    for i in range(1, 8):
        a = math.pi * i / 8
        b.beam((.4 * math.cos(a), -.04, 5.6 + .4 * math.sin(a)), (1.38 * math.cos(a), -.04, 5.6 + 1.38 * math.sin(a)), .07, 4, 1)
    b.prism(arch_poly(0, .42, 5.5, 5.6, 10), -.12, .1, 0, 1)
    me = b.mesh('relief', [M['granit'], M['granitpucat']], lampu=lambda x, y, z: .85 * math.exp(-z / 4.5) + .1)
    for i in range(10):
        put(me, FR(x1 + 1.4, y0 + 5.58 * (i + .5), 90), t0=35.2, d=.4, mode='rise')
        put(me, FR(x0 - 1.4, y1 - 5.58 * (i + .5), 270), t0=35.2, d=.4, mode='rise')


# ------------------------------------------------------------------ dataran dan payung
def dataran():
    D = DAT.difference(MAS.buffer(.4)).difference(LAMA)
    x0, y0, x1, y1 = D.bounds
    s = 25.5
    for i in range(int((x1 - x0) / s) + 1):
        for j in range(int((y1 - y0) / s) + 1):
            for p in polys(D.intersection(sbox(x0 + s * i, y0 + s * j, x0 + s * (i + 1), y0 + s * (j + 1)))):
                if p.area > 3:
                    c = p.centroid
                    t = 44.0 + 2.5 * math.hypot(c.x, c.y - 90) / 400 + .12 * rnd(i, j)
                    put(slab(MB(), p, -.2, .06).mesh(nm('lantai'), [M['marmar']]), t0=t, d=.4, mode='drop', amp=2.5)
    b = MB().box(-.5, .5, -.5, .5, 0, 3.4).box(-.53, .53, -.53, .53, 3.4, 3.75, 1).box(-.36, .36, -.36, .36, 3.75, 4.3, 1)
    for f in range(4):
        for x in (-.3, 0, .3):
            b.merge(MB().box(x - .10, x + .10, -.505, -.45, .3, 2.7, 2), RZ(f * math.pi / 2))
    ks = b.mesh('kiosk', [M['granitpucat'], M['atapmarmar'], M['gelap']], lampu=lambda x, y, z: .5)
    for x, y, w in PETA['kiosk']:
        if math.hypot(x - 49, y + 40) < 30 or math.hypot(x + 52, y + 38) < 30:   # jangan halang pandangan ke Kubah Hijau
            continue
        w = min(w, 13.0)
        put(ks, T((x, y, .06)) @ S3(w, w, 1), t0=45.8 + .6 * rnd(x), d=.4, mode='rise')
    # tanah perkuburan Baqi: hamparan pasir berpagar rendah
    B = Polygon(PETA['baqi']).buffer(0)
    b = slab(MB(), B, 0, .25)
    for p in polys(B.difference(B.buffer(-.5))):
        pass
    P = [tuple(c) for c in orient(B, 1.0).exterior.coords[:-1]]
    for a, c in zip(P, P[1:] + P[:1]):
        L = math.dist(a, c)
        b.merge(MB().box(0, L, 0, .4, 0, 3.0, 1), FR(a[0], a[1], math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))))
    put(b.mesh('baqi', [M['atapliat'], M['granitpucat']]), t0=43.6, d=.6, mode='rise')


def titik_payung():
    """250 kedudukan pada grid 25.5 m dalam dataran sebenar, mengelak masjid dan bangunan kecil."""
    D = DAT.buffer(-7)
    cal = []
    for i in range(26):
        for j in range(21):
            x, y = -319 + 25.5 * i, -112 + 25.5 * j
            p = Point(x, y)
            if not D.contains(p) or MAS.distance(p) < 14.2 or math.hypot(x + 116, y + 108) < 12:   # laluan kamera
                continue
            kd = min(math.hypot(x - a, y - b) for a, b, _ in PETA['kiosk'])
            cal.append((x, y, kd, MAS.distance(p)))
    cal.sort(key=lambda c: (c[2] < 9.5, c[3] if c[1] > 200 else 0))
    return [(x, y) for x, y, _, _ in cal[:250]], len(cal)


def tahap_payung(q):
    """Bentuk membran pada kemajuan bukaan q (0 tertutup .. 1 terbuka)."""
    na, nr = 48, 9
    V, F, pu, pv, tp = [], [], [], [], []
    e = q * q * (3 - 2 * q)
    for j in range(nr + 1):
        ro = j / nr
        for i in range(na):
            a = 2 * math.pi * i / na
            box = 1 / max(abs(math.cos(a)), abs(math.sin(a)))
            Lo = 12.55 * box
            rib = .5 - .5 * math.cos(8 * a)              # 0 pada rusuk, 1 di tengah membran
            zo = 10.6 + 3.9 * ro ** .55 + .35 * (box - 1) * ro - 1.0 * rib * ro ** 1.4 * (1 - .35 * ro)
            r_o = max(.55, Lo * ro * (1 - .030 * rib * ro))
            pl = 1 + .34 * math.cos(16 * a) * min(1, ro * 3)
            rc = (.50 + .78 * math.sin(math.pi * min(1, .12 + ro * .86)) ** .8) * pl
            zc = 9.9 + 11.4 * ro
            ph = e * math.pi / 2                         # lengan berayun dari tegak ke mendatar
            r = rc * math.cos(ph) + r_o * math.sin(ph)
            z = zc * (1 - e) + zo * e + 2.6 * math.sin(math.pi * e) * ro * .6
            V.append((r * math.cos(a), r * math.sin(a), z))
            pu.append(Lo * ro * math.cos(a))
            pv.append(Lo * ro * math.sin(a))
            tp.append(1 - e)
    for j in range(nr):
        for i in range(na):
            k = (i + 1) % na
            F.append((j * na + i, j * na + k, (j + 1) * na + k, (j + 1) * na + i))
    b = MB().add(V, F, True, 0)
    n0 = len(b.v)
    for i in range(8):                                   # lengan
        a = math.pi / 4 * i
        for j in range(nr):
            p, r = V[j * na + i * 6], V[(j + 1) * na + i * 6]
            b.beam((p[0], p[1], p[2] + .10), (r[0], r[1], r[2] + .10), .09, 4, 1)
    top = 14.6 * e + 21.4 * (1 - e)
    g = MB()
    kb.mahkota(g, 0, .75, False)
    b.merge(kb._ubah(g, 2), T((0, 0, top - .3)))
    b.beam((0, 0, 9.6), (0, 0, top), .22, 8, 1, .12)
    me = b.mesh(nm('payung'), [M['payung'], M['tiangpayung'], M['emas']], lampu=lambda x, y, z: .30)
    m = len(b.v) - len(pu)
    for nme, v in (('pu', pu + [0] * m), ('pv', pv + [0] * m), ('tutup', tp + [0] * m)):
        me.attributes.new(nme, 'FLOAT', 'POINT').data.foreach_set('value', v)
    return me


def payung():
    TAHAP[:] = [tahap_payung(i / 30) for i in range(31)]
    b = MB()
    b.lathe([(1.15, 0), (1.15, .5), (.86, .9), (.80, 1.0)], 8, mat=1, smooth=False, phase=math.pi / 8)
    b.lathe([(.66, 1.0), (.58, 6.6), (.70, 7.0), (1.12, 8.1), (1.12, 8.35)], 8, mat=0, smooth=False, phase=math.pi / 8)
    b.lathe([(1.14, 8.35), (1.14, 8.75)], 8, mat=2, smooth=False, phase=math.pi / 8)
    b.lathe([(.62, 8.75), (.62, 10.3)], 8, mat=0, smooth=False, phase=math.pi / 8)
    for i in range(4):                                   # tanglung emas di empat penjuru
        a = math.pi / 4 + i * math.pi / 2
        c, s = 1.05 * math.cos(a), 1.05 * math.sin(a)
        b.lathe([(.18, 8.75), (.34, 9.0), (.34, 9.05)], 6, c, s, 3)
        b.lathe([(.28, 9.05), (.30, 9.75)], 6, c, s, 4)
        b.lathe([(.38, 9.75), (.22, 10.05), (.05, 10.3), (.09, 10.42), (.01, 10.6)], 6, c, s, 3)
    tg = b.mesh('tiangpayung', [M['tiangpayung'], M['granit'], M['biru'], M['emas'], M['tanglung']], lampu=lambda x, y, z: .75 * math.exp(-z / 3.0) + .55 * math.exp(-abs(z - 8.2) / 1.0) + .1)
    pts, n = titik_payung()
    print(f'>> payung: {len(pts)} daripada {n} kedudukan', flush=True)
    for x, y in pts:
        put(tg, T((x, y, .06)), t0=49.99, d=.005)
        dz = .55 * ((round((x + 319) / 25.5) + round((y + 112) / 25.5)) % 2)   # dua ketinggian supaya tepi bertindih
        ob = put(TAHAP[0], T((x, y, .06 + dz)), t0=49.99, d=.005)
        d = math.hypot(x + 60, y + 30)
        PAYUNG.append((ob, 50.75 + 2.35 * min(1, d / 420) + .22 * rnd(x, y)))
    kecil = []                                           # 12 payung kecil di dua halaman dalam
    for a0, b0, a1, b1 in PETA['halaman']:
        for i in range(3):
            for j in range(2):
                kecil.append((a0 + (a1 - a0) * (i + .5) / 3, b0 + (b1 - b0) * (j + .5) / 2))
    for x, y in kecil:
        put(tg, T((x, y, .1)) @ S3(.66), t0=49.99, d=.005)
        put(TAHAP[30], T((x, y, .1)) @ S3(.66), t0=49.99, d=.005)


def set_payung(t, malam):
    for ob, t0 in PAYUNG:
        q = 0.0 if malam else min(1.0, max(0.0, (t - t0) / 1.55))
        me = TAHAP[round(q * 30)]
        if ob.data is not me:
            ob.data = me


def set_kubah27(t):
    """Kubah meluncur terbuka di atas relnya."""
    for p, c, s, t0 in KUBAH27:
        k = min(1.0, max(0.0, (t - t0) / 1.45))
        if t < p.t0 + p.d + .02:
            continue
        p.ob.matrix_world = T(c + Vector((0, s * 19.4 * ease_io(k), 0)))


# ------------------------------------------------------------------ kota sebenar
def kota():
    q = np.random.default_rng(5)
    G = {}
    from shapely.strtree import STRtree
    semua = [(Polygon(pts).buffer(0), h) for pts, h, d in PETA['bandar']]
    pokok = STRtree([P for P, _ in semua])
    for n, (P, h) in enumerate(semua):                   # tapak peta kadangkala bertindih: buang yang terlindung, asingkan dinding yang sama satah
        tutup = [semua[j][0] for j in pokok.query(P) if j != n and (semua[j][1], -j) > (h, -n)]
        if tutup and P.intersection(unary_union(tutup)).area > .8 * P.area:
            continue
        P = P.buffer(-(.06 + .54 * rnd(n, 7)), join_style=2)
        if P.is_empty:
            continue
        h += .4 * rnd(n, 8)
        c = P.centroid
        k = int(c.x // 210), int(c.y // 210)
        b, w = G.setdefault(k, (MB(), []))
        for p in polys(P):
            n0 = len(b.v)
            r = q.uniform()
            slab(b, p, -.5, h)
            if h > 24 and p.area > 350:                  # tingkat atas berundur
                i = p.buffer(-3.2)
                if i.area > 90 and i.geom_type == 'Polygon':
                    slab(b, i, h, h + 3.6)
            elif p.area > 120:
                i = p.buffer(-.6)
                if i.geom_type == 'Polygon' and i.area > 40:
                    x0, y0, x1, y1 = i.bounds
                    s = i.intersection(sbox(x0 + (x1 - x0) * .2, y0 + (y1 - y0) * .25, x0 + (x1 - x0) * .5, y0 + (y1 - y0) * .6))
                    slab(b, s, h, h + 2.8)
            w += [r] * (len(b.v) - n0)
    for (i, j), (b, w) in G.items():
        r = math.hypot(i * 210 + 105, j * 210 + 45)
        put(b.mesh(nm('kota'), [M['gedung']], warna=w), Matrix.Identity(4), Vector((i * 210, j * 210, -.5)), t0=42.5 + 2.6 * r / 1700 + .25 * rnd(i, j), d=1.0, mode='grow')
    b = MB()
    for pts, w in PETA['jalan']:
        n = len(pts)
        L, R = [], []
        for i, (x, y) in enumerate(pts):
            ax, ay = pts[max(0, i - 1)]
            bx, by = pts[min(n - 1, i + 1)]
            d = math.hypot(bx - ax, by - ay) or 1
            nx, ny = -(by - ay) / d * w / 2, (bx - ax) / d * w / 2
            L.append((x + nx, y + ny, .03 + w * .002))
            R.append((x - nx, y - ny, .03 + w * .002))
        b.add(R + L, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], False, 0)
    put(b.mesh('jalanraya', [M['jalan']]), t0=42.9, d=.5, mode='larut')


# ------------------------------------------------------------------ kren, jemaah, merpati
def kren():
    for x, y, h, L, ph, t0, t1 in ((-118, 48, 74, 52, .4, 41.2, 46.9), (128, 50, 78, 52, 2.2, 41.4, 47.1), (-228, 180, 82, 55, 1.2, 41.7, 47.0), (232, 172, 82, 55, 3.4, 41.9, 47.2), (-75, 330, 86, 55, 4.6, 42.0, 47.2), (88, 332, 86, 55, 5.4, 42.1, 47.3)):
        b = MB()
        w = 1.3
        for sx in (-w, w):
            for sy in (-w, w):
                b.beam((sx, sy, 0), (sx, sy, h), .22, 4)
        for k in range(int(h / 3.2)):
            z = k * 3.2
            for f in range(4):
                b.merge(MB().beam((-w, -w, z), (w, -w, z + 3.2), .13, 4), RZ(f * math.pi / 2))
        put(b.mesh(nm('kren'), [M['besi']]), T((x, y, 0)), t0=t0, d=.8, mode='rise', t1=t1, d1=.5)
        b = MB()
        for sy in (-.9, .9):
            b.beam((-16, sy, h), (L, sy, h), .20, 4)
        b.beam((-14, 0, h + 1.9), (L - 2, 0, h + 1.9), .20, 4)
        for k in range(int((L + 14) / 3.4)):
            u = -14 + k * 3.4
            for sy in (-.9, .9):
                b.beam((u, sy, h), (u + 1.7, 0, h + 1.9), .11, 4).beam((u + 1.7, 0, h + 1.9), (u + 3.4, sy, h), .11, 4)
        b.box(-17, -13, -1.4, 1.4, h - 2.2, h + .6, 1).box(-1.4, 1.4, -1.4, 1.4, h - 2.4, h, 1)
        b.beam((0, 0, h), (0, 0, h + 8), .3, 4).beam((0, 0, h + 8), (L * .7, 0, h + 1.9), .08, 4).beam((0, 0, h + 8), (-14, 0, h + 1.9), .08, 4)
        b.beam((L * .62, 0, h), (L * .62, 0, h * .45), .07, 4)
        b.box(L * .62 - 2, L * .62 + 2, -1, 1, h * .45 - 1.4, h * .45, 2)
        ob = bpy.data.objects.new('lengan', b.mesh(nm('lengan'), [M['besi'], M['batuhitam'], M['granitpucat']]))
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = HIDDEN
        KREN.append((ob, Vector((x, y, 0)), ph, t0 + .55, t1))


def set_kren(t):
    for ob, p, ph, t0, t1 in KREN:
        k = min(1, max(0, (t - t0) / .5)) * min(1, max(0, (t1 - t) / .3))
        ob.matrix_world = HIDDEN if k <= 0 else T(p) @ RZ(ph + .85 * math.sin(t * .62 + ph)) @ S3(max(1e-3, ease_out(k)))


def orang(jub, perempuan=False):
    """Jemaah umum yang sangat ringkas, dilihat dari jauh: jubah dan penutup kepala, tanpa wajah."""
    b = MB()
    if perempuan:
        b.lathe([(.36, 0), (.33, .5), (.25, 1.05), (.24, 1.28), (.15, 1.42), (.14, 1.55), (.12, 1.66), (.02, 1.73)], 9)
    else:
        b.lathe([(.28, 0), (.25, .6), (.22, 1.1), (.24, 1.32), (.13, 1.46), (.06, 1.5)], 9)
        b.lathe([(.05, 1.48), (.10, 1.55), (.105, 1.64), (.07, 1.74)], 8, mat=1)
        b.lathe([(.15, 1.50), (.135, 1.66), (.10, 1.76), (.01, 1.80)], 8, mat=2)
        for s in (-1, 1):
            b.beam((s * .22, 0, 1.36), (s * .30, .05, .86), .06, 5, 0, .05)
    return b.mesh(nm('orang'), [M[jub], M['kulit'], M['jubah0']], lampu=lambda x, y, z: .42)


def jemaah():
    O_ = [orang('jubah0'), orang('jubah1'), orang('jubah3'), orang('jubah0'), orang('jubah4'), orang('jubah2', True), orang('jubah5', True)]
    q = np.random.default_rng(9)
    pay = [(round((x + 319) / 25.5), round((y + 112) / 25.5)) for x, y in titik_payung()[0]]
    pay = {p: 1 for p in pay}
    n = 0
    while n < 460:
        x, y = q.uniform(-175, 175), -124 + 128 * q.uniform() ** .75
        if abs(x) < 52 and y > 4:
            continue
        gx, gy = (x + 319) / 25.5, (y + 112) / 25.5
        if math.hypot(gx - round(gx), gy - round(gy)) < .09:
            continue
        a = q.uniform(0, 6.28)
        sp = q.uniform(.5, 1.15) if q.uniform() < .72 else 0
        for d in range(2 if q.uniform() < .3 else 1):
            ob = bpy.data.objects.new('jemaah', O_[int(q.integers(len(O_)))])
            bpy.context.scene.collection.objects.link(ob)
            ob.matrix_world = HIDDEN
            JEMAAH.append((ob, x + d * .8, y + d * .3, a, sp, q.uniform(0, 6), q.uniform(.92, 1.06)))
            n += 1


def set_jemaah(t, ada, bersih=None):
    """bersih = (x, y, jejari) ruang kosong di sekitar kamera."""
    for ob, x, y, a, sp, ph, s in JEMAAH:
        if not ada:
            if ob.matrix_world.translation.z > -300:
                ob.matrix_world = HIDDEN
            continue
        u = (t - 50) * sp
        px, py = x + math.cos(a) * u, y + math.sin(a) * u
        if bersih and math.hypot(px - bersih[0], py - bersih[1]) < bersih[2] or (abs(px) < 51 and py > 5.5):
            ob.matrix_world = HIDDEN
            continue
        w = t * sp * 5.2 + ph
        ob.matrix_world = T((px, py, .06 + .03 * abs(math.sin(w)))) @ RZ(a - math.pi / 2) @ RY(.045 * math.sin(w) if sp else 0) @ S3(s)


def merpati():
    for f in range(6):
        w = .55 * math.sin(2 * math.pi * f / 6)
        b = MB().lathe([(.01, -.22), (.06, -.10), (.075, .02), (.045, .14), (.03, .20), (.01, .25)], 6)
        b.xform(RX(-math.pi / 2))
        for s in (-1, 1):
            e = (s * .22, .02, .20 * w)
            tip = (s * .50, -.06, .20 * w + .24 * w * 1.3)
            b.add([(s * .04, .10, .02), (s * .04, -.08, .02), (e[0], -.10, e[2]), (e[0], .12, e[2]), tip], [(0, 1, 2, 3), (3, 2, 4)], False)
        b.add([(-.05, -.18, 0), (.05, -.18, 0), (.09, -.36, 0), (-.09, -.36, 0)], [(0, 1, 2, 3)], False)
        BURUNG.append(b.mesh(nm('merpati'), [M['jubah1']]))
    q = np.random.default_rng(14)
    kaw = []
    for i in range(34):
        ob = bpy.data.objects.new('burung', BURUNG[0])
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = HIDDEN
        kaw.append((ob, q.normal(size=3) * (5.5, 3.4, 1.8), q.uniform(0, 6), q.uniform(.9, 1.1)))
    BURUNG.append(kaw)


def set_merpati(t, jalan):
    """jalan = (t0, t1, titik mula, titik akhir, skala) atau None."""
    kaw = BURUNG[-1]
    on = jalan and jalan[0] <= t < jalan[1]
    for i, (ob, o, ph, s) in enumerate(kaw):
        if not on:
            ob.matrix_world = HIDDEN
            continue
        t0, t1, a, b, sc = jalan
        u = (t - t0) / (t1 - t0) * s
        d = Vector(b) - Vector(a)
        p = Vector(a) + d * u + Vector((o[0] + .8 * math.sin(t * 1.7 + ph), o[1] + .6 * math.sin(t * 2.1 + ph * 2), o[2] + .5 * math.sin(t * 2.6 + ph) + 3.5 * math.sin(math.pi * min(1, u))))
        ob.data = BURUNG[int((t * 9.5 + ph) * 6 / 2) % 6]
        ob.matrix_world = T(p) @ RZ(math.atan2(d.y, d.x) - math.pi / 2) @ RY(.25 * math.sin(t * 1.7 + ph)) @ S3(sc)


def build():
    for L in (KUBAH27, PAYUNG, JEMAAH, KREN, BURUNG, TAHAP):
        L.clear()
    MEN[0] = kb.menara_moden(104)
    bumi()
    oasis()
    kota_lama()
    saudi1()
    saudi2()
    fasad_selatan()
    dataran()
    payung()
    kota()
    kren()
    jemaah()
    merpati()
