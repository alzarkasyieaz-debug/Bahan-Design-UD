"""Tapak, landskap, landasan, kereta api wap, perancah, pekerja dan lampu."""
import math
import numpy as np
import bpy
from geo import *
from materials import M
import station as st
from station import nm, boxp, rnd, FR, P, XC, X1, X2, XT, XE, XW, YC, YS, YT, YR, YB, XP, DC

LIGHTS, WORKERS, CRANES, TRAIN, PUFFS = [], [], [], {}, []
RY = 31.5                                                # landasan utama


def terrain():
    put(MB().box(-6000, 6000, -3000, 6000, -2, 0).mesh('tanah', [M['ground']]))
    rng = np.random.default_rng(7)
    ph = rng.uniform(0, 6.28, (9, 2))

    def ridge(x, o):
        return sum(a * math.sin(x * f + ph[i][0] + o) for i, (a, f) in enumerate(((.26, .0021), (.20, .0047), (.12, .0093), (.05, .019))))
    for row, (y0, h, wid, o) in enumerate(((1100, 95, 420, 0.0), (1750, 165, 620, 2.2), (2700, 255, 900, 4.1))):
        nx, ny = 300, 16
        V, F = [], []
        for j in range(ny + 1):
            v = j / ny
            for i in range(nx + 1):
                x = -3600 + 7200 * i / nx
                e = h * max(.12, .62 + ridge(x, o)) * math.sin(math.pi * min(1, v * 1.0) * .5) ** 1.3
                e += h * .09 * math.sin(x * .013 + v * 9 + o) * v + h * .05 * math.sin(x * .031 - v * 17) * v
                V.append((x + 14 * math.sin(v * 8 + i * .5), y0 + wid * v, max(-2, e) if j else -2))
        for j in range(ny):
            for i in range(nx):
                a = j * (nx + 1) + i
                F.append((a, a + 1, a + nx + 2, a + nx + 1))
        put(MB().add(V, F, True).mesh(nm('banjaran'), [M['hill']]))
    for cx, cy, r, h, sd in ((820, 800, 120, 88, 1), (1060, 930, 165, 112, 2), (640, 1010, 90, 70, 3), (-1050, 820, 130, 90, 4)):
        q = np.random.default_rng(sd)                       # bukit batu kapur Lembah Kinta
        k1, k2 = q.uniform(0, 6.28, 5), q.uniform(0, 6.28, 5)
        n, m = 56, 14
        V, F = [], []
        for j in range(m + 1):
            v = j / m
            for i in range(n):
                a = 2 * math.pi * i / n
                w = 1 + .20 * math.sin(2 * a + k1[0]) + .12 * math.sin(3 * a + k1[1]) + .07 * math.sin(7 * a + k1[2] + 2 * v) + .04 * math.sin(13 * a + 5 * v)
                rr = r * w * (1 - .22 * v ** 1.5 if v < .72 else (1 - .134) * math.cos((v - .72) / .28 * math.pi / 2) ** .7 + .001)
                V.append((cx + rr * math.cos(a), cy + rr * .8 * math.sin(a), h * (v / .72 * .80 if v < .72 else .80 + .20 * math.sin((v - .72) / .28 * math.pi / 2)) * (1 + .1 * math.sin(3 * a + k2[0])) - 2))
        for j in range(m):
            for i in range(n):
                F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        put(MB().add(V, F, True).mesh(nm('karst'), [M['karst']]))


def tree_mesh(seed, h, spread, leaves, mat, lsz=.62):
    q = np.random.default_rng(seed)
    b = MB()
    top = Vector((q.uniform(-.3, .3), q.uniform(-.3, .3), h * .52))
    b.beam((0, 0, -.3), top * .55, .045 * h, 7, 0, .034 * h)
    b.beam(top * .55, top, .034 * h, 7, 0, .024 * h)
    blobs = []
    for i in range(9):
        a, r = 2.4 * i + q.uniform(0, .6), spread * (.25 + .62 * (i / 8) ** .6)
        c = Vector((r * math.cos(a), r * math.sin(a), h * (.62 + .30 * (1 - i / 8) + q.uniform(-.05, .05))))
        blobs.append((c, spread * q.uniform(.36, .52)))
        b.beam(top * .8, c, .016 * h, 5, 0, .006 * h)
    V, F = [], []
    for k in range(leaves):
        c, r = blobs[int(q.integers(len(blobs)))]
        d = Vector(q.normal(size=3)).normalized()
        p = c + Vector((d.x, d.y, d.z * .72)) * r * q.uniform(.72, 1.05)
        nrm = (d + Vector(q.normal(size=3)) * .45).normalized()
        t1 = nrm.orthogonal().normalized()
        t1 = (Matrix.Rotation(q.uniform(0, 6.28), 3, nrm) @ t1)
        t2 = nrm.cross(t1)
        s = lsz * q.uniform(.7, 1.25)
        o = len(V)
        V += [p - t1 * s, p + t2 * s * .55, p + t1 * s, p - t2 * s * .55]
        F.append((o, o + 1, o + 2, o + 3))
    b.add(V, F, False, 1)
    return b.mesh(nm('pokok'), [M['trunk'], M[mat]])


