"""Zaman lama Masjid Quba: 1 H (622), pertukaran kiblat 2 H, binaan batu Umar ibn Abd al-Aziz (706-712), masjid Uthmaniyah 1829
dan pembaharuan 1968. Tiada manusia digambarkan; hanya bangunan.

Ukuran zaman lama mengikut catatan sejarah jika ada (32 x 32 m bagi 706, 40 x 40 m bagi 1829); susun aturnya ialah tafsiran."""
from asas import *

H1 = 3.4                                                 # tinggi dinding masjid pertama
A = (-12.0, 12.0, -14.0, 10.0)                           # 1 H
B = (-12.0, 12.0, -20.0, 10.0)                           # 2 H: dinding kiblat di kedudukan baharu
W = (-16.0, 16.0, -22.0, 10.0)                           # 706: 66 x 66 hasta
O = (-20.0, 20.0, -26.0, 14.0)                           # 1829: 40 x 40 m
AKHIR = dict(t1=32.95, d1=.8, mode1='pudar')             # 1984: masjid lama dirobohkan


def tirus(cx, r, z0, zs, rise, n=20):
    """Bukaan gerbang tirus: lebar 2r, garis lonjak zs, puncak zs + rise."""
    return Polygon([(cx - r, z0), (cx + r, z0)] + [(cx + x, z) for x, z in lengkung(0, zs, r, rise, n)]).buffer(0)


def cincin_tirus(b, cx, r, z0, zs, rise, w, y0, y1, mat, w0=0.0):
    """Bingkai dari jarak w0 hingga w di keliling bukaan tirus."""
    k = (r + w) / r
    ri = r + w0 - .012                                   # bibir dalam terjulur 12 mm daripada tepi bukaan supaya tidak sesatah
    for p in polys(tirus(cx, r + w, z0, zs, rise * k).difference(tirus(cx, ri, z0 - 1, zs, rise * ri / r))):
        b.prism(p, y0, y1, 0, mat)
    return b


# ------------------------------------------------------------------ 1 Hijrah (622)
def masjid622():
    x0, x1, y0, y1 = A
    L, D = x1 - x0, y1 - y0
    end = dict(t1=17.47, d1=.01)
    buang = dict(t1=13.55, d1=.75, mode1='pudar')        # dinding selatan lama, digantikan dinding kiblat baharu
    ti = lambda k0: (lambda u, z: (.40 + 1.1 * k0 + .8 * u + z * .35) if z < 1.19 else 2.15 + (z - 1.2) / 2.2 * 3.1 + .5 * u + .22 * k0)
    ms, kw = ('asasbatu', 'lumpur'), dict(dasar=1.2, blk=2.0, amp=1.3)
    dinding(x0, y0, 0, L, H1, .8, ms, [(12.0, 1.9, 2.5, False)], tf=ti(0), **kw, **buang)
    dinding(x1, y0, 90, D, H1, .8, ms, [(9.0, 1.8, 2.5, False)], tf=ti(.25), **kw, **end)
    dinding(x1, y1, 180, L, H1, .8, ms, tf=ti(.5), **kw, **end)
    dinding(x0, y1, 270, D, H1, .8, ms, [(15.0, 1.8, 2.5, False)], tf=ti(.75), **kw, **end)
    kotak(-1.45, 1.45, y0 - .06, y0 + .86, 2.5, 2.72, 'kayu', t0=5.0, d=.4, amp=1.5, **buang)
    kotak(x1 - .86, x1 + .06, y0 + 7.6, y0 + 10.4, 2.5, 2.72, 'kayu', t0=5.1, d=.4, amp=1.5, **end)
    kotak(x0 - .06, x0 + .86, y1 - 16.4, y1 - 13.6, 2.5, 2.72, 'kayu', t0=5.2, d=.4, amp=1.5, **end)
    for ox, oy, dg, ln, t, k in ((x0, y0, 0, L, 5.95, buang), (x1, y0, 90, D, 6.1, end), (x1, y1, 180, L, 6.25, end), (x0, y1, 270, D, 6.4, end)):
        put(kemuncak(ln), FR(ox, oy, dg, H1), t0=t, d=.4, mode='rise', **k)
    # serambi di utara: kiblat pertama menghala Baitulmaqdis
    serambi([x0 + 2.5 + i * (L - 5.0) / 4 for i in range(5)], [y1 - 2.4, y1 - 6.1, y1 - 9.8], H1 - .35, 7.75, .115, 17.47, 9.6, d1=.01, tm=1.1, sm=1.2)


