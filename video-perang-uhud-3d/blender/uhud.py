"""Set Uhud: gunung dan medan sebenar, Bukit Pemanah, wadi Qanat, perkhemahan Quraisy (3 Hijrah), serta Makam Syuhada, Masjid Sayyid al-Syuhada dan bandar (hari ini).
Tiada manusia dimodelkan. Penanda tentera dilukis kemudian oleh gabung.py. Koordinat meter, asalan puncak Bukit Pemanah."""
import json
import math
import os
import numpy as np
import shapely
from asas import MB, grid, mesh
from badar import Aras, acuan, akasia, bongkah_batu, dari_acuan, elipsoid, gabung_tepi, gelung, jadi, kereta, khemah, kuda, lic, muat, paip, pokok_bandar, salin, sebar, semak, unta

OSM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'tempat.json'), encoding='utf-8'))
BUKIT, MAKAM, HAMZAH, MASJID = (shapely.Polygon(OSM[k]) for k in ('bukit', 'makam', 'hamzah', 'masjid'))
WADI = shapely.LineString(OSM['wadi'])
KHEMAH = (-930.0, -400.0)                                     # pusat perkhemahan Quraisy (ilustrasi): barat daya, di tepi wadi


class ArasTak:
    """Pensampel ketinggian pada grid tidak sekata, disambung kepada grid 10 m di luarnya."""

    def __init__(s, z, x, y, luar):
        s.z, s.x, s.y, s.luar = z, x, y, luar

    def __call__(s, px, py):
        px, py = np.asarray(px, float), np.asarray(py, float)
        i, j = np.clip(np.searchsorted(s.x, px) - 1, 0, len(s.x) - 2), np.clip(np.searchsorted(s.y, py) - 1, 0, len(s.y) - 2)
        a, b = np.clip((px - s.x[i]) / (s.x[i + 1] - s.x[i]), 0, 1), np.clip((py - s.y[j]) / (s.y[j + 1] - s.y[j]), 0, 1)
        z = (s.z[j, i] * (1 - a) + s.z[j, i + 1] * a) * (1 - b) + (s.z[j + 1, i] * (1 - a) + s.z[j + 1, i + 1] * a) * b
        return np.where((px > s.x[0]) & (px < s.x[-1]) & (py > s.y[0]) & (py < s.y[-1]), z, s.luar(px, py))


def tanah(zaman):
    f = muat('tanah')
    Z, d = f[zaman].astype(np.float64), 10.0
    ax = -8000 + d * (np.arange(Z.shape[0]) + .5)
    aras = Aras(Z, ax[0], ax[0], d)
    j = muat('jauh')
    f_, zj = j['f'], j['z'].astype(np.float64)
    k = np.abs(f_) <= 34000
    f_, zj = f_[k], zj[np.ix_(k, k)]
    X, Y = np.meshgrid(f_, f_)
    R = np.maximum(np.abs(X), np.abs(Y))
    dl = R < 7900
    zj[dl] = aras(X[dl], Y[dl]) - 14 * lic(7900, 7600, R[dl])
    grid('jauh', f_, f_, zj, 'bumi', (R[:-1, :-1] < 7600) & (R[1:, 1:] < 7600) & (R[:-1, 1:] < 7600) & (R[1:, :-1] < 7600))
    Z2 = (Z[::2, ::2] + Z[1::2, ::2] + Z[::2, 1::2] + Z[1::2, 1::2]) / 4
    a2 = ax[::2] + 5
    A, B = np.meshgrid(a2, a2)
    Z2 = Z2 - 6 * lic(1.0, .985, np.maximum(np.abs(A) / 4000, np.abs(B) / 4600))
    grid('sederhana', a2, a2, Z2, 'bumi', np.maximum(np.abs(A[:-1, :-1] + 10) / 4000, np.abs(B[:-1, :-1] + 10) / 4600) < .975)
    ix, iy = np.abs(ax) < 4010, np.abs(ax) < 4610
    x, y, z = ax[ix], ax[iy], Z[np.ix_(iy, ix)]
    cx, cy = np.meshgrid(x[:-1] + 5, y[:-1] + 5)
    t = muat('tampal')
    gx, gy = t['x'], t['y']
    grid('dekat', x, y, z, 'bumi', (cx > gx[0] + 12) & (cx < gx[-1] - 12) & (cy > gy[0] + 12) & (cy < gy[-1] - 12))
    gz = gabung_tepi(gx, gy, t[zaman].astype(np.float64), aras, 110)
    atas = ArasTak(gz, gx, gy, aras)
    h = muat('bukit')                                         # Bukit Pemanah 0.35 m, dengan lubang di bawahnya
    hx, hy = h['x'], h['y']
    cx, cy = np.meshgrid((gx[1:] + gx[:-1]) / 2, (gy[1:] + gy[:-1]) / 2)
    grid('tampal', gx, gy, gz, 'tampal', (cx > hx[0] + 3) & (cx < hx[-1] - 3) & (cy > hy[0] + 3) & (cy < hy[-1] - 3))
    hz = gabung_tepi(hx, hy, h[zaman].astype(np.float64), atas, 8)
    A, B = np.meshgrid(hx, hy)
    tp = np.minimum(np.minimum(A - hx[0], hx[-1] - A), np.minimum(B - hy[0], hy[-1] - B))
    grid('bukit', hx, hy, hz - .25 * lic(3.2, .2, tp), 'bukit')      # tepinya menyelam di bawah tampalan supaya tiada garis jahitan
    atas = ArasTak(hz, hx, hy, atas)
    return dict(aras=aras, atas=atas, gunung=Aras(f['gunung'].astype(np.float64), ax[0], ax[0], d), tani=Aras(f['tani'].astype(np.float64), ax[0], ax[0], d))


