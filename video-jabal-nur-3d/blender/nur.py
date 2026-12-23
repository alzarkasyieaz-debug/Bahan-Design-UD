"""Jabal Nur: tampalan gunung, puncak, batu, laluan mendaki, pendaki, Gua Hira', garis kedudukan dan penanda."""
import math
import os
import numpy as np
from scipy import ndimage as nd
from asas import MB, Kumpulan, Matrix, Vector, grid, mesh, orang_acuan, warna_orang
from bandar import MODEN, aras

Q = {}
_R3 = np.random.default_rng(99).normal(size=(40, 40, 40))


def kampung():
    """Makkah 610 M dari jauh: Kaabah dan rumah batu kecil dengan beberapa pelita (gambaran umum, bukan pelan sebenar)."""
    rng = np.random.default_rng(610)
    a, b = MB(), MB()
    a.kotak(-6, 6, -5.2, 5.2, 0, 9, (.05, .045, .04), 0, Matrix.Rotation(math.radians(34), 4, 'Z'))
    for i in range(170):
        q, r = rng.uniform(0, 6.28), rng.uniform(45, 330)
        x, y, s, h = r * math.cos(q), r * math.sin(q) * 1.25, rng.uniform(2.6, 5.5), rng.uniform(2.6, 4.2)
        z = float(aras(x, y))
        a.kotak(-s, s, -s * .8, s * .8, -2, h, tuple(np.array((.30, .235, .165)) * rng.uniform(.8, 1.15)), 0, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rng.uniform(0, 3), 4, 'Z'))
        if i % 4 == 0:
            b.kotak(x - 3.2, x + 3.2, y - 3.2, y + 3.2, z + h, z + h + 3.5)
    LAMA[:] = [a.ob('kampung', 'orang'), b.ob('pelita', 'pelita')]


LAMA = []


def bising3(p, wl, benih=0):
    return nd.map_coordinates(_R3, ((np.asarray(p) / wl + 7.3 * benih) % 40).T, order=1, mode='grid-wrap')