def tapak():
    """Tapak mirbad: tikar jemuran kurma, telaga, longgokan bata lumpur, batu dan batang kurma."""
    q = np.random.default_rng(8)
    for i, (x, y, a) in enumerate(((16.6, -13.5, .08), (16.2, -9.8, -.05), (20.4, -12.2, .12), (15.9, -5.9, .02), (19.9, -7.9, -.1), (-17.5, -18.5, .3), (-20.6, -15.6, .2))):
        b = MB().box(-1.6, 1.6, -1.15, 1.15, 0, .05)
        for j in range(170):
            u, v = q.uniform(-1.4, 1.4), q.uniform(-.95, .95)
            b.lathe([(.045, .05), (.065, .085), (.02, .125)], 5, u, v, 1)
        put(b.mesh(nm('jemuran'), [M['tikar'], M['buahkering']]), T((x, y, 0)) @ RZ(a), t1=17.47, d1=.01)
    b = MB()                                             # telaga
    for k in range(3):
        for i in range(11):
            a = 2 * math.pi * (i + .5 * (k % 2)) / 11
            b.merge(MB().box(-.34, .34, -.20, .20, k * .28, k * .28 + .27), T((1.15 * math.cos(a), 1.15 * math.sin(a), 0)) @ RZ(a + math.pi / 2))
    b.lathe([(.95, .02), (.95, .03)], 14, mat=2)
    for s in (-1, 1):
        b.beam((s * 1.45, 0, 0), (s * 1.25, 0, 2.35), .08, 6, 1)
    b.beam((-1.55, 0, 2.3), (1.55, 0, 2.3), .07, 6, 1).beam((0, 0, 2.3), (0, 0, .7), .018, 4, 1)
    put(b.mesh('telaga', [M['asasbatu'], M['batang'], M['gelap']]), T((-17.2, -24.5, 0)), t1=17.47, d1=.01)
    for x, y, a in ((8.2, -19.5, .1), (-8.6, -20.2, -.15), (15.4, 2.2, .06), (3.2, -7.8, .4)):
        b = MB()
        for i in range(6):
            for j in range(4):
                for z in range(int(3 + 3 * rnd(x, i, j) + (2 if 1 < i < 4 else 0))):
                    b.box(i * .46 - 1.4, i * .46 - .98, j * .46 - .9, j * .46 - .48, z * .17, z * .17 + .155)
        put(b.mesh(nm('longgok'), [M['lumpur']]), T((x, y, 0)) @ RZ(a), t0=-1, d=.05, mode='pop', t1=5.6 + .5 * rnd(x), d1=.6)
    for x, y in ((-3.6, -19.2), (16.2, 6.5), (-15.2, -4)):
        b = MB()
        for i in range(26):
            r = q.uniform(.22, .5)
            a, d = q.uniform(0, 6.28), 1.6 * q.uniform() ** .5
            b.lathe([(r * .7, 0), (r, r * .4), (r * .75, r * .95), (r * .2, r * 1.15)], 6, d * math.cos(a), d * math.sin(a), smooth=False, phase=a)
        put(b.mesh(nm('batu'), [M['asasbatu']]), T((x, y, 0)), t0=-1, d=.05, mode='pop', t1=2.8 + rnd(x), d1=.6)
    for x, y, a in ((6.5, -8.6, .3), (-9.4, 5.2, 1.5), (15.6, -1.6, 1.4)):
        b = MB()
        for z in range(3):
            for i in range(5 - z):
                b.beam((-1.7, (i + z / 2) * .44, .22 + z * .38), (1.7 + .3 * rnd(i, z), (i + z / 2) * .44, .22 + z * .38), .2, 8, 0, .17)
        put(b.mesh(nm('balak'), [M['batang']]), T((x, y, 0)) @ RZ(a), t0=5.0 + .2 * rnd(x), d=.4, amp=2, t1=8.6 + .8 * rnd(y), d1=.5)


