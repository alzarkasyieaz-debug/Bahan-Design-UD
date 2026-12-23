"""Sekitar masjid: rupa bumi sebenar (Gunung Uhud, Gunung Ayr), kebun kurma Quba, kampung lama, bandar dan jalan sebenar (OpenStreetMap),
dataran, kolam, lampu tiang, kren, jemaah masa kini dari jauh dan burung merpati."""
import json
import os
import geo
from asas import *
from shapely.strtree import STRtree

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
PETA = json.load(open(os.path.join(DATA, 'peta.json')))
MAS = sbox(-26.6, -48.6, 26.6, 47.6)
DAT = Polygon(PETA['dataran']).buffer(0)
KEBUN = [Polygon(k).buffer(0) for k in PETA['kebun']]
KOLAM = (-47.0, -80.0, 11.0)                             # x, y, jejari
JEMAAH, KREN, BURUNG, LAMPU = [], [], [], []


# ------------------------------------------------------------------ bumi dan tumbuhan
def bumi():
    d = np.load(os.path.join(DATA, 'bumi.npz'))
    E, gx, gy = d['E'].astype(float), d['gx'], d['gy']
    X, Y = np.meshgrid(gx, gy)
    r = np.hypot(X, Y)
    k = np.clip((r - 1500) / 1900, 0, 1)
    k = k * k * (3 - 2 * k)
    gyv, gxv = np.gradient(E, gy, gx)
    sl = np.clip(np.hypot(gxv, gyv) / .35, 0, 1)
    q = np.random.default_rng(3)
    nz = q.normal(size=E.shape)
    nz = (nz + np.roll(nz, 1, 0) + np.roll(nz, 1, 1) + np.roll(nz, (1, 1), (0, 1))) / 2
    Z = np.maximum(E, -25) * k * 1.10 + nz * 13 * sl * k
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
    return b.mesh(nm('kurma'), [M['batang'], M[mat], M['buah']], lampu=lambda x, y, z: .22 * math.exp(-z / 6) + .05)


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


CUT84 = dict(t1=32.47, d1=.01)
LALUAN = [((24, -46), (4, -28), 11), ((-22, -56), (0, -14), 10), ((60, -46), (10, -20), 9), ((-66, 2), (-20, -2), 10), ((-80, -16), (-20, -4), 11), ((-72, -52), (-16, -10), 11)]   # koridor kamera zaman lama


def dekat_laluan(x, y):
    from shapely.geometry import LineString
    p = Point(x, y)
    return any(LineString([a, b]).distance(p) < r for a, b, r in LALUAN)


def rumah_lumpur(b, w, q, x, y, a, dx, dy, h):
    """Rumah lumpur berbumbung rata dengan tembok tepi, pintu kecil dan rasuk."""
    F = T((x, y, 0)) @ RZ(a)
    c = MB().box(0, dx, 0, dy, -.2, h)
    p = .35
    for bx in ((0, dx, 0, p), (0, dx, dy - p, dy), (0, p, p, dy - p), (dx - p, dx, p, dy - p)):
        c.box(*bx, h, h + .7)
    if q.uniform() < .35:
        c.box(p, dx * .55, p, dy * .6, h, h + 2.7)
    b.merge(c, F)
    w += [q.uniform()] * len(c.v)


