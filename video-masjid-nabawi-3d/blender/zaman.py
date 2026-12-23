"""Zaman awal: masjid pertama 622 M, pembesaran 7 H, binaan batu zaman al-Walid 707 M dengan empat menara,
dan dewan Uthmaniyah 1849-1860. Tiada manusia digambarkan; hanya bangunan.

Kedudukan mengikut peta sebenar; susun atur dalaman zaman lama ialah tafsiran berdasarkan ukuran yang direkodkan."""
import math
import numpy as np
from geo import *
from bahan import M

T, RZ, RX, RY = Matrix.Translation, lambda a: Matrix.Rotation(a, 4, 'Z'), lambda a: Matrix.Rotation(a, 4, 'X'), lambda a: Matrix.Rotation(a, 4, 'Y')
S3 = lambda x, y=None, z=None: Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))
H1 = 3.6                                                 # tinggi dinding masjid pertama
A = (-8.0, 22.0, 34.0, 69.5)                             # 622: 30 x 35.5 m
B = (-28.0, 22.0, 34.0, 84.0)                            # 7 H: 50 x 50 m
W = (-43.5, 40.5, 14.7, 114.7)                           # 707: 84 x 100 m
O = (-49.3, 45.5, 14.7, 70.5)                            # dewan Uthmaniyah
KUBAH = (30.0, 40.6)                                     # pusat Kubah Hijau (peta)


def kotak(x0, x1, y0, y1, z0, z1, mat, **k):
    return put(MB().box(x0, x1, y0, y1, z0, z1).mesh(nm('kotak'), [M[mat]]), **k)


def dinding(ox, oy, deg, L, h, th, mats, pintu=(), hc=.3, blk=2.4, tf=None, dasar=0.0, t1=None, d=.38, amp=1.6, z0=0.0, d1=.7, mode1='sink', c=.022):
    """Dinding berlapis. pintu = [(x tengah, lebar, tinggi, gerbang?)]. tf(u, z) = masa mendarat. mats = (bawah, atas)."""
    P = rect(0, L, z0, z0 + h)
    for cx, w, hh, gb in pintu:
        P = P.difference(arch_poly(cx, w / 2, z0, z0 + hh - w / 2, 14) if gb else rect(cx - w / 2, cx + w / 2, z0, z0 + hh))
    F = FR(ox, oy, deg)
    for i, (p, k) in enumerate(courses(P, hc, blk, z0, seed=int(ox + oy))):
        x0, zz0, x1, zz1 = p.bounds
        j = (rnd(ox, i, 3) - .5) * th * .035
        me = MB().prism(p, j, th + j * .5, c).mesh(nm('bata'), [M[mats[0] if zz0 < dasar - .01 else mats[1]]])
        put(me, F, F @ Vector(((x0 + x1) / 2, th / 2, zz0)), tf((x0 + x1) / 2 / L, zz0) + .10 * rnd(i, oy), d, 'drop', amp, t1, d1, mode1)


# ------------------------------------------------------------------ 622 M
def batang_mesh(h, r0=.21, r1=.17, seed=0):
    b = MB()
    n = 12
    prof = [(r0 * 1.25, 0), (r0 * 1.2, .12)]
    for i in range(n):                                   # parut pelepah: gelang bertingkat
        z = .12 + (h - .2) * i / n
        r = r0 + (r1 - r0) * i / n
        prof += [(r * 1.10, z + .02), (r * .96, z + (h - .2) / n * .92)]
    prof += [(r1, h)]
    b.lathe(prof, 10, phase=seed, smooth=False)
    return b.mesh(nm('batang'), [M['batang']])


def pelepah_mesh(L, seed, mat='pelepah'):
    """Satu pelepah kering: tulang tengah dan dua barisan daun."""
    q = np.random.default_rng(seed)
    b = MB().beam((0, 0, .03), (L, 0, .05), .035, 4, 0, .012)
    for i in range(26):
        u = .10 + .88 * i / 25
        w = .62 * math.sin(math.pi * min(1, u * .9 + .12)) + .12
        for s in (-1, 1):
            x = L * u
            a = q.uniform(.35, .62)
            tip = (x + w * math.cos(a) * .9, s * w * 1.05, .02 + q.uniform(-.03, .05))
            b.add([(x - .05, 0, .05), (x + .06, 0, .05), tip], [(0, 1, 2) if s > 0 else (1, 0, 2)], False, 0)
    return b