def batu(T, zaman, q):
    """Batu di Bukit Pemanah, di kaki dan lurah Uhud, dan kerikil di wadi."""
    ar, gn = T['atas'], T['gunung']
    A = [dict(bongkah_batu(q), mat=['batuuhud']) for _ in range(7)]
    lamaq = zaman == 'lama'
    P = []
    # bukit: padat di cerun, jarang di puncak
    n = 5200 if lamaq else 1300
    x, y = q.uniform(-75, 100, n), q.uniform(-125, 85, n)
    j = shapely.distance(BUKIT, shapely.points(x, y))
    dl = shapely.contains_xy(BUKIT, x, y)
    w = q.random(n) < np.where(dl, .42, np.clip(1 - j / (34 if lamaq else 9), 0, 1) ** 2 * .75)
    P.append((x[w], y[w], np.clip(.46 * q.lognormal(0, .60, w.sum()), .15, 2.3) * np.where(dl[w], .8, 1.1)))
    # kaki gunung: batu runtuhan berkelompok
    n = 90000
    x, y = q.uniform(-1450, 1650, n), q.uniform(-700, 2900, n)
    g = gn(x, y)
    kel = np.sin(x * .023 + 1.7 * np.sin(y * .017)) + np.sin(y * .029 + 1.3 * np.sin(x * .019))
    kaki = np.exp(-((g - .35) / .28) ** 2) * (g > .02)
    w = q.random(n) < (.10 * (g > .6) + .42 * kaki) * (.35 + .65 * (kel > .4)) * np.where(np.hypot(x, y - 500) < 1300, 1, .45)
    if not lamaq:
        w &= g > .5
    P.append((x[w], y[w], .50 * q.lognormal(0, .68, w.sum())))
    if lamaq:                                                 # medan: kerikil jarang; wadi: batu sungai
        n = 5200
        x, y = q.uniform(-1050, 600, n), q.uniform(-420, 520, n)
        P.append((x, y, np.clip(.10 * q.lognormal(0, .7, n), .05, .55)))
        s = q.uniform(500, 3000, 4200)
        p = shapely.get_coordinates(shapely.line_interpolate_point(WADI, s)) + q.normal(0, 13, (4200, 2))
        P.append((*p.T, np.clip(.13 * q.lognormal(0, .7, 4200), .05, .8)))
    x, y, k = (np.concatenate(a) for a in zip(*P))
    k = np.clip(k, .05, 3.0)
    V = np.column_stack([x, y, ar(x, y) - .24 * k])
    for i, a in enumerate(A):
        w = np.arange(len(x)) % len(A) == i
        sebar(f'batu{i}', a, V[w], k[w], q.uniform(0, 6.28, w.sum()))
    print('>> batu', len(x), flush=True)


