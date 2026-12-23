"""Kubah Hijau (profil diukur daripada gambar rujukan), kubah kayu 1279, kubah perak dan semua jenis menara."""
import math
import numpy as np
from geo import *
from bahan import M
from zaman import T, RZ, RX, RY, S3, KUBAH

ZK = 15.2                                                # aras bibir kubah (bumbung 10.2-12.4 m)
PROF = [(8.25, 0), (8.25, .16), (7.80, .42), (7.72, 1.95), (7.30, 2.12), (7.05, 2.18), (7.02, 3.2), (6.98, 4.28), (6.64, 4.5), (6.56, 4.9), (6.55, 5.5), (6.50, 5.9),
        (6.40, 6.3), (6.25, 6.7), (6.05, 7.1), (5.80, 7.55), (5.50, 8.0), (5.15, 8.45), (4.75, 8.9), (4.30, 9.35), (3.80, 9.8), (3.25, 10.25), (2.70, 10.65),
        (2.15, 11.0), (1.60, 11.32), (1.10, 11.6), (.65, 11.85), (.30, 12.05), (.12, 12.2)]


def bulan(r, th=None):
    """Bulan sabit terbuka ke atas."""
    from shapely.geometry import Point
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


def cincin(prof, a0, a1, n, th=.35):
    b = MB()
    (r0, z0), (r1, z1) = prof
    b.lathe([(r0, z0), (r0, z0), (r1, z1), (r1, z1), (max(.02, r1 - th), z1), (max(.02, r1 - th), z1), (max(.02, r0 - th), z0)], n, arc=(a0, a1), smooth=True)
    return b


def kubah_hijau(t_bata=30.45, t_siap=32.12):
    C = T((KUBAH[0], KUBAH[1], ZK))
    # tapak putih di bawah bibir
    b = MB().lathe([(8.75, -4.8), (8.75, -.62)], 48, cap=False).lathe([(8.75, -.62), (8.95, -.55), (8.95, -.25), (8.5, -.10), (8.1, .02)], 48, cap=False, smooth=False)
    for i in range(12):                                  # cungkup putih kecil di sekeliling tapak
        a = 2 * math.pi * (i + .5) / 12
        x, y = 9.25 * math.cos(a), 9.25 * math.sin(a)
        b.lathe([(1.30, -2.75), (1.26, -2.2), (1.10, -1.65), (.82, -1.2), (.45, -.92), (.05, -.80)], 20, x, y)
        b.lathe([(1.42, -4.8), (1.42, -2.95), (1.50, -2.9), (1.50, -2.72), (1.30, -2.72)], 8, x, y, smooth=False, phase=a + math.pi / 8, cap=False)
    put(b.mesh('tapakputih', [M['lepa']], lampu=lambda x, y, z: .55), C, t0=30.35, d=.5, mode='rise')
    # susunan bata gelang demi gelang
    lv = [0.0, .95, 1.95, 3.05, 4.28, 5.1, 5.9, 6.7, 7.55, 8.45, 9.35, 10.25, 11.0, 11.6, 12.1]
    f = lambda z: float(np.interp(z, [p[1] for p in PROF], [p[0] for p in PROF])) - .10
    k, tot = 0, sum(max(6, 20 - j) for j in range(len(lv) - 1))
    for j, (z0, z1) in enumerate(zip(lv, lv[1:])):
        m = max(6, 20 - j)
        for i in range(m):
            a0, a1 = 2 * math.pi * i / m + .4 * j, 2 * math.pi * (i + 1) / m + .4 * j
            put(cincin(((f(z0 + .02), z0), (f(z1), z1 - .02)), a0, a1, 3).mesh(nm('batakubah'), [M['batakubah']]), C, t0=t_bata + (t_siap - t_bata) * k / tot, d=.32, mode='drop', amp=3.0, t1=t_siap + .30, d1=.34, mode1='pudar')
            k += 1
    # kulit akhir dengan jalur kimpalan, tingkap gendang dan lingkaran hiasan
    b = MB()
    q = [PROF[0]]
    for p in PROF[1:]:
        q.append(p)
    hard = {.16, .42, 1.95, 2.12, 4.28}
    prof = []
    for p in q:
        prof.append(p)
        if p[1] in hard:
            prof.append(p)
    b.lathe(prof, 96, cap=False)
    for i in range(48):
        a = 2 * math.pi * i / 48
        up = [p for p in PROF if p[1] >= 4.5 and p[0] > (.9 if i % 2 == 0 else 2.6)]
        for p, r in zip(up, up[1:]):
            b.beam(((p[0] + .02) * math.cos(a), (p[0] + .02) * math.sin(a), p[1]), ((r[0] + .02) * math.cos(a), (r[0] + .02) * math.sin(a), r[1]), .045, 4)
    for n, r, z, w, h in ((16, 7.76, .62, .62, 1.0), (32, 7.02, 2.45, .34, .62), (32, 7.0, 3.42, .34, .55)):
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n
            B = RZ(a + math.pi / 2) @ T((0, -r - .03, z))
            b.merge(MB().prism(arch_poly(0, w / 2, 0, h - w / 2, 8), -.02, .1, 0, 1), B)
            b.merge(MB().prism(arch_poly(0, w / 2 + .10, 0, h - w / 2, 8).difference(arch_poly(0, w / 2, -.1, h - w / 2, 8)), -.10, .1, 0, 0), B)
    for r, z in ((7.10, 3.24), (7.06, 4.3), (6.62, 4.95)):
        b.lathe([(r - .1, z - .06), (r + .06, z), (r - .1, z + .06)], 96, cap=False)
    put(b.mesh('kubahhijau', [M['kubah'], M['gelap']], lampu=lambda x, y, z: .10 + (.52 - .40 * y / 8.3 - .16 * x / 8.3) * math.exp(-z / 11)), C, t0=t_siap + .30, d=.34, mode='larut')   # menggantikan bata secara larut
    put(mahkota(MB(), 0, 1.35).mesh('mahkotahijau', [M['emas']], lampu=lambda x, y, z: .8), C @ T((0, 0, 12.0)), t0=33.05, d=.5, mode='pop')