def palm_mesh(seed, h):
    q = np.random.default_rng(seed)
    b = MB()
    b.lathe([(.30, -.2), (.24, .5), (.21, h * .5), (.17, h * .82)], 9, cap=False)
    b.lathe([(.17, h * .82), (.2, h * .86), (.12, h)], 9, mat=1, cap=False)
    for i in range(15):
        a = 2 * math.pi * i / 15 + q.uniform(-.15, .15)
        up = q.uniform(.15, 1.0)
        L = h * .36
        pts = []
        for j in range(8):
            u = j / 7
            pts.append(Vector((math.cos(a) * L * u, math.sin(a) * L * u, h + L * (up * .75 * u - (.55 + .5 * up) * u * u))))
        side = Vector((-math.sin(a), math.cos(a), 0))
        for j in range(7):
            for s in (-1, 1):
                for f in (0, .5):
                    p = pts[j].lerp(pts[j + 1], f)
                    w = L * .30 * math.sin(math.pi * min(1, (j + f + 1.2) / 8.2)) + .05
                    e = (pts[j + 1] - pts[j]).normalized()
                    tip = p + side * s * w + e * w * .5 - Vector((0, 0, w * .35))
                    b.add([p - e * .07, p + e * .09, tip], [(0, 1, 2)], False, 1)
    return b.mesh(nm('palma'), [M['palmtrunk'], M['palm']])


def scatter():
    T = [tree_mesh(1, 10, 4.6, 1500, 'leafA', .8), tree_mesh(2, 13, 6.0, 1900, 'leafC', .95), tree_mesh(3, 8, 3.6, 1100, 'leafB', .7), tree_mesh(4, 11, 5.4, 1600, 'leafC', .85)]
    PM = [palm_mesh(5, 10.5), palm_mesh(6, 9.0)]
    q = np.random.default_rng(11)

    def place(me, x, y, s, **k):
        B = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(q.uniform(0, 6.28), 4, 'Z') @ Matrix.Diagonal((s, s, s * q.uniform(.9, 1.15), 1))
        put(me, B, **k)
    n = 0
    while n < 330:                                       # hutan & kebun di belakang landasan
        x, y = q.uniform(-420, 420), 48 + 330 * q.uniform(0, 1) ** 1.5
        if abs(x) < 95 and y < 52:
            continue
        place(T[int(q.integers(4))] if q.uniform() < .86 else PM[int(q.integers(2))], x, y, q.uniform(.8, 1.7))
        n += 1
    for _ in range(90):                                  # kiri dan kanan tapak
        s = 1 if q.uniform() < .5 else -1
        place(T[int(q.integers(4))] if q.uniform() < .7 else PM[int(q.integers(2))], s * (88 + 190 * q.uniform() ** 1.3), q.uniform(-70, 22), q.uniform(.7, 1.35))
    # landskap siap: palma di laluan tengah, pokok hiasan di hadapan arked
    # palma membingkai tepi padang supaya arked kekal nampak dalam syot penutup
    for i, (x, y, z) in enumerate(((27.5, -58, .95), (34, -50, .86), (43, -40, .80), (52, -31.5, .76))):
        for s in (-1, 1):
            place(PM[i % 2], s * x, y, z, t0=22.1 + .14 * i, d=.6, mode='pop')
    for i, x in enumerate((50.5, 58)):
        for s in (-1, 1):
            place(T[2], s * x, -8, .50, t0=22.0 + .1 * i, d=.6, mode='pop')
    return T, PM


def rails():
    b = MB()
    for y in (RY, RY + 5, RY - 4.2):
        x0, x1 = -420, 420
        V = [(x0, y - 2.1, 0), (x0, y - 1.35, .32), (x0, y + 1.35, .32), (x0, y + 2.1, 0), (x1, y - 2.1, 0), (x1, y - 1.35, .32), (x1, y + 1.35, .32), (x1, y + 2.1, 0)]
        b.add(V, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], False, 0)
        for i in range(-190, 190):
            b.box(i * .95 - .12, i * .95 + .12, y - 1.0, y + 1.0, .3, .42, 1)
        for s in (-.53, .53):
            b.box(x0, x1, y + s - .04, y + s + .04, .42, .58, 2)
    put(b.mesh('landasan', [M['ballast'], M['sleeper'], M['steel']]))
    boxp(-78, 78, YB + .5, RY - 6.6, 0, .95, 'floor', 12.0, .6, 'growx')
    c = MB()                                             # bumbung platform
    for i in range(-10, 11):
        c.beam((i * 7.4, YB + 3.6, .9), (i * 7.4, YB + 3.6, 5.0), .1, 6, 1)
        c.beam((i * 7.4, YB + .5, 5.2), (i * 7.4, RY - 6.9, 4.8), .07, 4, 1)
    c.add([(-78, YB + .3, 5.35), (78, YB + .3, 5.35), (78, RY - 6.6, 4.85), (-78, RY - 6.6, 4.85)], [(0, 1, 2, 3)], False, 0)
    c.box(-78, 78, RY - 6.7, RY - 6.6, 4.5, 4.9, 0)
    put(c.mesh('kanopi', [M['coachroof'], M['iron']]), t0=16.0, d=.8, mode='rise')