# ------------------------------------------------------------------ 2 Hijrah: pertukaran kiblat
def kiblat2H():
    g = MB().box(0, 260, -.20, .20, 0, .10).mesh('kapur', [M['kapur']])
    put(g, FR(0, -1.6, -90, .06), t0=12.80, d=1.25, mode='growl', t1=16.9, d1=.45)
    b = MB()                                             # anak panah menghala Kaabah
    for s in (-1, 1):
        b.add([(0, 0, 0), (-1.5, s * 1.25, 0), (-1.5, s * .82, 0), (-.5, 0, 0)][::s], [(0, 1, 2, 3)])
    p = b.mesh('panah', [M['kapur']])
    for i in range(9):
        y = -26.5 - 11.5 * i
        put(p, FR(0, y, -90, .17) @ S3(1 + .10 * i), t0=13.15 + .085 * i, d=.3, mode='pop', t1=16.9, d1=.4)
    x0, x1, y0, _ = B
    ys = A[2]
    end = dict(t1=17.47, d1=.01)
    ms, kw = ('asasbatu', 'lumpur'), dict(dasar=1.2, blk=2.0, amp=1.8)
    sp = lambda k0, r=1: (lambda u, z: 14.15 + .30 * k0 + z / H1 * 1.45 + .45 * (u if r > 0 else 1 - u))
    dinding(x0, y0, 0, x1 - x0, H1, .8, ms, tf=sp(.6), **kw, **end)
    dinding(x1, y0, 90, ys - y0, H1, .8, ms, tf=sp(0, -1), hujung=(1, -1), **kw, **end)
    dinding(x0, ys, 270, ys - y0, H1, .8, ms, tf=sp(0), hujung=(-1, 1), **kw, **end)
    for ox, oy, dg, ln, t, hj in ((x0, y0, 0, x1 - x0, 16.35, (1, 1)), (x1, y0, 90, ys - y0, 16.2, (1, -1)), (x0, ys, 270, ys - y0, 16.2, (-1, 1))):
        put(kemuncak(ln, hujung=hj), FR(ox, oy, dg, H1), t0=t, d=.35, mode='rise', **end)
    serambi([x0 + 2.5 + i * (x1 - x0 - 5.0) / 4 for i in range(5)], [y0 + 2.5, y0 + 6.3], H1 - .35, 15.15, .05, 17.47, 15.72, d1=.01, tm=.62, sm=.62)


# ------------------------------------------------------------------ 706-712: Umar ibn Abd al-Aziz
def menara706(x, y, t0, end):
    a, n, hs = 2.25, 8, 2.75
    for i in range(n):
        s = a - .03 * i
        b = MB()
        P = rect(-s, s, 0, hs)
        for f in range(4):
            w = i in (2, 4, 6, 7)
            q = P if f % 2 == 0 else rect(-s + .44, s - .44, 0, hs)
            q = q.difference(arch_poly(0, .34, .75, 1.65, 10)) if w else q
            b.merge(MB().prism(q, -s, -s + .45, .03), RZ(f * math.pi / 2))
            if w:
                b.merge(MB().box(-.36, .36, -s + .3, -s + .34, .7, 2.1, 1), RZ(f * math.pi / 2))
        if i in (3, 6):
            b.box(-s - .16, s + .16, -s - .16, s + .16, hs - .34, hs, 2)
        put(b.mesh(nm('menara706'), [M['batu707'], M['gelap'], M['batu707b']]), T((x, y, i * hs)), t0=t0 + .24 * i, d=.42, mode='drop', amp=6, **end)
    b = MB().box(-2.55, 2.55, -2.55, 2.55, 0, .3).box(-2.3, 2.3, -2.3, 2.3, -.35, 0)
    for f in range(4):
        b.merge(serong(MB().box(-2.55, 2.55, -2.55, -2.33, .3, 1.15), -2.55, 2.55, -2.55), RZ(f * math.pi / 2))
        for u in (-1.95, -.65, .65, 1.95):
            b.merge(MB().box(u - .32, u + .32, -2.55, -2.33, 1.15, 1.72), RZ(f * math.pi / 2))
    put(b.mesh(nm('menara706'), [M['batu707']]), T((x, y, n * hs)), t0=t0 + .24 * n, d=.5, mode='drop', amp=6, **end)