def kubah_kayu(t0=27.75, t1=30.05):
    """1279: tapak segi empat sama, atas lapan segi, rangka kayu bersalut plumbum."""
    C = T((KUBAH[0], KUBAH[1], 9.35))
    kw = dict(t1=t1, d1=.55, mode1='pudar')
    for i in range(4):
        b = MB().box(-7.4 + .02 * (i % 2), 7.4 - .02 * (i % 2), -7.4, -6.9, 0, 3.6, 0)
        for x in np.linspace(-7.2, 7.2, 9):
            b.box(x - .14, x + .14, -7.6, -7.4, 0, 3.6, 1)
        b.box(-7.7, 7.7, -7.7, -6.8, 3.6, 3.95 + .03 * (i % 2), 1)
        for k in range(8):                               # papan lantai di atas tapak
            b.add([(-7.4 + .92 * k, -7.4 + .92 * k, 3.9), (7.4 - .92 * k, -7.4 + .92 * k, 3.9), (7.4 - .92 * k - .9, -7.4 + .92 * k + .9, 3.9), (-7.4 + .92 * k + .9, -7.4 + .92 * k + .9, 3.9)], [(0, 1, 2, 3)], False, 0)
        put(b.mesh(nm('tapakkayu'), [M['kayu'], M['jati']]), C @ RZ(i * math.pi / 2), t0=t0 + .09 * i, d=.4, mode='drop', amp=4, **kw)
    r8 = 7.25
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4
        w = r8 * math.tan(math.pi / 8)
        P = rect(-w, w, 0, 2.7).difference(arch_poly(0, .55, .5, 1.5, 10))
        b = MB().prism(P, -r8, -r8 + .35, 0, 0).box(-w - .05, w + .05, -r8 - .15, -r8 + .4, 2.7, 3.0, 1)
        put(b.mesh(nm('lapansegi'), [M['kayu'], M['jati']]), C @ T((0, 0, 3.95)) @ RZ(a), t0=t0 + .38 + .05 * i, d=.38, mode='drop', amp=4, **kw)
    R = lambda u: (7.0 * math.cos(u * math.pi / 2) ** .82, 6.95 + 8.6 * math.sin(u * math.pi / 2) ** 1.02)
    us = np.linspace(0, .985, 12)
    for i in range(24):
        a = 2 * math.pi * i / 24
        b = MB()
        for u, v in zip(us, us[1:]):
            (r0, z0), (r1, z1) = R(u), R(v)
            b.beam((r0, 0, z0), (r1, 0, z1), .13, 5)
        put(b.mesh(nm('rusuk'), [M['kayu']]), C @ RZ(a), Vector((KUBAH[0] + 7 * math.cos(a), KUBAH[1] + 7 * math.sin(a), 9.35 + 6.9)), t0=t0 + .72 + .022 * i, d=.4, mode='grow', **kw)
    for j, u in enumerate((.14, .30, .46, .62, .78)):
        r, z = R(u)
        b = MB()
        for i in range(24):
            a0, a1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
            b.beam((r * math.cos(a0), r * math.sin(a0), z), (r * math.cos(a1), r * math.sin(a1), z), .09, 4)
        put(b.mesh(nm('gelang'), [M['jati']]), C, t0=t0 + 1.0 + .06 * j, d=.32, mode='drop', amp=3, **kw)
    for i in range(24):                                  # helaian plumbum
        a = 2 * math.pi * (i + .5) / 24
        b = MB().lathe([(R(u)[0] + .20, R(u)[1]) for u in np.linspace(0, 1, 14)], 3, arc=(a - math.pi / 24, a + math.pi / 24))
        for u, v in zip(us, us[1:]):
            (r0, z0), (r1, z1) = R(u), R(v)
            c, s = math.cos(a + math.pi / 24), math.sin(a + math.pi / 24)
            b.beam(((r0 + .22) * c, (r0 + .22) * s, z0), ((r1 + .22) * c, (r1 + .22) * s, z1), .05, 4)
        put(b.mesh(nm('plumbum'), [M['plumbum']]), C, t0=t0 + 1.32 + .026 * ((i * 7) % 24), d=.42, mode='drop', amp=4.5, **kw)
    put(mahkota(MB(), 0, 1.0).mesh('mahkotakayu', [M['emas']]), C @ T((0, 0, 15.6)), t0=t0 + 1.95, d=.35, mode='pop', **kw)