def lama(T):
    q = np.random.default_rng(3)
    f, ar = muat('nabawi'), T['atas']
    batu(T, 'lama', q)
    # ---- perkhemahan Quraisy di barat daya, unta dan kuda
    KH = [jadi(khemah(q), 'khemah'), jadi(khemah(q), 'khemah2'), jadi(khemah(q), 'khemah'), jadi(khemah(q), 'khemah2')]
    jw = lambda p: shapely.distance(WADI, shapely.points(*p))
    R = []
    while len(R) < 150:
        p = (q.normal(KHEMAH[0], 135), q.normal(KHEMAH[1], 58))
        if jw(p) > 52 and all(math.hypot(p[0] - r[0], p[1] - r[1]) > 13.5 for r in R):
            R.append(p)
    R = np.array(R)
    for i in range(4):
        w = np.arange(len(R)) % 4 == i
        sebar(f'khemah{i}', KH[i], np.column_stack([R[w], ar(*R[w].T) - .05]), np.ones(w.sum()), q.normal(.9, .35, w.sum()) + math.pi * (q.random(w.sum()) < .4))
    U = []
    for cx, cy, sx, sy, n in ((KHEMAH[0] - 40, KHEMAH[1] - 95, 170, 34, 260), (KHEMAH[0] + 190, KHEMAH[1] - 60, 60, 40, 90), (KHEMAH[0] - 250, KHEMAH[1] + 70, 60, 60, 90)):
        U.append(np.column_stack([q.normal(cx, sx, n), q.normal(cy, sy, n)]))
    U = np.vstack(U)
    ok = [np.hypot(*(R - u).T).min() > 7 and jw(u) > 30 and (i == 0 or np.hypot(*(U[:i] - u).T).min() > 3.8) for i, u in enumerate(U)]
    U = U[ok]
    sebar('unta', unta(), np.column_stack([U, ar(*U.T) - .03]), q.uniform(.92, 1.08, len(U)), q.uniform(0, 6.28, len(U)))
    H = np.column_stack([np.linspace(KHEMAH[0] + 60, KHEMAH[0] + 250, 26), KHEMAH[1] + 74 + q.normal(0, 3.2, 26)])
    sebar('kuda', kuda(), np.column_stack([H, ar(*H.T)]), np.ones(len(H)), q.normal(1.2, .5, len(H)))
    # ---- kebun tamar di tepi wadi (di luar medan)
    KM = [dari_acuan(f'kurmaA{i}', acuan(f, f'kurma{i}')) for i in range(4)]
    for m in KM:
        m.hide_render = True
        m.location = (0, 0, -9000)
    x, y = np.meshgrid(np.arange(-3000, 2800, 9.0), np.arange(-1500, 2400, 9.0))
    x, y = x.ravel() + q.normal(0, 1.8, x.size), y.ravel() + q.normal(0, 1.8, y.size)
    w = (q.random(x.size) < .62 * T['tani'](x, y)) & (T['gunung'](x, y) < .1) & (shapely.distance(WADI, shapely.points(x, y)) > 38)
    x, y = x[w], y[w]
    dk = np.hypot(x + 700, y + 100) < 1250
    s, h = q.uniform(.78, 1.15, len(x)), q.uniform(0, 6.28, len(x))
    p = np.column_stack([x, y, ar(x, y) - .1])
    salin('kurma', KM, p[dk], s[dk], h[dk], q.integers(0, 4, dk.sum()))
    b = MB()                                                  # kurma ringkas untuk jarak jauh
    paip(b, [(0, 0, 0), (.1, .05, 6.6)], [.24, .17], 5, 0)
    for i in range(13):
        a, t = i * 2.399, .25 + .55 * (i % 3) / 2
        c, r = np.array([math.cos(a), math.sin(a)]), 3.1
        n = np.array([-c[1], c[0]]) * .42
        q0, q1, q2 = (0, 0, 6.6), (*(c * r * .55), 6.9 + 1.5 * (1 - t)), (*(c * r), 6.6 + 1.1 * (1 - t) - 2.2 * t)
        b.f([(q0[0] - n[0] * .3, q0[1] - n[1] * .3, q0[2]), (q0[0] + n[0] * .3, q0[1] + n[1] * .3, q0[2]), (q1[0] + n[0], q1[1] + n[1], q1[2]), (q1[0] - n[0], q1[1] - n[1], q1[2])], mi=1)
        b.f([(q1[0] - n[0], q1[1] - n[1], q1[2]), (q1[0] + n[0], q1[1] + n[1], q1[2]), (q2[0], q2[1], q2[2])], mi=1)
    sebar('kurmaJ', jadi(b, ['batang', 'kurma']), p[~dk], s[~dk], h[~dk])
    # ---- akasia dan semak kering
    AK = [akasia(q) for _ in range(5)]
    n = 900
    x, y = q.uniform(-1450, 1500, n), q.uniform(-740, 900, n)
    d = shapely.distance(WADI, shapely.points(x, y))
    w = (T['gunung'](x, y) < .12) & (d > 26) & (q.random(n) < np.where(d < 110, .85, .20)) & (np.hypot((x + 260) / 1.5, y - 60) > 205) & (np.hypot(x - 10, y + 15) > 95) & (np.hypot(x - KHEMAH[0], y - KHEMAH[1]) > 230)
    x, y = x[w], y[w]
    for i, a in enumerate(AK):
        w = np.arange(len(x)) % 5 == i
        sebar(f'akasia{i}', a, np.column_stack([x[w], y[w], ar(x[w], y[w]) - .1]), q.uniform(.55, 1.12, w.sum()), q.uniform(0, 6.28, w.sum()))
    n = 15000
    x, y = q.uniform(-1450, 1500, n), q.uniform(-740, 1500, n)
    d, g = shapely.distance(WADI, shapely.points(x, y)), T['gunung'](x, y)
    kel = np.sin(x * .031 + 1.2 * np.sin(y * .021)) + np.sin(y * .037 + .9 * np.sin(x * .027))
    w = q.random(n) < np.where(d < 90, .75, np.where(g > .3, .20, .16 + .30 * (kel > .7))) * np.where(np.hypot((x + 260) / 1.5, y - 60) < 205, .35, 1)
    x, y = x[w], y[w]
    semak(f, 'semakU', np.column_stack([x, y, ar(x, y) - .05]), q, (.45, 1.35))
    # ---- akasia ringkas jauh di dataran
    AR, KC = T['aras'], []
    for _ in range(5):
        b = MB()
        h = q.uniform(2.6, 4.6)
        paip(b, [(0, 0, 0), (.1, .1, h * .8)], [.16, .06], 4, 0)
        for i in range(7):
            a, r = q.uniform(0, 6.28), h * .55 * q.uniform() ** .6
            elipsoid(b, (r * math.cos(a), r * math.sin(a), h * q.uniform(.80, .98)), (h * q.uniform(.16, .30), h * q.uniform(.16, .30), h * q.uniform(.05, .09)), 6, 3, 1)
        KC.append(jadi(b, ['batang', 'daun']))
    n = 15000
    x, y = q.uniform(-4200, 4200, n), q.uniform(-5600, 4200, n)
    kel = np.sin(x * .0047 + 1.3 * np.sin(y * .003)) + np.sin(y * .0056 + 1.1 * np.sin(x * .0037))
    w = (T['gunung'](x, y) < .1) & (q.random(n) < .22 + .34 * (kel > .5)) & ~((x > -1460) & (x < 1520) & (y > -740) & (y < 1200)) & (shapely.distance(WADI, shapely.points(x, y)) > 26)
    x, y = x[w], y[w]
    for i, a in enumerate(KC):
        w = np.arange(len(x)) % 5 == i
        sebar(f'akasiaJ{i}', a, np.column_stack([x[w], y[w], AR(x[w], y[w]) - .2]), q.uniform(.6, 1.35, w.sum()), q.uniform(0, 6.28, w.sum()))
    print('>> khemah', len(R), 'unta', len(U), 'kurma', len(p), 'dekat', int(dk.sum()), flush=True)