def bebola(n):
    """Ikosfera licin (bucu satuan, muka)."""
    g = (1 + 5 ** .5) / 2
    V = [Vector(v).normalized() for v in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        tg, N = {}, []

        def tengah(a, b):
            k = (min(a, b), max(a, b))
            if k not in tg:
                V.append(((V[a] + V[b]) / 2).normalized())
                tg[k] = len(V) - 1
            return tg[k]
        for a, b, c in F:
            x, y, z = tengah(a, b), tengah(b, c), tengah(c, a)
            N += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = N
    return np.array([tuple(v) for v in V]), np.array(F)


_BB = {}


def bongkah(saiz, benih, sub=4, kasar=.10):
    """Bongkah granit: polihedron cembung rawak dengan penjuru tumpul dan permukaan kasar. saiz = separuh ukuran (x, y, z)."""
    if sub not in _BB:
        _BB[sub] = bebola(sub)
    D, F = _BB[sub]
    r = np.random.default_rng(benih)
    N = [np.array(v, float) + r.normal(0, .13, 3) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    H = [1 + r.uniform(-.06, .06) for _ in N]
    for _ in range(9):
        N.append(r.normal(size=3))
        H.append(r.uniform(1.02, 1.32))
    N = np.array([v / np.linalg.norm(v) for v in N])
    s = (np.maximum(D @ N.T, 0) / np.array(H)) ** 16
    R = s.sum(1) ** (-1 / 16)
    P = D * R[:, None] * np.array(saiz)
    m = float(np.mean(saiz))
    k = kasar * m * (bising3(P + benih, .9 * m, 1) * .55 + bising3(P + benih, .36 * m, 2) * .30 + (bising3(P + benih, .15 * m, 3) * .16 if sub > 3 else 0))
    return P + D * k[:, None], F


def build():
    f = os.environ['NUR_OLAH']
    a, b = np.load(f'{f}/nur3.npz'), np.load(f'{f}/puncak.npz')
    P, u, v, Z = a['P'], a['u'], a['v'], a['z']
    u4, v4, z4 = b['u'], b['v'], b['z']
    Q.update(P=P, u=u, v=v, Z=Z, u4=u4, v4=v4, z4=z4, gua=np.array([*(P + a['gua']), float(b['zg'])]), kel=b['kel'], puncak=np.array([P[0] + a['puncak'][0], P[1] + a['puncak'][1], a['puncak'][2]]))
    cu, cv = np.meshgrid((u[:-1] + u[1:]) / 2, (v[:-1] + v[1:]) / 2)
    e = 1.3
    grid('jabalnur', P[0] + u, P[1] + v, Z, 'nur', (cu > u4[0] + e) & (cu < u4[-1] - e) & (cv > v4[0] + e) & (cv < v4[-1] - e))
    grid('puncak', P[0] + u4, P[1] + v4, z4, 'nur')
    lal, lo = a['lal'], a['lo']
    Q['lal'] = [lal[i:j] + np.array([P[0], P[1], 0]) for i, j in zip(lo[:-1], lo[1:])]
    laluan()
    kampung()
    batu()
    gua()
    garis()


def tinggi(x, y):
    """Aras permukaan gunung (tampalan puncak jika di dalamnya)."""
    x, y = np.atleast_1d(np.asarray(x, float)) - Q['P'][0], np.atleast_1d(np.asarray(y, float)) - Q['P'][1]
    o = nd.map_coordinates(Q['Z'], [(y - Q['v'][0]) / 2.5, (x - Q['u'][0]) / 2.5], order=1, mode='nearest')
    k = (x > Q['u4'][0]) & (x < Q['u4'][-1]) & (y > Q['v4'][0]) & (y < Q['v4'][-1])
    o[k] = nd.map_coordinates(Q['z4'], [(y[k] - Q['v4'][0]) / .4, (x[k] - Q['u4'][0]) / .4], order=1, mode='nearest')
    return o


def laluan():
    """Anak tangga konkrit dengan tembok rendah mengikut laluan sebenar OSM; beberapa pondok rehat."""
    m = MB()
    Q['pendaki'] = []
    for n, a in enumerate(Q['lal']):
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a[:, :2], axis=0).T))])
        gx, gy = np.gradient(a[:, 0]), np.gradient(a[:, 1])
        gl = np.hypot(gx, gy)
        z = np.max([tinggi(a[:, 0] - gy / gl * o_, a[:, 1] + gx / gl * o_) for o_ in (-1.2, 0, 1.2)], 0)      # ikut permukaan sebenar di seluruh lebar tangga
        z = nd.gaussian_filter1d(nd.maximum_filter1d(z, 3), 1.6) + .10
        k = int(s[-1] / .95)
        q = np.linspace(0, s[-1], k + 1)
        p = np.column_stack([np.interp(q, s, a[:, i]) for i in (0, 1)])
        zz = np.interp(q, s, z)
        t = np.gradient(p, axis=0)
        t /= np.hypot(*t.T)[:, None]
        nn = np.column_stack([-t[:, 1], t[:, 0]])
        w = 1.35
        lw = nd.gaussian_filter1d(nn, 3, axis=0)
        lw /= np.hypot(*lw.T)[:, None]
        l, r = p + lw * w, p - lw * w
        c0, c1 = (.44, .40, .34), (.33, .295, .245)
        for i in range(k):
            zt = max(zz[i], zz[i + 1])
            m.f([(*r[i], zt), (*r[i + 1], zt), (*l[i + 1], zt), (*l[i], zt)], c0)
            zb = min(zz[i], zz[i + 1]) - .5
            for g, h in ((i, zz[i - 1] if i else zt - .3), (i + 1, zz[min(k, i + 2)])):
                m.f([(*r[g], zb), (*l[g], zb), (*l[g], zt), (*r[g], zt)], c1)
        o = l if n != 1 else r                               # tembok rendah di sebelah luar
        o2 = o + (o - p) * .20
        for i in range(k):
            za, zb = zz[i] + .55, zz[i + 1] + .55
            m.f([(*o[i + 1], zb), (*o[i], za), (*o[i], za - 1.0), (*o[i + 1], zb - 1.0)], (.50, .46, .40))
            m.f([(*o2[i], za), (*o2[i + 1], zb), (*o2[i + 1], zb - 1.7), (*o2[i], za - 1.7)], (.44, .40, .34))
            m.f([(*o[i], za), (*o[i + 1], zb), (*o2[i + 1], zb), (*o2[i], za)], (.54, .50, .44))
        Q['pendaki'].append(np.column_stack([p, zz]))
        for f in ((.30, .72) if n != 1 else (.55,)):         # pondok rehat berbumbung rata
            i = int(k * f)
            c, d_ = p[i] + lw[i] * (3.6 if n != 1 else -3.6), math.atan2(t[i][1], t[i][0])
            M = Matrix.Translation((*c, max(zz[i], float(tinggi(*c)[0])))) @ Matrix.Rotation(d_, 4, 'Z')
            for x in (-2.2, 2.2):
                for y in (-1.6, 1.6):
                    m.kotak(x - .06, x + .06, y - .06, y + .06, -2.5, 2.5, (.45, .45, .44), 0, M)
            m.kotak(-2.7, 2.7, -2.1, 2.1, 2.5, 2.66, (.70, .68, .62), 0, M, True)
            m.kotak(-2.4, 2.4, -1.8, 1.8, -2.5, .05, (.42, .38, .32), 0, M)
    MODEN.append(m.ob('laluan', 'tangga'))
    # pendaki bergerak perlahan
    rng = np.random.default_rng(41)
    k = rng.choice(3, 230, p=(.22, .40, .38))
    Q['pd'] = dict(k=k, s0=rng.uniform(0, 1, 230), v=rng.choice([-1, 1], 230) * rng.uniform(.35, .75, 230), y=rng.uniform(-.85, .85, 230))
    Q['pd']['g'] = Kumpulan('pendaki', orang_acuan(), 230, 'orang', warna_orang(230, rng, .42))
    MODEN.append(Q['pd']['g'].ob)