def kubah_perak():
    C = T((7.9, 29.6, 10.2))
    b = MB().lathe([(5.5, 0), (5.5, 2.3), (5.7, 2.35), (5.7, 2.6), (5.2, 2.7)], 16, mat=1, smooth=False)
    q = [(5.1, 2.7), (5.12, 3.3), (5.0, 4.1), (4.65, 5.0), (4.1, 5.9), (3.35, 6.75), (2.45, 7.5), (1.5, 8.1), (.6, 8.55), (.1, 8.75)]
    b.lathe(q, 48)
    for i in range(32):
        a = 2 * math.pi * i / 32
        for (r0, z0), (r1, z1) in zip(q, q[1:-1]):
            b.beam(((r0 + .01) * math.cos(a), (r0 + .01) * math.sin(a), z0), ((r1 + .01) * math.cos(a), (r1 + .01) * math.sin(a), z1), .05, 4)
    for i in range(8):
        b.merge(MB().prism(arch_poly(0, .45, .5, 1.4, 8), -.04, .1, 0, 2), RZ(i * math.pi / 4) @ T((0, -5.5, 0)))
    mahkota(b_ := MB(), 8.7, .8)
    b.merge(_ubah(b_, 3))
    put(b.mesh('kubahperak', [M['plumbum'], M['lepa'], M['gelap'], M['emas']], lampu=lambda x, y, z: .32 * math.exp(-z / 8) + .06), C, t0=37.9, d=.55, mode='pop')