def tikar_pelepah(seed, wx=2.5, wy=2.3):
    b = MB().box(-wx / 2, wx / 2, -wy / 2, wy / 2, 0, .05, 1)
    q = np.random.default_rng(seed)
    for i in range(6):
        y = -wy / 2 + wy * (i + .5) / 6
        f = pelepah_mesh(wx * 1.12, seed * 10 + i)
        sg = 1 if i % 2 else -1
        b.merge(f, T((-sg * wx * .56, y, .06 + .012 * i)) @ RZ(0 if sg > 0 else math.pi) @ RZ(q.uniform(-.05, .05)))
    return b.mesh(nm('tikar'), [M['pelepah'], M['tikar']])


def serambi(xs, ys, h, t0, dt, t1=None, tr=None, d1=.6, tm=.85, sm=1.0, mode1='sink'):
    """Serambi: tiang batang kurma, rasuk, kasau dan bumbung pelepah."""
    bm = [batang_mesh(h, seed=i) for i in range(4)]
    n = 0
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            t = t0 + dt * n
            put(bm[(i + j) % 4], T((x + .1 * (rnd(i, j) - .5), y, 0)) @ RZ(rnd(i, j) * 6), t0=t, d=.42, mode='drop', amp=2.4, t1=t1, d1=d1, mode1=mode1)
            n += 1
    ta = t0 + dt * n * .72 if tr is None else tr
    x0, x1 = xs[0] - 1.3, xs[-1] + 1.3
    for j, y in enumerate(ys):
        put(MB().beam((x0, y, h + .10), (x1, y, h + .10), .13, 8, 0, .11).mesh(nm('rasuk'), [M['kayu']]), t0=ta + .12 * j, d=.4, mode='drop', amp=1.8, t1=t1, d1=d1, mode1=mode1)
    y0, y1 = min(ys) - 1.4, max(ys) + 1.4
    m = int((x1 - x0) / .95)
    for i in range(m + 1):
        x = x0 + (x1 - x0) * i / m
        put(MB().beam((x, y0, h + .26), (x, y1, h + .26), .07, 6).mesh(nm('kasau'), [M['batang']]), t0=ta + .35 + .028 * i * sm, d=.34, mode='drop', amp=1.4, t1=t1, d1=d1, mode1=mode1)
    ms = [tikar_pelepah(s) for s in range(5)]
    nx, ny = max(1, round((x1 - x0) / 2.35)), max(1, round((y1 - y0) / 2.0))
    for i in range(nx):
        for j in range(ny):
            p = (x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny, h + .34 + .02 * ((i + j) % 2))
            put(ms[(i * 3 + j) % 5], T(p) @ RZ(math.pi * ((i + j) % 2) + .06 * (rnd(i, j) - .5)), t0=ta + tm + (.055 * i + .05 * j) * sm, d=.42, mode='drop', amp=2.2, t1=t1, d1=d1, mode1=mode1)


def bilik(x, y, w, l, t0, t1, deg=0, h=2.5):
    """Bilik kecil bata lumpur di luar dinding, dari luar sahaja."""
    b = MB()
    b.prism(rect(0, l, 0, h).difference(rect(l * .4, l * .4 + .9, 0, 1.85)), 0, .4, .02, 0)
    b.box(0, .4, .4, w, 0, h, 0).box(l - .4, l, .4, w, 0, h, 0).box(0, l, w - .4, w, 0, h, 0)
    b.box(l * .4 + .02, l * .4 + .88, .22, .26, 0, 1.85, 2)
    for i in range(int(l / .55) + 1):
        b.beam((.1 + i * .55, -.25, h + .06), (.1 + i * .55, w + .25, h + .06), .055, 5, 3)
    b.box(-.12, l + .12, -.12, w + .12, h + .1, h + .24, 1)
    put(b.mesh(nm('bilik'), [M['lumpur'], M['tikar'], M['kain'], M['batang']]), FR(x, y, deg), t0=t0, d=.6, mode='rise', t1=t1, d1=.01)