def plan_lines():
    """Garis ukur kapur mengikut tapak sebenar + tapak asas konkrit."""
    H = [(0, YC), (XC, YC), (XC, 0), (X1, 0), (X1, YS), (X2, YS), (X2, 0), (XT, 0), (XT, YR), (XE, YR), (XE, YT), (XW, YT), (XW, YB), (0, YB)]
    for s in (-1, 1):
        pts = [(s * x, y) for x, y in H]
        tot = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        acc = 0
        geo_top = []
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b)
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            B = Matrix.Translation((a[0], a[1], .06)) @ Matrix.Rotation(ang, 4, 'Z')
            t0, d = .55 + 2.5 * acc / tot, max(.10, 2.5 * L / tot)
            put(MB().box(0, L, -.13, .13, 0, .05).mesh(nm('kapur'), [M['chalk']]), B, t0=t0, d=d, mode='growl', t1=5.2, d1=.3)
            put(MB().box(-.7 if acc else 0, L + (0 if b == pts[-1] else .7), -.85, .85, -.12, .20).mesh(nm('asas'), [M['cement2']]), Matrix.Translation((0, 0, .004 * len(geo_top) + .002 * (s > 0))) @ B, t0=2.75 + 1.7 * acc / tot + .1, d=max(.18, 2.0 * L / tot), mode='growl')
            put(MB().beam((0, 0, 0), (0, 0, 1.15), .055, 5).mesh(nm('pancang'), [M['timber']]), B, t0=t0 - .05, d=.2, mode='rise', t1=5.4, d1=.3)
            geo_top.append(1)
            acc += L
    lines = [(-X1, 4.4, X1, 4.4), (-XT, 11.7, XT, 11.7)] + [(x, 4.4, x, YB) for x in (-39.6, -26.4, -13.2, 0, 13.2, 26.4, 39.6)]
    for i, (x0, y0, x1, y1) in enumerate(lines):
        L = math.dist((x0, y0), (x1, y1))
        B = Matrix.Translation((x0, y0, .06)) @ Matrix.Rotation(math.atan2(y1 - y0, x1 - x0), 4, 'Z')
        put(MB().box(0, L, -.08, .08, 0, .04).mesh(nm('kapur'), [M['chalk']]), B, t0=2.0 + .09 * i, d=.6, mode='growl', t1=5.2, d1=.3)
        put(MB().box(0, L, -.5, .5, -.12, .16 + .004 * max(0, i - 1)).mesh(nm('asas'), [M['cement2']]), B, t0=3.5 + .07 * i, d=.6, mode='growl')
    for i in range(4):                                   # tapak tembok arked
        for s in (-1, 1):
            x = s * (XC + P * (i + .5 + .5))
            boxp(x - 1.5, x + 1.5, -1.0, 1.4, 0, .283, 'cement2', 3.7 + .1 * i, .3, 'grow')


def scaffold():
    H, W, D = 2.15, 3.3, 1.35
    mods = []
    for v in range(3):
        b = MB()
        j = lambda k: (rnd(v, k) - .5) * .10
        for y in (0, D):
            b.beam((-W / 2 + j(1), y, -.12), (-W / 2 + j(2), y, H + .18), .055, 5)
            b.beam((-W / 2 - .25, y + .07, H - .15 + j(3)), (W / 2 + .3, y + .07, H - .15 + j(4)), .045, 5)
            b.beam((-W / 2 - .2, y - .07, H * .55 + j(5)), (W / 2 + .2, y - .07, H * .55 + j(6)), .04, 5)
        b.beam((-W / 2, 0, 0), (W / 2, 0, H), .04, 5) if v != 1 else b.beam((W / 2, 0, 0), (-W / 2, 0, H), .04, 5)
        b.beam((-W / 2, -.15, H - .05), (-W / 2, D + .15, H - .05), .045, 5)
        for q in range(3):
            b.box(-W / 2 - .1 + j(7 + q), W / 2 + .1, .12 + q * .42, .48 + q * .42, H, H + .05, 1)
        mods.append(b.mesh(nm('perancah'), [M['bamboo'], M['plank']]))

    def run(xs, y, zmax, deg=0, ox=0, oy=0, base=0.0, tb=None):
        F = FR(ox, oy, deg)
        for i, x in enumerate(xs):
            for k in range(int(zmax / H)):
                z = base + k * H
                w = F @ Vector((x, y, z))
                t = tb(k, w) if tb else (8.75 + .10 * k + .012 * (w.x + 50) if z < 6.6 else 10.0 + (z - 7) / 7 * 2.4 + abs(w.x - 10) / 60 * .8)
                off = 20.75 + abs(w.x) / 60 * 1.9 + (1 - z / 20) * .35 + .3 * rnd(w.x, z)
                g = (i + round(deg / 45)) % 2
                put(mods[(i + k) % 3], F @ Matrix.Translation((x, y + .009 * g, z + .012 * g)), t0=t, d=.32, mode='rise', t1=off, d1=.34)
    seg = lambda a, b, n: [a + (b - a) * (i + .5) / n for i in range(n)]
    for s in (-1, 1):
        run([s * x for x in seg(8.0, 31.2, 7)], -2.6, 15.2)
        run([s * XP + x for x in seg(-6.6, 6.6, 4)], YS - 2.8, 15.2)
        run([s * (XE + XW) / 2 + x for x in (-1.65, 1.65)], YT - 2.6, 15.2)
        run([s * x for x in (48.8, 52.1)], YR - 2.4, 13.0)
    run(seg(-6.6, 6.6, 4), YC - 2.8, 15.2)
    for f in (2, 3, 4, 5, 6):                             # perancah gendang kubah
        run([0], -6.9, 6.5, 45 * f, DC.x, DC.y, 14.1, lambda k, w: 14.75 + .28 * k + .05 * f)