def kampung():
    """Kampung Quba dan kebun kurmanya (susun atur umum, bukan pelan sebenar)."""
    q = np.random.default_rng(31)
    SM, BT = [semak(i) for i in range(4)], [batuan(i) for i in range(4)]
    n = 0
    while n < 420:
        x, y = q.uniform(-90, 90), q.uniform(-85, 75)
        if -21.5 < x < 21.5 and -27.5 < y < 25.5:
            continue
        k = SM if n % 5 < 2 else BT
        put(k[n % 4], T((x, y, 0)) @ RZ(q.uniform(0, 6.28)) @ S3(q.uniform(.7, 1.6)), **CUT84)
        n += 1
    # rumah: beberapa buah pada zaman awal, bertambah kemudian
    rumah = []
    for era, m, r0, r1, t0 in ((0, 26, 34, 150, None), (1, 120, 36, 260, 17.47)):
        G = {}
        k = 0
        while k < m:
            a, r = q.uniform(0, 6.283), r0 + (r1 - r0) * q.uniform() ** .75
            x, y = r * math.cos(a), r * math.sin(a) - 6
            dx, dy = q.uniform(5, 9), q.uniform(5, 9)
            rk = q.uniform(-.25, .25)
            if dekat_laluan(x + dx / 2, y + dy / 2) or sbox(-27, -34, 27, 32).intersects(sbox(x - 2, y - 2, x + dx + 2, y + dy + 2)) or any(math.hypot(x - c[0], y - c[1]) < 11 for c in rumah):
                k += .02
                continue
            rumah.append((x, y))
            b, w = G.setdefault((int(r // 60), int(a // 1.6)), (MB(), []))
            rumah_lumpur(b, w, q, x, y, rk, dx, dy, 2.9 + 1.9 * q.uniform() * (1 + .6 * era))
            k += 1
        for (i, j), (b, w) in G.items():
            put(b.mesh(nm('kampung'), [M['rumah']], warna=w), Matrix.Identity(4), Vector((0, 0, 0)), t0=t0, d=.01, t1=(32.47 if i < 2 else 42.2 + .35 * i), d1=.01 if i < 2 else .7)
    b = MB()                                             # tembok kebun daripada lumpur
    for _ in range(46):
        a, r = q.uniform(0, 6.283), q.uniform(48, 190)
        x, y, L, dg = r * math.cos(a), r * math.sin(a), q.uniform(12, 34), 90 * int(q.integers(2)) + q.uniform(-8, 8)
        mid = FR(x, y, dg) @ Vector((L / 2, 0, 0))
        if dekat_laluan(mid.x, mid.y) or dekat_laluan(x, y) or max(abs(mid.x), abs(x)) < 30 and -40 < mid.y < 36:
            continue
        b.merge(MB().box(0, L, 0, .45, -.2, 1.5 + .4 * q.uniform()), FR(x, y, dg))
    put(b.mesh('tembok', [M['tikarlumpur']]), **CUT84)


def kebun():
    """Pokok kurma: kebun rapat di sekeliling kampung; sebahagian kebun sebenar kekal hingga hari ini."""
    PK = [kurma(1, 8.5, 'kurma'), kurma(2, 6.8, 'kurma2'), kurma(3, 10.4, 'kurma'), kurma(4, 5.2, 'kurma2')]
    q = np.random.default_rng(12)

    def tanam(x, y, s, **k):
        put(PK[int(q.integers(4))], T((x, y, 0)) @ RZ(q.uniform(0, 6.28)) @ RX(q.uniform(-.06, .06)) @ S3(s, s, s * q.uniform(.88, 1.15)), **k)
    # kumpulan yang membingkai babak pembukaan
    for x, y, s in ((-27, 16, 1.0), (-31, 6, .9), (-34, 21, 1.1), (30, 9, 1.05), (34, -4, .95), (37, 15, 1.1), (-24, 28, 1.05), (-10, 27, .95), (4, 30, 1.1), (15, 26, .9), (24, 31, 1.0), (-37, -8, .95), (36, 28, 1.0), (-15, 37, 1.1), (-41, 32, .95), (45, 4, 1.1), (43, -14, .9)):
        tanam(x, y, s, **CUT84)
    U = unary_union(KEBUN)
    kota_ = STRtree([Polygon(p).buffer(1.5) for p, h, d in PETA['kota']])
    n = 0
    while n < 520:                                       # kebun lama: hilang apabila bandar tumbuh
        a, r = q.uniform(0, 6.283), 34 + 560 * q.uniform() ** .72
        x, y = r * math.cos(a), r * math.sin(a) - 5
        if abs(x) < 27 and -36 < y < 32 or dekat_laluan(x, y):
            continue
        if math.sin(x * .021 + 1.3) + math.sin(y * .026 + .4) < -.55 and q.uniform() < .8:
            continue
        P = Point(x, y)
        if U.contains(P):
            continue
        tanam(x, y, q.uniform(.75, 1.25), **(CUT84 if DAT.buffer(4).contains(P) or r < 120 else dict(t1=41.9 + 2.2 * r / 600 + .3 * q.uniform(), d1=.5)))
        n += 1
    n = 0
    for g in KEBUN:                                      # kebun sebenar mengikut peta
        if g.is_empty:
            continue
        x0, y0, x1, y1 = g.bounds
        s = 10.5 if math.hypot(g.centroid.x, g.centroid.y) < 500 else 15
        for x in np.arange(x0, x1, s):
            for y in np.arange(y0, y1, s):
                p = Point(x + q.uniform(-1.6, 1.6), y + q.uniform(-1.6, 1.6))
                if g.contains(p) and p.distance(Point(0, 0)) < 1100 and not dekat_laluan(p.x, p.y) and not DAT.contains(p) and len(kota_.query(p, 'intersects')) == 0:
                    tanam(p.x, p.y, q.uniform(.8, 1.2))
                    n += 1
    b = MB()
    for g in KEBUN:
        slab(b, g.difference(DAT).difference(sbox(-60, -60, 60, 60)), -.1, .035)
    put(b.mesh('tanahkebun', [M['kebun']]), t0=17.47, d=.01)
    print('>> kurma kebun sebenar:', n, flush=True)
    # pokok di dataran hari ini: dua barisan di sisi masjid dan di tepi dataran
    for x, y in titik_pokok():
        tanam(x, y, q.uniform(.92, 1.08), t0=44.3 + 1.3 * math.hypot(x, y) / 200 + .2 * q.uniform(), d=.45, mode='rise')


def titik_pokok():
    out = [(s * 46.5, y) for s in (-1, 1) for y in np.arange(-34.8, 60, 11.6)]
    out += [(x, 66) for x in np.arange(-34.8, 36, 11.6) if abs(x) > 6]
    out += [(x, -66) for x in np.arange(23.2, 94, 11.6)]
    b = DAT.buffer(-7).exterior
    L = b.length
    for i in range(int(L / 13)):
        p = b.interpolate(13 * i)
        out.append((p.x, p.y))
    ok = []
    for x, y in out:
        p = Point(x, y)
        if DAT.contains(p) and MAS.distance(p) > 9 and math.hypot(x - KOLAM[0], y - KOLAM[1]) > 17 and not koridor(x, y) and all(math.hypot(x - a, y - c) > 7 for a, c in ok):
            ok.append((x, y))
    return ok


def koridor(x, y):
    """Ruang pandangan kamera babak penutup (barat daya) dikosongkan."""
    from shapely.geometry import LineString
    p = Point(x, y)
    return Polygon([(-90, -112), (-60, -126), (34, -62), (26, -46), (-28, 6), (-52, 20), (-60, -20)]).contains(p) or LineString([(-52, -92), (-20, -60)]).distance(p) < 9


# ------------------------------------------------------------------ bandar sebenar
def kota():
    q = np.random.default_rng(5)
    G = {}
    semua = [(Polygon(pts).buffer(0), h) for pts, h, d in PETA['kota']]
    pokok = STRtree([P for P, _ in semua])
    for n, (P, h) in enumerate(semua):                   # tapak peta kadangkala bertindih: buang yang terlindung
        tutup = [semua[j][0] for j in pokok.query(P) if j != n and (semua[j][1], -j) > (h, -n)]
        if tutup and P.intersection(unary_union(tutup)).area > .8 * P.area:
            continue
        P = P.buffer(-(.06 + .54 * rnd(n, 7)), join_style=2)
        if P.is_empty:
            continue
        h += .4 * rnd(n, 8)
        c = P.centroid
        if koridor(c.x, c.y) or c.distance(MAS) < 14 or DAT.contains(c):   # struktur kecil di dalam dataran tidak ditunjukkan
            continue
        b, w = G.setdefault((int(c.x // 170), int(c.y // 170)), (MB(), []))
        for p in polys(P):
            n0 = len(b.v)
            r = q.uniform()
            slab(b, p, -.5, h)
            if p.area > 90:                              # tembok bumbung dan bilik atas
                i = p.buffer(-.45, join_style=2)
                if i.geom_type == 'Polygon' and i.area > 40:
                    slab(b, p.difference(i), h, h + .9)
                    x0, y0, x1, y1 = i.bounds
                    slab(b, i.intersection(sbox(x0 + (x1 - x0) * .2, y0 + (y1 - y0) * .25, x0 + (x1 - x0) * .5, y0 + (y1 - y0) * .6)), h, h + 2.8)
            w += [r] * (len(b.v) - n0)
    for (i, j), (b, w) in G.items():
        r = math.hypot(i * 170 + 85, j * 170 + 85)
        put(b.mesh(nm('kota'), [M['gedung']], warna=w), Matrix.Identity(4), Vector((i * 170, j * 170, -.5)), t0=42.3 + 2.3 * r / 1500 + .25 * rnd(i, j), d=1.0, mode='grow')
    b = MB()
    from shapely.geometry import LineString
    garisan = []
    for pts, w in PETA['jalan']:                         # jalan bawah tanah di bawah dataran tidak kelihatan
        L = LineString(pts).difference(DAT.buffer(-1))
        garisan += [(list(g.coords), w) for g in getattr(L, 'geoms', [L]) if g.geom_type == 'LineString' and g.length > 3]
    for k, (pts, w) in enumerate(garisan):
        n = len(pts)
        zj = .045 + w * .002 + .10 * (k * .6180339887 % 1)   # aras berlainan supaya persimpangan tidak sesatah
        L, R = [], []
        for i, (x, y) in enumerate(pts):
            ax, ay = pts[max(0, i - 1)]
            bx, by = pts[min(n - 1, i + 1)]
            d = math.hypot(bx - ax, by - ay) or 1
            nx, ny = -(by - ay) / d * w / 2, (bx - ax) / d * w / 2
            L.append((x + nx, y + ny, zj))
            R.append((x - nx, y - ny, zj))
        b.add(R + L, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], False, 0)
    put(b.mesh('jalanraya', [M['jalan']]), t0=42.5, d=.5, mode='larut')


# ------------------------------------------------------------------ dataran, kolam dan lampu
def titik_lampu():
    out = []
    D = DAT.buffer(-3)
    for i in range(-7, 9):
        for j in range(-9, 10):
            x, y = 23.2 * i + 11.6 * (j % 2), 23.2 * j
            p = Point(x, y)
            if D.contains(p) and MAS.distance(p) > 7 and math.hypot(x - KOLAM[0], y - KOLAM[1]) > KOLAM[2] + 4 and math.hypot(x + 66, y + 101) > 13 and math.hypot(x + 72, y + 112) > 13:
                out.append((x, y))
    return out


def dataran():
    LAMPU[:] = titik_lampu()
    LP = np.array(LAMPU)

    def terang(x, y, z=0):
        d2 = (LP[:, 0] - x) ** 2 + (LP[:, 1] - y) ** 2
        dm = math.hypot(max(0, abs(x) - 26.6), max(0, abs(y) - 47.5))
        return min(1.3, float((1 / (1 + d2 / 20.0)).sum()) * .62 + .34 * math.exp(-dm / 9))
    kol = Point(KOLAM[0], KOLAM[1]).buffer(KOLAM[2] + .9, 24)
    D = DAT.difference(MAS.buffer(-.4)).difference(kol)
    x0, y0, x1, y1 = D.bounds
    s, g = 23.2, 2.9
    for i in range(int((x1 - x0) / s) + 1):
        for j in range(int((y1 - y0) / s) + 1):
            K = D.intersection(sbox(x0 + s * i, y0 + s * j, x0 + s * (i + 1), y0 + s * (j + 1)))
            if K.is_empty or K.area < 2:
                continue
            b = MB()
            for a in range(8):                           # grid halus supaya cahaya lampu pada lantai licin
                for c in range(8):
                    sel = sbox(x0 + s * i + g * a, y0 + s * j + g * c, x0 + s * i + g * (a + 1), y0 + s * j + g * (c + 1))
                    if K.contains(sel):
                        X0, Y0, X1, Y1 = sel.bounds
                        b.add([(X0, Y0, .03), (X1, Y0, .03), (X1, Y1, .03), (X0, Y1, .03)], [(0, 1, 2, 3)])
                    else:
                        for p in polys(K.intersection(sel)):
                            b.add([(*c_, .03) for c_ in orient(p, 1.0).exterior.coords[:-1]], [tuple(range(len(p.exterior.coords) - 1))])
            c = K.centroid
            put(b.mesh(nm('lantai'), [M['dataranbatu']], lampu=terang), t0=42.9 + 1.9 * math.hypot(c.x, c.y) / 260 + .12 * rnd(i, j), d=.4, mode='drop', amp=2.0)
    x, y, r = KOLAM                                      # kolam bulat dengan tembok rendah
    b = MB().lathe([(r + 1.0, 0), (r + 1.0, .55), (r + .9, .62), (r + .1, .62), (r, .55), (r, -.1)], 64, smooth=False, cap=False)
    b.lathe([(1.5, -.1), (1.5, .7), (1.7, .8), (1.7, .95), (1.2, 1.0), (.35, 1.1), (.30, 2.0), (.75, 2.25), (.80, 2.4), (.1, 2.45)], 24, smooth=False)
    put(b.mesh('kolam', [M['marmarputih']], lampu=lambda x, y, z: .42), T((x, y, 0)), t0=43.6, d=.4, mode='rise')
    b = MB()
    b.add([((r + .02) * math.cos(2 * math.pi * i / 64), (r + .02) * math.sin(2 * math.pi * i / 64), .44) for i in range(64)], [tuple(range(64))])
    put(b.mesh('air', [M['air']]), T((x, y, 0)), t0=43.9, d=.3, mode='larut')
    b = MB()                                             # lampu tiang hiasan lima glob
    b.lathe([(.30, 0), (.30, .25), (.18, .45), (.14, .9), (.07, 1.1), (.055, 4.3), (.10, 4.4), (.06, 4.55), (.05, 5.2)], 10)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        c, s_ = math.cos(a), math.sin(a)
        b.beam((0, 0, 4.45), (.62 * c, .62 * s_, 4.62), .03, 5).beam((.62 * c, .62 * s_, 4.62), (.62 * c, .62 * s_, 4.78), .05, 6)
        b.lathe([(.02, 4.76), (.15, 4.82), (.21, 4.97), (.15, 5.12), (.02, 5.18)], 10, .62 * c, .62 * s_, 1)
    b.lathe([(.02, 5.18), (.17, 5.25), (.24, 5.42), (.17, 5.59), (.02, 5.66)], 10, mat=1)
    lt = b.mesh('lampu', [M['tiangbesi'], M['tanglung']], lampu=lambda x, y, z: .25)
    for x, y in LAMPU:
        put(lt, T((x, y, .03)), t0=44.4 + 1.2 * math.hypot(x, y) / 200 + .1 * rnd(x, y), d=.4, mode='rise')


# ------------------------------------------------------------------ kren, jemaah, merpati
def kren():
    for x, y, h, L, ph, t0, t1 in ((-46, 8, 58, 40, .4, 34.0, 44.35), (47, -26, 62, 42, 2.4, 34.3, 44.35), (40, 62, 66, 42, 4.4, 34.6, 44.35)):
        b = MB()
        w = 1.0
        for sx in (-w, w):
            for sy in (-w, w):
                b.beam((sx, sy, 0), (sx, sy, h), .17, 4)
        for k in range(int(h / 2.6)):
            for f in range(4):
                b.merge(MB().beam((-w, -w, k * 2.6), (w, -w, k * 2.6 + 2.6), .10, 4), RZ(f * math.pi / 2))
        put(b.mesh(nm('kren'), [M['besi']]), T((x, y, 0)), t0=t0, d=.8, mode='rise', t1=t1, d1=.7, mode1='pudar')
        b = MB()
        for sy in (-.8, .8):
            b.beam((-13, sy, h), (L, sy, h), .16, 4)
        b.beam((-11, 0, h + 1.6), (L - 2, 0, h + 1.6), .16, 4)
        for k in range(int((L + 11) / 3.0)):
            u = -11 + k * 3.0
            for sy in (-.8, .8):
                b.beam((u, sy, h), (u + 1.5, 0, h + 1.6), .09, 4).beam((u + 1.5, 0, h + 1.6), (u + 3.0, sy, h), .09, 4)
        b.box(-14, -10.5, -1.2, 1.2, h - 1.9, h + .5, 1).box(-1.2, 1.2, -1.2, 1.2, h - 2.1, h, 1)
        b.beam((0, 0, h), (0, 0, h + 6.5), .24, 4).beam((0, 0, h + 6.5), (L * .7, 0, h + 1.6), .06, 4).beam((0, 0, h + 6.5), (-11, 0, h + 1.6), .06, 4)
        b.beam((L * .62, 0, h), (L * .62, 0, h * .5), .05, 4).box(L * .62 - 1.6, L * .62 + 1.6, -.8, .8, h * .5 - 1.1, h * .5, 2)
        ob = bpy.data.objects.new('lengan', b.mesh(nm('lengan'), [M['besi'], M['batuhitam'], M['putih']]))
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = HIDDEN
        KREN.append((ob, Vector((x, y, 0)), ph, t0 + .55, t1))


def tapak_bina():
    """Tapak pembinaan 1984: palet bata, blok basalt, timbunan pasir, kabin, lori dan pagar."""
    q = np.random.default_rng(21)
    habis = lambda i: dict(t1=41.95 + .3 * rnd(i, 2), d1=.35)
    pal = []
    for s in range(3):
        b = MB().box(-.62, .62, -.62, .62, .10, .14, 1)
        for x in (-.55, 0, .55):
            b.box(x - .06, x + .06, -.62, .62, 0, .10, 1)
        h = (1.0, .8, .55)[s]
        b.box(-.58, .58, -.58, .58, .14, .14 + h, 0).box(-.58, .20 - .3 * s, -.58, .58, .14 + h, .14 + h + .22, 0)
        pal.append(b.mesh(nm('palet'), [M['putih'], M['kayu']]))
    n = 0
    for cx, cy, nx, ny in ((35.5, -12, 4, 6), (36, 20, 4, 5), (-34, -34, 4, 6), (-35, 30, 4, 5), (12, -62, 6, 3), (-14, -61, 5, 3), (31.5, 40, 2, 5)):
        for i in range(nx):
            for j in range(ny):
                n += 1
                if q.uniform() < .84:
                    put(pal[int(q.integers(3))], T((cx + (i - nx / 2) * 1.75, cy + (j - ny / 2) * 1.75, 0)) @ RZ(q.uniform(-.09, .09)), t0=32.95 + .9 * rnd(n), d=.35, mode='drop', amp=2, **habis(n))
    for k, (cx, cy) in enumerate(((34, -44), (38.5, -40), (34, -34), (-34, -8), (-38.5, -4), (-34, 4), (-20, 62), (-14, 63), (38, 4), (24, -64))):
        b = MB()                                         # blok basalt
        for i in range(3):
            for j in range(4 - i):
                for l in range(2):
                    x, y = (l - .5) * 3.1, (j - (3 - i) / 2) * .95
                    b.box(x - 1.42 + .1 * q.uniform(), x + 1.42 - .1 * q.uniform(), y - .40, y + .40, i * .74, i * .74 + .70)
        put(b.mesh(nm('timbunbasalt'), [M['basalt']]), T((cx, cy, 0)) @ RZ(q.uniform(-.15, .15)), t0=33.1 + .5 * rnd(k, 7), d=.4, mode='drop', amp=2, **habis(k))
    for k, (cx, cy, r, h) in enumerate(((44, 40, 4.6, 2.3), (50, 33, 3.6, 1.8), (-46, -22, 4.8, 2.4), (-44, -46, 3.8, 1.9), (-46, 48, 4.4, 2.1))):
        b = MB()                                         # timbunan pasir
        pr = []
        for i in range(9):
            u = i / 8
            pr.append([(r * (1 - u) * (1 + .10 * math.sin(3 * a + k) + .06 * math.sin(7 * a + 2 * k)) * math.cos(a), r * (1 - u) * (1 + .10 * math.sin(3 * a + k) + .06 * math.sin(7 * a + 2 * k)) * math.sin(a), h * (1 - (1 - u) ** 1.35) * (1 + .05 * math.sin(5 * a))) for a in np.linspace(0, 2 * math.pi, 29)[:-1]])
        V = [p for c in pr for p in c]
        b.add(V, [(i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j) for i in range(8) for j in range(28)], True)
        put(b.mesh(nm('pasir'), [M['tikarlumpur']]), T((cx, cy, -.05)), t0=32.95 + .3 * rnd(k, 9), d=.5, mode='rise', **habis(k + 40))
    for k, (cx, cy, a) in enumerate(((-52, 22, 90), (-52, 30, 90), (52, 52, 90), (52, 60, 90))):
        b = MB().box(-3, 3, -1.2, 1.2, .3, 2.9, 0).box(-3.1, 3.1, -1.3, 1.3, 2.9, 3.05, 0)
        for x in (-2.0, .1):
            b.box(x - .5, x + .5, -1.24, -1.2, 1.3, 2.2, 1)
        b.box(1.4, 2.3, -1.24, -1.2, .35, 2.4, 2)
        for x in (-2.6, 2.6):
            b.box(x - .2, x + .2, -1, 1, 0, .3, 2)
        put(b.mesh(nm('kabin'), [M['atapputih'], M['tingkap'], M['pintu']]), T((cx, cy, 0)) @ RZ(math.radians(a)), t0=33.0 + .1 * k, d=.4, mode='drop', amp=2, **habis(k + 60))
    b = MB()                                             # lori rata
    b.box(-4.2, 4.2, -1.15, 1.15, .95, 1.12, 2).box(2.6, 4.4, -1.12, 1.12, .8, 2.75, 0).box(4.38, 4.42, -1.0, 1.0, 1.75, 2.5, 1).box(-4.2, 2.3, -1.15, -1.08, 1.12, 1.5, 0).box(-4.2, 2.3, 1.08, 1.15, 1.12, 1.5, 0)
    for x in (-3.0, -1.9, 3.3):
        for s in (-1, 1):
            b.merge(MB().lathe([(.02, -.16), (.50, -.16), (.50, .16), (.02, .16)], 14, mat=2, smooth=False), T((x, s * 1.0, .5)) @ RX(math.pi / 2))
    b.box(-3.8, 1.9, -.95, .95, 1.12, 1.95, 3)
    lori = b.mesh('lori', [M['besi'], M['tingkap'], M['batuhitam'], M['putih']])
    for k, (cx, cy, a) in enumerate(((41, -66, 160), (-31, -58, 20), (45, 12, 95), (-43, 14, 88))):
        put(lori, T((cx, cy, 0)) @ RZ(math.radians(a)), t0=33.05 + .12 * k, d=.4, mode='drop', amp=1.5, **habis(k + 80))
    pg = MB().box(0, 5.7, -.03, .03, .1, 2.1, 0)         # pagar tapak
    for u in range(12):
        pg.box(u * .5, u * .5 + .06, -.06, -.03, .1, 2.1, 0)
    pg.box(-.06, .06, -.06, .06, 0, 2.3, 1)
    pg = pg.mesh('pagar', [M['atapputih'], M['kon']])
    for ox, oy, dg, m in ((-60, -76, 0, 21), (60, -76, 90, 26), (60, 74, 180, 21), (-60, 74, 270, 26)):
        for i in range(m):
            if dg == 0 and i in (12, 13):
                continue
            put(pg, FR(ox, oy, dg) @ T((i * 5.75, 0, 0)), t0=32.85 + .03 * i, d=.3, mode='rise', **habis(i + dg))


def set_kren(t):
    for ob, p, ph, t0, t1 in KREN:
        k = min(1, max(0, (t - t0) / .5)) if t <= t1 or (t < t1 + .7 and geo.LAMA[0]) else 0   # lesap bersama tiangnya
        ob.matrix_world = HIDDEN if k <= 0 else T(p) @ RZ(ph + .85 * math.sin(t * .62 + ph)) @ S3(max(1e-3, ease_out(k)))


def orang(jub, perempuan=False):
    """Jemaah umum masa kini yang sangat ringkas, dilihat dari jauh: jubah dan penutup kepala, tanpa wajah."""
    b = MB()
    if perempuan:
        b.lathe([(.36, 0), (.33, .5), (.25, 1.05), (.24, 1.28), (.15, 1.42), (.14, 1.55), (.12, 1.66), (.02, 1.73)], 12)
    else:
        b.lathe([(.28, 0), (.25, .6), (.22, 1.1), (.24, 1.32), (.13, 1.46), (.06, 1.5)], 12)
        b.lathe([(.05, 1.48), (.10, 1.55), (.105, 1.64), (.07, 1.74)], 10, mat=1)
        b.lathe([(.15, 1.50), (.135, 1.66), (.10, 1.76), (.01, 1.80)], 10, mat=2)
        for s in (-1, 1):
            b.beam((s * .22, 0, 1.36), (s * .30, .05, .86), .06, 6, 0, .05)
    return b.mesh(nm('orang'), [M[jub], M['kulit'], M['jubah0']], lampu=lambda x, y, z: .42)


def jemaah():
    """(objek, x, y, arah, laju, fasa, skala, kumpulan): kumpulan 0 = halaman (siang), 1 = dataran (malam)."""
    LK = [orang('jubah0'), orang('jubah1'), orang('jubah3'), orang('jubah0'), orang('jubah4')]
    PR = [orang('jubah2', True), orang('jubah5', True)]
    q = np.random.default_rng(9)

    def satu(x, y, a, sp, kump, o=None):
        ob = bpy.data.objects.new('jemaah', o or (LK + PR)[int(q.integers(7))])
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = HIDDEN
        JEMAAH.append((ob, x, y, a, sp, q.uniform(0, 6), q.uniform(.92, 1.06), kump))
    n = 0
    while n < 30:                                        # halaman: berjalan menuju dewan solat; laluan tengah ke mihrab lapang
        x, y = q.uniform(-13, 13), q.uniform(-12.5, 4.5)
        if abs(x) < 1.7 or any(math.hypot(x - j[1], y - j[2]) < 1.5 for j in JEMAAH):
            continue
        satu(x, y, -math.pi / 2 + q.uniform(-.35, .35), q.uniform(.45, .95) if q.uniform() < .6 else 0, 0, LK[int(q.integers(5))])
        n += 1
    for r in range(5):                                   # saf di dalam dewan
        for i in range(30):
            if q.uniform() < .82:
                satu(-10.4 + .72 * i, -30.5 - 2.4 * r, -math.pi / 2, 0, 0, LK[int(q.integers(5))])
    n = 0
    while n < 190:                                       # dataran
        x, y = q.uniform(-100, 90), q.uniform(-150, 90)
        p = Point(x, y)
        if not DAT.buffer(-4).contains(p) or MAS.distance(p) < 3.5 or math.hypot(x - KOLAM[0], y - KOLAM[1]) < 14:
            continue
        a, sp = q.uniform(0, 6.28), q.uniform(.5, 1.15) if q.uniform() < .72 else 0
        for d in range(2 if q.uniform() < .35 else 1):
            satu(x + .8 * d, y + .3 * d, a, sp, 1)
            n += 1


def tapis_jemaah(kam):
    """Buang jemaah yang pada bila-bila masa dalam syotnya terlalu dekat dengan kamera, dinding atau kolam, supaya tiada yang
    muncul atau hilang secara tiba-tiba. kam(t) = kedudukan kamera."""
    J = {0: [(t, *kam(t)[:2], 14.0) for t in np.linspace(47.5, 52.49, 21)], 1: [(t, *kam(t)[:2], 24.0) for t in np.linspace(52.5, 59.99, 31)]}

    def lepas(j):
        _, x, y, a, sp, *_, g = j
        for t, cx, cy, r in J[g]:
            u = (t - J[g][0][0]) * sp
            px, py = x + math.cos(a) * u, y + math.sin(a) * u
            if math.hypot(px - cx, py - cy) < r or g == 1 and (abs(px) < 28.5 and abs(py) < 50 or math.hypot(px - KOLAM[0], py - KOLAM[1]) < 13):
                return False
        return True
    JEMAAH[:] = [j for j in JEMAAH if lepas(j)]


def set_jemaah(t, kump):
    t0 = {0: 47.5, 1: 52.5}.get(kump, 0)
    for ob, x, y, a, sp, ph, s, g in JEMAAH:
        if g != kump:
            if ob.matrix_world.translation.z > -300:
                ob.matrix_world = HIDDEN
            continue
        u = (t - t0) * sp
        px, py = x + math.cos(a) * u, y + math.sin(a) * u
        w = t * sp * 5.2 + ph
        ob.matrix_world = T((px, py, .05 + .03 * abs(math.sin(w)))) @ RZ(a - math.pi / 2) @ RY(.045 * math.sin(w) if sp else 0) @ S3(s)


def merpati():
    for f in range(6):
        w = .55 * math.sin(2 * math.pi * f / 6)
        b = MB().lathe([(.01, -.22), (.06, -.10), (.075, .02), (.045, .14), (.03, .20), (.01, .25)], 6)
        b.xform(RX(-math.pi / 2))
        for s in (-1, 1):
            b.add([(0, .08, .02), (0, -.10, .02), (s * .30, -.10, .02 + .30 * w), (s * .30, .07, .02 + .30 * w), (s * .58, -.12, .02 + .62 * w)], [(0, 1, 2, 3), (3, 2, 4)])
        BURUNG.append(b.mesh(nm('merpati'), [M['jubah1']]))
    q = np.random.default_rng(14)
    kaw = []
    for i in range(30):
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
    for L in (JEMAAH, KREN, BURUNG, LAMPU):
        L.clear()
    bumi()
    kampung()
    kebun()
    kota()
    dataran()
    tapak_bina()
    kren()
    jemaah()
    merpati()