def masjid706():
    x0, x1, y0, y1 = W
    L, h = x1 - x0, 9.0
    end = dict(t1=24.97, d1=.01)
    ms = ('batu707b', 'batu707')
    sp = lambda k0: (lambda u, z: 17.62 + .24 * k0 + z / h * 2.0 + .4 * u)
    kw = dict(dasar=2.2, hc=1.0, blk=3.2, amp=3.5, d=.42, c=.03, **end)
    dinding(x0, y0, 0, L, h, 1.0, ms, tf=sp(0), **kw)
    dinding(x1, y0, 90, L, h, 1.0, ms, [(19.0, 2.6, 4.8, True)], tf=sp(1), **kw)
    dinding(x1, y1, 180, L, h, 1.0, ms, [(16.0, 2.6, 4.8, True)], tf=sp(2), **kw)
    dinding(x0, y1, 270, L, h, 1.0, ms, [(13.0, 2.6, 4.8, True)], tf=sp(3), **kw)
    g = gerigi(L / 4, 1.33, .95, 1.15, .42, 'batu707b')
    for i, (ox, oy, dg) in enumerate(((x0, y0, 0), (x1, y0, 90), (x1, y1, 180), (x0, y1, 270))):
        for j in range(4):
            put(g, FR(ox, oy, dg, h + .004 * i) @ T((L / 4 * j, 0, 0)), t0=20.15 + .07 * j + .13 * i, d=.4, mode='rise', **end)
    # halaman 24 x 12.5 m, tiga baris dewan di selatan
    cx, cy0, cy1 = 12.0, -9.0, 3.5
    tg = tiang(.34, 4.3, 'batu707b', '', 12).mesh(nm('tiang'), [M['batu707b'], M['batu707'], M['batu707b']])
    m4 = ('batu707', 'batu707b', 'batu707')
    g4 = petak_gerbang(4.0, 4.3, 1.58, 1.62, 7.3, .7, m4, 2, .36)
    gs = petak_gerbang(12.5 / 3, 4.3, 1.66, 1.70, 7.285, .7, m4, 2, .36)
    for r, y in enumerate((cy0, cy0 - 4.2, cy0 - 8.4, cy1)):
        t = 18.45 + .28 * r
        for i in range(-3, 4):
            put(tg, T((4.0 * i, y, 0)), t0=t + .05 * (i + 3), d=.42, mode='rise', **end)
            if i < 3:
                put(g4, T((4.0 * i + 2, y, 0)), t0=t + .5 + .06 * (i + 3), d=.45, mode='drop', amp=3, **end)
    for s in (-1, 1):
        for i in range(3):
            if i:
                put(tg, T((s * cx, cy0 + 12.5 / 3 * i, 0)), t0=18.9 + .06 * i, d=.42, mode='rise', **end)
            put(gs, FR(s * cx, cy0 + 12.5 / 3 * (i + .5), 90), t0=19.4 + .07 * i, d=.45, mode='drop', amp=3, **end)

    def papak(a0, a1, b0, b1, t):
        b = MB().box(a0, a1 - .02, b0, b1, 7.65, 8.05, 0)
        for i in range(int((b1 - b0) / 1.4)):
            b.box(a0, a1, b0 + .4 + i * 1.4, b0 + .66 + i * 1.4, 7.3, 7.65, 1)
        put(b.mesh(nm('papak'), [M['atapliat'], M['jati']]), t0=t, d=.5, mode='drop', amp=4.5, **end)
    m = 8
    for i in range(m):
        a = x0 + 1.0 + (L - 2.0) * i / m
        papak(a, a + (L - 2.0) / m, y0 + 1.0, cy0 + .4, 19.9 + .075 * i)
        papak(a, a + (L - 2.0) / m, cy1 - .4, y1 - 1.0, 20.4 + .06 * i)
    for i in range(3):
        a = cy0 + .4 + (cy1 - cy0 - .8) * i / 3
        papak(x0 + 1.0, -cx + .4, a, a + (cy1 - cy0 - .8) / 3, 20.2 + .08 * i)
        papak(cx - .4, x1 - 1.0, a, a + (cy1 - cy0 - .8) / 3, 20.3 + .08 * i)
    for ox, oy, dg, ln in ((cx, cy0 + .42, 180, 24.0), (-cx, cy1 - .42, 0, 24.0), (-cx + .42, cy0, 90, 12.5), (cx - .42, cy1, 270, 12.5)):
        b = MB().box(0, ln, -.12, .5, 0, .62)            # kornis dan gerigi menghadap halaman
        k = round(ln / 1.33)
        for i in range(k):
            u = ln * (i + .5) / k
            b.box(u - .40, u + .40, -.02, .34, .62, 1.05).box(u - .2, u + .2, -.02, .34, 1.05, 1.4)
        put(b.mesh(nm('kornis'), [M['batu707b']]), FR(ox, oy, dg, 7.4 + .006 * (dg in (90, 270))), t0=20.95, d=.45, mode='drop', amp=3, **end)
    menara706(x0 + 2.35, y1 - 2.35, 21.1, end)
    put(MB().box(x0 + .5, x1 - .5, y0 + .5, y1 - .5, -.4, .02).mesh('lantai706', [M['atapliat']]), t0=17.47, d=.01, **end)


