"""Masjid Quba hari ini: dibina semula 1984-1986 zaman Raja Fahd (arkitek Abdel-Wahed El-Wakil).

Pelan 53 x 95 m, kedudukan kubah dan menara daripada peta; ketinggian dan butiran muka daripada pandangan sisi serta gambar rujukan.
6 kubah besar, 56 kubah kecil, 4 menara, halaman 29 x 34.8 m dan bumbung kanvas boleh tarik (1987)."""
from asas import *
from lama import tirus, cincin_tirus

X, YS, YU = 26.54, -47.41, 47.41                         # muka luar dinding; YS = arah kiblat
ZB, ZA, ZD = 7.3, 11.0, 10.6                             # atas basalt, atas dinding, aras bumbung
HX, H0, H1 = 14.5, -13.4, 21.4                           # halaman
P = 5.8
ZT, ZL = 4.75, 5.45                                      # kepala tiang batu, garis lonjak gerbang
BESAR = [(0.0, -36.2), (-14.3, -36.2), (14.3, -36.2), (0.0, -21.9), (-14.3, -21.9), (14.3, -21.9)]
MENARA = [(23.2, 41.6), (-23.2, 41.6), (23.2, -44.4), (-23.2, -44.4)]   # menara terdekat kamera disiapkan akhir sekali
KECIL = [(s * x, y) for s in (-1, 1) for x in (17.4, 23.2) for y in (-10.4, -4.5, 1.25, 7.0, 12.75, 18.5)]
KECIL += [(P * i, y) for y in (24.3, 30.05) for i in range(-4, 5)] + [(s * x, 35.8) for s in (-1, 1) for x in (5.8, 11.6, 17.4)]
KECIL += [(s * 23.2, y) for s in (-1, 1) for y in (-39.3, -33.3, -25.0, -18.9)]
KANVAS, TAHAP = [], []


def lampuh(me, fn):
    """Suluhan hijau pucat pada waktu malam."""
    me.attributes.new('lampuh', 'FLOAT', 'POINT').data.foreach_set('value', [float(fn(*v.co)) for v in me.vertices])
    return me


L_DIND = lambda x, y, z: .50 * math.exp(-max(0, z) / 4.0) + .34 * math.exp(-abs(z - 8.2) / 2.2) + .07
L_DALAM = lambda x, y, z: .52 * math.exp(-abs(z - 5.0) / 3.5) + .16


# ------------------------------------------------------------------ garis pelan
def garis():
    def jalur(ax, ay, bx, by, t0, d):
        L = math.dist((ax, ay), (bx, by))
        put(MB().box(0, L, -.17, .17, 0, .10).mesh(nm('kapur'), [M['kapur']]), FR(ax, ay, math.degrees(math.atan2(by - ay, bx - ax)), .05), t0=t0, d=d, mode='growl', t1=35.7, d1=.4)
    q = [(-X, YS), (X, YS), (X, YU), (-X, YU), (-X, YS)]
    t = 33.30
    for a, b in zip(q, q[1:]):
        d = .80 * math.dist(a, b) / 296
        jalur(*a, *b, t, d + .05)
        t += d
    q = [(-HX, H0), (HX, H0), (HX, H1), (-HX, H1), (-HX, H0)]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        jalur(*a, *b, 33.75 + .1 * i, .3)
    for i, (x, y) in enumerate(BESAR):
        b = MB().lathe([(5.95, 0), (5.95, .10), (5.65, .10), (5.65, 0), (5.95, 0)], 48, smooth=False, cap=False)
        put(b.mesh(nm('kapur'), [M['kapur']]), T((x, y, .05)), t0=33.95 + .07 * i, d=.35, mode='pop', t1=35.7, d1=.4)


# ------------------------------------------------------------------ dinding luar
def gerigi86(L, step=1.16):
    """Gerigi putih berantai: kepala bulat, dua cuping dan lubang bulat."""
    b = MB()
    n = max(1, round(L / step))
    w = L / n
    c = lambda x, z, r: Point(x, z).buffer(r, 6)
    u = unary_union([c(0, 1.13, .22), rect(-.13, .13, .2, 1.1), c(-.25, .66, .235), c(.25, .66, .235), rect(-.22, .22, .5, .82), rect(-w / 2, w / 2, 0, .26), rect(-.30, .30, .2, .46)])
    u = u.difference(c(0, .60, .125)).simplify(.012)
    for i in range(n):
        b.merge(MB().prism(u, 0, .30), T((w * (i + .5), 0, 0)))
    return b.mesh(nm('gerigi'), [M['putih']], lampu=lambda x, y, z: .32)


