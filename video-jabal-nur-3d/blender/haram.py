"""Masjidil Haram, Kaabah, mataf dengan jemaah tawaf, dan Menara Jam."""
import math
import os
import numpy as np
import bpy
from asas import MB, Kumpulan, mesh, orang_acuan, warna_orang
from bandar import MODEN

def silang(a, b):
    return a[0] * b[1] - a[1] * b[0]


TUKAR = {(1.0, .127, .007): (.60, .47, .29), (.25, .209, .122): (.66, .60, .48), (.418, .347, .195): (.62, .55, .42), (.366, .235, .08): (.58, .44, .22), (.02, .205, .462): (.33, .41, .46),
         (1.0, .604, 0): (.83, .56, .16), (.05, .2, .11): (.085, .20, .135), (.112, .06, .07): (.40, .31, .21), (.258, .06, .007): (.60, .39, .12), (.328, .223, .188): (.50, .42, .31),
         (.047, .141, .147): (.10, .26, .20), (0, 0, 0): (.70, .70, .67), (.855, .839, .658): (.80, .775, .69), (.089, .072, .038): (.30, .25, .17)}


def tukar(c):
    """Warna OSM yang janggal (jingga, coklat gelap) diganti dengan warna batu, marmar dan emas."""
    c = c.copy()
    for a, b in TUKAR.items():
        c[np.abs(c - np.array(a)).max(1) < .012] = b
    return c


def build():
    f = os.environ['NUR_OLAH']
    h, j, k = (np.load(f'{f}/{n}.npz') for n in ('haram', 'jam', 'kaabah'))
    MODEN.append(mesh('haram', h['v'], h['l'], h['s'], 'osm3d', None, h['uv'], {'j': h['j']}, tukar(h['c'])))
    V = j['v'].copy()
    V[:, 2] += 4.0
    MODEN.append(mesh('menarajam', V, j['l'], j['s'], 'osm3d', None, j['uv'], {'j': j['j']}, tukar(j['c'])))
    muka_jam()
    mataf(h['matafa'], k)
    pelataran(h)


def muka_jam():
    """Cakera jam pada empat muka: bezel emas, muka putih, 12 penanda dan dua jarum (tanpa tulisan)."""
    m = MB()
    cx, cy, zc, r = -66.0, -485.0, 451.7, 19.6
    for ar, d in ((-math.pi / 2, 22.9), (math.pi / 2, 22.9), (0.0, 32.6), (math.pi, 32.6)):
        n = np.array([math.cos(ar), math.sin(ar), 0])
        t = np.array([-math.sin(ar), math.cos(ar), 0])
        o = np.array([cx, cy, zc]) + n * d
        q = lambda a, b, e: o + t * a + np.array([0, 0, b]) + n * e
        N = 48
        A = [2 * math.pi * i / N for i in range(N + 1)]
        m.f([q(r * math.cos(a), r * math.sin(a), .5) for a in A[:-1]], (.78, .79, .76), 0)
        for a, b in zip(A, A[1:]):
            m.f([q(r * math.cos(a), r * math.sin(a), .9), q((r + 1.7) * math.cos(a), (r + 1.7) * math.sin(a), .9), q((r + 1.7) * math.cos(b), (r + 1.7) * math.sin(b), .9), q(r * math.cos(b), r * math.sin(b), .9)], (.80, .53, .14), 1)
        for i in range(12):
            a, w = math.pi / 6 * i, .75 if i % 3 else 1.2
            u, p = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            c = [u * (r - 4.4) + p * w, u * (r - 4.4) - p * w, u * (r - 1.0) - p * w, u * (r - 1.0) + p * w]
            m.f([q(*v, 1.0) for v in (c if silang(c[1] - c[0], c[2] - c[1]) > 0 else c[::-1])], (.02, .10, .07), 0)
        for a, L, w in ((math.radians(90 - 305), 11.5, 1.0), (math.radians(90 - 60), 16.5, .7)):
            u, p = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            c = [-u * 3 - p * w, u * L - p * w * .4, u * L + p * w * .4, -u * 3 + p * w]
            m.f([q(*v, 1.3) for v in c], (.02, .10, .07), 0)
    ob = m.ob('mukajam', ('orang', 'emas'))
    MODEN.append(ob)