def set_pendaki(t):
    q = Q['pd']
    P, A = np.zeros((230, 3)), np.zeros(230)
    for n, a in enumerate(Q['pendaki']):
        i = np.where(q['k'] == n)[0]
        L = len(a) - 1
        s = np.mod(q['s0'][i] * L + q['v'][i] * t * 1.5, L)
        x = np.column_stack([np.interp(s, np.arange(L + 1), a[:, j]) for j in range(3)])
        d = np.column_stack([np.interp(np.minimum(s + 1, L), np.arange(L + 1), a[:, j]) - np.interp(np.maximum(s - 1, 0), np.arange(L + 1), a[:, j]) for j in range(2)])
        ar = np.arctan2(d[:, 1], d[:, 0])
        x[:, 0] += -np.sin(ar) * q['y'][i]
        x[:, 1] += np.cos(ar) * q['y'][i]
        x[:, 2] += .12
        P[i], A[i] = x, ar + np.where(q['v'][i] > 0, 0, math.pi)
    q['g'].letak(P, A)


def batu():
    """Bongkah bertaburan di cerun curam; lebih halus di sekitar puncak."""
    rng = np.random.default_rng(23)
    from scipy.spatial import cKDTree
    kd = cKDTree(np.vstack(Q['lal'])[:, :2])
    Z = Q['Z']
    gy, gx = np.gradient(nd.gaussian_filter(Z, 1.5), 2.5)
    c = np.hypot(gx, gy)
    n1 = nd.gaussian_filter(rng.normal(size=Z.shape), 9)
    w = np.clip((c - .30) / .35, 0, 1) * np.clip(n1 / n1.std() + .7, 0, 2)
    U, V = np.meshgrid(Q['u'], Q['v'])
    w *= np.clip(1.25 - np.hypot(U, V) / 900, .12, 1)
    dalam4 = (U > Q['u4'][0]) & (U < Q['u4'][-1]) & (V > Q['v4'][0]) & (V < Q['v4'][-1])
    for nama_, topeng, n, sub, s0, s1 in (('batujauh', w, 13500, 1, .55, 2.5), ('batupuncak', w * dalam4 + .30 * dalam4, 1500, 2, .30, 1.2), ('bongkahpuncak', w * dalam4 + .22 * dalam4, 190, 3, 1.2, 3.0)):
        i = rng.choice(Z.size, n, p=(topeng / topeng.sum()).ravel())
        x = Q['P'][0] + U.ravel()[i] + rng.uniform(-1.2, 1.2, n)
        y = Q['P'][1] + V.ravel()[i] + rng.uniform(-1.2, 1.2, n)
        s = s0 * (s1 / s0) ** (rng.uniform(0, 1, n) ** 2.2)
        ok = (kd.query(np.column_stack([x, y]))[0] > 1.9 + s) & (np.hypot(x - Q['gua'][0], y - Q['gua'][1]) > 8.5 + s)
        x, y, s = x[ok], y[ok], s[ok]
        z = tinggi(x, y)
        T = [bongkah((1, .82, .70), 300 + j, sub, .12) for j in range(7)]
        VV, FF, o = [], [], 0
        for j in range(len(x)):
            P, F = T[j % 7]
            a, b = rng.uniform(0, 6.28), rng.normal(0, .28)
            R = np.array(Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(b, 3, 'X'))
            VV.append(P @ R.T * s[j] * rng.uniform(.8, 1.2, 3) + (x[j], y[j], z[j] + s[j] * (.12 if s1 < 2.6 else -.18)))
            FF.append(F + o)
            o += len(P)
        F = np.vstack(FF)
        mesh(nama_, np.vstack(VV), F.ravel(), np.arange(len(F)) * 3, 'batugua' if sub > 1 else 'nur', licin=sub > 1)