# ------------------------------------------------------------------ 1829: Sultan Mahmud II
def kubah1829():
    b = MB().lathe([(2.42, 0), (2.42, .42), (2.22, .50)], 8, smooth=False, phase=math.pi / 8)
    b.lathe([(2.14, .50), (2.12, .85), (1.98, 1.35), (1.70, 1.85), (1.28, 2.28), (.72, 2.60), (.10, 2.76)], 24)
    b.lathe([(.06, 2.7), (.13, 2.88), (.05, 3.02), (.09, 3.16), (.01, 3.5)], 7, mat=1)
    return b.mesh(nm('kubah1829'), [M['lepa'], M['emas']])


def panel1829(w, h, tingkap=True, hujung=(0, 0)):
    P = rect(-w / 2, w / 2, 0, h - .40)                  # selebihnya diliputi kornis
    b = MB()
    if tingkap:
        P = P.difference(tirus(0, .62, 3.9, 5.0, .85))
        cincin_tirus(b, 0, .62, 3.9, 5.0, .85, .16, -.07, .2, 0)
        b.box(-.7, .7, .40, .44, 3.8, 6.0, 1)
        for x in (-.31, 0, .31):
            b.box(x - .03, x + .03, .24, .30, 3.9, 5.8, 2)
        for z in (4.35, 4.85, 5.3):
            b.box(-.6, .6, .24, .30, z - .03, z + .03, 2)
    b.prism(P, 0, .9)
    b.box(-w / 2, w / 2, -.10, 1.0, h - .42, h - .24).box(-w / 2, w / 2, -.16, 1.0, h - .24, h)
    serong(b, -w / 2, w / 2, 0, *hujung)
    return b.mesh(nm('dinding1829'), [M['lepa'], M['gelap'], M['kayu']])