def mataf(poly, k):
    """Lantai marmar putih, serambi bertingkat di sekelilingnya, Kaabah, Hijr Ismail dan Maqam Ibrahim."""
    a = poly[:-1]
    if np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]) < 0:
        a = a[::-1]
    m = MB()
    m.f([(*p, .46) for p in a], mi=0)
    MODEN.append(m.ob('lantaimataf', 'marmar'))
    # serambi: tiang dan papak menonjol di hadapan dinding dalam, tiga aras
    m = MB()
    n = len(a)
    e = np.roll(a, -1, 0) - a
    L = np.hypot(*e.T)
    s = np.concatenate([[0], np.cumsum(L)])
    tot = s[-1]
    kel = np.vstack([a, a[:1]])
    at = lambda q: np.array([np.interp(q % tot, s, kel[:, i]) for i in (0, 1)])
    dal = lambda q: (lambda t: np.array([-t[1], t[0]]) / max(np.hypot(*t), 1e-6))(at(q + .8) - at(q - .8))   # arah ke dalam mataf
    N = int(tot / 5.2)
    for z0, z1, mj in ((0, 6.7, 3.6), (7.3, 13.4, 2.6), (14.0, 19.6, 1.8)):
        for i in range(N):
            q = tot * i / N
            p, d = at(q), dal(q)
            c = p + d * mj
            m.kotak(c[0] - .42, c[0] + .42, c[1] - .42, c[1] + .42, z0, z1 - 1.5, (.66, .64, .60))
            q1, q2 = q, tot * (i + 1) / N
            a1, a2, d1, d2 = at(q1), at(q2), dal(q1), dal(q2)
            c1, c2 = a1 + d1 * (mj + .5), a2 + d2 * (mj + .5)
            t = (c2 - c1) / max(np.hypot(*(c2 - c1)), 1e-6)
            K = 6                                          # pusu lengkung antara tiang
            for u in range(K):
                x0, x1 = u / K, (u + 1) / K
                h0, h1 = (z1 - 1.75 - 1.5 * (1 - math.sqrt(max(0, 1 - (2 * x - 1) ** 2))) for x in (x0, x1))
                b0, b1 = c1 + (c2 - c1) * x0, c1 + (c2 - c1) * x1
                m.f([(*b1, h1), (*b0, h0), (*b0, z1), (*b1, z1)], (.70, .68, .64))
            o1, o2 = a1 + d1 * (mj + .9), a2 + d2 * (mj + .9)
            m.f([(*o2, z1), (*o1, z1), (*o1, z1 + .6), (*o2, z1 + .6)], (.74, .72, .67))
            m.f([(*a1, z1 + .6), (*o1, z1 + .6), (*o2, z1 + .6), (*a2, z1 + .6)][::-1], (.72, .70, .66))
            m.f([(*a1, z1), (*o1, z1), (*o2, z1), (*a2, z1)], (.40, .37, .32))
    MODEN.append(m.ob('serambimataf', 'orang'))
    # ---- Kaabah
    kb = k['kb']
    if silang(kb[1] - kb[0], kb[2] - kb[1]) < 0:
        kb = kb[::-1]
    c = kb.mean(0)
    KB = lambda s_: c + (kb - c) * s_
    m = MB()
    ring = lambda r0, z0, r1, z1, mi, col: [m.f([(*r0[i], z0), (*r0[(i + 1) % 4], z0), (*r1[(i + 1) % 4], z1), (*r1[i], z1)], col, mi) for i in range(4)]
    ring(KB(1.07), .12, KB(1.02), .75, 2, (.7, .7, .68))
    ring(KB(1.0), .7, KB(1.0), 9.05, 0, (.01, .01, .01))
    ring(KB(1.006), 9.05, KB(1.006), 10.05, 1, (.8, .5, .1))                      # jalur emas abstrak
    ring(KB(1.0), 10.05, KB(1.0), 13.1, 0, (.01, .01, .01))
    m.f([(*p, 12.75) for p in KB(1.0)], (.72, .71, .68), 2)
    t = (kb[3] - kb[0]) / np.hypot(*(kb[3] - kb[0]))
    # pintu emas pada muka timur laut, berhampiran penjuru Hajar Aswad (timur)
    tm = kb[np.argmax(kb[:, 0] - .3 * kb[:, 1])]
    ut = max(kb, key=lambda p: p[1])
    d = (ut - tm) / np.hypot(*(ut - tm))
    nm = np.array([d[1], -d[0]])
    p0, p1 = tm + d * 2.2 + nm * .12, tm + d * 4.1 + nm * .12
    m.f([(*p0, 2.2), (*p1, 2.2), (*p1, 5.3), (*p0, 5.3)], (.8, .5, .1), 1)
    MODEN.append(m.ob('kaabah', ('kiswah', 'emas', 'marmar')))
    # ---- Hijr Ismail: tembok separuh bulatan di barat laut
    bl = np.array(sorted(kb.tolist(), key=lambda p: p[1] - p[0])[-2:])
    mid = bl.mean(0)
    n_ = (mid - c) / np.hypot(*(mid - c))
    ar = math.atan2(n_[1], n_[0])
    m = MB()
    A = np.linspace(ar - math.pi / 2, ar + math.pi / 2, 21)
    o = mid + n_ * 2.2
    for a0, a1 in zip(A, A[1:]):
        q = lambda r, a_, z: (o[0] + r * math.cos(a_), o[1] + r * math.sin(a_), z)
        m.f([q(5.9, a0, .1), q(5.9, a1, .1), q(5.9, a1, 1.42), q(5.9, a0, 1.42)])
        m.f([q(4.6, a1, .1), q(4.6, a0, .1), q(4.6, a0, 1.42), q(4.6, a1, 1.42)])
        m.f([q(4.6, a0, 1.42), q(5.9, a0, 1.42), q(5.9, a1, 1.42), q(4.6, a1, 1.42)])
    MODEN.append(m.ob('hijr', 'marmar'))
    mq = c + np.array([math.cos(ar + math.pi), math.sin(ar + math.pi)]) * 0 + nm * 16.5 + d * 1.5
    m = MB().putar([(.75, .1), (.75, 1.0), (.6, 1.05), (.6, 2.5), (.45, 3.0), (0, 3.4)], 8, *mq)
    MODEN.append(m.ob('maqam', 'emas'))
    # ---- jemaah tawaf: lawan jam pada lengkung ofset keliling Kaabah dan Hijr Ismail (Hijr tidak dilalui)
    import shapely
    rng = np.random.default_rng(7)
    hijr = shapely.Polygon([(o[0] + 5.9 * math.cos(x), o[1] + 5.9 * math.sin(x)) for x in A])
    teras = shapely.union_all([shapely.Polygon(kb), hijr]).convex_hull
    lantai = shapely.Polygon(a).buffer(-4.5)
    PT, SS, mula, pjg, s0, laju, sah = [], [], [], [], [], [], []
    ofs, dx, i = 0.0, .75, 0
    while dx < 62:
        g = np.array(shapely.segmentize(shapely.orient_polygons(teras.buffer(dx, quad_segs=24)).exterior, 1.0).coords)
        L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(g, axis=0).T))])
        penuh = lantai.contains(shapely.LineString(g))
        padat = .92 if dx < 15 else .78 * math.exp(-(dx - 15) / 24)
        n = int(L[-1] * padat / .80)
        PT.append(g), SS.append(L + ofs)
        mula += [ofs] * n
        pjg += [L[-1]] * n
        s0 += list(rng.uniform(0, L[-1], n))
        laju += list((.80 + .010 * dx) * rng.uniform(.93, 1.07, n) * (1 if penuh else 0))
        ofs += L[-1] + 50
        dx += .80 if dx < 16 else 1.05
        i += 1
    TW.update(p=np.vstack(PT), s=np.concatenate(SS), a=np.array(mula), L=np.array(pjg), s0=np.array(s0), v=np.array(laju), geser=rng.uniform(-.34, .34, (len(s0), 2)))
    q = letak_tawaf(0)
    diam = TW['v'] == 0
    buang = np.zeros(len(q[0]), bool)
    buang[diam] = ~shapely.contains_xy(lantai, q[0][diam, :2])
    for k_ in ('a', 'L', 's0', 'v', 'geser'):
        TW[k_] = TW[k_][~buang]
    n = len(TW['a'])
    TW['g'] = Kumpulan('tawaf', orang_acuan(), n, 'orang', warna_orang(n, rng, .52), rng.uniform(.92, 1.06, n))
    MODEN.append(TW['g'].ob)
    set_tawaf(0)
    print('>> jemaah tawaf', n, 'dalam', i, 'lengkung')