def worker_mesh(pose, cloth, trous, hat):
    b = MB()
    a = .24 if pose else .10
    b.beam((-.09, -a, 0), (-.08, 0, .82), .075, 6, 1, .095)
    b.beam((.09, a, 0), (.08, 0, .82), .075, 6, 1, .095)
    b.lathe([(.15, .78), (.17, .95), (.2, 1.3), (.13, 1.44), (.06, 1.48)], 9, mat=0)
    b.beam((-.22, 0, 1.36), (-.30, .28 if pose else -.18, .98), .05, 5, 0, .045)
    b.beam((.22, 0, 1.36), (.30, -.28 if pose else -.30, 1.02 if pose else 1.25), .05, 5, 0, .045)
    b.lathe([(.02, 1.46), (.105, 1.53), (.12, 1.62), (.09, 1.72), (.02, 1.76)], 9, mat=2)
    if hat == 0:
        b.lathe([(.30, 1.66), (.17, 1.76), (.01, 1.90)], 12, mat=3)
    else:
        b.lathe([(.10, 1.63), (.15, 1.68), (.15, 1.75), (.09, 1.83), (.01, 1.85)], 10, mat=0)
    return b.mesh(nm('pekerja'), [M[cloth], M[trous], M['skin'], M['attap']])


def workers():
    W = [worker_mesh(p, c, t, h) for p, c, t, h in ((1, 'cloth0', 'cloth4', 0), (1, 'cloth2', 'cloth0', 1), (0, 'cloth0', 'cloth2', 0), (1, 'cloth3', 'cloth4', 1), (0, 'cloth1', 'cloth0', 1), (1, 'cloth5', 'cloth4', 0))]
    q = np.random.default_rng(5)

    def add(a, b, sp, t0, t1, z=0.0):
        ob = bpy.data.objects.new('pekerja', W[int(q.integers(len(W)))])
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = HIDDEN
        ph = q.uniform(0, 50)
        if t0 > 5:                                       # bukan di awal syot: muncul seorang demi seorang
            t0 += 1.2 * rnd(ph)
        if t1 > 20:                                      # beredar seorang demi seorang
            t1 += .7 * (rnd(ph, 3) - .3)
        WORKERS.append((ob, Vector((*a, z)), Vector((*b, z)), sp, ph, t0, t1))
    for _ in range(26):
        x, y = q.uniform(-50, 50), q.uniform(-24, -13)
        add((x, y), (x + q.uniform(-14, 14), y + q.uniform(-4, 4)), q.uniform(1.6, 3.2), 0, 21.5)
    for _ in range(22):                                  # rapat dengan fasad (babak arked)
        x = q.uniform(-31, 31)
        y = -4.4 if abs(x) > 9 else -14.5
        add((x, y + q.uniform(-2, .6)), (x + q.uniform(-6, 6), y + q.uniform(-2, .6)), q.uniform(1.2, 2.6), 5, 21.2)
    for _ in range(14):
        add((q.uniform(-40, 40), q.uniform(2, 18)), (q.uniform(-40, 40), q.uniform(2, 18)), q.uniform(1.5, 3), 0, 9)
    for _ in range(26):                                  # di atas perancah
        s = -1 if q.uniform() < .5 else 1
        a, k = s * q.uniform(9, 30), int(q.integers(3, 6))
        add((a, -2.0), (s * q.uniform(9, 30), -2.0), q.uniform(.8, 1.8), 12.2, 20.6, k * 2.15 + 2.2)
    for _ in range(10):                                  # tidak dipaparkan: hanya mengekalkan urutan rawak kumpulan seterusnya
        add((q.uniform(-5, 5), -8.6), (q.uniform(-5, 5), -8.6), 1.0, 900, 900)
    for _ in range(16):                                  # orang ramai pada penamat
        x, y = q.uniform(-34, 34), q.uniform(-24, -15)
        add((x, y), (x + q.uniform(-10, 10), y + q.uniform(-1, 1)), .55, 22.8, 99)


