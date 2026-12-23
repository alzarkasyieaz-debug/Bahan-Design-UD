"""Perkakas geometri: pembina mesh, pemotong lapisan bata, profil larik dan "piece" beranimasi.

Unit = meter. -Y = arah kiblat (selatan), +X = timur, Z = atas. Asalan = pusat Masjid Quba hari ini (24.4394 U, 39.6173 T);
seluruh babak diputar 4.03 darjah supaya dinding masjid selari dengan paksi.
"""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector
from shapely.geometry import Polygon, box as sbox
from shapely.geometry.polygon import orient


# ------------------------------------------------------------------ pembina mesh
class MB:
    def __init__(self):
        self.v, self.f, self.s, self.m = [], [], [], []

    def add(self, V, F, smooth=False, mat=0):
        o = len(self.v)
        self.v.extend(tuple(p) for p in V)
        for fc in F:
            self.f.append(tuple(i + o for i in fc))
            self.s.append(smooth)
            self.m.append(mat)
        return self

    def box(self, x0, x1, y0, y1, z0, z1, mat=0):
        V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        return self.add(V, F, False, mat)

    def beam(self, a, b, r, n=6, mat=0, r2=None, smooth=True):
        """Silinder (tiang/kayu) dari a ke b."""
        a, b = Vector(a), Vector(b)
        d = (b - a)
        if d.length < 1e-6:
            return self
        q = d.to_track_quat('Z', 'Y').to_matrix()
        r2 = r if r2 is None else r2
        V = []
        for p, rr in ((a, r), (b, r2)):
            for i in range(n):
                t = 2 * math.pi * i / n
                V.append(p + q @ Vector((rr * math.cos(t), rr * math.sin(t), 0)))
        F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self.add(V, F, smooth, mat)
        self.add(V, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], False, mat)
        return self

    def lathe(self, prof, n=16, cx=0.0, cy=0.0, mat=0, smooth=True, phase=0.0, cap=True, arc=None):
        """Putaran profil [(r, z), ...] dari bawah ke atas. Bucu tajam jika titik diulang."""
        rows, seg = [], []
        for r, z in prof:
            rows.append((r, z))
        full = arc is None
        a0, a1 = (0, 2 * math.pi) if full else arc
        cnt = n if full else n + 1
        base = len(self.v)
        V = []
        for r, z in rows:
            for i in range(cnt):
                t = phase + a0 + (a1 - a0) * i / n
                V.append((cx + r * math.cos(t), cy + r * math.sin(t), z))
        F = []
        for j in range(len(rows) - 1):
            if rows[j] == rows[j + 1]:
                continue
            for i in range(n):
                k = (i + 1) % cnt if full else i + 1
                F.append((j * cnt + i, j * cnt + k, (j + 1) * cnt + k, (j + 1) * cnt + i))
        self.add(V, F, smooth, mat)
        if cap and full:
            if rows[0][0] > 1e-4:
                self.add(V[:cnt], [tuple(range(cnt - 1, -1, -1))], False, mat)
            if rows[-1][0] > 1e-4:
                self.add(V[-cnt:], [tuple(range(cnt))], False, mat)
        return self

    def prism(self, poly, y0, y1, c=0.0, mat=0, back=True, cut_v=False):
        """Ekstrud poligon (x, z) dari y0 (muka depan) ke y1. c = serong pada sambungan mendatar."""
        if poly.interiors:                               # poligon berlubang: belah pada pusat lubang
            for p in belah(poly):
                self.prism(p, y0, y1, c, mat, back, cut_v)
            return self
        P = [tuple(p) for p in orient(poly, 1.0).exterior.coords[:-1]]
        P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]
        n = len(P)
        if n < 3:
            return self
        if c > 0:
            Q = _inset(P, c, cut_v)
            V = [(x, y0, z) for x, z in Q] + [(x, y0 + c, z) for x, z in P] + [(x, y1, z) for x, z in P]
            F = [tuple(range(n))]
            for i in range(n):
                k = (i + 1) % n
                F.append((i + n, k + n, k, i))
                F.append((i + 2 * n, k + 2 * n, k + n, i + n))
            if back:
                F.append(tuple(range(3 * n - 1, 2 * n - 1, -1)))
        else:
            V = [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P]
            F = [tuple(range(n))] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)]
            if back:
                F.append(tuple(range(2 * n - 1, n - 1, -1)))
        return self.add(V, F, False, mat)

    def sweep(self, prof, path, mat=0, closed=False, smooth=False, caps=True):
        """Sapu profil [(keluar, z)] (dari bawah ke atas) sepanjang laluan [(x, y, nx, ny)];
        (nx, ny) ialah arah keluar pada bucu (sudah termasuk faktor mitre)."""
        m = len(prof)
        V = []
        for x, y, nx, ny in path:
            for o, z in prof:
                V.append((x + nx * o, y + ny * o, z))
        F = []
        L = len(path)
        for j in range(L if closed else L - 1):
            k = (j + 1) % L
            for i in range(m - 1):
                F.append((j * m + i, k * m + i, k * m + i + 1, j * m + i + 1))
        self.add(V, F, smooth, mat)
        if caps and not closed:
            self.add(V[:m], [tuple(range(m))], False, mat)
            self.add(V[-m:], [tuple(range(m - 1, -1, -1))], False, mat)
        return self

    def xform(self, M):
        self.v = [tuple(M @ Vector(p)) for p in self.v]
        return self

    def merge(self, other, M=None):
        V = other.v if M is None else [tuple(M @ Vector(p)) for p in other.v]
        o = len(self.v)
        self.v.extend(V)
        self.f.extend(tuple(i + o for i in fc) for fc in other.f)
        self.s.extend(other.s)
        self.m.extend(other.m)
        return self

    def mesh(self, name, mats, lampu=None, warna=None):
        """lampu(x, y, z) -> kecerahan suluhan malam bagi setiap bucu; warna = senarai nombor rawak setiap bucu."""
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.polygons.foreach_set('use_smooth', self.s)
        me.polygons.foreach_set('material_index', self.m)
        for mt in mats:
            me.materials.append(mt)
        if lampu is not None:
            me.attributes.new('lampu', 'FLOAT', 'POINT').data.foreach_set('value', [float(lampu(*p)) for p in self.v])
        if warna is not None:
            me.attributes.new('warna', 'FLOAT', 'POINT').data.foreach_set('value', warna)
        me.update()
        return me


