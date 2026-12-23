"""Perkakas binaan bersama: dinding berlapis, serambi batang kurma, tiang, gerbang, gerigi, hiasan puncak dan serambi menara."""
import math
import numpy as np
from shapely.geometry import Point, Polygon, box as sbox
from shapely.ops import unary_union
from geo import *
from bahan import M

T, RZ, RX, RY = Matrix.Translation, lambda a: Matrix.Rotation(a, 4, 'Z'), lambda a: Matrix.Rotation(a, 4, 'X'), lambda a: Matrix.Rotation(a, 4, 'Y')
S3 = lambda x, y=None, z=None: Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))


def kotak(x0, x1, y0, y1, z0, z1, mat, **k):
    return put(MB().box(x0, x1, y0, y1, z0, z1).mesh(nm('kotak'), [M[mat]]), **k)


def serong(b, a=None, c=None, y0=0.0, sa=1, sc=1):
    """Potong hujung dinding 45 darjah di penjuru: bucu di x = a (mula) dan x = c (hujung) dianjak mengikut kedalaman, supaya muka
    dua dinding yang bertemu tidak pernah sesatah. sa/sc: 1 = penjuru, -1 = sambungan yang mengisi serong dinding lama, 0 = tegak."""
    xs = [p[0] for p in b.v]
    w = .9 * (max(xs) - min(xs))
    a, c = a if sa else None, c if sc else None
    b.v = [(x + sa * min(y - y0, w) if a is not None and abs(x - a) < 1e-4 else x - sc * min(y - y0, w) if c is not None and abs(x - c) < 1e-4 else x, y, z) for x, y, z in b.v]
    return b


def dinding(ox, oy, deg, L, h, th, mats, pintu=(), hc=.3, blk=2.4, tf=None, dasar=0.0, t1=None, d=.38, amp=1.6, z0=0.0, d1=.7, mode1='sink', c=.022, hujung=(1, 1)):
    """Dinding berlapis. pintu = [(x tengah, lebar, tinggi, gerbang?)]. tf(u, z) = masa mendarat. mats = (bawah, atas). hujung: lihat serong()."""
    P = rect(0, L, z0, z0 + h)
    for cx, w, hh, gb in pintu:
        P = P.difference(arch_poly(cx, w / 2, z0, z0 + hh - w / 2, 14) if gb else rect(cx - w / 2, cx + w / 2, z0, z0 + hh))
    F = FR(ox, oy, deg)
    for i, (p, k) in enumerate(courses(P, hc, blk, z0, seed=int(ox + oy))):
        x0, zz0, x1, zz1 = p.bounds
        j = (rnd(ox, i, 3) - .5) * th * .035
        me = serong(MB().prism(p, j, th + j * .5, c), 0, L, 0, *hujung).mesh(nm('bata'), [M[mats[0] if zz0 < dasar - .01 else mats[1]]])
        put(me, F, F @ Vector(((x0 + x1) / 2, th / 2, zz0)), tf((x0 + x1) / 2 / L, zz0) + .10 * rnd(i, oy), d, 'drop', amp, t1, d1, mode1)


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


def kemuncak(L, th=.8, hujung=(1, 1)):
    """Lapisan lepa lumpur yang membulat di atas dinding; hujungnya diserong supaya bersambung kemas di penjuru."""
    n = max(2, int(L / 1.1))
    pf = [(-.05, 0), (-.04, .07), (.12, .16), (th / 2, .19), (th - .12, .16), (th + .04, .07), (th + .05, 0)]
    V, F, m = [], [], len(pf)
    for i in range(n + 1):
        for y, z in pf:
            V.append((L * i / n, y, z + .035 * (rnd(i, y) - .5) * (z > 0)))
    for i in range(n):
        for j in range(m - 1):
            F.append((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1))
    b = MB().add(V, F, True, 0)                          # penutup hujung berasingan supaya normal licin tidak terganggu
    b.add(V[:m], [tuple(range(m))]).add(V[-m:], [tuple(range(m - 1, -1, -1))])
    return serong(b, 0, L, 0, *hujung).mesh(nm('lepalumpur'), [M['tikarlumpur']])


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
    e = .02 if bibir else 0                              # perut gerbang dinding diundur 2 cm di belakang bibir supaya tidak sesatah
    P = Polygon([(w / 2, zs), (w / 2, top), (-w / 2, top), (-w / 2, zs)] + lengkung(w, zs, r + e, rise * (r + e) / r)[::-1]).buffer(0)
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