def masjid622():
    x0, x1, y0, y1 = A
    L, D = x1 - x0, y1 - y0
    end, D1 = 15.35, .7                                  # bahagian yang dibuka untuk pembesaran 7 H: dipudarkan serentak
    ti = lambda k0: (lambda u, z: (.55 + 1.5 * k0 + .9 * u + z * .30) if z < 1.19 else 2.35 + (z - 1.2) / 2.4 * 3.5 + .55 * u + .22 * k0)
    ms = ('asasbatu', 'lumpur')
    dinding(x0, y0, 0, L, H1, .8, ms, [(13.5, 2.0, 2.6, False)], tf=ti(0), dasar=1.2, blk=2.2, amp=1.3, t1=19.97, d1=.01)
    dinding(x1, y0, 90, D, H1, .8, ms, [(10.0, 1.8, 2.6, False)], tf=ti(.25), dasar=1.2, blk=2.2, amp=1.3, t1=19.97, d1=.01)
    dinding(x1, y1, 180, L, H1, .8, ms, tf=ti(.5), dasar=1.2, blk=2.2, amp=1.3, t1=end, d1=D1, mode1='pudar')
    dinding(x0, y1, 270, D, H1, .8, ms, [(16.5, 1.8, 2.6, False)], tf=ti(.75), dasar=1.2, blk=2.2, amp=1.3, t1=end, d1=D1, mode1='pudar')
    for fx, w, a in ((x0 + 13.5, 2.0, 0), ):
        kotak(fx - w / 2 - .5, fx + w / 2 + .5, y0 - .06, y0 + .86, 2.6, 2.82, 'kayu', t0=5.2, d=.4, amp=1.5, t1=19.97, d1=.01)
    kotak(x1 - .86, x1 + .06, y0 + 8.6, y0 + 11.4, 2.6, 2.82, 'kayu', t0=5.3, d=.4, amp=1.5, t1=19.97, d1=.01)
    kotak(x0 - .06, x0 + .86, y1 - 17.9, y1 - 15.1, 2.6, 2.82, 'kayu', t0=5.4, d=.4, amp=1.5, t1=end, d1=D1, mode1='pudar')
    for ox, oy, dg, ln, t, t1 in ((x0, y0, 0, L, 6.35, 19.97), (x1, y0, 90, D, 6.5, 19.97), (x1, y1, 180, L, 6.65, end), (x0, y1, 270, D, 6.8, end)):
        put(kemuncak(ln), FR(ox, oy, dg, H1), t0=t, d=.4, mode='rise', t1=t1, d1=.01 if t1 > 19 else D1, mode1='sink' if t1 > 19 else 'pudar')
    # serambi di utara: kiblat pertama menghala Baitulmaqdis
    serambi([x0 + 2.6 + i * (L - 5.2) / 5 for i in range(6)], [y1 - 2.4, y1 - 6.7, y1 - 11.0], H1 - .35, 8.05, .145, end, 10.85, d1=D1, tm=1.35, sm=1.35, mode1='pudar')
    bilik(x1 + 5.2, y0 + 1.6, 5.0, 4.4, 5.6, 19.97, 90)
    bilik(x1 + 5.2, y0 + 12.4, 5.0, 4.4, 6.0, 19.97, 90)


def kemuncak(L, th=.8):
    """Lapisan lepa lumpur yang membulat di atas dinding."""
    n = max(2, int(L / 1.1))
    pf = [(-.05, 0), (-.04, .07), (.12, .16), (th / 2, .19), (th - .12, .16), (th + .04, .07), (th + .05, 0)]
    V, F, m = [], [], len(pf)
    for i in range(n + 1):
        for y, z in pf:
            V.append((L * i / n, y, z + .035 * (rnd(i, y) - .5) * (z > 0)))
    for i in range(n):
        for j in range(m - 1):
            F.append((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1))
    F += [tuple(range(m)), tuple(range(n * m + m - 1, n * m - 1, -1))]
    return MB().add(V, F, True, 0).mesh(nm('lepalumpur'), [M['tikarlumpur']])