def menara1829(x, y, t0):
    seg = []
    b = MB().box(-2.05, 2.05, -2.05, 2.05, 0, 9.4).box(-2.2, 2.2, -2.2, 2.2, 9.4, 9.75)
    for f in range(4):
        b.merge(MB().prism(tirus(0, .42, 6.4, 7.5, .6), -2.08, -1.9, 0, 1), RZ(f * math.pi / 2))
    seg.append((b, 0))
    b = MB().lathe([(2.55, 0), (1.62, 1.5)], 8, smooth=False, phase=math.pi / 8).lathe([(1.42, 1.5), (1.40, 6.0)], 24, cap=False)
    b.lathe([(1.56, 1.5), (1.56, 1.75), (1.42, 1.85)], 24)
    seg.append((b, 9.75))
    b = MB()
    serambi_azan(b, 1.42, 2.25, 1.6, 16, 0, 1, 1.0, 3, 0, 1.6)
    b.lathe([(1.18, 1.6), (1.16, 6.6)], 24, cap=False)
    seg.append((b, 15.75))
    b = MB()
    serambi_azan(b, 1.16, 1.85, 1.3, 16, 0, 1, .95, 3, 0, 1.3)
    b.lathe([(.92, 1.3), (.90, 4.7), (1.08, 4.8), (1.08, 5.0)], 20)
    for i in range(8):
        b.merge(MB().prism(tirus(0, .16, 2.6, 3.6, .3, 8), -.94, -.8, 0, 1), RZ(i * math.pi / 4))
    seg.append((b, 22.35))
    b = MB().lathe([(1.12, 0), (1.02, .25), (.62, 1.9), (.12, 4.0)], 20, mat=2)
    g = MB()
    mahkota(g, 3.9, .55)
    b.merge(ubah(g, 3))
    seg.append((b, 27.35))
    for i, (b, z) in enumerate(seg):
        put(b.mesh(nm('menara1829'), [M['lepa'], M['gelap'], M['batugelaplama'], M['emas']]), T((x, y, z)), t0=t0 + .30 * i, d=.45, mode='drop', amp=7, **AKHIR)