def sisi(ox, oy, dg, L, t, portal=(), buka=(), tingkap=()):
    """Satu sisi dinding luar. portal = [(u, r, zs, rise)], buka = [(u, w, z0, z1)] tingkap berjeriji, tingkap = [u, ...]."""
    F = FR(ox, oy, dg)
    A_ = rect(0, L, 0, ZB)
    B_ = rect(0, L, ZB, ZA - .28)                        # selebihnya diliputi kornis
    for u, r, zs, rs in portal:
        g = tirus(u, r + .42, -1, zs, rs * (r + .42) / r)
        A_, B_ = A_.difference(g), B_.difference(g)
    for u, w, z0, z1 in buka:
        A_ = A_.difference(rect(u - w / 2, u + w / 2, z0, z1))
    for u in tingkap:
        B_ = B_.difference(tirus(u, .52, ZB + .65, ZB + 1.55, .75))
    for i, (p, k) in enumerate(courses(A_, ZB / 5, 2.9, 0, seed=int(ox))):
        x0, z0, x1, z1 = p.bounds
        j = (rnd(ox, i, 5) - .5) * .02
        put(serong(MB().prism(p, j, .72, .035), 0, L).mesh(nm('basalt'), [M['basalt']], lampu=L_DIND), F, F @ Vector(((x0 + x1) / 2, .4, z0)),
            t + z0 / ZB * 1.75 + .55 * (x0 + x1) / 2 / L + .12 * rnd(i, ox), .42, 'drop', 3.2)
    m = round(L / P)
    for i in range(m):
        a, c = L * i / m, L * (i + 1) / m
        b = MB()
        for p in polys(B_.intersection(rect(a, c, ZB, ZA))):
            b.prism(p, .08, .9)
        b.box(a, c, -.06, .30, ZB - .02, ZB + .16).box(a, c, -.02, .93, ZA - .30, ZA - .18).box(a, c, -.10, .97, ZA - .18, ZA)
        serong(b, 0, L)
        for u in tingkap:
            if a <= u < c:
                cincin_tirus(b, u, .52, ZB + .65, ZB + 1.55, .75, .15, .0, .2, 0)
                b.box(u - .6, u + .6, .50, .54, ZB + .6, ZB + 2.4, 1)
                for k in range(-1, 2):
                    b.box(u + k * .26 - .02, u + k * .26 + .02, .34, .38, ZB + .65, ZB + 2.25, 2)
                for k in range(5):
                    b.box(u - .52, u + .52, .34, .38, ZB + .80 + k * .32, ZB + .84 + k * .32, 2)
        put(b.mesh(nm('panel'), [M['putih'], M['tingkap'], M['kon']], lampu=L_DIND), F, F @ Vector(((a + c) / 2, .4, ZB)), t + 2.15 + .6 * (a + c) / 2 / L, .45, 'drop', 4)
        put(MB().box(max(a, 1.0), min(c, L - 1.0), .72, .95, 0, ZD - .05).mesh(nm('lapisdalam'), [M['putih']], lampu=L_DALAM) if not any(a - 2 < u < c + 2 for u, *_ in portal) else MB().box(a, a + .1, .74, .95, 0, 1).mesh(nm('lapisdalam'), [M['putih']]),
            F, t0=t + 1.9 + .6 * (a + c) / 2 / L, d=.45, mode='rise')
        put(gerigi86(c - a), F @ T((a, .12, ZA + .004 * (dg in (90, 270)))), t0=t + 3.35 + .6 * (a + c) / 2 / L, d=.4, mode='rise')
    for u, w, z0, z1 in buka:                            # tingkap bawah dengan bingkai putih dan jeriji
        b = MB().box(-w / 2, w / 2, .42, .46, z0, z1, 1)
        for p in polys(rect(-w / 2 - .22, w / 2 + .22, z0 - .22, z1 + .22).difference(rect(-w / 2 + .012, w / 2 - .012, z0 + .012, z1 - .012))):
            b.prism(p, -.06, .3, 0, 0)
        k = round(w / .30)
        for i in range(1, k):
            b.box(-w / 2 + w * i / k - .018, -w / 2 + w * i / k + .018, .18, .22, z0, z1, 2)
        for i in range(1, round((z1 - z0) / .30)):
            b.box(-w / 2, w / 2, .18, .22, z0 + .30 * i - .018, z0 + .30 * i + .018, 2)
        put(b.mesh(nm('jeriji'), [M['putih'], M['tingkap'], M['kon']], lampu=L_DIND), F @ T((u, 0, 0)), t0=t + 2.0 + .5 * u / L, d=.4, mode='pop')
    for u, r, zs, rs in portal:                          # portal: tiga bingkai tirus bertingkat, kekisi dan pintu kayu
        b = MB()
        for w0, w1, y0, y1 in ((.42, .0, -.10, .9), (.0, -.28, .28, 1.0), (-.28, -.52, .62, 1.1)):
            r0, r1 = r + w0, r + w1
            for p in polys(tirus(0, r0, 0, zs, rs * r0 / r).difference(tirus(0, r1, -1, zs, rs * r1 / r))):
                b.prism(p, y0, y1, 0, 0)
        ri = r - .52
        for p in polys(tirus(0, ri, 4.55, zs, rs * ri / r)):
            b.prism(p, .98, 1.02, 0, 1)
        n = 9
        for i in range(1, n):                            # kekisi putih di atas pintu
            xx = -ri + 2 * ri * i / n
            zt = zs + (rs * ri / r) * (1 - (abs(xx) / ri) ** 1.6)
            b.box(xx - .035, xx + .035, .86, .94, 4.55, max(4.6, zt), 0)
        for i in range(int((zs + rs - 4.8) / .42)):
            z = 4.75 + .42 * i
            ww = ri if z < zs else ri * max(0, 1 - ((z - zs) / (rs * ri / r))) ** .62
            b.box(-ww, ww, .86, .94, z - .035, z + .035, 0)
        b.box(-ri, ri, .74, 1.1, 4.15, 4.55, 0)
        for s in (-1, 1):
            b.box(*sorted((0.02 * s, ri * s)), .92, 1.0, 0, 4.15, 2)
            for i in range(4):
                for j in range(2):
                    xx = s * ri * (.27 + .47 * j)
                    b.box(xx - ri * .18, xx + ri * .18, .88, .94, .25 + i * .97, 1.05 + i * .97, 2)
        put(b.mesh(nm('portal'), [M['putih'], M['tingkap'], M['pintu']], lampu=lambda x, y, z: .62 * math.exp(-z / 6) + .30), F @ T((u, 0, 0)), t0=t + 2.3 + .4 * u / L, d=.5, mode='rise')
        put(MB().box(u - r - 1.2, u + r + 1.2, -1.5, .1, 0, .16).box(u - r - .7, u + r + .7, -1.0, .1, .16, .32).mesh(nm('tangga'), [M['marmarputih']], lampu=lambda x, y, z: .3), F, t0=t + 2.0, d=.4, mode='rise')