# ------------------------------------------------------------------ hari ini
def masjid_syuhada(T):
    """Masjid Sayyid al-Syuhada (2017): tapak sebenar (OpenStreetMap), satu kubah dan dua menara; ketinggian, tingkap dan perincian dipermudah."""
    ar = T['atas']
    P = MASJID if MASJID.exterior.is_ccw else shapely.Polygon(list(MASJID.exterior.coords)[::-1])
    c = np.array(P.exterior.coords)[:-1]
    z = float(ar(*c.T).mean())
    H, b, n = 12.5, MB(), len(c)
    lengkung = lambda w, h0, h1: [(-w, h0), (w, h0), (w, h1)] + [(w * math.cos(a), h1 + w * 1.25 * math.sin(a)) for a in np.linspace(0, math.pi, 11)[1:-1]] + [(-w, h1)]
    for i in range(n):
        p, r = c[i], c[(i + 1) % n]
        L = np.hypot(*(r - p))
        t = (r - p) / L
        nn = np.array([t[1], -t[0]])
        b.f([(*p, z - 2), (*r, z - 2), (*r, z + H + 1.2), (*p, z + H + 1.2)])
        b.f([(*(r - nn * .5), z + H + 1.2), (*(p - nn * .5), z + H + 1.2), (*p, z + H + 1.2), (*r, z + H + 1.2)])
        b.f([(*(p - nn * .5), z + H), (*(r - nn * .5), z + H), (*(r - nn * .5), z + H + 1.2), (*(p - nn * .5), z + H + 1.2)][::-1])
        m = int(L / 7.4)
        for j in range(m):
            o = p + t * L * (j + .5) / m
            b.f([(*(o + nn * .04 + t * x), z + y) for x, y in lengkung(2.35, .2, 7.3)], mi=2)
            b.f([(*(o + nn * .09 + t * x), z + y) for x, y in lengkung(1.75, .9, 7.1)], mi=1)
            for x in (-.62, .62):                             # kisi menegak
                b.f([(*(o + nn * .13 + t * (x - .07)), z + .9), (*(o + nn * .13 + t * (x + .07)), z + .9), (*(o + nn * .13 + t * (x + .07)), z + 8.6), (*(o + nn * .13 + t * (x - .07)), z + 8.6)], mi=2)
        for j in range(m + 1):                                # tiang rata
            o = p + t * L * j / m
            a = [(*(o + t * (-.45)), 0), (*(o + t * .45), 0), (*(o + t * .45 + nn * .32), 0), (*(o + t * (-.45) + nn * .32), 0)]
            for u, v in ((0, 3), (3, 2), (2, 1)):
                b.f([(a[u][0], a[u][1], z), (a[v][0], a[v][1], z), (a[v][0], a[v][1], z + H + .2), (a[u][0], a[u][1], z + H + .2)][::-1], mi=0)
        for hh in (10.3, H + .45):
            b.f([(*(p + nn * .36), z + hh), (*(r + nn * .36), z + hh), (*(r + nn * .36), z + hh + .42), (*(p + nn * .36), z + hh + .42)], mi=2)
    b.f([(*q, z + H) for q in c], mi=3)
    C = np.array(P.centroid.coords[0])
    b.putar([(9.6, z + H), (9.6, z + H + 3.4), (10.1, z + H + 3.4), (10.1, z + H + 4.0), (9.2, z + H + 4.0)], 32, *C, mi=0)
    b.putar([(9.2 * math.cos(a), z + H + 4.0 + 9.4 * math.sin(a)) for a in np.linspace(0, math.pi / 2 - .02, 15)] + [(.0, z + H + 13.5)], 44, *C, mi=4)
    b.putar([(.14, z + H + 13.2), (.14, z + H + 15.0), (.48, z + H + 15.6), (.14, z + H + 16.2), (.08, z + H + 18.0), (0, z + H + 18.1)], 8, *C, mi=5)
    for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1)):          # lampu langit rendah di bumbung
        s = C + np.array([u * 22, v * 27])
        b.kotak(s[0] - 5, s[0] + 5, s[1] - 5, s[1] + 5, z + H, z + H + 1.7, mi=0)
    k = np.argsort(c[:, 0])[:2]                               # dua menara di muka barat (menghadap Makam Syuhada)
    for sudut in c[k]:
        d = C - sudut
        s = sudut + np.sign(d) * 4.2
        h = z + H
        b.kotak(s[0] - 3.0, s[0] + 3.0, s[1] - 3.0, s[1] + 3.0, z, h + 12, mi=0)
        pr = [(2.6, h + 12), (2.4, h + 27), (3.7, h + 28.8), (3.7, h + 30.4), (3.5, h + 30.4), (3.5, h + 29.1), (1.9, h + 29.1), (1.8, h + 38), (2.7, h + 39.4), (2.7, h + 40.6), (1.45, h + 40.6), (1.45, h + 44.2), (1.75, h + 44.2), (1.6, h + 46.0), (.85, h + 48.2), (.15, h + 49.8)]
        b.putar(pr, 18, *s, mi=0)
        b.putar([(.09, h + 49.4), (.09, h + 51.2), (.32, h + 51.7), (.08, h + 52.2), (.05, h + 54.0), (0, h + 54.1)], 8, *s, mi=5)
    return mesh('masjid_syuhada', b.v, b.l, b.s, ['lepa', 'gelapkaca', 'putih', 'bumbungmasjid', 'kubahputih', 'emasmas'], b.mi)