def _inset(P, c, cut_v):
    """Anjakan ke dalam bagi tepi mendatar sahaja (garis rustikasi), semua tepi jika cut_v."""
    n = len(P)
    lines = []
    for i in range(n):
        (x0, z0), (x1, z1) = P[i], P[(i + 1) % n]
        dx, dz = x1 - x0, z1 - z0
        L = math.hypot(dx, dz)
        nx, nz = -dz / L, dx / L                      # normal ke dalam (CCW)
        o = c if (cut_v or abs(nz) > 0.6) else 0.0
        lines.append((x0 + nx * o, z0 + nz * o, dx / L, dz / L))
    Q = []
    for i in range(n):
        x0, z0, ax, az = lines[i - 1]
        x1, z1, bx, bz = lines[i]
        det = ax * -bz + bx * az
        if abs(det) < 0.05:
            Q.append((x1, z1))
        else:
            t = ((x1 - x0) * -bz + bx * (z1 - z0)) / det
            q = (x0 + ax * t, z0 + az * t)
            Q.append(q if math.dist(q, P[i]) < 2.5 * c else P[i])   # elak duri pada bucu tirus
    return Q


# ------------------------------------------------------------------ poligon bantu
def arch_poly(cx, r, z0, zs, n=24):
    """Bukaan gerbang separuh bulat: lebar 2r, dari z0, garis lonjak zs."""
    pts = [(cx - r, z0), (cx + r, z0)]
    pts += [(cx + r * math.cos(math.pi * i / n), zs + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    return Polygon(pts).buffer(0)


def seg_arch_poly(cx, w, z0, zs, rise, n=10):
    """Bukaan gerbang segmental."""
    R = (w * w / 4 + rise * rise) / (2 * rise)
    a = math.asin(w / 2 / R)
    pts = [(cx - w / 2, z0), (cx + w / 2, z0)]
    pts += [(cx + R * math.sin(a - 2 * a * i / n), zs + rise - R + R * math.cos(a - 2 * a * i / n)) for i in range(n + 1)]
    return Polygon(pts).buffer(0)


def rect(x0, x1, z0, z1):
    return sbox(x0, z0, x1, z1)


def belah(p):
    """Belah poligon berlubang kepada poligon tanpa lubang."""
    if not p.interiors:
        return [p]
    x = Polygon(p.interiors[0]).centroid.x
    a, b, c, d = p.bounds
    out = []
    for q in (p.intersection(rect(a - 1, x, b - 1, d + 1)), p.intersection(rect(x, c + 1, b - 1, d + 1))):
        for r in ([q] if q.geom_type == 'Polygon' else getattr(q, 'geoms', [])):
            if r.geom_type == 'Polygon' and r.area > 1e-6:
                out += belah(r)
    return out


def polys(g):
    if g.is_empty:
        return []
    if g.geom_type == 'Polygon':
        return [g]
    return [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']


def courses(poly, h, blk=None, z0=None, seed=0):
    """Potong dinding kepada lapisan (dan blok berselang-seli). Pulang [(poligon, k_lapisan)]."""
    out = []
    x0, zz0, x1, zz1 = poly.bounds
    z = zz0 if z0 is None else z0
    k = 0
    while z < zz1 - 1e-3:
        zt = min(z + h, zz1)
        if zz1 - zt < 0.22 * h:
            zt = zz1
        raw = poly.intersection(sbox(x0 - 1, z, x1 + 1, zt))
        # buang jalur/duri nipis (< 5 cm): ia terbalik apabila diserong dan menjadi serpihan hitam
        band = raw.buffer(-.026, join_style=2).buffer(.026, join_style=2).intersection(raw)
        for p in polys(band):
            if p.area < 0.004:
                continue
            if blk is None or p.bounds[2] - p.bounds[0] < blk * 1.35:
                out.append((p, k))
                continue
            px0, _, px1, _ = p.bounds
            off = (0.5 * blk if (k + seed) % 2 else 0.0)
            cuts = [px0]
            x = math.floor(px0 / blk) * blk + off
            while x < px1:
                if x - cuts[-1] > 0.45 * blk and px1 - x > 0.45 * blk:
                    cuts.append(x)
                x += blk
            cuts.append(px1)
            for a, b in zip(cuts, cuts[1:]):
                for q in polys(p.intersection(sbox(a, z - 1, b, zt + 1))):
                    q = q.buffer(-.026, join_style=2).buffer(.026, join_style=2).intersection(q)
                    if q.geom_type != 'Polygon':
                        q = max(polys(q), key=lambda g: g.area, default=None)
                    if q is not None and q.area > 0.004:
                        out.append((q, k))
        z = zt
        k += 1
    return out


def voussoirs(cx, zs, r, depth, n, tooth=0.10):
    """Batu gerbang dari kiri dan kanan ke batu kunci. Pulang [(poligon, urutan)]."""
    out = []
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        key = i == n // 2
        ri = r - (tooth if i % 2 == 0 else 0.0)
        ro = r + depth + (0.22 if key else (0.0 if i % 2 else 0.10))
        m = 3
        inner = [(cx + ri * math.cos(a0 + (a1 - a0) * j / m), zs + ri * math.sin(a0 + (a1 - a0) * j / m)) for j in range(m + 1)]
        outer = [(cx + ro * math.cos(a0 + (a1 - a0) * j / m), zs + ro * math.sin(a0 + (a1 - a0) * j / m)) for j in range(m + 1)]
        out.append((Polygon(inner + outer[::-1]), min(i, n - 1 - i)))
    return out


def ring_poly(cx, zs, r, n=36):
    return Polygon([(cx + r * math.cos(2 * math.pi * i / n), zs + r * math.sin(2 * math.pi * i / n)) for i in range(n)])


# ------------------------------------------------------------------ "piece": bahagian beranimasi
class Piece:
    __slots__ = ('ob', 'base', 'c', 't0', 'd', 'mode', 'amp', 't1', 'd1', 'mode1', 'last', 'tag')

    def __init__(self, ob, base, c, t0, d, mode, amp, t1, d1, mode1, tag):
        self.ob, self.base, self.c = ob, base, c
        self.t0, self.d, self.mode, self.amp = t0, d, mode, amp
        self.t1, self.d1, self.mode1 = t1, d1, mode1
        self.last, self.tag = None, tag


PIECES = []
_N = [0]


def nm(s):
    _N[0] += 1
    return f'{s}.{_N[0]:05d}'


def rnd(*k):
    """Nombor rawak tetap 0..1 daripada kunci."""
    v = math.sin(sum(float(x) * c for x, c in zip(k, (12.9898, 78.233, 37.719, 4.581)))) * 43758.5453
    return v - math.floor(v)


def FR(ox=0.0, oy=0.0, deg=0.0, oz=0.0):
    """Rangka setempat: x sepanjang dinding, y = 0 di muka luar dan bertambah ke dalam."""
    return Matrix.Translation((ox, oy, oz)) @ Matrix.Rotation(math.radians(deg), 4, 'Z')


HIDDEN = Matrix.Translation((0, 0, -400)) @ Matrix.Scale(1e-3, 4)


def put(me, base=None, pivot=None, t0=None, d=0.4, mode='drop', amp=1.0, t1=None, d1=0.4, mode1='sink', tag=''):
    """Letak mesh dalam babak. t0=None bermaksud sentiasa wujud."""
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    base = Matrix.Identity(4) if base is None else base
    if pivot is None:
        bb = [base @ Vector(c) for c in _bbox(me)]
        pivot = Vector((sum(p.x for p in bb) / 8, sum(p.y for p in bb) / 8, min(p.z for p in bb)))
    ob.matrix_world = base
    if t0 is not None or t1 is not None:
        PIECES.append(Piece(ob, base, Vector(pivot), t0 if t0 is not None else -99, d, mode, amp, t1, d1, mode1, tag))
    return ob


_BB = {}


def _bbox(me):
    k = me.name
    if k not in _BB:
        n = len(me.vertices)
        a = np.empty(n * 3, dtype=np.float32)
        me.vertices.foreach_get('co', a)
        a = a.reshape(-1, 3)
        lo, hi = a.min(0), a.max(0)
        _BB[k] = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    return [Vector(p) for p in _BB[k]]


def ease_out(t, p=3):
    return 1 - (1 - t) ** p


def ease_io(t):
    return t * t * (3 - 2 * t)


def back_out(t, s=1.4):
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


def _anim(mode, k, amp, c):
    """Matriks animasi masuk pada kemajuan k (0..1) sekitar pangsi c."""
    T, S = Matrix.Translation, Matrix.Diagonal
    if mode == 'drop':                                   # turun ke tempatnya, hentakan kecil
        q = k / 0.78
        if q < 1:
            off = amp * (1 - q * q)
        else:
            u = (k - 0.78) / 0.22
            off = amp * 0.045 * 4 * u * (1 - u)
        s = min(1.0, 0.25 + 2.6 * k)
        return T((0, 0, off)) @ T(c) @ S((s, s, s, 1)) @ T(-c)
    if mode == 'pop':
        s = max(1e-3, back_out(k))
        return T(c) @ S((s, s, s, 1)) @ T(-c)
    if mode == 'rise':                                   # tumbuh dari tapak
        s = max(1e-3, back_out(k, 0.9))
        w = min(1.0, 0.6 + 1.2 * k)
        return T(c) @ S((w, w, s, 1)) @ T(-c)
    if mode == 'grow':
        s = max(1e-3, ease_out(k))
        return T(c) @ S((1, 1, s, 1)) @ T(-c)
    if mode == 'growx':
        s = max(1e-3, ease_io(k))
        return T(c) @ S((s, 1, 1, 1)) @ T(-c)
    if mode == 'growl':                                  # memanjang pada paksi-x setempat (lihat apply_time)
        return Matrix.Identity(4)
    if mode == 'sink':
        s = max(1e-3, k)
        return T(c) @ S((1, 1, s, 1)) @ T(-c)
    if isinstance(mode, tuple) and mode[0] == 'from':    # luncur dari ofset (dx, dy, dz)
        e = 1 - ease_out(k)
        s = min(1.0, 0.2 + 2.2 * k)
        return T(Vector(mode[1]) * e * amp) @ T(c) @ S((s, s, s, 1)) @ T(-c)
    raise ValueError(mode)


LAMA = [True]                                            # larutan: True = bahagian lama masih ada, False = sudah tiada (lihat render.py)


def pudar(t):
    """Baki kelegapan keadaan lama pada masa t (bahagian 'pudar' keluar, bahagian 'larut' masuk); None jika tiada larutan."""
    for p in PIECES:
        if p.mode1 == 'pudar' and p.t1 < t < p.t1 + p.d1:
            return 1 - ease_io((t - p.t1) / p.d1)
        if p.mode == 'larut' and p.t0 < t < p.t0 + p.d:
            return 1 - ease_io((t - p.t0) / p.d)
    return None


def apply_time(t):
    """Tetapkan kedudukan semua bahagian pada masa t (fungsi tulen masa)."""
    changed = 0
    for p in PIECES:
        if p.mode1 == 'pudar' and p.t1 < t < p.t1 + p.d1:
            state = 'S' if LAMA[0] else 'H'
        elif p.mode == 'larut' and p.t0 < t < p.t0 + p.d:
            state = 'H' if LAMA[0] else 'S'               # pengganti: hanya ada dalam render tanpa bahagian lama
        elif t <= p.t0 or (p.t1 is not None and t >= p.t1 + p.d1):
            state = 'H'
        elif p.t1 is not None and t > p.t1:
            state = ('o', round((t - p.t1) / p.d1, 4))
        elif t < p.t0 + p.d:
            state = ('i', round((t - p.t0) / p.d, 4))
        else:
            state = 'S'
        if state == p.last:
            continue
        p.last = state
        changed += 1
        if state == 'H':
            p.ob.matrix_world = HIDDEN
        elif state == 'S':
            p.ob.matrix_world = p.base
        elif state[0] == 'i':
            m = _anim(p.mode, state[1], p.amp, p.c) @ p.base
            p.ob.matrix_world = m @ Matrix.Diagonal((max(1e-3, ease_io(state[1])), 1, 1, 1)) if p.mode == 'growl' else m
        else:
            p.ob.matrix_world = _anim(p.mode1, 1 - ease_io(state[1]), p.amp, p.c) @ p.base
    return changed
