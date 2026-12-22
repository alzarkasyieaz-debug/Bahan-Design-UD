"""Model Stesen Keretapi Ipoh (bangunan 1914-1917), dibina sebagai bahagian beranimasi.

Pelan mengikut tapak OpenStreetMap/Overture (120 x 31 m); ketinggian dianggar daripada perspektif foto.
"""
import math
from geo import *
from materials import M

P = 6.6                                   # jarak antara tembok tiang arked
XC, X1, X2, XT, XE, XW = 6.0, 32.4, 44.0, 47.0, 54.2, 60.6
YC, YS, YR, YT, YB = -10.0, -5.6, 10.0, 8.4, 21.0
Z1, Z2, ZP, ZS = 8.5, 14.0, 15.35, 4.0
XP = (X1 + X2) / 2                        # paksi pavilion sisi
DC = Vector((0, -4.6, 0))                 # paksi kubah utama

ENT1 = [(-.3, 7.3), (.08, 7.3), (.08, 7.55), (.14, 7.55), (.14, 7.75), (.05, 7.75), (.05, 8.0), (.28, 8.12),
        (.30, 8.2), (.56, 8.24), (.56, 8.4), (.64, 8.5), (-.3, 8.52)]
ENT2 = [(-.3, 12.45), (.08, 12.45), (.08, 12.75), (.15, 12.75), (.15, 12.92), (.05, 12.95), (.05, 13.3), (.24, 13.36),
        (.26, 13.52), (.66, 13.58), (.68, 13.8), (.82, 14.0), (-.3, 14.05)]


def rnd(*a):
    return (math.sin(sum((i + 1) * 12.9898 * v for i, v in enumerate(a)) + 4.1) * 43758.5453) % 1.0