def masjid1829():
    x0, x1, y0, y1 = O
    h, p = 7.2, 5.0
    pn = [panel1829(p, h, hujung=k) for k in ((1, 0),) + ((0, 0),) + ((0, 1),)]
    pn = [pn[0]] + [pn[1]] * 6 + [pn[2]]
    for s, (ox, oy, dg) in enumerate(((x0, y0, 0), (x1, y0, 90), (x1, y1, 180), (x0, y1, 270))):
        for i in range(8):
            if s == 3 and i in (3, 4):                   # ruang portal di tengah muka barat
                continue
            put(pn[i], FR(ox, oy, dg) @ T((p * (i + .5), 0, 0)), t0=25.12 + .10 * s + .06 * i, d=.5, mode='rise', **AKHIR)
    # portal barat
    b = MB()
    P = rect(-5, 5, 0, h - .02).union(rect(-2.9, 2.9, 0, 9.28)).difference(tirus(0, 1.65, 0, 4.2, 2.2))
    b.prism(P, 0, .9)
    cincin_tirus(b, 0, 1.65, 0, 4.2, 2.2, .34, -.16, .3, 0)
    b.box(-2.98, 2.98, -.14, 1.0, 9.0, 9.3).box(-5, 5, -.12, 1.0, h - .3, h)
    b.box(-1.65, 1.65, .55, .62, 0, 3.6, 2).box(-1.65, 1.65, .50, .66, 3.6, 3.9, 0).box(-1.65, 1.65, .62, .66, 3.9, 6.5, 1)
    b.box(-.04, .04, .50, .56, 0, 3.6, 1)
    put(b.mesh('portal1829', [M['lepa'], M['gelap'], M['pintu']]), FR(x0, y1 - 20.0, 270), t0=25.5, d=.5, mode='rise', **AKHIR)
    # tiang, gerbang dan kubah: tiga baris dewan di selatan, satu baris di tiga sisi lain
    tg = tiang(.30, 3.5, 'batu707b', '', 12).mesh(nm('tiang'), [M['batu707b'], M['marmarputih'], M['batu707b']])
    # petak tepi lebih sempit: gerbang bermula di muka dalam dinding, bukan di muka luar; arah y direndahkan 1.5 cm di persilangan
    lp = ('lepa', 'lepa', 'lepa')
    gx, gy = [[petak_gerbang(w, 3.5, r, 2.55, z, .62, lp, 0, .24) for w, r in ((p - .8, 1.72), (p, 2.12))] for z in (6.5, 6.485)]
    tepi = lambda k: .4 if k == 0 else -.4 if k == 7 else 0
    G = lambda i, j: (x0 + p * i, y0 + p * j)
    dalam = lambda i, j: 1 <= i < 7 and 3 <= j < 7       # petak halaman
    for i in range(1, 8):
        for j in range(1, 8):
            if 1 < i < 7 and 3 < j < 7:
                continue
            put(tg, T((*G(i, j), 0)), t0=25.85 + .05 * j + .03 * i, d=.42, mode='rise', **AKHIR)
    for i in range(8):
        for j in range(1, 8):
            if not (dalam(i, j) and dalam(i, j - 1)):
                put(gx[0 if tepi(i) else 1], T((G(i, j)[0] + p / 2 + tepi(i), G(i, j)[1], 0)), t0=26.25 + .06 * j + .03 * i, d=.42, mode='drop', amp=3, **AKHIR)
    for i in range(1, 8):
        for j in range(8):
            if not (dalam(i, j) and dalam(i - 1, j)):
                put(gy[0 if tepi(j) else 1], FR(G(i, j)[0], G(i, j)[1] + p / 2 + tepi(j), 90), t0=26.35 + .06 * j + .03 * i, d=.42, mode='drop', amp=3, **AKHIR)
    kb = kubah1829()
    s_ = lambda k, n: .45 if k == n else 0               # papak tepi berakhir di dalam dinding
    pk = lambda i, j: MB().box(-p / 2 + s_(i, 0), p / 2 - s_(i, 7), -p / 2 + s_(j, 0), p / 2 - s_(j, 7), 6.45, 6.85).mesh(nm('papak'), [M['lepa']])
    n = 0
    for j in range(8):
        for i in range(8):
            if dalam(i, j):
                continue
            c = T((G(i, j)[0] + p / 2, G(i, j)[1] + p / 2, 0))
            t = 26.95 + .11 * j + .05 * i
            put(pk(i, j), c, t0=t - .25, d=.35, mode='drop', amp=2.5, **AKHIR)
            if not (i == 0 and j == 7):                  # tapak menara
                put(kb, c @ T((0, 0, 6.85)), t0=t, d=.46, mode='pop', **AKHIR)
            n += 1
    menara1829(x0 + 2.4, y1 - 2.4, 27.2)
    # kubah kecil mabrak an-naqah dan telaga di halaman
    b = MB()
    for f in range(4):
        b.merge(MB().prism(rect(-1.9, 1.9, 0, 3.7).difference(tirus(0, 1.25, 0, 1.9, 1.3)), -1.9, -1.45), RZ(f * math.pi / 2))
    b.box(-2.05, 2.05, -2.05, 2.05, 3.7, 3.95)
    b.lathe([(1.75, 3.95), (1.72, 4.4), (1.55, 4.95), (1.2, 5.45), (.7, 5.8), (.08, 6.0)], 24).lathe([(.06, 5.95), (.12, 6.1), (.05, 6.25), (.01, 6.7)], 7, mat=1)
    put(b.mesh('mabrak', [M['lepa'], M['emas']]), T((-4.5, .4, 0)), t0=28.3, d=.5, mode='pop', **AKHIR)
    b = MB().lathe([(1.25, 0), (1.25, .8), (1.35, .8), (1.35, .95), (.95, .95), (.95, .3)], 16, smooth=False).lathe([(.94, .32), (.94, .33)], 12, mat=1)
    put(b.mesh('telaga1829', [M['batu707b'], M['gelap']]), T((6.0, -2.0, 0)), t0=28.45, d=.4, mode='pop', **AKHIR)
    put(MB().box(x0 + .5, x1 - .5, y0 + .5, y1 - .5, -.4, .02).mesh('lantai1829', [M['atapliat']]), t0=24.97, d=.01, **AKHIR)