def slab(b, poly, z0, z1, mat=0):
    for p in polys(poly):
        P = [tuple(c) for c in orient(p, 1.0).exterior.coords[:-1]]
        n = len(P)
        b.add([(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], False, mat)
    return b


def bulan(r, th=None):
    """Bulan sabit terbuka ke atas."""
    P = Point(0, 0).buffer(r, 20).difference(Point(0, r * .30).buffer(r * .80, 20))
    b = MB()
    for p in polys(P):
        b.prism(p, -(th or r * .14), th or r * .14)
    return b


def mahkota(b, z, s, sabit=True):
    """Hiasan puncak emas: bebola bertingkat dan bulan sabit."""
    b.lathe([(.42 * s, z), (.30 * s, z + .10 * s), (.10 * s, z + .30 * s), (.24 * s, z + .52 * s), (.30 * s, z + .70 * s), (.20 * s, z + .90 * s), (.07 * s, z + 1.05 * s),
             (.16 * s, z + 1.22 * s), (.20 * s, z + 1.36 * s), (.12 * s, z + 1.52 * s), (.05 * s, z + 1.64 * s), (.10 * s, z + 1.78 * s), (.11 * s, z + 1.86 * s), (.04 * s, z + 2.0 * s), (.035 * s, z + 2.25 * s)], 12, mat=0)
    if sabit:
        b.merge(bulan(.42 * s), T((0, 0, z + 2.62 * s)))
    return b


def ubah(b, mat):
    b.m = [mat] * len(b.m)
    return b


def serambi_azan(b, r0, r1, z, n, m_batu, m_gelap, tinggi=1.1, lapis=4, ph=0.0, hh=1.6):
    """Muqarnas mengembang dari r0 ke r1, lantai serambi dan pagar. z = aras lantai."""
    for i in range(lapis):
        u0, u1 = i / lapis, (i + 1) / lapis
        a, c = r0 + (r1 - r0) * u0 ** .8, r0 + (r1 - r0) * u1 ** .8
        za, zc = z - hh * (1 - u0), z - hh * (1 - u1)
        b.lathe([(a, za), (c, za + (zc - za) * .35), (c, zc)], n, mat=m_batu, smooth=False, phase=ph)
        k = n * (3 if n <= 8 else 1)
        for j in range(k):                               # petak bayang muqarnas
            t = 2 * math.pi * (j + .5 * (i % 2)) / k + ph
            rr = c * (math.cos(math.pi / n) / math.cos(((t - ph) % (2 * math.pi / n)) - math.pi / n)) if n <= 8 else c
            b.merge(MB().box(-.10 * r1 / 3, .10 * r1 / 3, -.03, .05, 0, (zc - za) * .55, m_gelap), RZ(t + math.pi / 2) @ T((0, -rr, za + (zc - za) * .40)))
    b.lathe([(r1 + .10, z), (r1 + .10, z + .18), (r1 - .05, z + .18)], n, mat=m_batu, smooth=False, phase=ph)
    b.lathe([(r1 + .05, z + .18), (r1 + .05, z + tinggi), (r1 - .12, z + tinggi), (r1 - .12, z + .18)], n, mat=m_batu, smooth=False, phase=ph, cap=False)
    for j in range(n if n > 8 else n * 2):
        t = 2 * math.pi * (j + .5) / (n if n > 8 else n * 2) + ph
        rr = (r1 + .06) * (math.cos(math.pi / n) / math.cos(((t - ph) % (2 * math.pi / n)) - math.pi / n)) if n <= 8 else r1 + .06
        b.merge(MB().box(-.22, .22, -.02, .04, 0, tinggi * .45, m_gelap), RZ(t + math.pi / 2) @ T((0, -rr, z + .18 + tinggi * .2)))


def lengk(r, z, h, n=8):
    return lengkung(0, z, r, h, 2 * n)