def FR(ox=0.0, oy=0.0, deg=0.0):
    return Matrix.Translation((ox, oy, 0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z')


# ---- jadual masa pembinaan (saat dalam video)
def t_ground(x, z):
    return 5.15 + (x + 50) / 100 * 2.0 + max(0, z - 0.2) / 7.0 * 1.9 + 0.12 * rnd(x, z)


def t_upper(x, z):
    return 10.0 + (z - 8.5) / 5.5 * 2.3 + abs(x - 10) / 60 * 1.1 + 0.12 * rnd(x, z)


def t_any(x, z):
    return t_ground(x, z) if z < 8.45 else t_upper(x, z)


_n = [0]


def nm(s):
    _n[0] += 1
    return f'{s}.{_n[0]}'


def wall(F, poly, y0, y1, mat='brick', h=0.62, blk=None, tf=t_any, c=0.028, amp=1.3, d=0.32, seed=0, cut_v=False):
    for p, k in courses(poly, h, blk, seed=seed):
        b = MB().prism(p, y0, y1, c, cut_v=cut_v).xform(F)
        cx, cz = p.centroid.x, p.bounds[1]
        w = F @ Vector((cx, (y0 + y1) / 2, cz))
        put(b.mesh(nm('dinding'), [M[mat]]), pivot=w, t0=tf(w.x, cz), d=d, amp=amp)


def arch(F, cx, r, depth, y0, y1, n=13, zs=ZS, tf=None):
    """Gerbang batu bertakik (rustikasi) + acuan kayu sementara."""
    w = F @ Vector((cx, 0, zs))
    t = (tf or (lambda x: t_ground(x, 4.4)))(w.x)
    for p, k in voussoirs(cx, zs, r, depth, n):
        b = MB().prism(p, y0 - (0.09 if k % 2 == 0 else 0.03), y1, 0.03, cut_v=True).xform(F)
        c = F @ Vector((p.centroid.x, (y0 + y1) / 2, p.centroid.y))
        out = Vector((p.centroid.x - cx, 0, p.centroid.y - zs)).normalized() * 1.1
        put(b.mesh(nm('batu'), [M['vous']]), pivot=c, t0=t + k * 0.105, d=0.26, mode=('from', tuple(F.to_3x3() @ out)))
    f = MB()                                                 # acuan
    for a in range(8):
        a0, a1 = math.pi * a / 8, math.pi * (a + 1) / 8
        for y in (y0 + .15, y1 - .15):
            f.beam((cx + (r - .2) * math.cos(a0), y, zs + (r - .2) * math.sin(a0)), (cx + (r - .2) * math.cos(a1), y, zs + (r - .2) * math.sin(a1)), .07, 5)
    for y in (y0 + .15, y1 - .15):
        f.beam((cx - r + .2, y, zs), (cx + r - .2, y, zs), .08, 5)
        f.beam((cx, y, 0.1), (cx, y, zs + r - .2), .08, 5)
        for s in (-1, 1):
            f.beam((cx + s * (r - .25), y, 0.1), (cx + s * (r - .25), y, zs), .08, 5)
            f.beam((cx, y, zs), (cx + s * r * .62, y, zs + r * .62), .06, 5)
    put(f.xform(F).mesh(nm('acuan'), [M['timber']]), t0=t - 0.55, d=0.3, mode='rise', t1=12.2 + rnd(w.x), d1=0.3)


def sweep_ent(prof, pts, mat='cement', tf=t_any, amp=1.6, d=0.36, one=False):
    """Kornis mengikut laluan pts=[(x, y), ...] (kiri ke kanan), sudut dimitre."""
    n = len(pts)
    nrm = []
    for i in range(n - 1):
        dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        L = math.hypot(dx, dy)
        nrm.append((dy / L, -dx / L))
    path = []
    for i in range(n):
        a = nrm[max(0, i - 1)]
        b = nrm[min(n - 2, i)]
        q = 1 + a[0] * b[0] + a[1] * b[1]
        q = max(q, 0.3)
        path.append((pts[i][0], pts[i][1], (a[0] + b[0]) / q, (a[1] + b[1]) / q))
    b = MB().sweep(prof, path)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    put(b.mesh(nm('kornis'), [M[mat]]), pivot=(cx, cy, prof[0][1]), t0=tf(cx, prof[0][1]), d=d, amp=amp)


# ------------------------------------------------------------------ mesh dikongsi
SH = {}


def shared():
    def col(r, z0, z1, blocks=(), sq=False):
        H = z1 - z0
        cuts = [z0, z0 + H * .42, z0 + H * .78, z1]
        out = []
        for i in range(3):
            a, b = cuts[i], cuts[i + 1]
            m = MB()
            rr = lambda z: r * (1 - 0.13 * ((z - z0) / H) ** 1.6)
            if sq:
                m.box(-r, r, -r, r, a, b)
            else:
                m.lathe([(rr(a), a), (rr((a + b) / 2), (a + b) / 2), (rr(b), b)], 18, cap=False)
            if i == 0:
                m.box(-r * 1.38, r * 1.38, -r * 1.38, r * 1.38, z0, z0 + .16)
                if sq:
                    m.box(-r * 1.24, r * 1.24, -r * 1.24, r * 1.24, z0 + .16, z0 + .3)
                    m.box(-r * 1.1, r * 1.1, -r * 1.1, r * 1.1, z0 + .3, z0 + .42)
                else:
                    m.lathe([(r * 1.32, z0 + .16), (r * 1.34, z0 + .24), (r * 1.1, z0 + .32), (r * 1.18, z0 + .38), (r * 1.0, z0 + .44)], 18, cap=False)
            if i == 2:
                if sq:
                    m.box(-r * 1.12, r * 1.12, -r * 1.12, r * 1.12, z1 - .36, z1 - .28)
                    m.box(-r * 1.18, r * 1.18, -r * 1.18, r * 1.18, z1 - .22, z1 - .12)
                else:
                    m.lathe([(r * .9, z1 - .42), (r * 1.02, z1 - .38), (r * .92, z1 - .32), (r * .95, z1 - .24), (r * 1.25, z1 - .12)], 18, cap=False)
                m.box(-r * 1.32, r * 1.32, -r * 1.32, r * 1.32, z1 - .13, z1)
            for bz in blocks:
                if a <= bz < b:
                    m.box(-r * 1.22, r * 1.22, -r * 1.22, r * 1.22, bz, bz + .6)
            out.append(m.mesh(nm('tiang'), [M['cement']]))
        return out
    SH['col1'] = col(.31, 1.1, 7.3, (2.0, 3.25))
    SH['pil1'] = col(.33, 1.1, 7.3, (), True)
    SH['col2'] = col(.27, 8.52, 12.45)
    SH['pil2'] = col(.29, 8.52, 12.45, (), True)
    SH['colG'] = col(.26, 0.3, 4.6, (2.2,))
    SH['colU'] = col(.2, 8.52, 12.45)
    b = MB()
    b.lathe([(.075, 0), (.075, .05), (.06, .08), (.115, .25), (.1, .36), (.055, .55), (.085, .62), (.085, .7)], 8, cap=False)
    SH['bal'] = b
    br = [(0, 0), (.16, .02), (.3, .18), (.42, .45), (.72, .66), (1.0, .74), (1.0, .92), (0, .92)]
    m = MB()                                                 # pendakap melengkung bawah cucur
    n = len(br)
    V = [(-.12, -o, z) for o, z in br] + [(.12, -o, z) for o, z in br]
    m.add(V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])
    SH['brk'] = m.mesh('pendakap', [M['cement']])


def column(kind, x, y, F=None, tf=t_any):
    F = F or Matrix.Identity(4)
    for i, me in enumerate(SH[kind]):
        B = F @ Matrix.Translation((x, y, 0))
        z = me.vertices[0].co.z
        c = B @ Vector((0, 0, z))
        put(me, B, c, tf(c.x, z) + .35 + .12 * i, .34, amp=2.0)


_BL = {}


def balustrade(F, u0, u1, y, z, tf=t_any, dt=0.5, h=1.0):
    L = u1 - u0
    key = (round(L, 2), h)
    if key not in _BL:
        b = MB()
        b.box(-L / 2, L / 2, -.14, .14, 0, .13)
        b.box(-L / 2, L / 2, -.17, .17, .13 + .7, .13 + .7 + .16)
        n = max(2, int(round(L / .34)))
        for i in range(n):
            b.merge(SH['bal'], Matrix.Translation((-L / 2 + (i + .5) * L / n, 0, .13)))
        _BL[key] = b.mesh(nm('susur'), [M['cement']])
    B = F @ Matrix.Translation(((u0 + u1) / 2, y, z))
    c = B @ Vector((0, 0, 0))
    put(_BL[key], B, c, tf(c.x, z) + dt, .35, 'rise')


_WN = {}


def window(F, cx, y, z0, w, h, nx, nz, tf=t_any, dt=1.3, arch_top=False):
    key = (w, h, nx, nz)
    if key not in _WN:
        b = MB()
        fr = .09
        b.box(-w / 2, w / 2, .05, .09, 0, h, 1)
        for i in range(nx + 1):
            t = fr if i in (0, nx) else .045
            x = -w / 2 + w * i / nx
            b.box(max(-w / 2, x - t / 2), min(w / 2, x + t / 2), -.02, .05, 0, h)
        for j in range(nz + 1):
            t = fr if j in (0, nz) else .045
            z = h * j / nz
            b.box(-w / 2, w / 2, -.015, .05, max(0, z - t / 2), min(h, z + t / 2))
        _WN[key] = b.mesh(nm('tingkap'), [M['cement'], M['tingkap']])
    B = F @ Matrix.Translation((cx, y, z0))
    c = B @ Vector((0, 0, 0))
    put(_WN[key], B, c, tf(c.x, z0) + dt, .3, 'pop')


def boxp(x0, x1, y0, y1, z0, z1, mat, t0, d=.35, mode='drop', amp=1.0, F=None, **k):
    b = MB().box(x0, x1, y0, y1, z0, z1)
    if F is not None:
        b.xform(F)
    return put(b.mesh(nm('blok'), [M[mat]]), t0=t0, d=d, mode=mode, amp=amp, **k)


def plinth(F, u0, u1, y0, y1, t=None):
    for i, (a, b) in enumerate(((0, .55), (.55, 1.1))):
        m = MB().prism(rect(u0, u1, a, b), y0, y1, .035, cut_v=True).xform(F)
        w = F @ Vector(((u0 + u1) / 2, 0, 0))
        put(m.mesh(nm('alas'), [M['stone']]), t0=(5.0 + (w.x + 50) / 100 * 1.5 if t is None else t) + .14 * i, d=.28, amp=.8)


# ------------------------------------------------------------------ bahagian bangunan
def main_wing(s):
    """Sayap utama: empat petak arked di bawah, beranda di atas."""
    F = FR()
    lo, hi = (XC, X1) if s > 0 else (-X1, -XC)
    cs = [s * (XC + P * (i + .5)) for i in range(4)]
    piers = [s * (XC + P * i) for i in range(5)]
    low = rect(lo, hi, 1.1, 7.32)
    up = rect(lo, hi, Z1, 12.5)
    for c in cs:
        low = low.difference(arch_poly(c, 1.95, 1.0, ZS)).difference(ring_poly(c, ZS, 2.62).intersection(rect(c - 3, c + 3, ZS, 9)))
        up = up.difference(rect(c - 2.0, c + 2.0, Z1 - .1, 12.12))
        arch(F, c, 1.95, .67, 0, .9)
        balustrade(F, c - 2.0, c + 2.0, .3, Z1 + .02)
        # siling & lampu ditambah dalam tapak.lights
    wall(F, low, 0, .9, blk=1.3)
    wall(F, up, 0, .75, blk=1.3)
    for i, x in enumerate(piers):
        inner = i in (0, 4)
        a, b = (x - 1.35, x + 1.35)
        if i == 0:
            a, b = (x, x + 1.35) if s > 0 else (x - 1.35, x)
        if i == 4:
            a, b = (x - 1.35, x) if s > 0 else (x, x + 1.35)
        plinth(F, a, b, -.1, 1.0)
        if not inner:
            plinth(F, x - .98, x + .98, -.78, -.1)
            for dx in (-.52, .52):
                column('col1', x + dx, -.36)
                column('col2', x + dx, -.32)
            boxp(x - 1.15, x + 1.15, -.5, .5, 14.02, ZP, 'cement', t_upper(x, 14.6), mode='rise')
            boxp(x - 1.25, x + 1.25, -.6, .6, ZP - .16, ZP + .05, 'cement', t_upper(x, 14.6) + .2, amp=.6)
        else:
            xx = x + (.62 if i == 0 else -.62) * s
            plinth(F, xx - .45, xx + .45, -.78, -.1)
            column('col1', xx, -.36)
            column('col2', xx, -.32)
    # kornis per petak, menganjur di atas tiang berpasangan
    for prof in (ENT1, ENT2):
        edge = [XC] + [XC + P * (i + .5) for i in range(4)] + [X1]
        for i in range(5):
            a, b = edge[i], edge[i + 1]
            pc = XC + P * i
            q = [(a, 0)]
            if 0 < i < 4:
                q += [(pc - 1.02, 0), (pc - 1.02, -.42), (pc + 1.02, -.42), (pc + 1.02, 0)]
            q.append((b, 0))
            q = q if s > 0 else [(-x, y) for x, y in q[::-1]]
            sweep_ent(prof, q)
    for i, c in enumerate(cs):                               # langkan bumbung
        a, b = c - P / 2 + 1.2, c + P / 2 - 1.2
        balustrade(F, a, b, 0, 14.05, dt=.8, h=1.0)
    boxp(lo, hi, .75, 21, 8.12, 8.46, 'floor', 9.3 + (0 if s < 0 else .35), .5, 'growx')
    boxp(lo, hi, .75, 21, 13.55, 13.885, 'floor', 12.7 + (0 if s < 0 else .2), .5, 'growx')


def serlian(F, cx):
    """Tingkap tiga bahagian dengan lengkung di atas dan papan berpendakap di bawah."""
    window(F, cx, .22, 9.75, 2.9, 2.65, 6, 5)
    for dx in (-2.3, 2.3):
        window(F, cx + dx, .22, 9.75, .72, 2.65, 2, 5)
    b = MB()
    for dx in (-2.86, -1.7, 1.7, 2.86):
        b.box(cx + dx - .17, cx + dx + .17, -.17, .1, 9.55, 12.45)
        b.box(cx + dx - .23, cx + dx + .23, -.24, .1, 12.3, 12.5)
    b.box(cx - 3.2, cx + 3.2, -.2, .1, 12.5, 12.78)
    b.box(cx - 3.35, cx + 3.35, -.36, .1, 12.78, 12.95)
    b.box(cx - 3.2, cx + 3.2, -.26, .1, 9.4, 9.56)
    b.box(cx - 3.0, cx + 3.0, -.14, .1, 8.72, 9.4)
    for i in range(16):                                      # lengkung lunet
        a0, a1 = math.pi * i / 16, math.pi * (i + 1) / 16
        q = Polygon([(cx + r * math.cos(a), 12.95 + r * math.sin(a)) for r, a in ((1.62, a0), (1.98, a0), (1.98, a1), (1.62, a1))])
        b.prism(q, -.2, .1, 0)
    w = F @ Vector((cx, 0, 0))
    put(b.xform(F).mesh(nm('serlian'), [M['cement']]), t0=t_upper(w.x, 12.2), d=.4, mode=('from', tuple(F.to_3x3() @ Vector((0, -1.6, 0)))))
    for dx in (-2.5, -1.1, 1.1, 2.5):
        B = F @ Matrix.Translation((cx + dx, 0, 8.55)) @ Matrix.Diagonal((1.3, .42, .3, 1))
        put(SH['brk'], B, t0=t_upper(w.x, 9.5), d=.3, mode='pop')


def pavilion(cx, half, yf, r, kind, wall_top):
    """Pavilion menganjur: gerbang besar, tingkap Serlian, pedimen segi tiga / melengkung."""
    F = FR(0, yf)
    low = rect(cx - half, cx + half, 1.1, 7.32).difference(arch_poly(cx, r, 1.0, ZS)).difference(ring_poly(cx, ZS, r + .78).intersection(rect(cx - 5, cx + 5, ZS, 9)))
    wall(F, low, 0, .95, blk=1.35)
    arch(F, cx, r, .78, 0, .95, 15)
    up = wall_top.difference(rect(cx - 1.45, cx + 1.45, 9.75, 12.4))
    for dx in (-2.3, 2.3):
        up = up.difference(rect(cx + dx - .36, cx + dx + .36, 9.75, 12.4))
    wall(F, up, 0, .8, blk=2.1)
    serlian(F, cx)
    for s in (-1, 1):
        plinth(F, min(cx + s * half, cx + s * (r + .05)), max(cx + s * half, cx + s * (r + .05)), -.1, 1.05)
        a = cx + s * (half - 1.05)
        plinth(F, a - 1.3, a + 1.3, -.95, -.1)
        for k, dx in (('pil', .52), ('col', -.52)):
            for lv, y in (('1', -.5), ('2', -.46)):
                column(k + lv, a + s * dx, y, F)
        boxp(min(cx + s * half, cx + s * (half - 1.9)), max(cx + s * half, cx + s * (half - 1.9)), yf + 1.0, yf + 2.2, 14.02, 15.9, 'cement', t_upper(cx, 14.8), mode='rise')
    yb = 0.0
    e = .45                                                  # kornis keliling dengan anjakan di bucu
    L = [(-half, yb), (-half, yf + 2.1), (-half - e, yf + 2.1), (-half - e, yf - e), (-half + 2.15, yf - e), (-half + 2.15, yf)]
    R = [(-x, y) for x, y in L[::-1]]
    sweep_ent(ENT1, [(cx + x, y) for x, y in L + R])
    for q in (L, R):
        sweep_ent(ENT2, [(cx + x, y) for x, y in q])
    boxp(cx - half + .8, cx + half - .8, yf + .8, .75, 8.12, 8.46, 'floor', t_ground(cx, 7.6), .5, 'growx')
    boxp(cx - half + .1, cx + half - .1, yf + .8, .75, 13.6, 13.975, 'floor', t_upper(cx, 13.2), .5, 'growx')


def pav_side(cx, half, yf, s, r, uw):
    """Dinding sisi pavilion: gerbang kecil di bawah, tingkap di atas."""
    deg = 90 * s
    F = FR(cx + s * half, 0, deg)
    m = lambda y: y * s
    u = m((yf) / 2 + .1)
    a, b = sorted((m(yf + .95), m(0)))
    zs = ZS if r > 1.5 else 4.7
    low = rect(a, b, 1.1, 7.32).difference(arch_poly(u, r, 1.0, zs)).difference(ring_poly(u, zs, r + .55).intersection(rect(u - 4, u + 4, zs, 9)))
    wall(F, low, 0, .9, blk=1.35)
    arch(F, u, r, .55, 0, .9, 11, zs)
    up = rect(a, b, Z1, 12.5).difference(rect(u - uw / 2, u + uw / 2, 9.75, 12.1))
    wall(F, up, 0, .75, blk=1.6)
    window(F, u, .2, 9.75, uw, 2.35, max(2, int(uw / .48)), 5)
    plinth(F, a, u - r, -.1, 1.0)
    plinth(F, u + r, b, -.1, 1.0)
    f0 = m(yf + 1.05)
    c0 = F @ Vector((f0, -.5, 0))
    plinth(F, f0 - 1.1, f0 + 1.1, -.9, -.1)
    for lv in '12':
        column('col' + lv, f0 + m(.55) * 1.0, -.46, F)
    a, b = sorted((m(yf + 2.4), m(-.3)))
    if b - a > 1.5:
        balustrade(F, a, b, 0, 14.05, dt=.8)


def gable(cx, half, yf):
    """Pedimen segi tiga tengah."""
    for s in (-1, 1):
        q = [(cx, 18.05), (cx + s * (half + 1.15), 13.98), (cx + s * (half + 1.15), 14.4 - .9), (cx, 17.5)]
        q = Polygon([(cx, 17.42), (cx + s * (half + 1.2), 13.72), (cx + s * (half + 1.2), 14.12), (cx, 17.98)])
        b = MB().prism(q, yf - 1.0, yf + 3.0, 0)
        b.prism(Polygon([(cx, 17.98), (cx + s * (half + 1.3), 14.12), (cx + s * (half + 1.3), 14.28), (cx, 18.16)]), yf - 1.15, yf + 3.0, 0)
        for i in range(11):                                  # modilion
            f = (i + .6) / 11.4
            x, z = cx + s * (half + .9) * f, 17.42 - 3.7 * f * (half + .9) / (half + 1.2)
            b.box(x - .13, x + .13, yf - .8, yf - .02, z - .24, z + .02)
        put(b.mesh(nm('pedimen'), [M['cement']]), t0=13.35 + .15 * (s > 0), d=.55, mode=('from', (s * 3.0, 0, 3.0)))


def curved(cx, half, yf):
    """Pedimen melengkung pavilion sisi."""
    zt, hw = 18.05, half + 1.2
    rise = zt - 14.05
    R = (hw * hw + rise * rise) / (2 * rise)
    zc, A = zt - R, math.asin(hw / R)
    N = 16
    for i in range(N):
        a0, a1 = -A + 2 * A * i / N, -A + 2 * A * (i + 1) / N
        P2 = lambda rr, a: (cx + rr * math.sin(a), zc + rr * math.cos(a))
        b = MB().prism(Polygon([P2(R - .5, a0), P2(R - .5, a1), P2(R - .12, a1), P2(R - .12, a0)]), yf - 1.05, yf + 2.4, 0)
        b.prism(Polygon([P2(R - .12, a0), P2(R - .12, a1), P2(R + .06, a1), P2(R + .06, a0)]), yf - 1.25, yf + 2.4, 0)
        am = (a0 + a1) / 2
        x, z = P2(R - .62, am)
        b.box(x - .13, x + .13, yf - .85, yf, z - .12, z + .16)
        put(b.mesh(nm('lengkung'), [M['cement']]), t0=13.0 + .07 * min(i, N - 1 - i) + .1 * (cx > 0), d=.35, amp=2.2)
    return R - .5, zc


def loggia(F, u0, u1, n, s, glazed=False):
    """Serambi tiga aras pada sayap hujung."""
    us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    lo, hi = min(u0, u1), max(u0, u1)
    w0 = F @ Vector(((u0 + u1) / 2, 0, 0))
    boxp(lo, hi, -.1, 2.4, 4.6, 5.1, 'cement', t_ground(w0.x, 4.6), F=F)
    boxp(lo, hi, 0, 2.4, 8.1, 8.5, 'cement', t_ground(w0.x, 7.4), F=F)
    boxp(lo, hi, 0, 2.4, 0, .32, 'floor', 5.0, F=F)
    for i, u in enumerate(us):
        uu = u + (.3 if i == 0 else -.3 if i == n else 0) * (1 if u1 > u0 else -1)
        column('colG', uu, .3, F)
        column('colU', uu, .25, F)
        boxp(uu - .2, uu + .2, .05, .5, 5.1, 8.1, 'cement', t_ground(w0.x, 6.0), F=F)
    for a, b in zip(us, us[1:]):
        a, b = min(a, b) + .28, max(a, b) - .28
        balustrade(F, a, b, .28, 5.1)
        balustrade(F, a, b, .25, 8.52)
        if n > 2:
            q = rect(a - .1, b + .1, 6.9, 8.12).difference(seg_arch_poly((a + b) / 2, b - a, 5, 7.05, .42))
            wall(F, q, .1, .42, 'cement', 1.4)
    balustrade(F, lo + .3, hi - .3, 0, 14.05, dt=.7)


def turret(x, y):
    """Menara oktagon kecil (chattri) di bucu."""
    k = dict(n=8, phase=math.pi / 8, smooth=False)
    for i, (z0, z1) in enumerate(((0, 2.8), (2.8, 5.6), (5.6, 8.5), (8.5, 11.2), (11.2, 14.0))):
        b = MB().lathe([(.95, z0), (.95, z1)], cx=x, cy=y, **k)
        if i in (2, 4):
            b.lathe([(.95, z1 - .5), (1.2, z1 - .3), (1.5, z1 - .1), (1.5, z1)], cx=x, cy=y, **k)
        put(b.mesh(nm('turet'), [M['cement']]), t0=t_any(x, z0), d=.35, amp=2)
    b = MB().lathe([(.74, 14.0), (.74, 16.7), (.98, 16.85), (.98, 17.05), (.7, 17.1)], cx=x, cy=y, **k)
    put(b.mesh(nm('turet'), [M['cement']]), t0=14.0, d=.4, mode='rise')
    b = MB()
    for i in range(8):
        a = math.pi / 4 * i
        b.beam((x + .58 * math.cos(a), y + .58 * math.sin(a), 17.1), (x + .58 * math.cos(a), y + .58 * math.sin(a), 18.35), .075, 6)
    b.lathe([(.2, 17.1), (.2, 18.35)], 8, x, y)
    b.lathe([(.74, 18.35), (.86, 18.45), (.86, 18.58), (.68, 18.62)], 16, x, y)
    b.lathe([(.68, 18.62)] + [(.68 * math.cos(a * math.pi / 16), 18.62 + .72 * math.sin(a * math.pi / 16)) for a in range(1, 8)] + [(.05, 19.36), (.03, 19.8)], 16, x, y)
    put(b.mesh(nm('chattri'), [M['cement']]), t0=16.4 + .3 * rnd(x, y), d=.45, amp=4)


def mercu(zt, h):
    """Profil pucuk kubah setinggi h dari puncak zt."""
    return [(.16, zt - .003), (.16, zt + .1), (.1, zt + .16), (.17, zt + .32), (.05, zt + .45), (.02, zt + h)]


def dome_mesh(r, zb, stilt, cx=0, cy=0, n=48, m=14, fin=0.9):
    pr = [(r, zb), (r, zb + stilt)] + [(r * math.cos(math.pi / 2 * i / m), zb + stilt + r * 1.0 * math.sin(math.pi / 2 * i / m)) for i in range(1, m)]
    zt = zb + stilt + r
    pr += mercu(zt, fin) if fin else [(.16, zt - .003), (.005, zt)]
    return MB().lathe(pr, n, cx, cy, cap=False)


def end_tower(s):
    """Menara hujung bersegi dengan cucur lebar dan kubah."""
    x0, x1 = (XE, XW) if s > 0 else (-XW, -XE)
    cx, cy, hw = (x0 + x1) / 2, YT + 3.2, 3.2
    faces = [FR(cx, YT, 0), FR(cx + hw, cy, 90), FR(cx - hw, cy, -90), FR(cx, cy + hw, 180)]
    tt = lambda x, z: (t_ground(x, z) if z < 8.4 else 10.2 + (z - 8.4) / 8 * 3.4)
    for i, F in enumerate(faces):
        q = rect(-hw, hw, 0, 16.7)
        if i < 3:
            for z0, w, h in ((1.5, 1.35, 2.9), (6.0, 1.1, 1.25), (9.9, 1.35, 2.7)):
                q = q.difference(rect(-w / 2, w / 2, z0, z0 + h))
                window(F, 0, .2, z0, w, h, 3, max(2, int(h / .5)), tt)
            b = MB().prism(Polygon([(-1.0, 4.7), (1.0, 4.7), (0, 5.35)]), -.22, 0).box(-.85, .85, -.16, 0, 1.28, 1.48)
            b.box(-.85, .85, -.16, 0, 9.7, 9.88)
            for j in range(10):
                a0, a1 = math.pi * j / 10, math.pi * (j + 1) / 10
                b.prism(Polygon([(rr * math.cos(a), 12.85 + .8 * rr * math.sin(a)) for rr, a in ((.72, a0), (1.0, a0), (1.0, a1), (.72, a1))]), -.22, 0)
            put(b.xform(F).mesh(nm('hias'), [M['cement']]), t0=13.2, d=.3, mode='pop')
        if i in (1, 2):                                      # dinding sisi: 8 mm ke luar, hujungnya ke dalam (elak muka sesatah)
            q = q.intersection(rect(-hw + .02, hw - .02, 0, 16.7))
            dx = .008 if i == 1 else -.008
            wall(F @ Matrix.Translation((0, -.008, 0)), q, 0, .5, h=.62, tf=lambda x, z: tt(x - dx, z), c=.04)
        else:
            wall(F, q, 0, .5, h=.62, tf=tt, c=.04)
        for j in range(5):
            B = F @ Matrix.Translation(((j - 2) * 1.42, 0, 15.75))
            put(SH['brk'], B, t0=14.1 + .05 * j, d=.3, mode='pop')
    pts = [(cx - hw, YT), (cx + hw, YT), (cx + hw, YT + 2 * hw), (cx - hw, YT + 2 * hw)]
    pr = [(-.3, 16.66), (1.38, 16.68), (1.46, 16.9), (.1, 17.35), (-.35, 17.4), (-.35, 17.75), (-3.0, 17.78)]
    nn = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    b = MB().sweep(pr, [(p[0], p[1], a, c) for p, (a, c) in zip(pts, nn)], closed=True)
    put(b.mesh(nm('cucur'), [M['cement']]), t0=14.7, d=.45, amp=3)
    put(dome_mesh(2.72, 17.7, .12, cx, cy, fin=1.5).mesh(nm('kubah'), [M['cement']]), t0=16.6 + .5 * (s > 0), d=.7, mode='rise')


def central_dome():
    """Gendang oktagon, cucur berpendakap, rangka kayu, dan kubah bata cengkerang."""
    ri, side = 5.0, 2 * 5.0 * math.tan(math.pi / 8)
    for f in range(8):
        a = 45 * f
        F = Matrix.Translation(DC) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Translation((0, -ri, 0))
        o = (f if f <= 4 else 8 - f)
        for p, k in courses(rect(-side / 2, side / 2, 14.0, 19.4), .6):
            b = MB().prism(p, 0, .55, .035).xform(F @ Matrix.Translation((0, 0, .004 * (f % 2))))   # elak muka sesatah di bucu
            put(b.mesh(nm('gendang'), [M['brick']]), t0=14.7 + k * .13 + o * .035, d=.28, amp=1.2)
        for j in range(6):
            B = F @ Matrix.Translation(((j - 2.5) * side / 6, 0, 19.05)) @ Matrix.Diagonal((1.05, 1.0, 1.0, 1))
            put(SH['brk'], B, t0=15.95 + f * .055 + j * .02, d=.28, mode='pop')
        q = 1 / math.cos(math.pi / 8)
        c, sn = math.cos(math.pi / 8), math.sin(math.pi / 8)
        pr = [(-.3, 19.96), (1.12, 19.98), (1.2, 20.12), (1.2, 20.32), (1.3, 20.42), (.05, 20.82), (-.3, 20.84), (-.3, 21.05), (-.95, 21.06), (-.95, 19.95), (-.3, 19.955)]
        b = MB().sweep(pr, [(-side / 2, 0, -math.tan(math.pi / 8), -1), (side / 2, 0, math.tan(math.pi / 8), -1)]).xform(F)
        put(b.mesh(nm('cucur8'), [M['cement']]), t0=16.35 + o * .09, d=.36, mode=('from', tuple(F.to_3x3() @ Vector((0, -2.2, .8)))))
    # rangka kayu (centering)
    R, zb, st = 4.42, 20.95, .35
    f = MB()
    nr = 16
    for i in range(nr):
        a = 2 * math.pi * i / nr
        pt = lambda ph: (DC.x + (R - .34) * math.cos(ph) * math.cos(a), DC.y + (R - .34) * math.cos(ph) * math.sin(a), zb + st + (R - .34) * math.sin(ph))
        rib = MB()
        for j in range(8):
            rib.beam(pt(math.pi / 2 * j / 8), pt(math.pi / 2 * (j + 1) / 8), .085, 5)
        rib.beam((DC.x, DC.y, zb), pt(math.pi / 4), .05, 5)
        put(rib.mesh(nm('rusuk'), [M['timber']]), pivot=(DC.x, DC.y, zb), t0=16.75 + .035 * i, d=.4, mode='rise', t1=19.6, d1=.01)
    for ph in (.0, .4, .8, 1.15):
        ring = MB()
        for i in range(nr * 2):
            a0, a1 = math.pi * i / nr, math.pi * (i + 1) / nr
            c = lambda a: (DC.x + (R - .34) * math.cos(ph) * math.cos(a), DC.y + (R - .34) * math.cos(ph) * math.sin(a), zb + st + (R - .34) * math.sin(ph))
            ring.beam(c(a0), c(a1), .06, 5)
        put(ring.mesh(nm('gelang'), [M['timber']]), pivot=(DC.x, DC.y, zb + st + R * math.sin(ph)), t0=17.2 + .12 * ph, d=.3, mode='pop', t1=19.6, d1=.01)
    # cengkerang: 10 gelang x 28 sektor
    NR, NS = 10, 28
    for j in range(NR):
        p0, p1 = math.pi / 2 * j / NR, math.pi / 2 * (j + 1) / NR
        b = MB()
        rows = []
        for rr in (R, R - .24):
            for ph in (p0, (p0 + p1) / 2, p1):
                for g in (-.5, 0, .5):
                    a = 2 * math.pi / NS * g
                    rows.append((rr * math.cos(ph) * math.cos(a), rr * math.cos(ph) * math.sin(a), st + rr * math.sin(ph)))
        Fc = []
        for u in range(2):
            for v in range(2):
                i0 = u * 3 + v
                Fc.append((i0, i0 + 1, i0 + 4, i0 + 3))
        b.add(rows, Fc, True)
        ed = [(0, 1), (1, 2), (2, 5), (5, 8), (8, 7), (7, 6), (6, 3), (3, 0)]
        b.add(rows, [(q, p, p + 9, q + 9) for p, q in ed])
        me = b.mesh(nm('cengkerang'), [M['batakubah']])
        order = sum(1 for _ in range(j))
        for i in range(NS):
            a = 2 * math.pi * i / NS
            B = Matrix.Translation((DC.x, DC.y, zb)) @ Matrix.Rotation(a, 4, 'Z')
            ph = (p0 + p1) / 2
            out = Vector((math.cos(ph) * math.cos(a), math.cos(ph) * math.sin(a), math.sin(ph) + .3)) * 1.7
            t0 = 17.35 + 2.0 * (j + (i / NS)) / NR
            put(me, B, t0=t0, d=.26, mode=('from', tuple(out)), t1=19.62, d1=.01)
    put(MB().lathe([(4.75, 20.95), (4.75, 21.15), (4.42, 21.2)], 48, DC.x, DC.y, cap=False).mesh('alaskubah', [M['cement']]), t0=17.0, d=.3, mode='pop')
    put(MB().lathe([(R, 0), (R, st + .01)], 72, cap=False).lathe([(R - .24, st + .01), (R - .24, 0)], 72, cap=False).mesh('leherkubah', [M['batakubah']]),
        Matrix.Translation((DC.x, DC.y, zb)), t0=17.05, d=.3, mode='rise', t1=19.62, d1=.01)
    full = dome_mesh(R, 0, st, 0, 0, 72, 20, 0)
    put(full.mesh('kubah_utama', [M['batakubah']]), Matrix.Translation((DC.x, DC.y, zb)), (DC.x, DC.y, zb), t0=19.6, d=.011, mode='grow')
    put(MB().lathe(mercu(st + R, 1.0), 72, cap=False).mesh('mercu', [M['batakubah']]),      # pucuk naik bersama nota terakhir syot
        Matrix.Translation((DC.x, DC.y, zb)), (DC.x, DC.y, zb + st + R), t0=19.6, d=.35, mode='rise')


def body():
    """Dinding dalam, dinding belakang, lantai, bumbung."""
    F = FR(0, 4.4)
    lo = rect(-XT, XT, .3, 8.12)
    up = rect(-XT, XT, Z1, 13.55)
    xs = [s * (XC + P * (i + .5)) for s in (-1, 1) for i in range(4)]
    for x in xs:
        for dx in (-1.35, 1.35):
            lo = lo.difference(rect(x + dx - .62, x + dx + .62, .2, 3.6))
            up = up.difference(rect(x + dx - .55, x + dx + .55, Z1 - .1, 11.4))
            window(F, x + dx, .15, .32, 1.24, 3.25, 2, 6)
            window(F, x + dx, .15, Z1 + .02, 1.1, 2.85, 2, 5)
    lo = lo.difference(arch_poly(0, 1.7, .2, 3.2))
    wall(F, lo, 0, .4, h=1.2, blk=6.6, c=0)
    wall(F, up, 0, .4, h=1.0, blk=6.6, c=0)
    G = FR(0, YB, 180)
    back = rect(-XW, XW, 0, 13.9)
    for i in range(-13, 14):
        for z0, h in ((.4, 3.4), (9.4, 2.0)):
            back = back.difference(rect(i * 4.4 - .7, i * 4.4 + .7, z0, z0 + h))
            window(G, i * 4.4, .15, z0, 1.4, h, 3, int(h / .55))
    wall(G, back, 0, .5, h=1.24, blk=8.8, c=.03)
    for x in [i * 13.2 for i in range(-3, 4)]:               # dinding bilik tingkat atas
        boxp(x - .15, x + .15, 4.8, 20.5, Z1, 13.5, 'brick', t_upper(x, 9.4), .5, 'grow')
        boxp(x - .15, x + .15, 4.8, 20.5, .3, 8.1, 'brick', t_ground(x, 2.0), .5, 'grow')
    boxp(-XT, XT, 11.6, 11.9, Z1, 13.4, 'brick', 11.2, .6, 'grow')
    for s in (-1, 1):                                        # lantai konkrit merebak dari tengah ke kedua-dua sayap
        put(MB().box(0, XT, min(0, s * YB), max(0, s * YB), -.2, .3).mesh(nm('lantai') if s < 0 else 'lantai_kanan', [M['floor']]),
            Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Z'), t0=3.95, d=.95, mode='growl')
    put(MB().box(0, -(YC + .3), -XC + .5, XC - .5, -.2, .22).mesh(nm('lantai'), [M['floor']]),
        Matrix.Rotation(-math.pi / 2, 4, 'Z'), t0=4.15, d=.6, mode='growl')
    # bumbung utama
    ye, yr, yk, ze, zr = 2.0, 10.4, 18.8, 14.15, 18.25
    L = math.hypot(yr - ye, zr - ze)
    ang = math.atan2(zr - ze, yr - ye)
    N = 27
    for i in range(N + 1):
        x = -44 + 88 * i / N
        b = MB()
        for a, c in (((ye, ze), (yr, zr)), ((yr, zr), (yk, ze)), ((ye, ze), (yk, ze)), ((yr, zr), (yr, ze)), ((yr, ze), ((ye + yr) / 2, (ze + zr) / 2)), ((yr, ze), ((yk + yr) / 2, (ze + zr) / 2))):
            b.beam((x, a[0], a[1] - .1), (x, c[0], c[1] - .1), .11, 4, smooth=False)
        put(b.mesh(nm('kekuda'), [M['timber']]), t0=13.2 + .05 * i, d=.32, mode='rise')
    w = 88 / 44
    b = MB().box(-w / 2, w / 2, 0, L + .15, 0, .09)
    tile = b.mesh('genting', [M['tile']])
    for i in range(44):
        x = -44 + w * (i + .5)
        t = 14.55 + 2.6 * abs(x) / 44 if abs(x) > 8 else 14.5 + rnd(x) * .4
        B = Matrix.Translation((x, ye, ze)) @ Matrix.Rotation(ang, 4, 'X')
        put(tile, B, t0=t, d=.5, mode=('from', (0, 2.4, 2.4)))
        B = Matrix.Translation((x, yk, ze)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(ang, 4, 'X')
        put(tile, B, t0=t + .1, d=.5, mode=('from', (0, -2.4, 2.4)))
    b = MB().beam((-44, yr, zr + .1), (44, yr, zr + .1), .2, 8)
    put(b.mesh('perabung', [M['tile']]), t0=17.4, d=.5, mode='growx')


def wings(s):
    """Bucu blok utama, serambi hujung dan badan sayap."""
    a, b = sorted((s * X2, s * (XT - .7)))
    F = FR()
    wall(F, rect(a, b, 1.1, 7.32), 0, .8, blk=1.3)
    wall(F, rect(a, b, Z1, 12.5), 0, .8, blk=1.3)
    plinth(F, a, b, -.1, .9)
    for lv in '12':
        column('col' + lv, s * (X2 + .75), -.34)
    q = [(s * X2, 0), (s * XT, 0)]
    q = q if s > 0 else q[::-1]
    for pr in (ENT1, ENT2):
        sweep_ent(pr, q)
        side = [(s * XT, 1.0), (s * XT, YR)]
        sweep_ent(pr, side if s > 0 else side[::-1])
        fr = [(s * XT, YR), (s * XE, YR)]
        sweep_ent(pr, fr if s > 0 else fr[::-1])
    turret(s * (XT - .45), .45)
    turret(s * (XT + .15), YR - .1)
    loggia(FR(s * XT, 0, 90 * s), s * 1.3, s * (YR - .9), 1, s)
    loggia(FR(0, YR), s * (XT + .5), s * XE, 4, s)
    # dinding belakang serambi + badan sayap
    a, b = sorted((s * XT, s * XE))
    g = rect(a, b, .3, 13.9)
    for i in range(4):
        x = s * (XT + .9 + 1.75 * i + .3)
        for z0, h in ((.32, 3.2), (Z1 + .05, 2.8)):
            g = g.difference(rect(x - .5, x + .5, z0, z0 + h))
            window(FR(0, YR + 2.4), x, .15, z0, 1.0, h, 2, 5)
    wall(FR(0, YR + 2.4), g, 0, .4, h=1.2, c=0)
    G = FR(s * (XT - 2.7), 0, 90 * s)
    y0, y1 = sorted((s * 2.0, s * YB))
    wall(G, rect(y0, y1, .3, 13.9), 0, .4, h=1.2, c=0)
    G = FR(s * XW, 0, 90 * s)
    y0, y1 = sorted((s * 14.8, s * YB))
    wall(G, rect(y0, y1, 0, 14.0), 0, .5, h=1.24, c=.03)
    a, b = sorted((s * XT, s * XW))
    boxp(a, b, YR + 2.4, YB, 8.1, 8.46, 'floor', 9.6, .5, 'growx')
    boxp(a, b, YR, YB, 13.6, 13.985, 'floor', 13.0, .5, 'growx')
    a, b = sorted((s * X1, s * XT))
    boxp(a, b, .75, YB, 8.12, 8.46, 'floor', 9.5, .5, 'growx')
    boxp(a, b, .75, YB, 13.6, 13.98, 'floor', 13.0, .5, 'growx')


def build():
    shared()
    for s in (-1, 1):
        main_wing(s)
    top = Polygon([(-XC, Z1), (XC, Z1), (XC, 14.0), (0, 17.42), (-XC, 14.0)])
    pavilion(0, XC, YC, 2.45, 'gable', top)
    gable(0, XC, YC)
    for s in (-1, 1):
        pav_side(0, XC, YC, s, 2.05, 3.2)
        R, zc = curved(s * XP, 5.8, YS)
        t = rect(s * XP - 5.8, s * XP + 5.8, Z1, 14.0).union(ring_poly(s * XP, zc, R, 96).intersection(rect(s * XP - 5.8, s * XP + 5.8, 13.9, 19)))
        pavilion(s * XP, 5.8, YS, 2.35, 'curve', t.buffer(0))
        for q in (-1, 1):
            pav_side(s * XP, 5.8, YS, q, 1.1, 2.2)
        wings(s)
        end_tower(s)
    body()
    central_dome()