def makam(T, q):
    """Makam Syuhada Uhud: tembok sekeliling dan kawasan kecil bertanda di dalamnya (OpenStreetMap). Tiada nama pada mana-mana batu."""
    ar = T['atas']
    c = np.array(MAKAM.exterior.coords)[:-1]
    gelung('tembokM', c, .45, -1.0, 1.15, ar, 'pagar')
    b = MB()                                                  # jeriji di atas tembok rendah
    for i in range(len(c)):
        p, r = c[i], c[(i + 1) % len(c)]
        L = np.hypot(*(r - p)); t = (r - p) / L
        a = math.atan2(t[1], t[0])
        for s in np.arange(.4, L, .42):
            o = p + t * s
            z = float(ar(*o))
            b.kotak(o[0] - .035, o[0] + .035, o[1] - .035, o[1] + .035, z + 1.1, z + 2.55)
        for h in (1.35, 2.45):
            m = max(1, int(L / 6))
            for j in range(m):
                u, v = p + t * L * j / m, p + t * L * (j + 1) / m
                zu, zv = float(ar(*u)) + h, float(ar(*v)) + h
                nn = np.array([-t[1], t[0]]) * .04
                for k in (1, -1):
                    b.f([(*(u + nn * k), zu), (*(v + nn * k), zv), (*(v + nn * k), zv + .09), (*(u + nn * k), zu + .09)][::k])
                b.f([(*(u - nn), zu + .09), (*(v - nn), zv + .09), (*(v + nn), zv + .09), (*(u + nn), zu + .09)])
    b.ob('jeriji', 'jeriji')
    gelung('dalamM', np.array(HAMZAH.exterior.coords)[:-1], .35, -.6, .42, ar, 'pagar')
    BT = [dict(bongkah_batu(q), mat=['kerikil']) for _ in range(4)]      # batu kecil penanda kawasan kubur, tanpa nama
    x, y = np.meshgrid(np.arange(-62, -16, 4.2), np.arange(124, 214, 5.2))
    x, y = x.ravel() + q.normal(0, .8, x.size), y.ravel() + q.normal(0, .8, y.size)
    w = shapely.contains_xy(MAKAM.buffer(-4), x, y) & ~shapely.contains_xy(HAMZAH.buffer(1.5), x, y) & (q.random(x.size) < .42)
    x, y = x[w], y[w]
    for i, a in enumerate(BT):
        w = np.arange(len(x)) % 4 == i
        sebar(f'tanda{i}', a, np.column_stack([x[w], y[w], ar(x[w], y[w]) + .05]), q.uniform(.12, .24, w.sum()), q.uniform(0, 6.28, w.sum()))