def _ubah(b, mat):
    b.m = [mat] * len(b.m)
    return b


# ------------------------------------------------------------------ menara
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


def panel_segi(b, s, z0, z1, mb, mg, mr=None):
    """Batang segi empat sama separuh lebar s dengan panel, niche dan tingkap kecil pada empat muka."""
    b.box(-s, s, -s, s, z0, z1, mb)
    H = z1 - z0
    for f in range(4):
        B = RZ(f * math.pi / 2)
        fr = rect(-s * .72, s * .72, z0 + H * .10, z0 + H * .93).difference(arch_poly(0, s * .52, z0 + H * .14, z0 + H * .74, 12))
        for p in polys(fr):
            b.merge(MB().prism(p, -s - .12, -s + .02, 0, mb), B)
        b.merge(MB().prism(arch_poly(0, s * .17, z0 + H * .42, z0 + H * .55, 10), -s - .03, -s + .1, 0, mg), B)
        b.merge(MB().box(-s * .34, s * .34, -s - .55, -s, z0 + H * .37, z0 + H * .41, mb).box(-s * .34, s * .34, -s - .55, -s - .47, z0 + H * .41, z0 + H * .455, mb), B)
        b.merge(MB().box(-.10, .10, -s - .02, -s + .1, z0 + H * .16, z0 + H * .27, mg), B)
    b.lathe([(s * 1.4142 + .10, z0), (s * 1.4142 + .10, z0 + .5), (s * 1.4142 - .05, z0 + .6)], 4, mat=mb, smooth=False, phase=math.pi / 4)


def gelanggang(b, r, z0, z1, n, mb, mg, mk):
    """Tingkat berarked: teras gelap, tiang marmar di bucu dan gelang gerbang tirus di atas."""
    b.lathe([(r * .60, z0), (r * .60, z1)], n * 2, mat=mg, smooth=True)
    H = z1 - z0
    w = 2 * r * math.sin(math.pi / n)
    ap = r * math.cos(math.pi / n)
    for i in range(n):
        a = 2 * math.pi * i / n
        b.lathe([(r * .13, z0), (r * .13, z0 + H * .04), (r * .085, z0 + H * .06), (r * .08, z0 + H * .60), (r * .13, z0 + H * .65)], 8, r * .95 * math.cos(a), r * .95 * math.sin(a), mk)
        P = rect(-w / 2, w / 2, z0 + H * .64, z1)
        q = lengk(w * .40, z0 + H * .64, H * .26)
        P = P.difference(Polygon(q).buffer(0))
        for p in polys(P):
            b.merge(MB().prism(p, -ap - .02, -ap + r * .16, 0, mb), RZ(a + math.pi / n + math.pi / 2))


def lengk(r, z, h, n=8):
    from zaman import lengkung
    return lengkung(0, z, r, h, 2 * n)


