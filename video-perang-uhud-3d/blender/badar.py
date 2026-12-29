"""Set Badar: rupa bumi sebenar, Jabal Malaikat, bandar hari ini, serta medan 2 Hijrah dengan pondok al-'Arish, telaga, khemah, unta dan kuda.
Tiada manusia dimodelkan. Penanda tentera dilukis kemudian oleh gabung.py."""
import math
import os
import bpy
import numpy as np
import shapely
import bahan as bh
from asas import MB, grid, mesh
from mathutils import Matrix, Vector

OLAH = os.environ['BADAR_OLAH']
KINI, LAMA, MALAM = [], [], []                               # objek khas hari ini / 2 Hijrah / babak malam


def muat(n):
    return np.load(os.path.join(OLAH, n + '.npz'), allow_pickle=False)


class Aras:
    """Pensampel ketinggian dwilinear pada grid sekata."""

    def __init__(s, z, x0, y0, d):
        s.z, s.x0, s.y0, s.d = z, x0, y0, d

    def __call__(s, x, y):
        u, v = (np.asarray(x, float) - s.x0) / s.d, (np.asarray(y, float) - s.y0) / s.d
        i, j = np.clip(np.floor(u).astype(int), 0, s.z.shape[1] - 2), np.clip(np.floor(v).astype(int), 0, s.z.shape[0] - 2)
        a, b, z = np.clip(u - i, 0, 1), np.clip(v - j, 0, 1), s.z
        return (z[j, i] * (1 - a) + z[j, i + 1] * a) * (1 - b) + (z[j + 1, i] * (1 - a) + z[j + 1, i + 1] * a) * b


def lic(a, b, v):
    k = np.clip((v - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def gabung_tepi(x, y, z, dasar, lebar):
    """Pudarkan butiran tampalan kepada grid asas di tepinya supaya tiada rekahan."""
    X, Y = np.meshgrid(x, y)
    t = np.minimum(np.minimum(X - x[0], x[-1] - X), np.minimum(Y - y[0], y[-1] - Y))
    w = lic(0, lebar, t)
    return dasar(X, Y) * (1 - w) + z * w


def acuan(f, nama):
    return dict(v=f[nama + '_v'], l=f[nama + '_l'], s=f[nama + '_s'], m=f[nama + '_m'], sm=f[nama + '_sm'], mat=[str(a) for a in f[nama + '_mat']])


def dari_acuan(name, a, v=None):
    return mesh(name, a['v'] if v is None else v, a['l'], a['s'], a['mat'], a['m'])


def sebar(name, a, P, sk, ar, bahan=None, sz=None):
    """Banyak salinan acuan dalam satu mesh. P (n,3), sk skala, ar putaran z; sz skala menegak tambahan."""
    n, V, L, S = len(P), a['v'], a['l'], a['s']
    c, s, k = np.cos(ar)[:, None], np.sin(ar)[:, None], np.asarray(sk)[:, None]
    kz = k if sz is None else k * np.asarray(sz)[:, None]
    W = np.stack([P[:, :1] + k * (V[:, 0] * c - V[:, 1] * s), P[:, 1:2] + k * (V[:, 0] * s + V[:, 1] * c), P[:, 2:3] + kz * V[:, 2]], -1).reshape(-1, 3)
    i = np.arange(n)[:, None]
    return mesh(name, W, (L[None] + i * len(V)).ravel(), (S[None] + i * len(L)).ravel(), bahan or a['mat'], np.tile(a['m'], n))


def salin(name, obs, P, sk, ar, pilih):
    """Salinan berkongsi data mesh (instans Cycles)."""
    o = []
    for i, (p, k, a, j) in enumerate(zip(P, sk, ar, pilih)):
        ob = bpy.data.objects.new(f'{name}{i}', obs[j].data)
        ob.location, ob.scale, ob.rotation_euler = p, (k, k, k), (0, 0, a)
        bpy.context.scene.collection.objects.link(ob)
        o.append(ob)
    return o


def elipsoid(b, c, r, n=9, m=6, mi=0, M=None):
    """Elipsoid kecil (badan unta, batu, daun)."""
    q = lambda i, j: (c[0] + r[0] * math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), c[1] + r[1] * math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n), c[2] - r[2] * math.cos(math.pi * j / m))
    for j in range(m):
        for i in range(n):
            f = [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]
            f = f[1:] if j == 0 else f[:3] if j == m - 1 else f
            f = [(p if M is None else tuple(M @ Vector(p))) for p in f]
            b.f(f, mi=mi)
    return b


def paip(b, P, R, n=7, mi=0):
    """Tiub melalui titik P dengan jejari R."""
    P = [Vector(p) for p in P]
    G = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = t.cross(Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))).normalized()
        w = t.cross(u)
        G.append([p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * R[i] for k in range(n)])
    for g, h in zip(G, G[1:]):
        for k in range(n):
            b.f([g[k], g[(k + 1) % n], h[(k + 1) % n], h[k]], mi=mi)
    b.f(G[-1], mi=mi)
    return b