def kini(T):
    q = np.random.default_rng(9)
    f = muat('nabawi')
    batu(T, 'kini', q)
    b = muat('bandar')
    mesh('bandar', b['v'], b['l'], b['s'], ['dinding', 'bumbung', 'alat'], b['m'], b['uv'], dict(warna=b['warna'], jenis=b['jenis']))
    j = muat('jalan')
    mesh('jalan', j['v'], j['l'], np.arange(len(j['l']) // 4) * 4, 'jalan', None, j['uv'], dict(kelas=j['kelas']), licin=True)
    p = muat('pokok')
    PB = [pokok_bandar(q) for _ in range(6)]
    P, sk = p['p'].copy(), p['s'] * 1.55
    P[:, 2] -= .1
    for i, a in enumerate(PB):
        w = np.arange(len(P)) % 6 == i
        sebar(f'pokok{i}', a, P[w], sk[w], q.uniform(0, 6.28, w.sum()))
    KM = [dari_acuan(f'kurmaB{i}', acuan(f, f'kurma{i}')) for i in range(4)]
    for m in KM:
        m.hide_render = True
        m.location = (0, 0, -9000)
    K = p['kurma']
    dk = np.hypot(K[:, 0], K[:, 1]) < 1150
    a = q.uniform(0, 6.28, len(K))
    salin('kurmaK', KM, K[dk, :3] - (0, 0, .15), K[dk, 3], a[dk], q.integers(0, 4, dk.sum()))
    b = MB()                                                  # rumpun kurma ringkas untuk kebun yang jauh
    paip(b, [(0, 0, 0), (0, 0, 5.6)], [.25, .2], 4, 0)
    for i in range(6):
        t = i * 1.05
        elipsoid(b, (1.35 * math.cos(t), 1.35 * math.sin(t), 6.1), (1.5, 1.0, .75), 5, 3, 1)
    sebar('kurmaS', jadi(b, ['batang', 'kurma']), K[~dk, :3], K[~dk, 3], a[~dk])
    makam(T, q)
    masjid_syuhada(T)
    kereta(T, q)
    print('>> pokok', len(P), 'kurma', len(K), 'dekat', int(dk.sum()), flush=True)