def dinding_luar():
    PT = (1.95, 7.3, 2.75)
    atas = [-39.3, -33.3, -25.0, -18.9, -4.5, 1.25, 7.0, 12.75, 24.3, 30.05, 35.8]
    kisi = [-4.5, 1.25, 7.0, 12.75]
    U = lambda v: [YU - y for y in v]                    # sisi barat: u dikira dari utara
    V = lambda v: [y - YS for y in v]
    sisi(-X, YU, 270, YU - YS, 34.15, [(u, *PT) for u in U([-10.4, 18.5])], [(u, 2.3, 1.5, 4.7) for u in U(kisi)], U(atas))
    sisi(X, YS, 90, YU - YS, 34.45, [(u, *PT) for u in V([-10.4, 18.5])], [(u, 2.3, 1.5, 4.7) for u in V(kisi)], V(atas))
    sisi(-X, YS, 0, 2 * X, 34.05, (), (), [X + x for x in (-17.4, -11.6, -6.2, 6.2, 11.6, 17.4)])
    sisi(X, YU, 180, 2 * X, 34.75, [(X, 2.35, 7.2, 3.0), (X - 11.6, *PT), (X + 11.6, *PT)], (), [X + x for x in (-17.4, -5.8, 5.8, 17.4)])
    # tonjolan mihrab berbentuk baji di tengah dinding kiblat
    b = MB().box(-3.7, 3.7, -1.15, .1, 0, ZB, 0).box(-3.85, 3.85, -1.27, .1, ZB, ZB + .22, 1)
    b.add([(-3.7, -1.15, ZB + .22), (3.7, -1.15, ZB + .22), (3.7, .1, ZB + .22), (-3.7, .1, ZB + .22), (-3.7, .0, 10.3), (3.7, .0, 10.3)], [(0, 1, 5, 4), (1, 2, 5), (3, 0, 4), (2, 3, 4, 5)], False, 1)
    put(b.mesh('tonjolan', [M['basalt'], M['putih']], lampu=L_DIND), FR(0, YS, 0), t0=36.0, d=.5, mode='rise')


# ------------------------------------------------------------------ tiang dan gerbang
def tiang_segi():
    s = .55
    b = MB().box(-s - .10, s + .10, -s - .10, s + .10, 0, .42, 1).box(-s, s, -s, s, .42, ZT, 0)
    for f in range(4):                                   # panel cetek dan jalur hiasan
        B = RZ(f * math.pi / 2)
        for p in polys(rect(-s + .10, s - .10, .62, 3.55).difference(rect(-s + .22, s - .22, .74, 3.43))):
            b.merge(MB().prism(p, -s - .035, -s + .01, 0, 0), B)
        for k in range(4):
            x = -.36 + .24 * k
            b.merge(MB().prism(Polygon([(x - .10, 4.02), (x, 3.86), (x + .10, 4.02), (x, 4.18)]), -s - .04, -s + .01, 0, 0), B)
    for z in (3.66, 4.30):
        b.box(-s - .04, s + .04, -s - .04, s + .04, z, z + .08, 0)
    b.box(-s - .07, s + .07, -s - .07, s + .07, ZT, ZT + .14, 2).box(-s, s, -s, s, ZT + .14, ZL, 2).box(-s - .05, s + .05, -s - .05, s + .05, ZT + .40, ZT + .52, 2)
    return b.mesh('tiang86', [M['tiangkelabu'], M['batuhitam'], M['putih']], lampu=L_DALAM)