def gua():
    """Gua Hira': celah antara bongkah granit yang bersandar. Panjang ±3.7 m, lebar ±1.6 m; pintu menghala timur laut,
    orang yang masuk menghadap Kaabah. Susunan tepat bongkah ialah tafsiran."""
    g, k = Q['gua'], Q['kel']
    B = np.array([[k[1], k[0], 0], [-k[0], k[1], 0], [0, 0, 1]])      # lajur: x' (kiri pemandang), y' (keluar pintu), z
    VV, FF, o = [], [], 0

    def letak(c, s, rot, benih, sub=5, kasar=.085):
        nonlocal o
        P, F = bongkah(s, benih, sub, kasar)
        R = np.array(Matrix.Rotation(math.radians(rot[2]), 3, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 3, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 3, 'X'))
        VV.append((P @ R.T + np.array(c)) @ B.T + g)
        FF.append(F + o)
        o += len(P)
    # dinding kiri dan bongkah di sebelahnya dipusing supaya cahaya bulan tidak menggesel permukaannya: lekuk gelap pada batu mudah disalah lihat sebagai wajah
    letak((2.02, -.55, .95), (1.02, 2.55, 1.75), (-4, -9, -8), 1)                  # dinding kiri, condong ke dalam
    letak((-1.98, -.75, .85), (1.05, 2.45, 1.65), (0, 11, -4), 2)                  # dinding kanan
    letak((.05, -.85, 2.78), (2.55, 2.75, .74), (7, -5, 6), 3)                     # papak bumbung
    letak((-.75, -3.05, .45), (.85, .70, 1.05), (0, 6, 10), 4)                     # batu belakang; celah di atasnya
    letak((.95, -3.25, .15), (.75, .65, .80), (0, 0, -20), 5)
    letak((3.75, .8, .55), (1.45, 1.5, 1.45), (-4, 6, -30), 6)                     # bongkah di sekeliling pintu
    letak((-3.75, .6, .75), (1.45, 1.75, 1.75), (-3, -8, -14), 7)
    letak((4.4, -2.6, 1.7), (1.9, 2.1, 1.9), (6, 0, 35), 8)
    letak((-4.6, -2.7, 1.35), (1.9, 2.3, 1.75), (0, 8, -30), 9)
    letak((1.6, -2.4, 3.75), (1.55, 1.65, .85), (-8, 9, 25), 10)
    letak((-2.35, -1.9, 3.35), (1.25, 1.55, .80), (6, -12, -16), 11)
    letak((3.05, 3.4, -.05), (.95, 1.05, .72), (0, 0, 50), 12, 4)
    letak((-2.95, 3.35, .0), (.85, 1.15, .80), (5, 0, -34), 13, 4)
    letak((-5.7, 1.4, .5), (1.6, 1.6, 1.5), (0, 0, 28), 15, 4)
    letak((.2, -5.6, -.9), (2.4, 1.6, 1.5), (0, 0, 12), 16, 4)
    r = np.random.default_rng(77)
    for i in range(64):                                      # timbunan bongkah semula jadi di sekeliling; laluan pintu dan celah belakang dibiarkan terbuka
        a, d, s = r.uniform(0, 6.28), r.uniform(5.6, 15.5), .75 * 3.4 ** (r.uniform() ** 1.7)
        x, y = d * math.cos(a), -1.2 + d * math.sin(a)
        if (y > 0 and abs(x) < 2.4 + s + .10 * y) or (y < -3 and abs(x - .2) < 1.7 + s):
            continue
        w = B @ np.array([x, y, 0]) + g
        h = float(tinggi(w[0], w[1])[0]) - g[2]
        letak((x, y, h + s * .22), (s * r.uniform(.85, 1.25), s * r.uniform(.8, 1.2), s * r.uniform(.6, .95)), (r.uniform(-16, 16), r.uniform(-16, 16), r.uniform(0, 360)), 100 + i, 4 if s > 1 else 3)
    r = np.random.default_rng(4)
    for i in range(230):                                     # serpihan kecil di lantai dan kaki dinding
        a, d = r.uniform(0, 6.28), r.uniform(1.2, 15) ** 1.0
        x, y = d * math.cos(a), 1.5 + d * math.sin(a)
        s = .05 * 6 ** (r.uniform() ** 1.6)
        if (abs(x) < .95 and -3 < y < 7 and s > .09) or (abs(x) < 1.6 and -4 < y < 0):
            continue
        w = B @ np.array([x, y, 0]) + g
        letak((x, y, float(tinggi(w[0], w[1])[0]) - g[2] + s * .1), (s, s * .85, s * .65), (r.uniform(-20, 20), 0, r.uniform(0, 360)), 40 + i, 2)
    F = np.vstack(FF)
    mesh('guahira', np.vstack(VV), F.ravel(), np.arange(len(F)) * 3, 'batugua', licin=True)