def jadi(b, mat):
    return dict(v=np.array(b.v, np.float32), l=np.array(b.l, np.int32), s=np.array(b.s, np.int32), m=np.array(b.mi, np.int32), mat=[mat] if isinstance(mat, str) else mat)


def unta():
    """Unta berehat (duduk melipat kaki), bentuk ringkas untuk dilihat dari jauh. Menghadap +X."""
    b = MB()
    elipsoid(b, (0, 0, .62), (1.15, .50, .56), 11, 7)
    elipsoid(b, (-.10, 0, 1.18), (.46, .30, .40), 9, 6)
    elipsoid(b, (.62, 0, .34), (.55, .52, .30), 9, 5)
    elipsoid(b, (-.72, 0, .32), (.58, .56, .30), 9, 5)
    paip(b, [(.95, 0, .74), (1.38, 0, .72), (1.72, 0, 1.02), (1.86, 0, 1.52), (1.90, 0, 1.84)], [.27, .21, .16, .13, .12])
    elipsoid(b, (2.12, 0, 1.92), (.34, .13, .15), 8, 5)
    b.kotak(-.42, .30, -.42, .42, 1.12, 1.32, mi=1)                 # pelana
    return jadi(b, ['unta', 'kain'])


def kuda():
    b = MB()
    elipsoid(b, (0, 0, 1.22), (.86, .33, .37), 11, 7)
    for x, y in ((.58, .18), (.58, -.18), (-.62, .19), (-.62, -.19)):
        paip(b, [(x, y, 1.1), (x + .03, y, .62), (x - .03, y, .02)], [.13, .075, .06], 6)
    paip(b, [(.66, 0, 1.38), (.98, 0, 1.72), (1.18, 0, 2.02)], [.25, .18, .13])
    elipsoid(b, (1.40, 0, 1.98), (.34, .11, .14), 8, 5, M=Matrix.Translation((1.4, 0, 1.98)) @ Matrix.Rotation(math.radians(28), 4, 'Y') @ Matrix.Translation((-1.4, 0, -1.98)))
    paip(b, [(-.82, 0, 1.36), (-1.02, 0, 1.1), (-1.06, 0, .62)], [.07, .08, .04], 5)
    return jadi(b, 'kuda')


def khemah(q):
    """Khemah bulu kambing: bumbung rendah tiga rabung, tepi ditarik ke tanah."""
    b = MB()
    L, W, H = q.uniform(6.5, 9.5), q.uniform(3.6, 5.0), q.uniform(1.9, 2.4)
    n = 6
    xs = np.linspace(-L / 2, L / 2, n + 1)
    rb = [H * (.80 + .20 * abs(math.cos(math.pi * 1.5 * (i / n) * 2 / 2))) if 0 < i < n else H * .62 for i in range(n + 1)]
    for i in range(n):
        a, c = xs[i], xs[i + 1]
        ta, tc = (1.0 if 0 < i else .8), (1.0 if i + 1 < n else .8)
        b.f([(a, -W / 2 * ta, 1.1), (c, -W / 2 * tc, 1.1), (c, 0, rb[i + 1]), (a, 0, rb[i])])
        b.f([(c, W / 2 * tc, .25), (a, W / 2 * ta, .25), (a, 0, rb[i]), (c, 0, rb[i + 1])])
        b.f([(c, W / 2 * tc + .35, 0), (a, W / 2 * ta + .35, 0), (a, W / 2 * ta, .25), (c, W / 2 * tc, .25)])
    for x, r, t in ((xs[0], rb[0], -1), (xs[-1], rb[-1], 1)):
        P = [(x, -W * .4, 1.1), (x, 0, r), (x, W * .4, .25), (x + .5 * t, W * .42, 0), (x + .5 * t, -W * .4, 0)]
        b.f(P if t > 0 else P[::-1])
    for x in xs[1:-1:2]:
        b.kotak(x - .05, x + .05, -W / 2 - .05, -W / 2 + .05, 0, 1.12)
    return b