# ------------------------------------------------------------------ 1968: Raja Faisal
def masjid1968():
    x0, x1, y0, y1 = O
    yu = y1 + 10.0
    kl = {k: serong(MB().box(-1.25, 1.25, -.20, .02, 0, 3.35).box(-1.25, 1.25, -.26, .02, 3.35, 3.55, 1), -1.25, 1.25, 0, *k).mesh(nm('batu1968'), [M['batugelaplama'], M['lepa']]) for k in ((0, 0), (1, 0), (0, 1))}
    for s, (ox, oy, dg) in enumerate(((x0, y0, 0), (x1, y0, 90), (x0, y1, 270))):
        for i in range(16):
            u = 2.5 * (i + .5)
            if dg == 270 and 15 < u < 25:
                continue
            put(kl[(i == 0 and s < 2) * 1, (i == 15 and s != 1) * 1], FR(ox, oy, dg) @ T((u, 0, 0)), t0=30.10 + .045 * i + .05 * s, d=.4, mode='rise', **AKHIR)
    # portal baharu yang lebih tinggi
    b = MB()
    P = rect(-3.4, 3.4, 0, 10.38).difference(tirus(0, 2.0, 0, 5.2, 3.1))
    b.prism(P, -.75, .1)
    for w0, w1, y in ((0, .30, -.92), (.29, .62, -.84)):
        cincin_tirus(b, 0, 2.0, 0, 5.2, 3.1, w1, y, -.7, 0, w0)
    for s in (-1, 1):
        b.box(*sorted((s * 3.4, s * 5.0)), -.20, .02, 0, 3.35, 1).box(*sorted((s * 2.66, s * 3.46)), -.82, .1, 0, 3.35, 1)
    b.box(-3.6, 3.6, -.90, .16, 10.1, 10.4)
    for i in range(6):
        x = -3 + 1.2 * i
        b.prism(Polygon([(x - .34, 10.4), (x + .34, 10.4), (x + .38, 10.8), (x, 11.35), (x - .38, 10.8)]), -.85, -.6)
    put(b.mesh('portal1968', [M['lepa'], M['batugelaplama']]), FR(x0, y1 - 20.0, 270), t0=30.85, d=.5, mode='rise', **AKHIR)
    # sayap utara
    pn = {k: panel1829(5.0, 7.2, hujung=k) for k in ((0, 0), (1, 0), (0, 1))}
    for s, (ox, oy, dg, m) in enumerate(((x1, y1, 90, 2), (x1, yu, 180, 8), (x0, yu, 270, 2))):
        for i in range(m):
            F = FR(ox, oy, dg)
            mu, hu = (i == 0 and s > 0) * 1, (i == m - 1 and s < 2) * 1
            put(pn[mu, hu], F @ T((5.0 * (i + .5), 0, 0)), t0=30.70 + .06 * i + .05 * (2 - s), d=.45, mode='rise', **AKHIR)
            for k in (0, 1):
                put(kl[mu * (k == 0), hu * (k == 1)], F @ T((5.0 * i + 1.25 + 2.5 * k, 0, 0)), t0=31.10 + .06 * i, d=.4, mode='rise', **AKHIR)
    for i in range(8):
        put(MB().box(x0 + 5 * i + .1, x0 + 5 * i + 5, y1, yu - .5, 6.4, 6.85).mesh(nm('bumbung1968'), [M['lepa']]), t0=31.25 + .05 * i, d=.4, mode='drop', amp=3, **AKHIR)


def build():
    masjid622()
    tapak()
    kiblat2H()
    masjid706()
    masjid1829()
    masjid1968()