def bahan_tapak():
    """Longgokan bata lumpur, batu, batang kurma dan tikar di tapak (ditarik apabila siap)."""
    q = np.random.default_rng(8)
    for x, y, a in ((-14, 40, .1), (-15.5, 47, -.15), (2, 28.5, .06), (15, 29.2, -.1), (-13, 57, .3), (27.5, 60, .2)):
        b = MB()
        for i in range(7):
            for j in range(4):
                for z in range(int(3 + 3 * rnd(x, i, j) + (2 if 1 < i < 5 else 0))):
                    b.box(i * .46 - 1.6, i * .46 - 1.18, j * .46 - .9, j * .46 - .48, z * .17, z * .17 + .155)
        put(b.mesh(nm('longgok'), [M['lumpur']]), T((x, y, 0)) @ RZ(a), t0=.05, d=.05, mode='pop', t1=6.2 + .4 * rnd(x), d1=.6)
    for x, y in ((-17, 35), (10, 26.8), (-12, 65)):
        b = MB()
        for i in range(26):
            r = q.uniform(.22, .5)
            a, d = q.uniform(0, 6.28), 1.7 * q.uniform() ** .5
            b.lathe([(r * .7, 0), (r, r * .4), (r * .75, r * .95), (r * .2, r * 1.15)], 6, d * math.cos(a), d * math.sin(a), smooth=False, phase=a)
        put(b.mesh(nm('batu'), [M['asasbatu']]), T((x, y, 0)), t0=.05, d=.05, mode='pop', t1=3.0 + rnd(x), d1=.6)
    for x, y, a in ((11.4, 54.6, .28), (-1.8, 50.5, .5), (-20, 52, 1.2)):
        b = MB()
        for z in range(3):
            for i in range(5 - z):
                b.beam((-1.7, (i + z / 2) * .44, .22 + z * .38), (1.7 + .3 * rnd(i, z), (i + z / 2) * .44, .22 + z * .38), .2, 8, 0, .17)
        put(b.mesh(nm('balak'), [M['batang']]), T((x, y, 0)) @ RZ(a), t0=5.4 + .2 * rnd(x), d=.4, amp=2, t1=8.4 + .8 * rnd(y), d1=.5)


# ------------------------------------------------------------------ 7 Hijrah
def masjid7H():
    x0, x1, y0, y1 = B
    ax0, _, _, ay1 = A
    end = 19.97
    ms = ('asasbatu', 'lumpur')
    sp = lambda k0, dr=1: (lambda u, z: 15.75 + .5 * k0 + z / 3.6 * 1.25 + .55 * (u if dr > 0 else 1 - u))
    dinding(x0, y0, 0, ax0 - x0, H1, .8, ms, tf=sp(0, -1), dasar=1.2, amp=1.8, t1=end, d1=.01, blk=2.6)
    dinding(x1, ay1, 90, y1 - ay1, H1, .8, ms, tf=sp(.1), dasar=1.2, amp=1.8, t1=end, d1=.01, blk=2.6)
    dinding(x1, y1, 180, x1 - x0, H1, .8, ms, [(24, 2.0, 2.6, False)], tf=sp(.5), dasar=1.2, amp=1.8, t1=end, d1=.01, blk=2.6)
    dinding(x0, y1, 270, y1 - y0, H1, .8, ms, [(26, 2.0, 2.6, False)], tf=sp(.8), dasar=1.2, amp=1.8, t1=end, d1=.01, blk=2.6)
    for ox, oy, dg, ln, t in ((x0, y0, 0, ax0 - x0, 17.6), (x1, ay1, 90, y1 - ay1, 17.6), (x1, y1, 180, x1 - x0, 17.75), (x0, y1, 270, y1 - y0, 17.9)):
        put(kemuncak(ln), FR(ox, oy, dg, H1), t0=t, d=.35, mode='rise', t1=end, d1=.01)
    # kiblat kini ke selatan: serambi utama di selatan, serambi suffah kecil di timur laut
    serambi([x0 + 2.8 + i * (x1 - x0 - 5.6) / 9 for i in range(10)], [y0 + 2.6, y0 + 7.0, y0 + 11.4], H1 - .35, 16.5, .034, end, 17.35, d1=.01)
    serambi([4.5, 9.4, 14.3, 19.2], [y1 - 2.4, y1 - 6.4], H1 - .35, 17.3, .06, end, 17.9, d1=.01)
    for i in range(6):
        bilik(x1 + 5.2, y0 + 17.4 + i * 5.0, 5.0, 4.2, 16.4 + .16 * i, 19.97, 90)


# ------------------------------------------------------------------ gerbang dan tiang
def tiang(r, h, mat, kap, n=14):
    """Tiang dengan tapak dan kepala. h = hingga bawah gerbang."""
    b = MB()
    b.box(-r * 1.6, r * 1.6, -r * 1.6, r * 1.6, 0, .22, 1)
    b.lathe([(r * 1.5, .22), (r * 1.5, .32), (r * 1.15, .48), (r * 1.15, .54)], n, mat=1)
    b.lathe([(r, .54), (r * .93, h - .95)], n, mat=0, cap=False)
    b.lathe([(r * 1.05, h - .95), (r * 1.12, h - .88), (r, h - .80), (r * 1.10, h - .55), (r * 1.55, h - .28), (r * 1.6, h - .24)], n, mat=2)
    b.box(-r * 1.75, r * 1.75, -r * 1.75, r * 1.75, h - .24, h, 1)
    return b