def telaga():
    b = MB()
    q = np.random.default_rng(9)
    for r, z in ((1.7, 0.0), (1.62, .34), (1.54, .66)):
        n = 17
        for i in range(n):
            a = 2 * math.pi * (i + (.5 if z == .34 else 0)) / n
            elipsoid(b, (r * math.cos(a), r * math.sin(a), z + .12), (.36 * q.uniform(.8, 1.1), .30 * q.uniform(.8, 1.1), .22), 7, 4, M=Matrix.Translation((r * math.cos(a), r * math.sin(a), 0)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Translation((-r * math.cos(a), -r * math.sin(a), 0)))
    return jadi(b, 'asasbatu')


def bongkah_batu(q, n=10, m=7):
    """Batu gurun: elipsoid yang dihiris satah rawak supaya bersudut."""
    a, p = np.meshgrid(np.linspace(0, 2 * np.pi, n + 1)[:-1], np.linspace(0, np.pi, m + 1)[1:-1])
    P = np.column_stack([(np.sin(p) * np.cos(a)).ravel(), (np.sin(p) * np.sin(a)).ravel(), np.cos(p).ravel()])
    P = np.vstack([[0, 0, 1], P, [0, 0, -1]])
    for _ in range(9):
        u = q.normal(size=3); u /= np.linalg.norm(u)
        h = q.uniform(.52, .86)
        P = P - np.maximum(P @ u - h, 0)[:, None] * u
    P *= q.uniform((.75, .55, .40), (1.25, .95, .85))
    L, S = [], []
    for i in range(n):
        S.append(len(L)); L += [0, 1 + i, 1 + (i + 1) % n]
        for j in range(m - 2):
            S.append(len(L)); L += [1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n]
        S.append(len(L)); L += [1 + (m - 2) * n + i, len(P) - 1, 1 + (m - 2) * n + (i + 1) % n]
    return dict(v=P.astype(np.float32), l=np.array(L, np.int32), s=np.array(S, np.int32), m=np.zeros(len(S), np.int32), mat=['bongkah'])


def akasia(q):
    """Akasia payung: batang bercabang, mahkota leper berkelompok."""
    b = MB()
    h = q.uniform(3.6, 5.4)
    for i in range(4):
        a = q.uniform(0, 6.28)
        r = q.uniform(.5, .95) * h * .48
        paip(b, [(0, 0, 0), (.12 * math.cos(a), .12 * math.sin(a), h * .32), (r * math.cos(a), r * math.sin(a), h * .86)], [.17, .11, .04], 5, 0)
    for i in range(26):
        a, r = q.uniform(0, 6.28), h * .62 * q.uniform() ** .6
        elipsoid(b, (r * math.cos(a), r * math.sin(a), h * q.uniform(.84, .98)), (h * q.uniform(.10, .20), h * q.uniform(.10, .20), h * q.uniform(.030, .055)), 7, 4, 1)
    return jadi(b, ['batang', 'daun'])


def pokok_bandar(q):
    b = MB()
    b.kotak(-.05, .05, -.05, .05, 0, .5, mi=0)
    for i in range(5):
        a, r = q.uniform(0, 6.28), .32 * q.uniform() ** .5
        elipsoid(b, (r * math.cos(a), r * math.sin(a), q.uniform(.55, .85)), (.34 * q.uniform(.7, 1.1), .34 * q.uniform(.7, 1.1), .28), 7, 5, 1)
    return jadi(b, ['batang', 'daun'])


# ------------------------------------------------------------------ rupa bumi
def tanah(zaman, malaikat_halus=True):
    f = muat('tanah')
    Z, d = f[zaman].astype(np.float64), 10.0
    ax = -8000 + d * (np.arange(Z.shape[0]) + .5)
    aras = Aras(Z, ax[0], ax[0], d)
    ob = []
    # ---- jauh dan sederhana
    j = muat('jauh')
    f_, zj = j['f'], j['z'].astype(np.float64)
    k = np.abs(f_) <= 34000
    f_, zj = f_[k], zj[np.ix_(k, k)]
    X, Y = np.meshgrid(f_, f_)
    R = np.maximum(np.abs(X), np.abs(Y))
    dl = R < 7900
    zj[dl] = aras(X[dl], Y[dl]) - 14 * lic(7900, 7600, R[dl])
    sel = (R[:-1, :-1] < 7600) & (R[1:, 1:] < 7600) & (R[:-1, 1:] < 7600) & (R[1:, :-1] < 7600)
    ob.append(grid('jauh', f_, f_, zj, 'bumi', sel))
    Z2 = (Z[::2, ::2] + Z[1::2, ::2] + Z[::2, 1::2] + Z[1::2, 1::2]) / 4
    a2 = ax[::2] + 5
    A, B = np.meshgrid(a2, a2)
    u = np.maximum(np.abs(A) / 4000, np.abs(B) / 4600)
    Z2 = Z2 - 6 * lic(1.0, .985, u)
    c = (A[:-1, :-1] + 10, B[:-1, :-1] + 10)
    ob.append(grid('sederhana', a2, a2, Z2, 'bumi', np.maximum(np.abs(c[0]) / 4000, np.abs(c[1]) / 4600) < .975))
    # ---- dekat 10 m dengan lubang di bawah tampalan
    ix, iy = np.abs(ax) < 4010, np.abs(ax) < 4610
    x, y, z = ax[ix], ax[iy], Z[np.ix_(iy, ix)]
    cx, cy = np.meshgrid(x[:-1] + 5, y[:-1] + 5)
    m = muat('malaikat')
    stp = 1 if malaikat_halus else 2
    mx, my, mz = m['x'][::stp], m['y'][::stp], m['z'][::stp, ::stp].astype(np.float64)
    lub = (cx > mx[0] + 12) & (cx < mx[-1] - 12) & (cy > my[0] + 12) & (cy < my[-1] - 12)
    if zaman == 'lama':
        g = muat('medan')
        gx, gy = g['x'], g['y']
        lub |= (cx > gx[0] + 12) & (cx < gx[-1] - 12) & (cy > gy[0] + 12) & (cy < gy[-1] - 12)
    ob.append(grid('dekat', x, y, z, 'bumi', lub))
    mz = gabung_tepi(mx, my, mz, aras, 90)
    ob.append(grid('malaikat', mx, my, mz, 'tampal'))
    arasM = Aras(mz, mx[0], my[0], mx[1] - mx[0])
    out = dict(ob=ob, aras=aras, malaikat=arasM, pasir=Aras(f['pasir'].astype(np.float64), ax[0], ax[0], d))
    if zaman == 'lama':
        gz = gabung_tepi(gx, gy, g['z'].astype(np.float64), aras, 120)
        ob.append(grid('medan', gx, gy, gz, 'tampal'))
        out['medan'] = Aras(gz, gx[0], gy[0], 2.0)
        out['arish'] = g['arish']
    return out


def batu_malaikat(T):
    """Batu gelap di rabung dan cerun timur (ikut gambar rujukan) serta semak kering."""
    q = np.random.default_rng(81)
    A = [bongkah_batu(q) for _ in range(7)]
    P, K = [], []
    ps, ar = T['pasir'], T['malaikat']
    n = 26000
    x, y = q.uniform(-2750, -1250, n), q.uniform(640, 3300, n)
    s = ps(x, y)
    kel = np.sin(x * .021 + 1.7 * np.sin(y * .013)) + np.sin(y * .027 + 1.3 * np.sin(x * .017))       # berkelompok
    keep = q.random(n) < np.where(s > .7, .035 + .20 * (kel > 1.15), .34)
    x, y, s = x[keep], y[keep], s[keep]
    k = np.where(s > .7, .30, .55) * q.lognormal(0, .62, len(x))
    # tabur batu di sepanjang rabung utama
    ry = q.uniform(900, 2700, 420)
    rx = np.array([(-2350 + 2.5 * np.argmax(ar(np.arange(-2350, -1990, 2.5), np.full(144, v)))) for v in ry]) + q.normal(0, 7, 420)
    x, y, k = np.concatenate([x, rx]), np.concatenate([y, ry]), np.concatenate([k, .26 * q.lognormal(0, .7, 420)])
    k = np.clip(k, .12, 3.2)
    P = np.column_stack([x, y, ar(x, y) - .22 * k])
    ob = []
    for i, a in enumerate(A):
        w = np.arange(len(x)) % len(A) == i
        ob.append(sebar(f'batu{i}', a, P[w], k[w], q.uniform(0, 6.28, w.sum())))
    f = muat('nabawi')
    n = 5200
    x, y = q.uniform(-2650, -1350, n), q.uniform(660, 3200, n)
    s, kel = ps(x, y), np.sin(x * .017 + 1.1) + np.sin(y * .021 + .6 * np.sin(x * .02))
    w = (s > .6) & (q.random(n) < .22 + .5 * (kel > .6))
    x, y = x[w], y[w]
    ob += semak(f, 'semakM', np.column_stack([x, y, ar(x, y) - .05]), q)
    print('>> batu', len(P), 'semak', len(x), flush=True)
    return ob


def semak(f, name, P, q, sk=(.7, 1.7)):
    ob = []
    for i in range(4):
        w = np.arange(len(P)) % 4 == i
        a = acuan(f, f'semak{i}')
        a['mat'] = ['daun' if i % 2 else 'pelepah']
        ob.append(sebar(f'{name}{i}', a, P[w], q.uniform(*sk, w.sum()), q.uniform(0, 6.28, w.sum())))
    return ob


# ------------------------------------------------------------------ 2 Hijrah
SAF_ISLAM, SAF_QURAISY = (262.0, -1655.0), (352.0, -2015.0)      # pusat barisan (ilustrasi): tepi dekat di utara, tepi jauh di selatan


def lama(T):
    q = np.random.default_rng(313)
    f, ar, o = muat('nabawi'), T['medan'], []
    hx, hy, hz = T['arish']
    a = acuan(f, 'arish')
    c, s = math.cos(math.radians(-32)), math.sin(math.radians(-32))
    v = a['v'].copy()
    v = np.column_stack([v[:, 0] * c - v[:, 1] * s + hx, v[:, 0] * s + v[:, 1] * c + hy, v[:, 2] + hz])
    o.append(dari_acuan('arish', a, v))
    # tetulang bawah: anyaman pelepah rapat dari tanah hingga lutut, supaya tiada celah berbentuk ganjil di bawah dinding
    w, r = MB(), np.random.default_rng(17)
    for u in np.arange(-3.15, 3.15, .30):
        w.kotak(u, u + .31, 2.48, 2.53, -.20, r.uniform(.66, .78))
    for u in np.arange(-2.40, 2.50, .30):
        for sx in (-3.14, 3.09):
            w.kotak(sx, sx + .05, u, u + .31, -.20, r.uniform(.66, .78))
    w = jadi(w, 'pelepah')
    g = w['v'].copy()
    o.append(dari_acuan('anyaman', w, np.column_stack([g[:, 0] * c - g[:, 1] * s + hx, g[:, 0] * s + g[:, 1] * c + hy, g[:, 2] + hz])))
    # 70 unta dan 2 kuda di belakang saf tentera Islam
    P = []
    while len(P) < 70:
        k = len(P) // 10
        cx, cy = (150 + 34 * k, -1552 - 6 * (k % 3))
        p = (cx + q.normal(0, 7.5), cy + q.normal(0, 7.5))
        if all(math.hypot(p[0] - r[0], p[1] - r[1]) > 3.9 for r in P):
            P.append(p)
    P = np.array(P)
    P = np.column_stack([P, ar(*P.T) - .03])
    o.append(sebar('unta', unta(), P, q.uniform(.92, 1.08, 70), q.uniform(0, 6.28, 70)))
    H = np.array([(118.0, -1602.0), (124.5, -1600.0)])
    o.append(sebar('kuda', kuda(), np.column_stack([H, ar(*H.T)]), np.ones(2), np.array([-1.2, -1.45])))
    # perkhemahan Quraisy di tepi lembah yang jauh
    n = 0
    KH = [jadi(khemah(q), 'khemah'), jadi(khemah(q), 'khemah2'), jadi(khemah(q), 'khemah'), jadi(khemah(q), 'khemah2')]
    R = []
    while len(R) < 96:
        p = (q.normal(470, 115), q.normal(-2235, 42))
        if p[1] < -2110 and all(math.hypot(p[0] - r[0], p[1] - r[1]) > 13.5 for r in R):
            R.append(p)
    R = np.array(R)
    for i in range(4):
        w = np.arange(len(R)) % 4 == i
        o.append(sebar(f'khemah{i}', KH[i], np.column_stack([R[w], ar(*R[w].T) - .05]), np.ones(w.sum()), q.normal(.25, .35, w.sum()) + math.pi * (q.random(w.sum()) < .4)))
    U = np.column_stack([q.normal(470, 135, 150), q.normal(-2300, 30, 150)])
    U = U[[i for i in range(len(U)) if np.hypot(*(R - U[i]).T).min() > 7 and (i == 0 or np.hypot(*(U[:i] - U[i]).T).min() > 3.8)]]
    o.append(sebar('unta2', unta(), np.column_stack([U, ar(*U.T) - .03]), q.uniform(.92, 1.08, len(U)), q.uniform(0, 6.28, len(U))))
    # telaga Badar
    W = np.array([(205.0, -1702.0), (246.0, -1716.0), (322.0, -1712.0), (352.0, -1690.0)])
    o.append(sebar('telaga', telaga(), np.column_stack([W, ar(*W.T) - .08]), np.ones(4), q.uniform(0, 6, 4)))
    # kurma jarang berhampiran air, akasia di dataran dan wadi
    KM = [dari_acuan(f'kurmaA{i}', acuan(f, f'kurma{i}')) for i in range(4)]
    for m in KM:
        m.hide_render = True
        m.location = (0, 0, -9000)
    K = [(q.normal(cx, sx), q.normal(cy, sy)) for cx, cy, sx, sy, n in ((590, -1330, 60, 42, 46), (720, -1530, 34, 60, 34), (330, -1340, 60, 30, 26), (-90, -1500, 40, 40, 14)) for _ in range(n)]
    K = np.array([p for p in K if math.hypot(p[0] - hx, p[1] - hy) > 34])
    o += salin('kurma', KM, np.column_stack([K, ar(*K.T) - .1]), q.uniform(.72, 1.12, len(K)), q.uniform(0, 6.28, len(K)), q.integers(0, 4, len(K)))
    AK = [akasia(q) for _ in range(5)]
    n = 620
    x, y = q.uniform(-860, 1460, n), q.uniform(-2760, -940, n)
    ruang = (np.abs(x - 300) < 330) & (y > -2130) & (y < -1560)                                  # medan terbuka
    ruang |= np.hypot(x - hx, y - hy) < 32
    ruang |= (np.hypot((x - 470) / 1.8, y + 2240) < 130) & (q.random(n) < .8)
    x, y = x[~ruang], y[~ruang]
    for i, a in enumerate(AK):
        w = np.arange(len(x)) % 5 == i
        o.append(sebar(f'akasia{i}', a, np.column_stack([x[w], y[w], ar(x[w], y[w]) - .1]), q.uniform(.55, 1.15, w.sum()), q.uniform(0, 6.28, w.sum())))
    n = 9000
    x, y = q.uniform(-880, 1480, n), q.uniform(-2780, -920, n)
    w = q.random(n) < np.where((np.abs(x - 300) < 260) & (y > -2100) & (y < -1590), .22, .75)
    x, y = x[w], y[w]
    m = len(x) // 2
    o += semak(f, 'semakB', np.column_stack([x[:m], y[:m], ar(x[:m], y[:m]) - .05]), q, (.5, 1.5))
    B = [bongkah_batu(q) for _ in range(5)]
    x, y = x[m:], y[m:]
    kk = np.clip(.18 * q.lognormal(0, .7, len(x)), .08, 1.3)
    for i, a in enumerate(B):
        w = np.arange(len(x)) % 5 == i
        o.append(sebar(f'batuB{i}', a, np.column_stack([x[w], y[w], ar(x[w], y[w]) - .2 * kk[w]]), kk[w], q.uniform(0, 6.28, w.sum())))
    # akasia ringkas di seluruh lembah
    AR = T['aras']
    KC = []
    for _ in range(5):
        b = MB()
        h = q.uniform(2.6, 4.6)
        paip(b, [(0, 0, 0), (.1, .1, h * .8)], [.16, .06], 4, 0)
        for i in range(7):
            a, r = q.uniform(0, 6.28), h * .55 * q.uniform() ** .6
            elipsoid(b, (r * math.cos(a), r * math.sin(a), h * q.uniform(.80, .98)), (h * q.uniform(.16, .30), h * q.uniform(.16, .30), h * q.uniform(.05, .09)), 6, 3, 1)
        KC.append(jadi(b, ['batang', 'daun']))
    n = 14000
    x, y = q.uniform(-3300, 3600, n), q.uniform(-4400, 4300, n)
    s_ = np.hypot(AR(x + 12, y) - AR(x - 12, y), AR(x, y + 12) - AR(x, y - 12)) / 24
    kel = np.sin(x * .0047 + 1.3 * np.sin(y * .003)) + np.sin(y * .0056 + 1.1 * np.sin(x * .0037))
    w = (s_ < .07) & (T['pasir'](x, y) < .5) & (q.random(n) < .24 + .34 * (kel > .5)) & ~((x > -870) & (x < 1470) & (y > -2770) & (y < -930))
    x, y = x[w], y[w]
    for i, a in enumerate(KC):
        w = np.arange(len(x)) % 5 == i
        o.append(sebar(f'akasiaJ{i}', a, np.column_stack([x[w], y[w], AR(x[w], y[w]) - .2]), q.uniform(.6, 1.35, w.sum()), q.uniform(0, 6.28, w.sum())))
    print('>> akasia lembah', len(x), flush=True)
    # batu dan semak rapat di sekitar pondok (babak malam)
    n = 700
    r, t = 5 + 42 * q.random(n) ** .7, q.uniform(0, 6.28, n)
    x, y = hx + r * np.cos(t), hy + r * np.sin(t)
    m = 190
    o += semak(f, 'semakH', np.column_stack([x[:m], y[:m], ar(x[:m], y[:m]) - .04]), q, (.4, .95))
    kk = np.clip(.10 * q.lognormal(0, .6, n - m), .04, .5)
    x, y = x[m:], y[m:]
    for i, a in enumerate(B):
        w = np.arange(len(x)) % 5 == i
        o.append(sebar(f'batuH{i}', a, np.column_stack([x[w], y[w], ar(x[w], y[w]) - .2 * kk[w]]), kk[w], q.uniform(0, 6.28, w.sum())))
    LAMA.extend(o)
    return o


def malam(T):
    """Pelita di dalam pondok: cahaya hangat sahaja, tiada sesiapa digambarkan."""
    hx, hy, hz = T['arish']
    b = MB()
    b.putar([(.0, .0), (.10, .02), (.12, .10), (.05, .16)], 10, mi=0)
    b.putar([(.012, .16), (.030, .20), (.0, .29)], 8, mi=1)
    a = jadi(b, ['asasbatu', 'lampu'])
    c, s = math.cos(math.radians(-32)), math.sin(math.radians(-32))
    for x, y in ((.6, .5),):
        P = np.array([[hx + x * c - y * s, hy + x * s + y * c, hz + .06]])
        MALAM.append(sebar('pelita', a, P, np.array([1.3]), np.zeros(1)))
    for x, y, z, e, r in ((.6, .5, 1.0, 95.0, .10), (-1.3, -.4, 1.5, 40.0, .25)):
        l = bpy.data.lights.new('api', 'POINT')
        l.energy, l.color, l.shadow_soft_size = e, (1.0, .55, .22), r
        ob = bpy.data.objects.new('api', l)
        ob.location = (hx + x * c - y * s, hy + x * s + y * c, hz + z)
        bpy.context.scene.collection.objects.link(ob)
        MALAM.append(ob)
    return MALAM


# ------------------------------------------------------------------ hari ini
def gelung(name, P, w, z0, z1, ar, bahan):
    """Tembok mengikut poligon tertutup."""
    b = MB()
    P = [np.array(p, float) for p in P]
    n = len(P)
    for i in range(n):
        a, c = P[i], P[(i + 1) % n]
        L = np.hypot(*(c - a))
        t = (c - a) / L
        m = max(1, int(L / 8))
        for j in range(m):
            p, r = a + t * L * j / m, a + t * L * (j + 1) / m
            nn = np.array([-t[1], t[0]]) * w / 2
            za, zc = float(ar(*p)), float(ar(*r))
            q = [(*(p - nn), za + z0), (*(r - nn), zc + z0), (*(r + nn), zc + z0), (*(p + nn), za + z0), (*(p - nn), za + z1), (*(r - nn), zc + z1), (*(r + nn), zc + z1), (*(p + nn), za + z1)]
            for f in ((0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)):
                b.f([q[k] for k in f])
            e = p
            b.kotak(e[0] - .28, e[0] + .28, e[1] - .28, e[1] + .28, za + z0, za + z1 + .25)
    return b.ob(name, bahan)


def masjid_arish(T, poli):
    """Masjid al-'Arish hari ini: tapak sebenar (OpenStreetMap); ketinggian, tingkap, kubah dan menara dipermudah."""
    ar = T['aras']
    P = shapely.Polygon(poli)
    if not P.exterior.is_ccw:
        P = shapely.Polygon(list(P.exterior.coords)[::-1])
    c = np.array(P.exterior.coords)[:-1]
    z = float(ar(*c.T).mean())
    H = 8.2
    b = MB()
    n = len(c)
    for i in range(n):
        p, r = c[i], c[(i + 1) % n]
        L = np.hypot(*(r - p))
        t = (r - p) / L
        nn = np.array([t[1], -t[0]])
        b.f([(*p, z - 2), (*r, z - 2), (*r, z + H + 1.0), (*p, z + H + 1.0)])
        b.f([(*(r - nn * .4), z + H + 1.0), (*(p - nn * .4), z + H + 1.0), (*p, z + H + 1.0), (*r, z + H + 1.0)])
        b.f([(*(p - nn * .4), z + H), (*(r - nn * .4), z + H), (*(r - nn * .4), z + H + 1.0), (*(p - nn * .4), z + H + 1.0)][::-1])
        m = int(L / 4.2)
        for j in range(m):                                    # tingkap berlengkung
            u = L * (j + .5) / m
            o = p + t * u + nn * .06
            w, h0, h1 = .85, 1.3, 5.0
            q = [(-w, h0), (w, h0), (w, h1)] + [(w * math.cos(a), h1 + w * 1.15 * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]] + [(-w, h1)]
            b.f([(*(o + t * x), z + y) for x, y in q], mi=1)
            o2 = p + t * u + nn * .03
            w2 = 1.10
            q = [(-w2, h0 - .25), (w2, h0 - .25), (w2, h1)] + [(w2 * math.cos(a), h1 + w2 * 1.15 * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]] + [(-w2, h1)]
            b.f([(*(o2 + t * x), z + y) for x, y in q], mi=2)
        for hh in (.9, H - .35):
            for s0, s1 in ((.10, 0),):
                b.f([(*(p + nn * s0), z + hh), (*(r + nn * s0), z + hh), (*(r + nn * s0), z + hh + .28), (*(p + nn * s0), z + hh + .28)], mi=2)
    b.f([(*q, z + H) for q in c], mi=3)
    C = np.array(P.representative_point().coords[0]) * .3 + np.array(P.centroid.coords[0]) * .7
    b.putar([(6.6, z + H), (6.6, z + H + 2.4), (6.9, z + H + 2.4), (6.9, z + H + 2.8), (6.3, z + H + 2.8)], 28, *C, mi=0)
    kb = [(6.3 * math.cos(a), z + H + 2.8 + 6.6 * math.sin(a)) for a in np.linspace(0, math.pi / 2 - .02, 13)]
    b.putar(kb + [(.0, z + H + 9.5)], 36, *C, mi=4)
    b.putar([(.10, z + H + 9.3), (.10, z + H + 10.6), (.34, z + H + 11.0), (.10, z + H + 11.4), (.06, z + H + 12.6), (0, z + H + 12.7)], 8, *C, mi=5)
    e = np.roll(c, -1, 0) - c
    k = int(np.argmax(np.hypot(*e.T)))
    for sudut in (c[k], c[(k + 1) % n]):                      # dua menara di hujung muka terpanjang
        d = C - sudut
        s = sudut + d / np.hypot(*d) * 3.4
        h = z + H
        b.kotak(s[0] - 2.1, s[0] + 2.1, s[1] - 2.1, s[1] + 2.1, z, h + 7, mi=0)
        pr = [(1.75, h + 7), (1.60, h + 17), (2.55, h + 18.2), (2.55, h + 19.3), (2.40, h + 19.3), (2.40, h + 18.4), (1.25, h + 18.4), (1.20, h + 24), (1.75, h + 24.9), (1.75, h + 25.7), (.95, h + 25.7), (.95, h + 28.0), (1.15, h + 28.0), (1.05, h + 29.2), (.55, h + 30.6), (.10, h + 31.6)]
        b.putar(pr, 16, *s, mi=0)
        b.putar([(.06, h + 31.4), (.06, h + 32.6), (.22, h + 32.9), (.05, h + 33.2), (.03, h + 34.4), (0, h + 34.5)], 8, *s, mi=5)
    o = mesh('masjid_arish', b.v, b.l, b.s, ['lepa', 'gelapkaca', 'putih', 'bumbungmasjid', 'kubahputih', 'emasmas'], b.mi)
    return o


def kini(T, dekat=False):
    q = np.random.default_rng(9)
    ar, o = T['aras'], []
    b = muat('bandar')
    o.append(mesh('bandar', b['v'], b['l'], b['s'], ['dinding', 'bumbung', 'alat'], b['m'], b['uv'], dict(warna=b['warna'], jenis=b['jenis'])))
    j = muat('jalan')
    o.append(mesh('jalan', j['v'], j['l'], np.arange(len(j['l']) // 4) * 4, 'jalan', None, j['uv'], dict(kelas=j['kelas']), licin=True))
    p, f = muat('pokok'), muat('nabawi')
    PB = [pokok_bandar(q) for _ in range(6)]
    P = p['p'].copy()
    P[:, 2] -= .1
    sk = p['s'] * 1.55
    for i, a in enumerate(PB):
        w = np.arange(len(P)) % 6 == i
        o.append(sebar(f'pokok{i}', a, P[w], sk[w], q.uniform(0, 6.28, w.sum())))
    KM = [dari_acuan(f'kurmaB{i}', acuan(f, f'kurma{i}')) for i in range(4)]
    for m in KM:
        m.hide_render = True
        m.location = (0, 0, -9000)
    K = p['kurma']
    o += salin('kurmaK', KM, K[:, :3] - (0, 0, .15), K[:, 3], q.uniform(0, 6.28, len(K)), q.integers(0, 4, len(K)))
    # tanah perkuburan: tembok, batu nisan kecil tanpa nama, semak kering
    kb = shapely.Polygon(p['kubur'])
    o.append(gelung('tembok', np.array(kb.exterior.coords)[:-1], .3, -1.0, 2.3, ar, 'pagar'))
    dl = kb.buffer(-9)
    bx = dl.bounds
    x, y = np.meshgrid(np.arange(bx[0], bx[2], 3.1), np.arange(bx[1], bx[3], 4.6))
    x, y = x.ravel() + q.normal(0, .45, x.size), y.ravel() + q.normal(0, .55, y.size)
    zon = np.sin(x * .035 + .8) + np.sin(y * .041 + 1.9) + np.sin((x + y) * .017)
    w = shapely.contains_xy(dl, x, y) & (zon > -.15) & (q.random(x.size) < .86)
    x, y = x[w], y[w]
    BT = [bongkah_batu(q) for _ in range(5)]
    for i, a in enumerate(BT):
        a = dict(a, mat=['kerikil'])
        w = np.arange(len(x)) % 5 == i
        for dy, t in ((0, 0), (1.75, 1)):                       # batu kepala dan batu kaki
            o.append(sebar(f'nisan{i}{t}', a, np.column_stack([x[w], y[w] + dy, ar(x[w], y[w] + dy) + .10]), q.uniform(.20, .34, w.sum()), q.uniform(0, 6.28, w.sum()), sz=q.uniform(1.1, 1.8, w.sum())))
    x, y = q.uniform(bx[0], bx[2], 900), q.uniform(bx[1], bx[3], 900)
    w = shapely.contains_xy(kb.buffer(-3), x, y)
    o += semak(f, 'semakK', np.column_stack([x[w], y[w], ar(x[w], y[w]) - .05]), q, (.4, 1.0))
    print('>> nisan', len(zon), 'pokok', len(P), 'kurma', len(K), flush=True)
    o.append(masjid_arish(T, p['arish']))
    o.append(kereta(T, q))
    KINI.extend(o)
    return o


def kereta(T, q):
    """Kereta diletak di tepi jalan (statik)."""
    d = muat('jalan')
    v, uv, kl = d['v'], d['uv'].reshape(-1, 4, 2), d['kelas']
    L = d['l'].reshape(-1, 4)
    A = v[L]
    tg = (A[:, 2] + A[:, 3]) / 2                              # hujung tengah
    a, c = (A[:, 0] + A[:, 3]) / 2, (A[:, 1] + A[:, 2]) / 2
    lb = np.abs(uv[:, 0, 0])
    r = np.hypot(a[:, 0] - 200, a[:, 1] + 900)
    ps = q.random(len(L)) < np.where(kl == 0, .16, .05) * (r < 3600)
    i = np.where(ps)[0]
    t = c[i] - a[i]
    ln = np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-3)[:, None]
    t = t / ln
    nn = np.column_stack([-t[:, 1], t[:, 0], np.zeros(len(i))])
    sisi = np.where(q.random(len(i)) < .5, 1, -1)[:, None]
    P = a[i] + t * ln * q.uniform(.2, .8, (len(i), 1)) + nn * sisi * (lb[i][:, None] - 1.1) + (0, 0, .02)
    b = MB()
    b.kotak(-2.2, 2.2, -.88, .88, .32, .92, (-1, 0, 0))
    b.kotak(-1.35, 1.0, -.78, .78, .92, 1.48, (.05, .055, .06))
    b.kotak(-1.25, .85, -.74, .74, 1.48, 1.53, (-1, 0, 0))
    for x in (-1.35, 1.35):
        b.kotak(x - .33, x + .33, -.92, .92, 0, .62, (.03, .03, .03))
    pal = np.array([(.72, .72, .70), (.62, .62, .60), (.50, .50, .50), (.08, .08, .09), (.30, .30, .32), (.33, .06, .05), (.10, .16, .30), (.55, .48, .36)])
    w = pal[q.choice(8, len(i), p=[.34, .16, .14, .12, .10, .05, .05, .04])]
    from asas import Kumpulan
    K = Kumpulan('kereta', b, len(i), 'cat', w)
    K.letak(P, np.arctan2(t[:, 1], t[:, 0]))
    print('>> kereta', len(i), flush=True)
    return K.ob