def yard():
    """Timbunan bahan, pondok atap dan kren derik."""
    def heap(x, y, r, h, mat):
        b = MB().lathe([(r, 0), (r * .72, h * .45), (r * .3, h * .88), (.05, h)], 22, x, y)
        put(b.mesh(nm('timbunan'), [M[mat]]), t0=1.2 + rnd(x), d=.5, mode='rise', t1=21.0 + rnd(y), d1=.5)
    for x, y, r in ((-38, -19, 3.0), (18, -18.5, 2.6), (41, -21, 3.2), (-14, -21.5, 2.3)):
        heap(x, y, r, r * .55, 'sand')
    for x, y, a in ((-26, -12.5, .2), (-20.5, -14.5, -.1), (12, -13, .1), (25, -12.6, -.2), (35, -13.5, .15), (-45, -13, .0), (-8.8, -16.5, .4)):
        b = MB()
        for i in range(5):
            for j in range(3):
                for k in range(5 - (i + j) % 2):
                    b.box(i * .55 - 1.4, i * .55 - .88, j * .55 - .8, j * .55 - .28, k * .26, k * .26 + .245)
        put(b.mesh(nm('longgokbata'), [M['batabata']]), Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z'), t0=2.2 + rnd(x) * 1.6, d=.4, amp=3, t1=20.8 + rnd(x), d1=.4)
    for x, y, a in ((-32, -15.5, .1), (4.5, -18, -.2), (31, -17.5, .05), (47, -16, .3)):
        b = MB()
        for k in range(4):
            for i in range(6 - k):
                b.beam((-2.8, (i + k / 2) * .36, .18 + k * .31), (2.8 + .3 * rnd(i, k), (i + k / 2) * .36, .18 + k * .31), .17, 6)
        put(b.mesh(nm('kayu'), [M['timber']]), Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z'), t0=1.8 + rnd(y), d=.4, amp=3, t1=21.0 + rnd(x), d1=.4)
    for x, y, a in ((-60, -20, .15), (62, -24, -.2), (-66, -6, 1.4)):    # pondok atap
        b = MB()
        for sx in (-3, 0, 3):
            for sy in (-2, 2):
                b.beam((sx, sy, 0), (sx, sy, 2.5), .09, 5)
        b.box(-3, 3, 1.9, 2.0, 0, 2.4, 1)
        for s in (-1, 1):
            b.add([(-3.7, s * 2.9, 2.1), (3.7, s * 2.9, 2.1), (3.7, 0, 4.0), (-3.7, 0, 4.0)], [(0, 1, 2, 3)], False, 2)
        put(b.mesh(nm('pondok'), [M['timber'], M['canvas'], M['attap']]), Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z'), t0=1.0 + rnd(x), d=.5, mode='rise', t1=21.4, d1=.5)
    for x, y, h, L, ph, t0, t1 in ((-19, 24.2, 24, 21, 0.4, 5.0, 20.9), (20, 24.2, 24, 21, 2.1, 5.6, 21.1), (49.5, -4.0, 20, 12, 3.6, 9.2, 21.0), (-49.5, -4.0, 20, 12, 1.0, 9.0, 21.2)):
        b = MB()                                         # tiang derik + tali
        b.beam((0, 0, 0), (0, 0, h), .26, 7, 0, .17)
        for a in (.6, 2.7, 4.8):
            b.beam((0, 0, h * .97), (9 * math.cos(a), 9 * math.sin(a), 0), .03, 4, 1)
        put(b.mesh(nm('derik'), [M['timber'], M['iron']]), Matrix.Translation((x, y, 0)), t0=t0, d=.6, mode='rise', t1=t1, d1=.5)
        el = math.radians(52)
        tip = (L * math.cos(el), 0, 1.2 + L * math.sin(el))
        b = MB().beam((.2, 0, 1.2), tip, .2, 7, 0, .12).beam((0, 0, h * .97), tip, .03, 4, 1)
        b.beam(tip, (tip[0], 0, tip[2] - 6.5), .028, 4, 1).box(tip[0] - .55, tip[0] + .55, -.4, .4, tip[2] - 7.2, tip[2] - 6.5, 2)
        ob = bpy.data.objects.new('lengan', b.mesh(nm('lengan'), [M['timber'], M['iron'], M['batabata']]))
        bpy.context.scene.collection.objects.link(ob)
        CRANES.append((ob, Vector((x, y, 0)), ph, t0 + .4, t1))


def garden():
    boxp(-95, 95, -26.5, -13.2, -.02, .05, 'road', 21.0, 1.3, 'growx')
    put(MB().box(0, 53.6, -3.6, 3.6, -.02, .06).mesh(nm('blok'), [M['path']]),   # laluan memanjang dari pintu ke hadapan
        Matrix.Translation((0, -26.4, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), t0=21.35, d=1.1, mode='growl')
    b = MB().box(0, 48, -34.5, 0, 0, .09).mesh('padang', [M['lawn']])
    for s in (-1, 1):
        B = Matrix.Translation((s * 5.0, -28.0, 0)) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Z')
        me = b if s > 0 else MB().box(0, 48, 0, 34.5, 0, .09).mesh('padang', [M['lawn']])
        put(me, B, t0=21.7, d=1.3, mode='growl')
        for y in (-27.7, -62.6):
            boxp(*sorted((s * 5, s * 53)), y - .14, y + .14, 0, .2, 'kerb', 22.0, .8, 'growx')
        put(MB().box(0, 34.9, -.12, .12, 0, .2).mesh(nm('blok'), [M['kerb']]),   # bebendul laluan memanjang ke hadapan
            Matrix.Translation((s * 4.75, -27.7, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), t0=21.95, d=.9, mode='growl')
        for i in range(6):                                # pagar hidup & bunga
            y0 = -29.2 - i * 5.6
            h = MB().box(-.55, .55, -2.3, 2.3, 0, .85).mesh(nm('pagar'), [M['hedge']])
            put(h, Matrix.Translation((s * 6.1, y0 - 2.3, .05)), t0=22.4 + .09 * i, d=.45, mode='rise')
        for i in range(7):
            x = s * (12 + i * 6)
            h = MB().lathe([(1.5, 0), (1.55, .3), (1.1, .62), (.3, .75)], 16).mesh(nm('bunga'), [M['flower'] if i % 2 else M['hedge']])
            put(h, Matrix.Translation((x, -30.4, .05)), t0=22.6 + .07 * i, d=.45, mode='pop')
        boxp(*sorted((s * 8, s * 52)), -61.8, -60.9, 0, .8, 'hedge', 22.8, .6, 'growx')


def lamp_post(x, y, t0, dusk=True):
    b = MB()
    b.lathe([(.2, 0), (.2, .3), (.1, .5), (.07, 1.0), (.055, 4.2), (.1, 4.3), (.05, 4.4)], 8)
    b.lathe([(max(.01, .245 * math.cos(q)), 4.735 + .335 * math.sin(q)) for q in np.linspace(-math.pi / 2, math.pi / 2, 15)], 28, mat=1)   # bola kaca
    put(b.mesh(nm('tianglampu'), [M['iron'], M['lampu']]), Matrix.Translation((x, y, 0)), t0=t0, d=.5, mode='rise')
    light(x, y, 4.75, 330, .22, 26.2 + abs(y + 28) / 40)


def light(x, y, z, e, r, on):
    l = bpy.data.lights.new(nm('L'), 'POINT')
    l.energy, l.shadow_soft_size, l.color = 0, r, (1.0, .44, .12)
    ob = bpy.data.objects.new(l.name, l)
    ob.location = (x, y, z)
    bpy.context.scene.collection.objects.link(ob)
    ob.hide_render = True
    LIGHTS.append((ob, l, e, on))


def lights():
    glb = MB().lathe([(.02, -.24), (.17, -.17), (.24, 0), (.17, .17), (.04, .24)], 12, mat=0).beam((0, 0, .2), (0, 0, 1.3), .02, 4, 1).mesh('glob', [M['lampu'], M['iron']])
    for s in (-1, 1):
        for i in range(4):
            x = s * (XC + P * (i + .5))
            on = 25.35 + .3125 * (i + 1)
            for z, e, f in ((6.4, 560, 0), (12.0, 280, .16)):
                light(x, 2.5, z, e, .24, on + f)
                put(glb, Matrix.Translation((x, 2.5, z + .3)), t0=19, d=.1, mode='pop')
        light(s * XP, YS + 3.0, 6.2, 900, .3, 25.35 + .3125 * 5)
        light(s * (XT - 1.3), 5.2, 3.6, 260, .2, 25.35 + .3125 * 5.5)
        light(s * (XT - 1.3), 5.2, 11.6, 260, .2, 25.35 + .3125 * 5.7)
        light(s * 51, YR + 1.2, 3.5, 230, .2, 25.35 + .3125 * 6)
        light(s * 51, YR + 1.2, 11.8, 230, .2, 25.35 + .3125 * 6.2)
        for y in (-29.5, -44, -58, -73):
            lamp_post(s * 4.4, y, 22.9)
        for x in (20, 38):
            lamp_post(s * x, -27.2, 23.0)
    light(0, YC + 5, 6.4, 1500, .35, 25.35)
    light(0, 2.4, 6.4, 520, .3, 25.45)


# ------------------------------------------------------------------ kereta api wap
def _wheel(r, sp=12, w=.12):
    b = MB()
    n = 28
    V, F = [], []
    for rr, y in ((r, -w), (r, w), (r * .86, w), (r * .86, -w)):
        for i in range(n):
            a = 2 * math.pi * i / n
            V.append((rr * math.cos(a), y, rr * math.sin(a)))
    for j in range(4):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, ((j + 1) % 4) * n + (i + 1) % n, ((j + 1) % 4) * n + i))
    b.add(V, F, False)
    for i in range(sp):
        a = 2 * math.pi * i / sp
        b.beam((0, 0, 0), (r * .9 * math.cos(a), 0, r * .9 * math.sin(a)), r * .045, 4)
    b.beam((0, -w * 1.2, 0), (0, w * 1.2, 0), r * .2, 8)
    return b.mesh(nm('roda'), [M['locored']])


def train():
    parts = []

    def add(me, B, spin=None):
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = HIDDEN
        parts.append((ob, B, spin))
    ax = Matrix.Rotation(math.pi / 2, 4, 'Y')            # larik sepanjang +X
    b = MB()
    z = 2.35
    b.merge(MB().lathe([(.80, 0), (.82, 1.5), (.82, 6.4)], 24), Matrix.Translation((-3.2, 0, z)) @ ax)
    b.merge(MB().lathe([(.86, 0), (.86, 1.4), (.80, 1.5), (.55, 1.62), (.1, 1.68)], 24, mat=1), Matrix.Translation((3.2, 0, z)) @ ax)
    for x in (-1.6, .2, 1.9):
        b.merge(MB().lathe([(.845, 0), (.845, .1)], 24, mat=2), Matrix.Translation((x, 0, z)) @ ax)
    b.lathe([(.24, z + .7), (.22, z + 1.15), (.34, z + 1.5), (.36, z + 1.62), (.28, z + 1.62)], 16, 4.0, 0, 1)
    b.lathe([(.36, z + .72), (.36, z + 1.0), (.22, z + 1.25), (.03, z + 1.3)], 16, 1.1, 0, 2)
    b.lathe([(.28, z + .72), (.28, z + .95), (.14, z + 1.15), (.02, z + 1.2)], 14, -1.0, 0, 0)
    b.box(-5.4, 5.0, -1.12, 1.12, 1.28, 1.42, 1)           # papan jalan
    b.box(-5.4, 5.0, -1.13, 1.13, 1.18, 1.28, 3)
    b.box(-5.4, 4.8, -.5, .5, .75, 1.3, 1)
    for s in (-1, 1):
        b.merge(MB().lathe([(.30, 0), (.30, 1.0)], 14, mat=0), Matrix.Translation((3.5, s * 1.0, .85)) @ ax)
        b.box(-5.4, -3.2, s * 1.14 - .04, s * 1.14 + .04, 1.4, 2.5, 0)
        b.box(-5.4, -5.2, s * 1.14 - .04, s * 1.14 + .04, 2.5, 3.5, 0)
        b.box(-3.4, -3.2, s * 1.14 - .04, s * 1.14 + .04, 2.5, 3.5, 0)
    b.box(-3.26, -3.2, -1.14, 1.14, 1.4, 3.5, 0)
    b.lathe([(1.36, 0), (1.36, 2.7)], 20, arc=(math.radians(38), math.radians(142)), mat=1) if False else None
    b.box(-5.7, -3.0, -1.3, 1.3, 3.5, 3.6, 1)
    b.box(-5.5, -3.1, -.9, .9, 3.6, 3.72, 1)
    b.box(4.95, 5.15, -1.15, 1.15, .75, 1.25, 3)
    add(b.mesh('loko', [M['loco'], M['iron'], M['brass'], M['locored']]), Matrix.Identity(4))
    big, sm = _wheel(.72), _wheel(.42, 9)
    for x in (-1.9, -.2, 1.5):
        for s in (-1, 1):
            add(big, Matrix.Translation((x, s * .62, .58 + .72)), .72)
    for x in (3.3, 4.4, -3.9):
        for s in (-1, 1):
            add(sm, Matrix.Translation((x, s * .6, .58 + .42)), .42)
    rod = MB().box(-1.9, 1.5, -.04, .04, -.06, .06).mesh('rod', [M['steel']])
    for s in (-1, 1):
        add(rod, Matrix.Translation((0, s * .84, 1.30)), ('rod', .72, .34))
    b = MB().box(-9.8, -6.0, -1.1, 1.1, 1.2, 2.7, 0).box(-9.7, -6.1, -1.0, 1.0, 2.7, 3.0, 1).box(-9.9, -5.9, -1.12, 1.12, 1.05, 1.2, 3)
    add(b.mesh('tender', [M['loco'], M['iron'], M['brass'], M['locored']]), Matrix.Identity(4))
    for x in (-9.0, -7.9, -6.8):
        for s in (-1, 1):
            add(sm, Matrix.Translation((x, s * .6, 1.0)), .42)
    c = MB()                                             # gerabak
    L = 14.0
    c.box(-L / 2, L / 2, -1.25, 1.25, 1.05, 2.05, 0).box(-L / 2, L / 2, -1.25, 1.25, 2.05, 2.15, 2)
    c.box(-L / 2, L / 2, -1.2, 1.2, 2.15, 3.0, 3)
    for i in range(12):
        x = -L / 2 + i * (L / 11)
        c.box(max(-L / 2, x - .14), min(L / 2, x + .14), -1.26, 1.26, 2.1, 3.05, 1)
    c.box(-L / 2, L / 2, -1.26, 1.26, 3.0, 3.25, 1)
    V = []
    for x in (-L / 2 - .3, L / 2 + .3):
        for i in range(9):
            a = math.pi * i / 8
            V.append((x, 1.42 * math.cos(a), 3.22 + .62 * math.sin(a)))
    c.add(V, [(i, i + 1, i + 10, i + 9) for i in range(8)], True, 4)
    c.add(V, [tuple(range(8, -1, -1)), tuple(range(9, 18))], False, 4)
    c.box(-L / 2, L / 2, -.6, .6, .7, 1.05, 5)
    me = c.mesh('gerabak', [M['coach'], M['cream'], M['brass'], M['tingkap'], M['coachroof'], M['iron']])
    for k in range(5):
        x0 = -17.6 - k * 14.9
        add(me, Matrix.Translation((x0, 0, 0)))
        for x in (-5.4, -4.2, 4.2, 5.4):
            for s in (-1, 1):
                add(sm, Matrix.Translation((x0 + x, s * .6, 1.0)), .42)
    TRAIN['parts'] = parts
    q = np.random.default_rng(3)
    ico = bpy.data.meshes.new('puff')
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts:
        d = v.co.normalized()
        v.co = d * (1 + .16 * math.sin(d.x * 5 + 1) * math.sin(d.y * 6) + .1 * math.sin(d.z * 9 + d.x * 4))
    bm.to_mesh(ico)
    bm.free()
    ico.materials.append(M['smoke'])
    ico.polygons.foreach_set('use_smooth', [True] * len(ico.polygons))
    for i in range(64):
        ob = bpy.data.objects.new('puff', ico)
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = HIDDEN
        PUFFS.append((ob, q.uniform(0, 6.28, 3), q.uniform(-1, 1, 3)))


def set_train(t, xf, active):
    """xf(t) = kedudukan x hadapan loko. Asap dilepaskan pada kadar tetap."""
    x = xf(t)
    for ob, B, spin in TRAIN['parts']:
        if not active:
            ob.matrix_world = HIDDEN
            continue
        T = Matrix.Translation((x, RY, 0)) @ B
        if isinstance(spin, tuple):
            a = -x / spin[1]
            T = Matrix.Translation((spin[2] * math.cos(a), 0, spin[2] * math.sin(a))) @ T
        elif spin:
            T = T @ Matrix.Rotation(x / spin, 4, 'Y')
        ob.matrix_world = T
    n, dt = len(PUFFS), .062
    k0 = math.floor(t / dt)
    for i in range(n):
        k = k0 - i
        ob, r, u = PUFFS[k % n]
        te = k * dt
        age = t - te
        life = n * dt
        if not active or age < 0 or age > life:
            ob.matrix_world = HIDDEN
            continue
        a = age / life
        xe = xf(te) + 4.0
        s = .50 + 3.4 * a ** .60
        p = (xe - 1.2 * age + u[0] * a * 1.6, RY + u[1] * a * 1.8 + age * .25, 4.3 + 15.0 * a ** .80 + u[2] * a * 1.5)
        ob.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(r[0] + a, 4, 'Z') @ Matrix.Rotation(r[1], 4, 'X') @ Matrix.Diagonal((s, s, s * .9, 1))
        ob.color = (1, 1, 1, .62 * (1 - a) ** 1.3 * min(1, a * 20))


def set_workers(t):
    for ob, a, b, sp, ph, t0, t1 in WORKERS:
        k = min(1, (t - t0) / .3 if t0 > 5 else 1, (t1 - t) / .3 if t1 > 20 else 1)
        if not t0 <= t <= t1 or k <= 0:
            if ob.matrix_world.translation.z > -300:
                ob.matrix_world = HIDDEN
            continue
        d = b - a
        L = max(.5, d.length)
        u = ((t * sp + ph) / L) % 2
        f, sgn = (u, 1) if u < 1 else (2 - u, -1)
        p = a + d * f
        yaw = math.atan2(d.y * sgn, d.x * sgn) + math.pi / 2
        w = t * sp * 5 + ph
        ob.matrix_world = Matrix.Translation((p.x, p.y, p.z + .05 * abs(math.sin(w)))) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(.06 * math.sin(w), 4, 'Y') @ Matrix.Scale(ease_out(k), 4)


def set_cranes(t):
    for ob, p, ph, t0, t1 in CRANES:
        k = min(1, max(0, (t - t0) / .5)) * min(1, max(0, (t1 - t) / .3))
        if k <= 0:
            ob.matrix_world = HIDDEN
        else:
            a = ph + .55 * math.sin(t * 1.15 + ph) + .25 * math.sin(t * 2.1)
            ob.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(ease_out(k), 4)


def set_lights(t, dusk):
    for ob, l, e, on in LIGHTS:
        k = max(0.0, min(1.0, (t - on) / .28)) if dusk else 0.0
        fl = 1 + (.5 * math.sin((t - on) * 60) * max(0, 1 - (t - on) / .35) if t > on else 0)
        l.energy = e * k * fl
        ob.hide_render = k <= 0


def build():
    from materials import simple
    simple('cement2', '#a59c8d', '#857c70', 1.2, 0.9, coord='World')
    terrain()
    scatter()
    rails()
    plan_lines()
    scaffold()
    yard()
    workers()
    garden()
    lights()
    train()
