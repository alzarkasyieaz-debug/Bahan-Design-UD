"""Bandar Makkah: bangunan, jalan, laluan kereta dan pokok daripada Overture Maps/OpenStreetMap -> tatasusunan mesh siap guna.
python -I olah_bandar.py <folder_mentah> <folder_olah>        (jalankan selepas olah_bumi.py)
Tinggi sebenar digunakan jika ada dalam data; selebihnya dianggar daripada keluasan, zon dan bonjolan DSM."""
import pickle, sys, time
import numpy as np, shapely
from pyproj import Transformer
from scipy import ndimage as nd
from shapely.ops import linemerge
src, out = sys.argv[1:3]
t0 = time.time()
T = Transformer.from_crs(4326, 32637, always_xy=True)
K = np.array(T.transform(39.8262, 21.4225))
Z0 = 293.0                                                   # aras mataf dalam model (aras laut, DSM)
rng = np.random.default_rng(610)
R = np.load(f'{out}/raster.npz')
X0, X1, Y0, Y1, d = R['ekst']
nama = lambda r: (r.get('names') or {}).get('primary') or ''
lokal = lambda g: shapely.transform(g, lambda a: np.column_stack(T.transform(a[:, 0], a[:, 1])) - K)
B = pickle.load(open(f'{src}/building.pkl', 'rb'))
G = lokal(shapely.from_wkb([r['geometry'] for r in B]))
KHAS = {'المسجد الحرام', 'أبراج الساعة', 'الكعبة', 'الحجر'}
masjid = next(g for g, r in zip(G, B) if nama(r) == 'المسجد الحرام')
BP = pickle.load(open(f'{src}/building_part.pkl', 'rb'))
GP = lokal(shapely.from_wkb([r['geometry'] for r in BP]))
dalam = [g for g in GP if g.centroid.distance(masjid) < 40 and np.hypot(g.centroid.x + 100, g.centroid.y - 150) < 520 and not (g.centroid.y < -230)]
tutup = shapely.convex_hull(shapely.union_all([masjid] + dalam))                 # kawasan masjid: tiada bangunan lain di dalamnya
# ---- aras tanah akhir: pelataran Haram rata pada z = 0
gx, gy = np.meshgrid(X0 + d * (np.arange(R['tanah'].shape[1]) + .5), Y0 + d * (np.arange(R['tanah'].shape[0]) + .5))
rata = shapely.convex_hull(masjid).buffer(25)
sub = (np.abs(gx + 100) < 900) & (np.abs(gy - 150) < 900)
jr = np.full(gx.shape, 1e9)
jr[sub] = shapely.distance(rata, shapely.points(gx[sub], gy[sub]))
w = np.clip(jr / 150, 0, 1); w = w * w * (3 - 2 * w)
tanah = ((R['tanah'] - Z0) * w).astype(np.float32)


def aras(x, y, o=1):
    return nd.map_coordinates(tanah, [(np.asarray(y) - Y0) / d - .5, (np.asarray(x) - X0) / d - .5], order=o, mode='nearest')


ndsm = nd.gaussian_filter(np.clip(R['dsm'] - R['tanah'], 0, None), 1.2)
S = lambda a, x, y: float(a[min(a.shape[0] - 1, max(0, int((y - Y0) / d))), min(a.shape[1] - 1, max(0, int((x - X0) / d)))])
np.savez_compressed(f'{out}/tanah.npz', z=tanah, ekst=R['ekst'], padat=R['padat'], bina=R['bina'])
P = np.load(f'{out}/nur.npz')['P']
# laluan dron: kawasan dekat diberi butiran (tembok bumbung, tangki air, rumah tangga)
LAL = shapely.LineString([(-900, -200), (0, 300), (900, 1000), (2300, 2700), tuple(P), (P[0] + 800, P[1] + 100)])
# ------------------------------------------------------------------ bangunan
hotel = ('Hilton', 'Hyatt', 'Conrad', 'Marriott', 'Jumeirah', 'Millennium', 'ماريوت', 'جميرا', 'هيلتون', 'Hotel', 'فندق', 'Towers', 'أبراج', 'Construction Phase')
V, L, ST, MI, UV, WR, JN = [], [], [], [], [], [], []
nv = nl = 0