def rangka():
    tg = tiang_segi()
    top = ZD
    put86 = ('putih', 'putih', 'putih')
    kecil = petak_gerbang(P, ZL, 2.35, 3.25, top, .86, put86, 0, .30)
    besar = petak_gerbang(12.0, ZL, 5.4, 4.75, top, 1.0, put86, 0, .42)
    kecily = petak_gerbang(P, ZL, 2.35, 3.25, top - .015, .86, put86, 0, .30)     # arah y direndahkan 1.5 cm di persilangan
    besary = petak_gerbang(12.0, ZL, 5.4, 4.75, top - .015, 1.0, put86, 0, .42)
    for me in (kecil, besar, kecily, besary):
        a = me.attributes.new('lampu', 'FLOAT', 'POINT')
        a.data.foreach_set('value', [L_DALAM(*v.co) for v in me.vertices])
    gl = lambda x, y: 34.95 + 1.5 * (y - YS) / 95 + .15 * rnd(x, y)       # gelombang dari kiblat ke utara
    ada = set()

    def tiang_(x, y):
        k = round(x, 1), round(y, 1)
        if k not in ada:
            ada.add(k)
            put(tg, T((x, y, 0)), t0=gl(x, y), d=.45, mode='rise')

    def gb(me, x, y, dg):
        put(me, FR(x, y, dg), t0=gl(x, y) + .95, d=.45, mode='drop', amp=4)
    # dewan solat: enam petak 12 m di bawah kubah besar
    for cx, cy in BESAR:
        for sx in (-6, 6):
            for sy in (-6, 6):
                tiang_(cx + sx, cy + sy)
        for sy in (-6, 6):
            if cy + sy < -14:
                gb(besar, cx, cy + sy, 0)
        for sx in (-6, 6):
            gb(besary, cx + sx, cy, 90)
    # serambi timur dan barat
    for s in (-1, 1):
        for i in range(7):
            y = H0 + P * i
            for x in (HX, HX + P):
                tiang_(s * x, y)
                gb(kecil, s * (x + P / 2), y, 0)
                if i < 6:
                    gb(kecily, s * x, y + P / 2, 90)
    # serambi utara
    for j, y in enumerate((H1, H1 + P, H1 + 2 * P)):
        for i in range(-4, 5):
            if i < 4 and (j > 0 or -3 <= i < 2):
                tiang_(P * (i + .5), y)
            if j > 0 or -2 <= i <= 2:
                gb(kecil, P * i, y, 0)
            if j < 2 and i < 4:
                gb(kecily, P * (i + .5), y + P / 2, 90)
    # muka dewan solat menghadap halaman: gerbang 12 m diapit gerbang sempit dan sederhana
    Q = rect(-HX, HX, ZL, top - .03).union(rect(-7.35, 7.35, top - .1, 13.33)).difference(tirus(0, 5.4, 0, ZL, 6.75, 30))
    for s in (-1, 1):
        Q = Q.difference(tirus(s * 7.25, .70, 0, ZL, .95)).difference(tirus(s * 11.25, 2.62, 0, ZL, 3.35))
        tiang_(s * 6.0, H0), tiang_(s * 8.5, H0)
    for k, (a, c) in enumerate(((-HX, -7.35), (-7.35, 0), (0, 7.35), (7.35, HX))):
        b = MB()
        for p in polys(Q.intersection(rect(a, c, 0, 20))):
            b.prism(p, -.55, .55)
        put(b.mesh(nm('muka'), [M['putih']], lampu=L_DALAM), FR(0, H0, 180), Vector((-(a + c) / 2, H0, ZL)), t0=36.6 + .1 * k, d=.5, mode='drop', amp=5)
    b = MB()
    for w0, w1, y in ((0, .34, -.66), (.33, .68, -.61)):
        cincin_tirus(b, 0, 5.4, ZL, ZL, 6.75, w1, y, -.5, 0, w0)
    for s in (-1, 1):
        cincin_tirus(b, s * 11.25, 2.62, ZL, ZL, 3.35, .30, -.64, -.5, 0)
    b.box(-7.5, 7.5, -.70, .70, 13.1, 13.35)
    put(b.mesh('bingkaimuka', [M['putih']], lampu=L_DALAM), FR(0, H0, 180), t0=37.05, d=.4, mode='drop', amp=3)
    # gerigi di keliling halaman
    for ox, oy, dg, n in ((HX, H0 + .45, 180, 5), (-HX, H1 - .45, 0, 5), (-HX + .45, H0, 90, 6), (HX - .45, H1, 270, 6)):
        for i in range(n):
            if dg == 180 and i in (1, 2, 3):
                continue
            F = FR(ox, oy, dg) @ T((P * i, 0, 0))
            put(MB().box(0, P, -.12, .5, ZD - .32, ZD + .008).mesh(nm('kornis'), [M['putih']], lampu=L_DALAM), F, t0=37.5 + .04 * i, d=.4, mode='drop', amp=3)
            put(gerigi86(P), F @ T((0, 0, ZD + .004 * (dg in (90, 270)))), t0=38.3 + .05 * i, d=.4, mode='rise')
    put(gerigi86(14.7), FR(7.35, H0 + .45, 180, 13.35), t0=38.4, d=.4, mode='rise')


def bumbung():
    R = sbox(-X + .9, YS + .9, X - .9, YU - .9).difference(sbox(-HX + .4, H0 + .4, HX - .4, H1 - .4))
    R = R.difference(unary_union([sbox(x - 5.6, y - 5.6, x + 5.6, y + 5.6) for x, y in BESAR]))
    for i in range(5):
        for j in range(9):
            c = R.intersection(sbox(-X + 2 * X * i / 5, YS + 94.82 * j / 9, -X + 2 * X * (i + 1) / 5, YS + 94.82 * (j + 1) / 9))
            for p in polys(c):
                if p.area > .5:
                    put(slab(MB(), p, ZD - .42, ZD - .02).mesh(nm('bumbung'), [M['atapputih']], lampu=lambda x, y, z: .16), t0=37.0 + .13 * j + .04 * i, d=.45, mode='drop', amp=6)


# ------------------------------------------------------------------ kubah beralur
def jejari(a, n, dalam):
    """Alur: lengkung cembung antara garis lembah."""
    return 1 - dalam * (1 - abs(math.sin(a * n / 2)) ** .55)