def lengkung(w, zs, r, rise, n=22):
    """Titik lengkung (dari kanan ke kiri): bulat jika rise = r, tirus jika lebih."""
    if rise <= r * 1.02:
        return [(r * math.cos(math.pi * i / n), zs + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    R = (r * r + rise * rise) / (2 * r)                  # dua lengkok bertemu di puncak
    a1 = math.asin(rise / R)
    h = n // 2
    q = [(r - R + R * math.cos(a1 * i / h), zs + R * math.sin(a1 * i / h)) for i in range(h + 1)]
    return q + [(-x, z) for x, z in q[-2::-1]]


def petak_gerbang(w, zs, r, rise, top, th, mats, belang=0, bibir=.42):
    """Satu petak dinding di atas gerbang: tepi x = -w/2..w/2, z dari zs ke top. mats: 0 dinding, 1/2 batu gerbang."""
    q = lengkung(w, zs, r, rise)
    P = Polygon([(w / 2, zs), (w / 2, top), (-w / 2, top), (-w / 2, zs)] + q[::-1]).buffer(0)
    b = MB()
    for p in polys(P):
        b.prism(p, -th / 2, th / 2, 0, 0)
    n = len(q) - 1
    cx, cz = 0, zs + rise * .15
    if bibir:
        for i in range(n):
            (ax, az), (bx, bz) = q[i], q[i + 1]
            def o(x, z):
                L = math.hypot(x - cx, z - cz) or 1
                return x + (x - cx) / L * bibir, z + (z - cz) / L * bibir
            pg = Polygon([(ax, az), (bx, bz), o(bx, bz), o(ax, az)])
            b.prism(pg, -th / 2 - .05, th / 2 + .05, 0, 1 + (i // max(1, belang)) % 2 if belang else 1)
    return b.mesh(nm('gerbang'), [M[m] for m in mats])


def gerigi(L, step, w, h, th, mat, jenis='tangga', z=0.0):
    """Barisan gerigi atas dinding sepanjang x = 0..L."""
    b = MB()
    n = max(1, round(L / step))
    for i in range(n):
        x = L * (i + .5) / n
        if jenis == 'tangga':
            b.box(x - w / 2, x + w / 2, 0, th, z, z + h * .55).box(x - w / 4, x + w / 4, 0, th, z + h * .55, z + h)
        else:                                            # bentuk daun
            P = Polygon([(x - w * .42, z), (x + w * .42, z), (x + w * .5, z + h * .42), (x + w * .28, z + h * .7), (x, z + h), (x - w * .28, z + h * .7), (x - w * .5, z + h * .42)])
            b.prism(P, 0, th)
    return b.mesh(nm('gerigi'), [M[mat]], lampu=lambda x, y, z: .34)


# ------------------------------------------------------------------ 707 M: al-Walid
def menara_walid(x, y, t0, t1):
    a, n, hs = 2.15, 9, 2.75
    for i in range(n):
        s = a - .035 * i
        b = MB()
        P = rect(-s, s, 0, hs)
        for f in range(4):
            w = i in (2, 5, 8)
            q = P if f % 2 == 0 else rect(-s + .44, s - .44, 0, hs)
            q = q.difference(arch_poly(0, .30, .75, 1.55, 10)) if w else q
            b.merge(MB().prism(q, -s, -s + .45, .03), RZ(f * math.pi / 2))
            if w:
                b.merge(MB().box(-.32, .32, -s + .3, -s + .34, .7, 2.0, 1), RZ(f * math.pi / 2))
        if i % 3 == 2:
            b.box(-s - .16, s + .16, -s - .16, s + .16, hs - .34, hs, 2)
        put(b.mesh(nm('menara707'), [M['batu707'], M['gelap'], M['batu707b']]), T((x, y, i * hs)), t0=t0 + .17 * i, d=.42, mode='drop', amp=6, t1=t1, d1=.02)
    z = n * hs
    b = MB().box(-2.5, 2.5, -2.5, 2.5, 0, .3).box(-2.25, 2.25, -2.25, 2.25, -.35, 0)
    for f in range(4):
        b.merge(MB().box(-2.5, 2.5, -2.5, -2.3, .3, 1.15), RZ(f * math.pi / 2))
        for u in (-1.9, -.65, .65, 1.9):
            b.merge(MB().box(u - .3, u + .3, -2.5, -2.3, 1.15, 1.7), RZ(f * math.pi / 2))
        b.merge(MB().box(-1.15, -.85, -1.15, -.85, .3, 3.0), RZ(f * math.pi / 2))
    b.box(-1.3, 1.3, -1.3, 1.3, 3.0, 3.35)
    b.lathe([(1.2, 3.35), (1.18, 3.8), (.95, 4.4), (.5, 4.85), (.08, 5.1)], 16)
    put(b.mesh(nm('menara707'), [M['batu707']]), T((x, y, z)), t0=t0 + .17 * n, d=.5, mode='drop', amp=6, t1=t1, d1=.02)


def masjid707():
    x0, x1, y0, y1 = W
    L, D, h = x1 - x0, y1 - y0, 10.35
    end = 34.97
    ms = ('batu707b', 'batu707')
    sp = lambda k0: (lambda u, z: 20.95 + .30 * k0 + z / h * 2.35 + .45 * u)
    kw = dict(dasar=2.2, hc=1.15, blk=5.0, amp=3.5, d=.42, t1=end, d1=.01, c=.03)
    dinding(x0, y0, 0, L, h, 1.1, ms, tf=sp(0), **kw)
    dinding(x1, y0, 90, D, h, 1.1, ms, [(21.5, 3.2, 5.6, True), (43, 2.8, 5.2, True)], tf=sp(1), **kw)
    dinding(x1, y1, 180, L, h, 1.1, ms, [(22, 3.0, 5.4, True), (42, 3.2, 5.8, True), (62, 3.0, 5.4, True)], tf=sp(2), **kw)
    dinding(x0, y1, 270, D, h, 1.1, ms, [(58, 3.2, 5.6, True), (91, 3.4, 5.8, True)], tf=sp(3), **kw)
    for i, (ox, oy, dg, ln) in enumerate(((x0, y0, 0, L), (x1, y0, 90, D), (x1, y1, 180, L), (x0, y1, 270, D))):
        F = FR(ox, oy, dg, h)
        m = 6
        g = gerigi(ln / m, 1.6, 1.15, 1.35, .45, 'batu707b')
        for j in range(m):
            put(g, F @ T((ln / m * j, 0, 0)), t0=23.55 + .06 * j + .12 * i, d=.4, mode='rise', t1=end, d1=.01)
    # serambi menghadap halaman
    cx0, cx1, cy0, cy1 = -23.7, 25.7, 49.4, 94.7
    bx, by = (cx1 - cx0) / 10, (cy1 - cy0) / 9
    tg = tiang(.42, 4.7, 'batu707b', '', 12).mesh(nm('tiang'), [M['batu707b'], M['batu707'], M['batu707b']])
    gx = petak_gerbang(bx, 4.7, bx / 2 - .5, bx / 2 - .5, 8.6, .8, ('batu707', 'batu707b', 'batumerah'), 2)
    gy = petak_gerbang(by, 4.7, by / 2 - .5, by / 2 - .5, 8.6, .8, ('batu707', 'batu707b', 'batumerah'), 2)
    n = 0
    sides = ((cx0, cy0, 0, 10, bx, gx), (cx1, cy0, 90, 9, by, gy), (cx1, cy1, 180, 10, bx, gx), (cx0, cy1, 270, 9, by, gy))
    for si, (ox, oy, dg, m, bb, g) in enumerate(sides):
        for row in range(3):
            F = FR(ox, oy, dg) @ T((0, -row * 5.0, 0))
            for i in range(m + (1 if row == 0 else 0)):
                t = 21.5 + .045 * i + .22 * si + .3 * row
                put(tg, F @ T((bb * i, 0, 0)), t0=t, d=.42, mode='rise', t1=end, d1=.01)
            for i in range(m):
                put(g, F @ T((bb * (i + .5), 0, 0)), t0=22.0 + .06 * i + .25 * si + .3 * row, d=.45, mode='drop', amp=3, t1=end, d1=.01)
            n += 1
    # bumbung: jalur rasuk jati dan papak liat
    def papak(a0, a1, b0, b1, t):
        b = MB().box(a0, a1 - .02, b0, b1, 8.95, 9.35, 0)
        for i in range(int((b1 - b0) / 1.6)):
            b.box(a0, a1, b0 + .4 + i * 1.6, b0 + .7 + i * 1.6, 8.6, 8.95, 1)
        put(b.mesh(nm('papak'), [M['atapliat'], M['jati']]), t0=t, d=.5, mode='drop', amp=4.5, t1=end, d1=.01)
    m = 17
    for i in range(m):
        a = x0 + 1.0 + (L - 2.0) * i / m
        papak(a, a + (L - 2.0) / m, y0 + 1.0, cy0 + .4, 22.9 + .055 * i)
        papak(a, a + (L - 2.0) / m, cy1 - .4, y1 - 1.0, 23.5 + .045 * i)
    for i in range(9):
        a = cy0 + .4 + (cy1 - cy0 - .8) * i / 9
        papak(x0 + 1.0, cx0 + .4, a, a + (cy1 - cy0 - .8) / 9, 23.2 + .06 * i)
        papak(cx1 - .4, x1 - 1.0, a, a + (cy1 - cy0 - .8) / 9, 23.3 + .06 * i)
    for (F, ln) in ((FR(cx0, cy0 - .4, 0, 8.6), cx1 - cx0), (FR(cx1 + .4, cy0, 90, 8.6), cy1 - cy0), (FR(cx1, cy1 + .4, 180, 8.6), cx1 - cx0), (FR(cx0 - .4, cy1, 270, 8.6), cy1 - cy0)):
        g = MB().box(0, ln, -.15, .75, .0, .75).merge(_mb(gerigi, ln, 1.6, 1.0, .8, .4)).mesh(nm('gerigi'), [M['batu707b']])
        put(g, F, t0=24.2, d=.45, mode='drop', amp=3, t1=end, d1=.01)
    for i, (x, y) in enumerate(((38.2, 17.2), (-41.2, 17.2), (-41.2, 112.2), (38.2, 112.2))):
        menara_walid(x, y, 23.80 + .30 * i, 30.6 if i == 0 else end)
    # tangga keliling asas menara tidak dibuat; lantai halaman pasir
    put(MB().box(x0 + .5, x1 - .5, y0 + .5, y1 - .5, -.4, .015).mesh('lantai707', [M['atapliat']]), t0=19.97, d=.01, t1=34.97, d1=.01)


def _mb(fn, L, step, w, h, th):
    """Versi MB bagi gerigi tangga untuk digabungkan (z bermula .75)."""
    b = MB()
    n = max(1, round(L / step))
    for i in range(n):
        x = L * (i + .5) / n
        b.box(x - w / 2, x + w / 2, 0, th, .75, .75 + h * .55).box(x - w / 4, x + w / 4, 0, th, .75 + h * .55, .75 + h)
    return b


def garis707():
    """Garis pelan bercahaya 84 x 100 m sebelum dinding naik."""
    x0, x1, y0, y1 = W
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    acc, tot = 0, 2 * (x1 - x0 + y1 - y0)
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        put(MB().box(0, L, -.22, .22, 0, .12).mesh(nm('kapur'), [M['kapur']]), FR(a[0], a[1], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), .05),
            t0=20.05 + .8 * acc / tot, d=.9 * L / tot + .05, mode='growl', t1=22.4, d1=.4)
        acc += L


# ------------------------------------------------------------------ 1849-1860: Sultan Abdulmajid
def kubah_kecil():
    b = MB()
    b.lathe([(2.42, 0), (2.42, .55), (2.2, .62)], 8, mat=1, smooth=False, phase=math.pi / 8)
    b.lathe([(2.12, .62), (2.1, .95), (1.98, 1.4), (1.72, 1.9), (1.3, 2.35), (.75, 2.68), (.12, 2.86)], 20, mat=0)
    b.lathe([(.07, 2.8), (.14, 3.0), (.05, 3.15), (.10, 3.3), (.01, 3.6)], 7, mat=2)
    return b.mesh(nm('kubahkecil'), [M['plumbum'], M['lepa'], M['emas']], lampu=lambda x, y, z: (.34 - .16 * y / 2.4) * math.exp(-z / 3.4) + .05)


def masjid1860(t_end=None):
    x0, x1, y0, y1 = O
    nx, ny = 17, 10
    bx, by = (x1 - x0) / nx, (y1 - y0) / ny
    zs, top = 5.3, 10.2
    tg = tiang(.36, zs, 'tiangmerah', '', 14).mesh(nm('tiang'), [M['tiangmerah'], M['marmarputih'], M['emas']], lampu=lambda x, y, z: .55 * math.exp(-z / 3))
    r = bx / 2 - .42
    gx = petak_gerbang(bx, zs, r, r * 1.22, top, .75, ('batumerah', 'marmarputih', 'batumerah'), 2, .5)
    gy = petak_gerbang(by, zs, r, r * 1.22, top, .75, ('batumerah', 'marmarputih', 'batumerah'), 2, .5)
    kb = kubah_kecil()
    pk = MB().box(-bx / 2, bx / 2, -by / 2, by / 2, top - .35, top).mesh(nm('papak'), [M['lepa']])
    gd = KUBAH
    for j in range(ny + 1):                              # j = 0 di hadapan (utara, menghadap halaman)
        y = y1 - by * j
        if y < y0 + .5:
            break
        for i in range(nx + 1):
            x = x0 + bx * i
            c = abs(i - nx / 2)
            put(tg, T((x, y, 0)), t0=35.02 + .10 * j + .035 * c, d=.45, mode='rise')
            if i < nx:
                put(gx, T((x + bx / 2, y, 0)), t0=35.55 + .11 * j + .05 * abs(i + .5 - nx / 2), d=.42, mode='drop', amp=3.2)
            if j < ny and (j < 3 or i in (0, nx)):
                put(gy, FR(x, y - by / 2, 90), t0=35.8 + .11 * j + .05 * c, d=.42, mode='drop', amp=3.2)
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + bx * (i + .5), y1 - by * (j + .5)
            t = 36.55 + .13 * j + .055 * abs(i + .5 - nx / 2)
            put(pk, T((x, y, 0)), t0=t - .35, d=.35, mode='drop', amp=2.5)
            if math.hypot(x - gd[0], y - gd[1]) < 10.6 or math.hypot(x - 7.9, y - 29.6) < 6.4:
                continue
            put(kb, T((x, y, top)), t0=t, d=.46, mode='pop')
    F = FR(x0, y1 + .35, 0, top)
    b = MB().box(0, x1 - x0, -.5, .15, 0, .35).mesh(nm('kornis'), [M['marmarputih']])
    put(b, F, t0=37.2, d=.4, mode='drop', amp=2)
    g = gerigi((x1 - x0) / 4, .95, .72, 1.0, .25, 'marmarputih', 'daun')
    for j in range(4):
        put(g, F @ T(((x1 - x0) / 4 * j, -.35, .35)), t0=37.4 + .08 * j, d=.4, mode='rise')
    # dinding luar selatan, timur, barat (batu merah jambu)
    lam = lambda x, y, z: .85 * math.exp(-z / 4.5) + .10
    X0, X1 = x0 - 1.4, x1 + 1.4
    put(MB().box(X0, X1, y0 - .9, y0, 0, 12.4).mesh(nm('dinding'), [M['granit']], lampu=lam), t0=35.02, d=.6, mode='grow')
    for xx in (X0, X1 - .9):
        put(MB().box(xx, xx + .9, y0, y1, 0, 12.4).mesh(nm('dinding'), [M['granit']], lampu=lam), t0=35.02, d=.6, mode='grow')
    for (ox, oy, dg, ln) in ((X0, y0 - .9, 0, X1 - X0), (X1, y0 - .9, 90, y1 - y0 + .9), (X0, y1, 270, y1 - y0 + .9)):
        m = 4
        g = gerigi(ln / m, .95, .72, 1.0, .25, 'granitpucat', 'daun')
        for j in range(m):
            put(g, FR(ox, oy, dg, 12.4) @ T((ln / m * j, .1, 0)), t0=35.4, d=.4, mode='rise')
    put(MB().box(x0, x1, y0, y1 + .9, -.2, .07).mesh('lantai1860', [M['marmarputih']], lampu=lambda x, y, z: .3), t0=34.97, d=.01)
    # dinding bilik di bawah Kubah Hijau (dari luar sahaja)
    kx, ky = KUBAH
    b = MB().box(kx - 8.4, kx + 8.4, ky - 8.4, ky + 8.4, 0, 10.45)
    for f in range(4):
        B = T((kx, ky, 0)) @ RZ(f * math.pi / 2)
        b.merge(MB().box(-8.5, 8.5, -8.55, -8.3, 0, .8, 1).box(-8.5, 8.5, -8.6, -8.3, 6.6, 7.0, 1), B)
        for x in (-5.4, 0, 5.4):
            for p in polys(arch_poly(x, 2.0, .8, 4.2, 14).difference(arch_poly(x, 1.7, .7, 4.2, 14))):
                b.merge(MB().prism(p, -8.55, -8.3, 0, 1), B)
    put(b.mesh('bilikkubah', [M['lepa'], M['granitpucat']]), t0=30.3, d=.01)


def build():
    masjid622()
    bahan_tapak()
    masjid7H()
    garis707()
    masjid707()
    masjid1860()