def tambah(v, muka, mi, uv, wr, jn):
    """muka: senarai (indeks (n,k)); uv: (n,k,2)"""
    global nv, nl
    V.append(v)
    for f, m_, u in zip(muka, mi, uv):
        n, k = f.shape
        L.append((f + nv).ravel()); ST.append(nl + k * np.arange(n)); MI.append(np.full(n, m_)); UV.append(u.reshape(-1, 2))
        WR.append(np.full(n, wr)); JN.append(np.full(n, jn)); nl += n * k
    nv += len(v)


def kotak(x0, x1, y0, y1, z0, z1, a, cx, cy, m_, wr):
    c, s = np.cos(a), np.sin(a)
    q = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    q = np.column_stack([cx + q[:, 0] * c - q[:, 1] * s, cy + q[:, 0] * s + q[:, 1] * c])
    v = np.column_stack([np.vstack([q, q]), np.repeat([z0, z1], 4)])
    f = np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    tambah(v, [f], [m_], [np.zeros((5, 4, 2))], wr, 0)


bil = dekat = 0
tinggi = []
for r, g in zip(B, G):
    if nama(r) in KHAS:
        continue
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.area < 12:
            continue
        c = p.centroid
        if not (X0 + 60 < c.x < X1 - 60 and Y0 + 60 < c.y < Y1 - 60) or tutup.contains(c):
            continue
        a = np.array(shapely.simplify(p, .35).exterior.coords)[:-1]
        if len(a) < 3:
            continue
        s2 = np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1])
        if s2 < 0:
            a = a[::-1]
        D, A = np.hypot(c.x, c.y), p.area
        q = rng.random(5)
        nm, jn = nama(r), 0
        h = r.get('height') or (r['num_floors'] * 3.4 if r.get('num_floors') else None)
        if h is None:
            if r.get('class') == 'roof':
                h = 5
            elif D < 1300 and any(k in nm for k in hotel):
                h, jn = 70 + 45 * q[0], 1
            else:
                nt = 2.6 + 2.6 * np.exp(-D / 2200) + S(ndsm, c.x, c.y) / 4.0 + 2.3 * (q[0] - .4)
                if D < 950:
                    nt += 3 + 4 * q[1]
                nt = min(nt, 1.6 + A / 26)
                if A > 2500 and D > 1200:
                    nt = min(nt, 3.2)
                if hasattr(P, '__len__') and np.hypot(c.x - P[0], c.y - P[1]) < 700:
                    nt = min(nt, 4.2)
                h = 3.3 * np.clip(round(nt), 1, 16) + .8
        elif h > 45:
            jn = 1
        zz = aras(a[:, 0], a[:, 1])
        zt, zb, n = float(zz.mean()) + h, float(zz.min()) - 2.5, len(a)
        tinggi.append(h)
        near = LAL.distance(c) < (900 if D > 1500 else 1100)
        e = np.roll(a, -1, 0) - a
        ln = np.hypot(*e.T)
        u0 = np.concatenate([[0], np.cumsum(ln)])
        i, j = np.arange(n), (np.arange(n) + 1) % n
        zg = float(zz.mean())
        uvw = np.stack([np.column_stack([u0[:-1], np.full(n, zb - zg)]), np.column_stack([u0[1:], np.full(n, zb - zg)]),
                        np.column_stack([u0[1:], np.full(n, h)]), np.column_stack([u0[:-1], np.full(n, h)])], 1)
        dind = np.column_stack([i, j, j + n, i + n])
        bil += 1
        if near and n < 40 and A > 40:
            nm1 = np.column_stack([e[:, 1], -e[:, 0]]) / np.maximum(ln, 1e-6)[:, None]
            m = np.roll(nm1, 1, 0) + nm1
            m /= np.maximum(np.sum(m * m, 1, keepdims=True) / 2, .35)
            dl = a - m * .32
            v = np.vstack([np.column_stack([a, np.full(n, zb)]), np.column_stack([a, np.full(n, zt)]), np.column_stack([dl, np.full(n, zt)]), np.column_stack([dl, np.full(n, zt - 1.05)])])
            ats = np.column_stack([i + n, j + n, j + 2 * n, i + 2 * n]); dlm = np.column_stack([i + 2 * n, j + 2 * n, j + 3 * n, i + 3 * n])
            tambah(v, [dind, ats, dlm, (np.arange(n) + 3 * n)[None]], [0, 1, 1, 1], [uvw, np.zeros((n, 4, 2)), np.zeros((n, 4, 2)), np.zeros((1, n, 2))], q[2], jn)
            dekat += 1
            k = int(np.argmax(ln)); ar = np.arctan2(e[k, 1], e[k, 0])
            rp = p.buffer(-2.2)
            if not rp.is_empty and A > 70:
                bx = rp.bounds
                for t in range(min(6, 2 + int(A / 160))):
                    for _ in range(6):
                        x, y = rng.uniform(bx[0], bx[2]), rng.uniform(bx[1], bx[3])
                        if rp.contains(shapely.Point(x, y)):
                            z = zt - 1.05
                            if t == 0:
                                kotak(-1.7, 1.7, -2.3, 2.3, z, z + 2.9, ar, x, y, 1, q[2])
                            elif t % 3 == 1:
                                kotak(-1.0, 1.0, -1.0, 1.0, z, z + 1.9, ar, x, y, 2, .9)
                            else:
                                kotak(-.65, .65, -.5, .5, z, z + 1.1, ar, x, y, 2, .3)
                            break
        else:
            v = np.vstack([np.column_stack([a, np.full(n, zb)]), np.column_stack([a, np.full(n, zt)])])
            tambah(v, [dind, (np.arange(n) + n)[None]], [0, 1], [uvw, np.zeros((1, n, 2))], q[2], jn)
