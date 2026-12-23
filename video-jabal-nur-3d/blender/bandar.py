"""Rupa bumi, bangunan, jalan, kereta dan pokok bandar Makkah."""
import math
import os
import numpy as np
import bpy
from asas import MB, Kumpulan, grid, mesh

MODEN = []                                                 # objek hari ini (disembunyikan dalam babak 610 M)
G = {}


def aras(x, y):
    a, (X0, X1, Y0, Y1, d) = G['tanah']
    fx, fy = np.clip((np.asarray(x) - X0) / d - .5, 0, a.shape[1] - 1.001), np.clip((np.asarray(y) - Y0) / d - .5, 0, a.shape[0] - 1.001)
    i, j = fx.astype(int), fy.astype(int)
    u, v = fx - i, fy - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def build():
    MODEN.clear()
    f = os.environ['NUR_OLAH']
    t = np.load(f'{f}/tanah.npz')
    G['tanah'] = (t['z'], t['ekst'])
    X0, X1, Y0, Y1, d = t['ekst']
    nur = np.load(f'{f}/nur3.npz')
    P, u, v = nur['P'], nur['u'], nur['v']
    # ---- tanah dekat 12.5 m, dilubangkan di bawah tampalan Jabal Nur
    x, y = np.arange(X0 + 100, X1 - 99, 12.5), np.arange(Y0 + 100, Y1 - 99, 12.5)
    Z = aras(*np.meshgrid(x, y))
    cx, cy = np.meshgrid((x[:-1] + x[1:]) / 2 - P[0], (y[:-1] + y[1:]) / 2 - P[1])
    grid('bumi', x, y, Z, 'bumi', (cx > u[0] + 14) & (cx < u[-1] - 14) & (cy > v[0] + 14) & (cy < v[-1] - 14))
    # ---- gunung-ganang jauh 100 m
    j = np.load(f'{f}/jauh.npz')
    q = j['f']
    cx, cy = np.meshgrid((q[:-1] + q[1:]) / 2, (q[:-1] + q[1:]) / 2)
    lub = (cx > x[0] + 60) & (cx < x[-1] - 60) & (cy > y[0] + 60) & (cy < y[-1] - 60)
    zz = j['z'] - 293.0
    QX, QY = np.meshgrid(q, q)
    zz = zz - 6.0 * ((QX > x[0] - 150) & (QX < x[-1] + 150) & (QY > y[0] - 150) & (QY < y[-1] + 150))
    grid('jauh', q, q, zz, 'bumi', lub)
    # ---- bangunan dan jalan
    b = np.load(f'{f}/bandar.npz')
    MODEN.append(mesh('bandar', b['v'], b['l'], b['s'], ('dinding', 'bumbung', 'alat'), b['m'], b['uv'], {'warna': b['warna'], 'jenis': b['jenis']}))
    r = np.load(f'{f}/jalan.npz')
    MODEN.append(mesh('jalan', r['v'], r['l'], np.arange(len(r['kelas'])) * 4, 'jalan', None, r['uv'], {'kelas': r['kelas']}))
    pokok(np.load(f'{f}/pokok.npz'))
    kereta(np.load(f'{f}/kereta.npz'))


def pokok(p):
    """Rumpun daun rendah poligon pada titik tumbuhan imej satelit."""
    g = (1 + 5 ** .5) / 2
    a = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]) / math.hypot(1, g)
    F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    rng = np.random.default_rng(3)
    n, s = len(p['p']), p['s'][:, None, None]
    V = a[None] * s * rng.uniform(.75, 1.25, (n, 12, 1)) * np.array([1, 1, .85]) + p['p'][:, None] + np.array([0, 0, 1])[None, None] * s * .95
    k = np.arange(n)[:, None, None] * 12
    MODEN.append(mesh('pokok', V.reshape(-1, 3), (F[None] + k).ravel(), np.arange(n * 20) * 3, 'daun', licin=True))


def kereta(q):
    rng = np.random.default_rng(12)
    p, o, k = q['p'], q['o'], q['k']
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))])
    pj = s[o[1:] - 1] - s[o[:-1]]
    jr = np.array([np.hypot(*(p[a:b, :2] - (1700, 2000)).T).min() for a, b in zip(o[:-1], o[1:])])   # utamakan koridor penerbangan
    w = pj * np.array([0, .5, 1.0, 1.7])[k] * np.clip(1.3 - jr / 5000, .12, 1)
    n = 3400
    i = rng.choice(len(k), n, p=w / w.sum())
    G['kereta'] = dict(p=p, s=s, a=s[o[:-1]][i], L=pj[i], s0=rng.uniform(0, 1, n) * pj[i], v=np.array([0, 9.0, 13.0, 20.0])[k[i]] * rng.uniform(.8, 1.2, n), arah=rng.choice([-1, 1], n),
                       lorong=np.array([0, 1.9, 2.4, 2.6])[k[i]] + rng.integers(0, 2, n) * np.array([0, 0, 2.6, 3.0])[k[i]])
    m = MB()
    m.kotak(-2.2, 2.2, -.88, .88, .28, .86, (-1, 0, 0))
    m.kotak(-1.35, .95, -.76, .76, .86, 1.42, (.035, .04, .045))
    for g in (-1, 1):
        m.f([(2.21, g * .72 - .16, .52), (2.21, g * .72 + .16, .52), (2.21, g * .72 + .16, .74), (2.21, g * .72 - .16, .74)], (1, .9, .7), 1)
        m.f([(-2.21, g * .72 + .16, .56), (-2.21, g * .72 - .16, .56), (-2.21, g * .72 - .16, .76), (-2.21, g * .72 + .16, .76)], (.3, .02, .02), 2)
    pal = np.array([(.70, .70, .69), (.42, .43, .44), (.05, .05, .055), (.20, .21, .22), (.34, .05, .04), (.06, .10, .22), (.45, .38, .28)])
    c = pal[rng.choice(7, n, p=(.46, .16, .12, .12, .05, .04, .05))]
    G['kereta']['g'] = Kumpulan('kereta', m, n, ('kereta', 'lampudepan', 'lampubelakang'), c, rng.choice([1.0, 1.08, 1.55], n, p=(.7, .22, .08)))
    MODEN.append(G['kereta']['g'].ob)


def set_kereta(t):
    q = G['kereta']
    s = q['a'] + np.mod(np.where(q['arah'] > 0, q['s0'] + q['v'] * t, q['s0'] - q['v'] * t), q['L'])
    P = np.column_stack([np.interp(s, q['s'], q['p'][:, i]) for i in range(3)])
    D = np.column_stack([np.interp(s + 3, q['s'], q['p'][:, i]) - np.interp(s - 3, q['s'], q['p'][:, i]) for i in range(2)]) * q['arah'][:, None]
    ar = np.arctan2(D[:, 1], D[:, 0])
    P[:, 0] += np.sin(ar) * q['lorong']
    P[:, 1] -= np.cos(ar) * q['lorong']
    q['g'].letak(P, ar)


def set_moden(ada):
    for ob in MODEN:
        if ob.hide_render == ada:
            ob.hide_render = not ada