def kulit(R, H, n, dalam, a0, a1, na, v0, v1, nv, th, nama, mat, lampu, tutup=True):
    """Kepingan kulit kubah dari sudut a0..a1 dan dongakan v0..v1 (0 tapak .. 1 puncak) dengan normal analitik supaya sambungan tidak kelihatan."""
    pt = lambda a, v, k=0.0: ((R * math.cos(v * math.pi / 2) ** .94 * jejari(a, n, dalam * (1 - v ** 6)) - k) * math.cos(a),
                              (R * math.cos(v * math.pi / 2) ** .94 * jejari(a, n, dalam * (1 - v ** 6)) - k) * math.sin(a), H * math.sin(v * math.pi / 2) - k * .4)
    b = MB()
    AA, VV = np.linspace(a0, a1, na + 1), np.minimum(np.linspace(v0, v1, nv + 1), .9985)
    w = na + 1
    V = [pt(a, v) for v in VV for a in AA]
    b.add(V, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(na)], True)
    nl = len(b.v)
    N = []
    for v in VV:
        for a in AA:
            u = min(v, .985)
            p, q = np.array(pt(a, u)), 1e-3
            d = np.cross(np.array(pt(a + q, u)) - p, np.array(pt(a, u + q)) - p)
            N.append(tuple(d / (np.linalg.norm(d) or 1)))
    if th:
        K = [pt(a, v, th) for v in VV for a in AA]
        b.add(K, [(j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(nv) for i in range(na)], False)
        tep = lambda idx, rev: b.add([V[i] for i in idx] + [K[i] for i in idx], [((k, k + 1, k + 1 + len(idx), k + len(idx)) if rev else (k + 1, k, k + len(idx), k + 1 + len(idx))) for k in range(len(idx) - 1)], False)
        tep(list(range(w)), False)
        tep([nv * w + i for i in range(w)], True)
        tep([j * w for j in range(nv + 1)], True)
        tep([j * w + na for j in range(nv + 1)], False)
    me = b.mesh(nm(nama), [M[mat]], lampu=lampu)
    ln = [(0.0, 0.0, 0.0)] * len(me.loops)
    for pl in me.polygons:
        if pl.use_smooth:
            for li in pl.loop_indices:
                ln[li] = N[me.loops[li].vertex_index]
    me.normals_split_custom_set(ln)
    return me


L_KUB = lambda x, y, z: .16 + .34 * math.exp(-max(0, z) / 2.2)


def tapak_kubah(b, s, z0, z1, k=.4142):
    """Tapak segi empat sama yang menjadi lapan segi: empat muka trapezium dan empat segi tiga di penjuru."""
    c = s * k
    lo = [(-s, -s, z0), (s, -s, z0), (s, s, z0), (-s, s, z0)]
    hi = [(-c, -s, z1), (c, -s, z1), (s, -c, z1), (s, c, z1), (c, s, z1), (-c, s, z1), (-s, c, z1), (-s, -c, z1)]
    b.add(lo + hi, [(0, 1, 5, 4), (1, 2, 7, 6), (2, 3, 9, 8), (3, 0, 11, 10), (1, 6, 5), (2, 8, 7), (3, 10, 9), (0, 4, 11), tuple(range(4, 12))])
    for f in range(4):                                   # garis rusuk pada segi tiga penjuru
        B = RZ(f * math.pi / 2)
        for a, d in (((s, -s, z0), (c, -s, z1)), ((s, -s, z0), (s, -c, z1))):
            b.merge(MB().beam(a, d, .09, 4), B)
    return b


def kubah_besar(i, cx, cy):
    utama = i == 0
    C = T((cx, cy, ZD))
    z1 = 4.1
    r8 = lambda s: s / math.cos(math.pi / 8)
    t0 = 37.9 + .16 * i
    b = MB().box(-6.5, 6.5, -6.5, 6.5, -.45, .35)
    tapak_kubah(b, 6.35, .35, z1)
    b.lathe([(r8(6.45), z1), (r8(6.6), z1 + .16), (r8(6.6), z1 + .40), (r8(6.2), z1 + .52)], 8, smooth=False, phase=math.pi / 8)
    put(b.mesh(nm('tapakkubah'), [M['putih']], lampu=lambda x, y, z: .30), C, t0=t0, d=.5, mode='rise')
    z = z1 + .5
    if utama:                                            # gendang lapan segi berceruk di atas mihrab
        for f in range(8):
            w = 6.15 * math.tan(math.pi / 8)
            Q = rect(-w, w, 0, 4.7).difference(tirus(0, 1.55, .7, 2.6, 1.35))
            b = MB().prism(Q, -6.15, -5.6)
            cincin_tirus(b, 0, 1.55, .7, 2.6, 1.35, .20, -6.24, -6.0, 0)
            for p in polys(tirus(0, 1.55, .7, 2.6, 1.35).difference(tirus(0, .46, 1.0, 2.35, .7))):
                b.prism(p, -5.85, -5.62)
            b.box(-.5, .5, -5.70, -5.66, .9, 3.2, 1)
            put(b.mesh(nm('gendang'), [M['putih'], M['tingkap']], lampu=lambda x, y, z: .46 * math.exp(-z / 3) + .16), C @ T((0, 0, z)) @ RZ(f * math.pi / 4), Vector((cx, cy, ZD + z)), t0=38.75 + .07 * f, d=.45, mode='drop', amp=4)
        b = MB().lathe([(r8(6.2), 0), (r8(6.4), .16), (r8(6.4), .36), (6.15, .46)], 8, smooth=False, phase=math.pi / 8)
        for k in range(40):                              # gerigi kecil di pangkal kubah
            a = 2 * math.pi * k / 40
            b.merge(MB().prism(Polygon([(-.30, .3), (.30, .3), (.34, .62), (0, 1.02), (-.34, .62)]), -6.22, -6.05), RZ(a))
        put(b.mesh('kornisgendang', [M['putih']], lampu=lambda x, y, z: .35), C @ T((0, 0, z + 4.7)), t0=39.45, d=.45, mode='drop', amp=4)
        z += 5.1
    R, H = 5.85, 4.65
    D = C @ T((0, 0, z))
    n, dl = 24, .050
    if utama:
        lv = [0, .075, .15, .225, .30, .375, .45, .525, .60, .675, .75, .83, .915, 1.0]
        ms = [16, 16, 16, 16, 16, 12, 12, 12, 12, 8, 8, 6, 4]
        tot, k = sum(ms), 0
        for j, (a, c) in enumerate(zip(lv, lv[1:])):
            m = ms[j]
            for g in range(m):                           # susunan bata gelang demi gelang, tanpa acuan
                q0, q1 = 2 * math.pi * g / m, 2 * math.pi * (g + 1) / m
                put(kulit(R, H, n, dl, q0, q1, 192 // m, a, c, 2, .30, 'batakubah', 'putihkubah', L_KUB), D, t0=40.05 + 1.62 * k / tot, d=.30, mode='drop', amp=2.2)
                k += 1
    else:
        nr = 9
        for j in range(nr):
            put(kulit(R, H, n, dl, 0, 2 * math.pi, 144, j / nr, (j + 1) / nr, 2, .30, 'gelangkubah', 'putihkubah', L_KUB), D, t0=39.55 + .16 * i + .135 * j, d=.34, mode='drop', amp=2.6)
    g = MB()
    mahkota(g, H - .05, .82)
    put(g.mesh(nm('mahkota'), [M['emas']], lampu=lambda x, y, z: .7), D, t0=44.55 + .05 * i, d=.45, mode='pop')


def kubah_kecil():
    b = MB().box(-2.8, 2.8, -2.8, 2.8, -.05, .55).lathe([(2.72, .55), (2.72, 1.35), (2.84, 1.42), (2.84, 1.62), (2.6, 1.70)], 32, smooth=False)
    me = b.mesh('gendangkecil', [M['putih']], lampu=lambda x, y, z: .22)
    kl = kulit(2.56, 2.55, 16, .055, 0, 2 * math.pi, 96, 0, 1, 9, 0, 'kubahkecil', 'putihkubahkecil', L_KUB)
    g = MB()
    mahkota(g, 0, .42, False)
    g = g.mesh('mahkotakecil', [M['emas']], lampu=lambda x, y, z: .6)
    for i, (x, y) in enumerate(KECIL):
        t = 38.15 + 1.45 * (y - YS) / 95 + .12 * rnd(i, 4)
        put(me, T((x, y, ZD)), t0=t, d=.4, mode='rise')
        put(kl, T((x, y, ZD + 1.66)), t0=t + .22, d=.45, mode='pop')
        put(g, T((x, y, ZD + 4.15)), t0=44.4 + .5 * (y - YS) / 95, d=.4, mode='pop')


# ------------------------------------------------------------------ menara 47 m
def menara():
    seg = []
    bahan_ = [M['putih'], M['gelap'], M['kon'], M['emas'], M['hijau'], M['tanglung']]
    r8 = lambda s: s / math.cos(math.pi / 8)
    ph = math.pi / 8

    def simpan(b, z, la, lh=None):
        me = b.mesh(nm('menara'), bahan_, lampu=la)
        if lh:
            lampuh(me, lh)
        seg.append((me, z))
    S = 2.78
    b = MB().box(-S, S, -S, S, 0, 3.58)
    for f in range(4):
        B = RZ(f * math.pi / 2)
        for p in polys(rect(-S + .35, S - .35, .5, 3.1).difference(rect(-S + .55, S - .55, .7, 2.9))):
            b.merge(MB().prism(p, -S - .07, -S + .01), B)
    b.box(-S - .10, S + .10, -S - .10, S + .10, 3.3, 3.6)
    simpan(b, 10.8, lambda x, y, z: .85 - .10 * z)
    b = tapak_kubah(MB(), S - .06, 0, 2.6)
    b.lathe([(r8(S - .06), 2.6), (r8(S + .07), 2.7), (r8(S + .07), 2.95), (r8(S - .10), 3.05), (r8(S - .10), 5.3)], 8, smooth=False, phase=ph)
    simpan(b, 14.4, lambda x, y, z: .95 - .09 * z)
    b = MB()                                             # batang lapan segi dengan ceruk tirus
    s = S - .12
    w = s * math.tan(math.pi / 8)
    h = 6.4
    b.lathe([(r8(s - .34), 0), (r8(s - .34), h)], 8, smooth=False, phase=ph)
    for f in range(8):
        Q = rect(-w, w, 0, h).difference(tirus(0, .62, .7, 3.0, 1.0)).difference(rect(-.62, .62, 4.75, 5.55))
        b.merge(MB().prism(Q, -s, -s + .4).box(-.20, .20, -s + .30, -s + .345, 1.1, 3.0, 1), RZ(f * math.pi / 4))
    for z in (.18, 4.3, 5.85):
        b.lathe([(r8(s), z), (r8(s + .11), z + .06), (r8(s + .11), z + .20), (r8(s), z + .26)], 8, smooth=False, phase=ph, cap=False)
    simpan(b, 19.7, lambda x, y, z: .95 - .07 * z)
    b = MB()
    serambi_azan(b, r8(s), r8(3.55), 3.2, 8, 0, 1, 1.15, 4, ph, 3.1)
    simpan(b, 26.1, lambda x, y, z: .42, lambda x, y, z: .55 * math.exp(-abs(z - 2.2) / 1.2))
    s2 = 2.0
    w2 = s2 * math.tan(math.pi / 8)
    b = MB().lathe([(r8(s2 - .28), 0), (r8(s2 - .28), 5.6)], 8, smooth=False, phase=ph)
    for f in range(8):
        Q = rect(-w2, w2, 0, 5.6).difference(tirus(0, .44, .9, 3.2, .8))
        b.merge(MB().prism(Q, -s2, -s2 + .33).box(-.14, .14, -s2 + .24, -s2 + .285, 1.2, 3.0, 1), RZ(f * math.pi / 4))
    b.lathe([(r8(s2), 4.6), (r8(s2 + .10), 4.66), (r8(s2 + .10), 4.82), (r8(s2), 4.88)], 8, smooth=False, phase=ph, cap=False)
    simpan(b, 29.3, lambda x, y, z: .80 * math.exp(-z / 6) + .12, lambda x, y, z: .40 * math.exp(-z / 1.6))
    b = MB()
    serambi_azan(b, r8(s2), 2.85, 2.3, 16, 0, 1, 1.05, 4, 0, 2.3)
    simpan(b, 34.7, lambda x, y, z: .36, lambda x, y, z: .60 * math.exp(-abs(z - 1.6) / 1.0))
    b = MB().lathe([(1.18, 0), (1.18, 4.0)], 20, mat=5)  # tanglung bertiang
    for f in range(8):
        w3 = 1.62 * math.tan(math.pi / 8)
        Q = rect(-w3, w3, 0, 4.0).difference(tirus(0, .42, .9, 2.5, .7))
        b.merge(MB().prism(Q, -1.62, -1.38), RZ(f * math.pi / 4))
    b.lathe([(r8(1.62), 4.0), (r8(1.85), 4.25), (r8(1.85), 4.55), (1.7, 4.65)], 8, smooth=False, phase=ph)
    simpan(b, 37.0, lambda x, y, z: .60 * math.exp(-z / 3) + .10, lambda x, y, z: .5 * math.exp(-z / 1.2))
    b = MB().lathe([(1.72, 0), (1.70, .35), (1.52, 1.25), (1.16, 2.35), (.66, 3.45), (.16, 4.35)], 24, mat=2)
    g = MB()
    mahkota(g, 4.2, .85)
    b.merge(ubah(g, 3))
    simpan(b, 41.6, lambda x, y, z: .22 + .5 * (z > 4))
    for k, (x, y) in enumerate(MENARA):
        for i, (me, z) in enumerate(seg):
            put(me, T((x, y, z)), t0=42.75 + .20 * k + .235 * i, d=.45, mode='drop', amp=9)


# ------------------------------------------------------------------ lantai dan bahagian dalam
def lantai():
    for i in range(5):
        for j in range(6):
            x0, y0 = -HX + P * i, H0 + P * j
            put(MB().box(x0, x0 + P, y0, y0 + P, -.1, .05).mesh(nm('lantaihalaman'), [M['lantaihalaman']]), t0=37.7 + .06 * (i + j), d=.4, mode='drop', amp=2)
    R = sbox(-X + .95, YS + .95, X - .95, YU - .95).difference(sbox(-HX, H0, HX, H1))
    for k, p in enumerate((sbox(-X, YS, X, H0), sbox(-X, H0, 0, YU), sbox(0, H0, X, YU))):
        put(slab(MB(), R.intersection(p), -.1, .07).mesh(nm('permaidani'), [M['permaidani']]), t0=37.4, d=.45, mode='rise')
    # dinding kiblat dalam dan mihrab
    yq = -42.0
    L = lambda x, y, z: .55 * math.exp(-abs(z - 5.5) / 4.5) + .22
    b = MB().prism(rect(-X + 1, X - 1, 0, ZD - .04).difference(tirus(0, 1.75, 0, 3.6, 2.3)), 0, .5)
    for s in (-1, 1):
        for x in (4.4, 14.3):
            for p in polys(tirus(s * x, 1.45, .4, 3.4, 1.9).difference(tirus(s * x, 1.2, .6, 3.4, 1.6))):
                b.prism(p, -.10, .1, 0, 0)
    for w0, w1, y, m in ((0, .36, -.16, 2), (.35, .70, -.10, 0)):
        cincin_tirus(b, 0, 1.75, 0, 3.6, 2.3, w1, y, .1, m, w0)
    b.box(-X + 1, -2.3, -.06, .1, 0, 1.5, 1).box(2.3, X - 1, -.06, .1, 0, 1.5, 1)
    b.lathe([(1.75, 0), (1.75, 3.6), (1.45, 4.9), (.8, 5.7), (.05, 5.95)], 24, mat=3, arc=(0, math.pi))
    b.box(-6.0, 6.0, -.12, .1, 6.7, 7.35, 1).box(-5.85, 5.85, -.16, .1, 6.82, 7.23, 2)
    for s in (-1, 1):                                    # hiasan bulat tanpa tulisan
        for r, y, m in ((.95, -.12, 1), (.78, -.16, 2), (.62, -.19, 1)):
            b.prism(Polygon([(s * 4.4 + r * math.cos(a), 8.4 + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]), y, .1, 0, m)
    put(b.mesh('kiblat', [M['putihdalam'], M['tiangkelabu'], M['emas'], M['marmarputih']], lampu=L), FR(X * 0, yq, 180), t0=36.2, d=.5, mode='rise')
    lg = MB()                                            # lampu gelang tiga tingkat
    for r, z in ((1.75, 0), (1.25, .75), (.72, 1.4)):
        n = max(8, int(r * 13))
        lg.lathe([(r - .05, z - .05), (r + .05, z - .05), (r + .05, z + .05), (r - .05, z + .05), (r - .05, z - .05)], 28, mat=0, smooth=False, cap=False)
        for i in range(n):
            a = 2 * math.pi * i / n
            lg.lathe([(.055, z + .05), (.075, z + .13), (.045, z + .30)], 6, r * math.cos(a), r * math.sin(a), 1)
    lg.beam((0, 0, 0), (0, 0, 4.0), .025, 5, 0)
    lg = lg.mesh('lampugelang', [M['emas'], M['lampugelang']])
    for x, y in BESAR:
        put(lg, T((x, y, 5.9)), t0=44.8, d=.4, mode='drop', amp=2)
    for s in (-1, 1):
        for y in (-4.7, 1.1, 6.9, 12.7, 18.5, -10.5):
            put(lg, T((s * 17.4, y, 5.6)) @ S3(.55), t0=44.8, d=.4, mode='drop', amp=2)


# ------------------------------------------------------------------ bumbung kanvas halaman (1987)
ZK, NK = 13.15, 40


def tahap_kanvas(q):
    """Satu jalur kanvas 5.7 m selebar petak, terlipat di utara (q = 0) hingga terbentang 34.8 m ke selatan (q = 1)."""
    lipat, sub = 12, 8
    Lk = 1.55 + (H1 - H0 - 1.55) * q
    a = Lk / lipat                                       # jarak antara palang
    s0 = 2.97                                            # panjang kain setiap lipatan
    d = min(1.38, math.sqrt(max(0.0, (s0 * s0 - a * a)) * .375)) + .05
    w = 2.85
    V, F, W = [], [], []
    for i in range(lipat):
        for j in range(sub + (i == lipat - 1)):
            u = j / sub
            V_z = -d * (4 * u * (1 - u)) ** (1.0 if a > 1.2 else .8)
            for x in (-w, -w / 3, w / 3, w):
                V.append((x, -(i + u) * a, V_z - .05 * (1 - (x / w) ** 2)))
    n = len(V) // 4
    F = [(4 * j + i, 4 * j + i + 1, 4 * (j + 1) + i + 1, 4 * (j + 1) + i) for j in range(n - 1) for i in range(3)]
    b = MB().add(V, F, True, 0)
    for i in range(lipat + 1):                           # palang melintang dan roda
        y = -i * a
        b.beam((-w - .03, y, .05), (w + .03, y, .05), .055, 6, 1)
        for x in (-w, w):
            b.box(x - .09, x + .09, y - .06, y + .06, .02, .20, 1)
    return b.mesh(nm('kanvas'), [M['kanvas'], M['kon']], lampu=lambda x, y, z: .10)


def kanvas():
    TAHAP[:] = [tahap_kanvas(i / NK) for i in range(NK + 1)]
    b = MB()                                             # kabel dan tiang hujung
    for i in range(6):
        x = -HX + P * i
        b.beam((x, H1 + 1.1, ZK + .2), (x, H0 - 1.0, ZK + .2), .035, 5, 0)
        for y in (H1 + 1.0, H0 - .9):
            b.beam((x, y, ZD - .1), (x, y, ZK + .55), .10, 6, 0)
    b.box(-HX, HX, H1 + .8, H1 + 1.2, ZK + .1, ZK + .35)
    put(b.mesh('kabel', [M['kon']]), t0=47.46, d=.01)
    for i in range(5):
        x = -HX + P * (i + .5)
        ob = put(TAHAP[0], T((x, H1 + .8, ZK)), t0=47.46, d=.01)
        KANVAS.append((ob, 47.58 + .16 * abs(i - 2)))


def set_kanvas(t, malam):
    """Kanvas dibuka pada siang hari dan dilipat pada waktu malam."""
    for ob, t0 in KANVAS:
        q = 0.0 if malam else min(1.0, max(0.0, (t - t0) / 2.7))
        me = TAHAP[round(ease_io(q) * NK)]
        if ob.data is not me:
            ob.data = me


def build():
    KANVAS.clear()
    garis()
    dinding_luar()
    rangka()
    bumbung()
    for i, c in enumerate(BESAR):
        kubah_besar(i, *c)
    kubah_kecil()
    menara()
    lantai()
    kanvas()