TW = {}


def letak_tawaf(t):
    s = TW['a'] + np.mod(TW['s0'] + TW['v'] * t * 1.8, TW['L'])
    f = lambda q: np.column_stack([np.interp(q, TW['s'], TW['p'][:, i]) for i in (0, 1)])
    P, D = f(s) + TW['geser'], f(s + .4) - f(s - .4)
    return np.column_stack([P, np.full(len(P), .47)]), np.arctan2(D[:, 1], D[:, 0])


def set_tawaf(t):
    TW['g'].letak(*letak_tawaf(t))


def pelataran(h):
    from scipy.spatial import ConvexHull
    v = h['v']
    q = v[(v[:, 2] < 60)][:, :2]
    H = q[ConvexHull(q).vertices]
    c = H.mean(0)
    H = c + (H - c) * (1 + 24 / np.hypot(*(H - c).T))[:, None]
    m = MB()
    m.f([(*p, .38) for p in H])
    MODEN.append(m.ob('plaza', 'marmarplaza'))
    rng = np.random.default_rng(17)                          # jemaah berjalan di pelataran
    from poligon import dalam
    P = np.column_stack([rng.uniform(H[:, 0].min(), H[:, 0].max(), 14000), rng.uniform(H[:, 1].min(), H[:, 1].max(), 14000)])
    P = P[[dalam(H, *p) for p in P]][:6500]
    g = Kumpulan('jemaahplaza', orang_acuan(), len(P), 'orang', warna_orang(len(P), rng, .5))
    g.letak(np.column_stack([P, np.full(len(P), .40)]), rng.uniform(0, 6.28, len(P)))
    MODEN.append(g.ob)