np.savez(f'{out}/bandar.npz', v=np.vstack(V).astype(np.float32), l=np.concatenate(L).astype(np.int32), s=np.concatenate(ST).astype(np.int32), m=np.concatenate(MI).astype(np.int32),
         uv=np.vstack(UV).astype(np.float32), warna=np.concatenate(WR).astype(np.float32), jenis=np.concatenate(JN).astype(np.float32))
print('bangunan', bil, 'berbutiran', dekat, 'bucu', nv, 'muka', sum(len(s) for s in ST), 'tinggi', np.percentile(tinggi, [5, 25, 50, 75, 95, 99.5]).round(1), round(time.time() - t0), 's', flush=True)
# ------------------------------------------------------------------ jalan
LEBAR = dict(motorway=15, trunk=14, primary=12.5, secondary=10.5, tertiary=8.5, residential=6.5, unclassified=6.5, living_street=5.5, service=4.5, unknown=4.0)
KEL = dict(motorway=3, trunk=3, primary=2, secondary=2, tertiary=1)
SG = pickle.load(open(f'{src}/segment.pkl', 'rb'))
V, L, ST, UV, KL = [], [], [], [], []
nv = 0
jambatan = terowong = 0
UT = []
for r in SG:
    if r.get('class') not in LEBAR:
        continue
    fl = [v for f in (r.get('road_flags') or []) for v in (f.get('values') or [])]
    if 'is_tunnel' in fl or 'is_under_construction' in fl:
        terowong += 1
        continue
    g = lokal(shapely.from_wkb(r['geometry']))
    if g.length < 8:
        continue
    g = shapely.segmentize(g, 14.0)
    a = np.array(g.coords)
    if len(a) < 2 or a[:, 0].min() < X0 + 50 or a[:, 0].max() > X1 - 50 or a[:, 1].min() < Y0 + 50 or a[:, 1].max() > Y1 - 50:
        continue
    if rata.buffer(-30).contains(g):
        continue
    lb = LEBAR[r['class']] / 2
    t = np.gradient(a, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
    nn = np.column_stack([-t[:, 1], t[:, 0]])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a, axis=0).T))])
    kl = KEL.get(r['class'], 0)
    kiri, kanan = a + nn * lb, a - nn * lb
    if 'is_bridge' in fl:
        jambatan += 1
        z = np.interp(s, [0, s[-1]], aras(a[[0, -1], 0], a[[0, -1], 1])) + 1.2 + 5.0 * np.sin(np.pi * np.clip(s / s[-1], 0, 1)) * min(1, s[-1] / 120)
        z = np.maximum(z, aras(a[:, 0], a[:, 1]) + .8)
        zl = zr = z
    else:
        zl, zr = (nd.gaussian_filter1d(np.maximum(aras(*k.T), aras(*a.T) - .5), 1.0, mode='nearest') + .55 + .12 * kl for k in (kiri, kanan))
        if kl:
            zm = (zl + zr) / 2; zl, zr = zm + (zl - zm) * .5 + .15, zm + (zr - zm) * .5 + .15
    n = len(a)
    V.append(np.vstack([np.column_stack([kiri, zl]), np.column_stack([kanan, zr])]))
    i = np.arange(n - 1)
    f = np.column_stack([i + n, i + 1 + n, i + 1, i]) + nv
    L.append(f.ravel())
    UV.append(np.stack([np.column_stack([np.full(n - 1, -lb), s[:-1]]), np.column_stack([np.full(n - 1, -lb), s[1:]]), np.column_stack([np.full(n - 1, lb), s[1:]]), np.column_stack([np.full(n - 1, lb), s[:-1]])], 1).reshape(-1, 2))
    KL.append(np.full(n - 1, kl)); nv += 2 * n
    if kl >= 2 or (kl == 1 and LAL.distance(g) < 1200):
        UT.append((kl, shapely.LineString(np.column_stack([a, (zl + zr) / 2]))))
