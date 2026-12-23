"""Perkakas mesh berasaskan numpy, lengkung masa dan kumpulan bergerak (kereta, orang)."""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector  # noqa: F401
import bahan as bh

OLAH = None


def ease_io(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def ease_out(u, p=3):
    return 1 - (1 - min(1.0, max(0.0, u))) ** p


def ramp(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def lerp(a, b, u):
    return tuple(p + (q - p) * u for p, q in zip(a, b)) if hasattr(a, '__len__') else a + (b - a) * u


def mesh(name, V, L, S, bahan, mi=None, uv=None, attr=None, warna=None, licin=False, coll=None):
    """V (n,3); L indeks bucu berturutan; S mula setiap muka. attr: {nama: nilai setiap muka}; warna: (m,3) setiap muka."""
    me = bpy.data.meshes.new(name)
    V, L, S = np.asarray(V, np.float32), np.asarray(L, np.int32), np.asarray(S, np.int32)
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.ravel())
    me.loops.add(len(L))
    me.loops.foreach_set('vertex_index', L)
    me.polygons.add(len(S))
    me.polygons.foreach_set('loop_start', S)
    me.polygons.foreach_set('use_smooth', np.full(len(S), licin))
    if mi is not None:
        me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    if uv is not None:
        me.uv_layers.new(name='UV').data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    for k, a in (attr or {}).items():
        me.attributes.new(k, 'FLOAT', 'FACE').data.foreach_set('value', np.asarray(a, np.float32))
    if warna is not None:
        me.attributes.new('c', 'FLOAT_COLOR', 'FACE').data.foreach_set('color', np.column_stack([warna, np.ones(len(warna))]).astype(np.float32).ravel())
    for b in ([bahan] if isinstance(bahan, str) else bahan):
        me.materials.append(bh.M[b])
    me.update(calc_edges=True)
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def grid(name, x, y, Z, bahan, buang=None, licin=True):
    """Permukaan ketinggian; buang = topeng sel (ny-1, nx-1) yang dilubangkan."""
    nx, ny = len(x), len(y)
    X, Y = np.meshgrid(x, y)
    i = np.arange(nx * ny).reshape(ny, nx)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    V = np.column_stack([X.ravel(), Y.ravel(), np.asarray(Z).ravel()])
    if buang is not None:
        q = q[~buang.ravel()]
        pk = np.zeros(len(V), bool)
        pk[q.ravel()] = True
        baru = np.cumsum(pk) - 1
        V, q = V[pk], baru[q]
    return mesh(name, V, q.ravel(), np.arange(len(q)) * 4, bahan, licin=licin)


class MB:
    """Pembina mesh kecil."""

    def __init__(s):
        s.v, s.l, s.s, s.c, s.mi, s.uv = [], [], [], [], [], []

    def f(s, P, c=(.5, .5, .5), mi=0, uv=None):
        o = len(s.v)
        s.v += [tuple(p) for p in P]
        s.s.append(len(s.l))
        s.l += range(o, o + len(P))
        s.c.append(c)
        s.mi.append(mi)
        s.uv += list(uv) if uv is not None else [(0.0, 0.0)] * len(P)
        return s

    def kotak(s, x0, x1, y0, y1, z0, z1, c=(.5, .5, .5), mi=0, M=None, bawah=False):
        q = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        if M is not None:
            q = [tuple(M @ Vector(p)) for p in q]
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)) + (((0, 3, 2, 1),) if bawah else ()):
            s.f([q[i] for i in f], c, mi)
        return s

    def putar(s, prof, n, cx=0.0, cy=0.0, c=(.5, .5, .5), mi=0, arc=(0, 2 * math.pi)):
        a = np.linspace(*arc, n + 1)
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            for i in range(n):
                q = [(cx + r0 * math.cos(a[i]), cy + r0 * math.sin(a[i]), z0), (cx + r0 * math.cos(a[i + 1]), cy + r0 * math.sin(a[i + 1]), z0),
                     (cx + r1 * math.cos(a[i + 1]), cy + r1 * math.sin(a[i + 1]), z1), (cx + r1 * math.cos(a[i]), cy + r1 * math.sin(a[i]), z1)]
                s.f(q[1:] if r0 < 1e-4 else q[:3] if r1 < 1e-4 else q, c, mi)
        return s

    def ob(s, name, bahan, licin=False, coll=None):
        return mesh(name, s.v, s.l, s.s, bahan, s.mi, s.uv, None, np.array(s.c), licin, coll)


class Kumpulan:
    """Banyak salinan acuan kecil dalam satu mesh; kedudukan dikemas kini setiap bingkai dengan numpy."""

    def __init__(s, name, acuan, n, bahan, warna, skala=None, coll=None):
        s.a = np.array(acuan.v, np.float32)
        s.n, m = n, len(s.a)
        L, S = np.array(acuan.l), np.array(acuan.s)
        k = np.arange(n)[:, None]
        w = np.repeat(np.array(acuan.c)[None], n, 0)                 # warna acuan (-1 = ganti dengan warna salinan)
        g = w[..., 0] < 0
        w[g] = np.repeat(np.asarray(warna)[:, None], len(S), 1)[g]
        s.sk = np.ones(n, np.float32) if skala is None else np.asarray(skala, np.float32)
        s.ob = mesh(name, np.zeros((n * m, 3)), (L[None] + k * m).ravel(), (S[None] + k * len(L)).ravel(), bahan, np.tile(acuan.mi, n), warna=w.reshape(-1, 3), coll=coll)

    def letak(s, p, ar):
        """p (n,3); ar = arah hadapan (radian dari +X)."""
        c, q, a, k = np.cos(ar)[:, None], np.sin(ar)[:, None], s.a, s.sk[:, None]
        V = np.stack([p[:, :1] + k * (a[:, 0] * c - a[:, 1] * q), p[:, 1:2] + k * (a[:, 0] * q + a[:, 1] * c), p[:, 2:] + k * a[:, 2]], -1)
        s.ob.data.vertices.foreach_set('co', V.astype(np.float32).ravel())
        s.ob.data.update()


def orang_acuan(tinggi=1.68):
    """Jemaah ringkas dari jauh: jubah dan kepala sahaja, tanpa wajah."""
    m = MB()
    n = 5
    for (r0, z0), (r1, z1) in (((.27, 0), (.21, .95)), ((.21, .95), (.23, 1.36)), ((.23, 1.36), (.07, 1.47))):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            m.f([(r0 * math.cos(a) * .8, r0 * math.sin(a), z0), (r0 * math.cos(b) * .8, r0 * math.sin(b), z0), (r1 * math.cos(b) * .8, r1 * math.sin(b), z1), (r1 * math.cos(a) * .8, r1 * math.sin(a), z1)], (-1, 0, 0))
    m.kotak(-.10, .10, -.09, .09, 1.44, tinggi, (.10, .075, .055))
    return m


def warna_orang(n, rng, putih=.5):
    pal = np.array([(.74, .73, .70), (.045, .045, .05), (.60, .56, .48), (.16, .19, .26), (.35, .30, .24), (.42, .20, .16), (.24, .34, .30)])
    k = rng.choice(7, n, p=np.array([putih, .24, .10, .05, .05, .03, .03]) / (putih + .5))
    return np.clip(pal[k] * rng.uniform(.85, 1.1, (n, 1)), 0, .85)