def menara_moden(H):
    """Menara Saudi: empat segi -> lapan segi zigzag -> arked bertiang -> silinder beralur -> kon, bujur dan bulan sabit."""
    s = H / 72.0
    w = 2.9 if H > 90 else 2.7
    seg = []
    gl = lambda k, d: (lambda x, y, z: k * math.exp(-max(0, z) / (d * s)) + .16)

    def simpan(b, z, g):
        seg.append((b.mesh(nm('menara'), [M['krim'], M['krimgelap'], M['chevron'], M['marmarputih'], M['emas'], M['gelap']], lampu=g), z))
    zb = [0, 9 * s, 17.5 * s, 26 * s, 42 * s, 53 * s, 60 * s]
    for i in range(3):
        b = MB()
        panel_segi(b, w - .06 * i, 0, zb[i + 1] - zb[i], 0, 5)
        if i == 2:
            serambi_azan(b, w * 1.33, w * 1.80, zb[3] - zb[2], 4, 0, 1, 1.3 * s, 4, math.pi / 4, 3.2 * s)
        simpan(b, zb[i], gl(.75, 8))
    ro = w * .92
    b = MB()
    h = zb[4] - zb[3]
    b.lathe([(ro, 0), (ro, h * .13)], 8, mat=0, smooth=False, phase=math.pi / 8)
    b.lathe([(ro * .97, h * .13), (ro * .97, h * .44)], 8, mat=2, smooth=False, phase=math.pi / 8)
    b.lathe([(ro * 1.03, h * .44), (ro * 1.03, h * .47), (ro * .96, h * .47), (ro * .96, h * .88)], 8, mat=0, smooth=False, phase=math.pi / 8)
    for i in range(8):
        b.merge(MB().prism(arch_poly(0, ro * .20, h * .52, h * .70, 8), -ro * .96 * math.cos(math.pi / 8) - .03, -ro * .8, 0, 5), RZ(i * math.pi / 4))
    serambi_azan(b, ro, ro * 1.36, h, 8, 0, 1, 1.2 * s, 4, math.pi / 8, 2.4 * s)
    simpan(b, zb[3], gl(1.5, 4.5))
    ra = w * .80
    b = MB()
    h = zb[5] - zb[4]
    gelanggang(b, ra, 0, h * .84, 8, 0, 5, 3)
    serambi_azan(b, ra * .98, ra * 1.34, h, 16, 0, 1, 1.1 * s, 3, 0, 1.9 * s)
    simpan(b, zb[4], gl(1.7, 4.5))
    rc = w * .58
    b = MB()
    h = zb[6] - zb[5]
    n = 16                                                # silinder beralur
    V, F = [], []
    zs = [0, h * .84]
    for z in zs:
        for i in range(n * 2):
            a = math.pi * i / n
            r = rc * (1.0 if i % 2 else .88)
            V.append((r * math.cos(a), r * math.sin(a), z))
    b.add(V, [(i, (i + 1) % (2 * n), 2 * n + (i + 1) % (2 * n), 2 * n + i) for i in range(2 * n)], False, 0)
    serambi_azan(b, rc, rc * 1.28, h, 16, 0, 1, .8 * s, 2, 0, 1.0 * s)
    simpan(b, zb[5], gl(1.7, 3.5))
    b = MB()
    b.lathe([(rc * .86, 0), (rc * .80, .8 * s), (rc * .62, 2.2 * s), (rc * .42, 4.0 * s), (rc * .36, 4.4 * s), (rc * .46, 4.7 * s), (rc * .32, 4.9 * s)], 20)
    b.lathe([(rc * .30, 4.9 * s), (rc * .55, 5.8 * s), (rc * .62, 6.7 * s), (rc * .52, 7.7 * s), (rc * .26, 8.7 * s), (rc * .16, 9.0 * s)], 20)
    g = MB()
    mahkota(g, 9.0 * s, 1.0 * s)
    b.merge(_ubah(g, 4))
    simpan(b, zb[6], lambda x, y, z: 1.2 * math.exp(-z / (4 * s)) + .30)
    return seg