kl = np.concatenate(KL)
np.savez(f'{out}/jalan.npz', v=np.vstack(V).astype(np.float32), l=np.concatenate(L).astype(np.int32), uv=np.vstack(UV).astype(np.float32), kelas=kl.astype(np.float32))
print('jalan: muka', len(kl), 'jambatan', jambatan, 'terowong diabaikan', terowong, flush=True)
# laluan kereta: jalan utama dicantum hujung ke hujung
PT, OF, KK = [], [0], []
for k in (1, 2, 3):
    gg = linemerge([g for q, g in UT if q == k])
    for g in getattr(gg, 'geoms', [gg]):
        if g.length > 160:
            PT.append(np.array(g.coords)); OF.append(OF[-1] + len(g.coords)); KK.append(k)
np.savez(f'{out}/kereta.npz', p=np.vstack(PT).astype(np.float32), o=np.array(OF), k=np.array(KK))
print('laluan kereta', len(KK), 'panjang km', round(sum(np.hypot(*np.diff(p[:, :2], axis=0).T).sum() for p in PT) / 1000))
# ------------------------------------------------------------------ pokok daripada indeks tumbuhan (NDVI)
W = np.load(f'{out}/warna_9000.npz')
e, nv_ = W['ekst'], W['ndvi']
j, i = np.where(nv_ > .27)
x, y = e[0] + (i + rng.random(len(i))) * 10, e[3] - (j + rng.random(len(j))) * 10
dl = shapely.distance(LAL, shapely.points(x, y))
pilih = (rng.random(len(x)) < np.clip(1.25 - dl / 3500, .10, 1)) & (x > X0 + 50) & (x < X1 - 50) & (y > Y0 + 50) & (y < Y1 - 50)
x, y = x[pilih], y[pilih]
np.savez_compressed(f'{out}/pokok.npz', p=np.column_stack([x, y, aras(x, y)]).astype(np.float32), s=(2.0 + 2.4 * rng.random(len(x))).astype(np.float32))
print('pokok', len(x), round(time.time() - t0), 's')