def garis():
    """Garis kedudukan Kaabah - Jabal Nur dan tiang cahaya penanda; reben sentiasa menghadap kamera dengan lebar piksel tetap."""
    A, B = np.array([-1.8, 1.9, 60.0]), Q['puncak'] + np.array([0, 0, 24.0])
    t = np.linspace(0, 1, 161)
    C = A[None] + (B - A)[None] * t[:, None]
    C[:, 2] += 4 * 130 * t * (1 - t)
    Q['garis'] = C
    tg = lambda c, h: np.column_stack([np.full(13, c[0]), np.full(13, c[1]), c[2] + h * np.linspace(0, 1, 13)])
    Q['reben'] = {}
    for nm, L, b, w in (('garis', C, 'garis', 12.0), ('tiang_kaabah', tg((-1.8, 1.9, 13.2), 620), 'sinar', 11.0), ('tiang_nur', tg(Q['puncak'], 520), 'sinar', 11.0), ('tiang_gua', tg(Q['gua'] + (0, 0, 4.4), 95), 'sinar2', 8.0)):
        n = len(L)
        u = np.linspace(0, 1, n)
        i = np.arange(n - 1)
        F = np.column_stack([i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1])
        uv = np.stack([np.column_stack([np.tile([-1.0, 1.0], n), np.repeat(u, 2)])[F.ravel()]])[0]
        ob = mesh(nm, np.repeat(L, 2, 0), F.ravel(), np.arange(n - 1) * 4, b, uv=uv)
        ob.visible_shadow = False
        ob.visible_diffuse = False
        Q['reben'][nm] = (ob, L, np.gradient(L, axis=0), w)


def set_reben(kamera, piksel, ada):
    for nm, (ob, L, T, w) in Q['reben'].items():
        ob.hide_render = nm not in ada
        if nm in ada:
            V = np.asarray(kamera)[None] - L
            s = np.cross(T, V)
            s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-6)
            r = np.maximum(np.linalg.norm(V, axis=1, keepdims=True) * piksel * w, .05)
            ob.data.vertices.foreach_set('co', np.stack([L - s * r, L + s * r], 1).astype(np.float32).ravel())
            ob.data.update()