def menara_raisiyah():
    """Menara utama tenggara (gaya Mamluk): batang segi empat, dua serambi muqarnas, jalur zigzag, puncak beralur."""
    seg = []

    def simpan(b, z, k, d):
        seg.append((b.mesh(nm('menara'), [M['krim'], M['krimgelap'], M['chevron'], M['marmarputih'], M['emas'], M['gelap']], lampu=lambda x, y, zz: k * math.exp(-max(0, zz) / d) + .15), z))
    for i, (z0, z1) in enumerate(((0, 10), (10, 20), (20, 30.4))):
        b = MB()
        panel_segi(b, 2.62, 0, z1 - z0, 0, 5)
        if i == 2:
            serambi_azan(b, 3.6, 5.05, z1 - z0, 4, 0, 1, 1.5, 5, math.pi / 4, 3.6)
        simpan(b, z0, .8, 9)
    b = MB().lathe([(2.45, 0), (2.45, 1.2)], 8, smooth=False, phase=math.pi / 8)
    b.lathe([(2.40, 1.2), (2.40, 6.6)], 8, mat=2, smooth=False, phase=math.pi / 8)
    b.lathe([(2.46, 6.6), (2.46, 7.6)], 8, smooth=False, phase=math.pi / 8)
    serambi_azan(b, 2.4, 3.45, 10.3, 8, 0, 1, 1.1, 4, math.pi / 8, 2.9)
    simpan(b, 30.4, 1.6, 5)
    b = MB().lathe([(2.0, 0), (2.0, 5.4)], 8, smooth=False, phase=math.pi / 8)
    for i in range(8):
        b.merge(MB().prism(arch_poly(0, .30, 1.5, 3.4, 8), -2.0 * math.cos(math.pi / 8) - .03, -1.6, 0, 5), RZ(i * math.pi / 4))
    serambi_azan(b, 2.0, 2.75, 7.3, 8, 0, 1, 1.0, 4, math.pi / 8, 2.0)
    simpan(b, 40.7, 1.7, 4.5)
    b = MB()
    gelanggang(b, 1.62, 0, 3.4, 8, 0, 5, 3)
    b.lathe([(1.62, 3.4), (1.95, 3.8), (1.95, 4.1), (1.5, 4.15)], 16)
    V, n = [], 12
    for r0, z in ((1.42, 4.15), (1.50, 5.0), (1.30, 6.4), (.86, 7.5), (.40, 8.1)):
        for i in range(2 * n):
            a = math.pi * i / n
            r = r0 * (1 if i % 2 else .90)
            V.append((r * math.cos(a), r * math.sin(a), z))
    b.add(V, [(j * 2 * n + i, j * 2 * n + (i + 1) % (2 * n), (j + 1) * 2 * n + (i + 1) % (2 * n), (j + 1) * 2 * n + i) for j in range(4) for i in range(2 * n)], True)
    g = MB()
    mahkota(g, 8.0, 1.15)
    b.merge(_ubah(g, 4))
    simpan(b, 48.0, 1.7, 4)
    return seg


def menara_salam():
    """Menara Bab al-Salam di barat daya: puncak kon hijau."""
    seg = []

    def simpan(b, z, k, d):
        seg.append((b.mesh(nm('menara'), [M['krim'], M['krimgelap'], M['kubah'], M['marmarputih'], M['emas'], M['gelap']], lampu=lambda x, y, zz: k * math.exp(-max(0, zz) / d) + .15), z))
    for i, (z0, z1) in enumerate(((0, 11.5), (11.5, 23))):
        b = MB()
        panel_segi(b, 2.15, 0, z1 - z0, 0, 5)
        if i == 1:
            serambi_azan(b, 3.0, 3.9, z1 - z0, 4, 0, 1, 1.2, 4, math.pi / 4, 2.4)
        simpan(b, z0, .8, 9)
    b = MB().lathe([(1.85, 0), (1.80, 7.5)], 8, smooth=False, phase=math.pi / 8)
    serambi_azan(b, 1.8, 2.6, 9.6, 8, 0, 1, 1.0, 4, math.pi / 8, 2.1)
    b.lathe([(1.45, 9.6), (1.45, 14.0), (1.62, 14.1), (1.62, 14.4)], 16)
    simpan(b, 23, 1.7, 5)
    b = MB().lathe([(1.60, 0), (.85, 6), (.12, 11.2)], 16, mat=2)
    g = MB()
    mahkota(g, 11.0, .8)
    b.merge(_ubah(g, 4))
    simpan(b, 37.4, .5, 9)
    return seg


def pasang(seg, x, y, t0, dt, amp=9, d=.5, t1=None):
    for i, (me, z) in enumerate(seg):
        put(me, T((x, y, z)), t0=t0 + dt * i, d=d, mode='drop', amp=amp, t1=t1, d1=.01)


def build():
    kubah_kayu()
    kubah_hijau()
    kubah_perak()
    pasang(menara_raisiyah(), 40.3, 24.9, 30.5, .24, 8, .45)
    pasang(menara_salam(), -39.7, 23.8, 35.0, .22, 8, .4)
