"""Bandar Uhud hari ini: bangunan, jalan, kereta dan pokok di sekitar Bukit Pemanah.
python -I olah_uhud_kini.py <folder_mentah> <folder_keluar>. Jalankan selepas olah_uhud.py.
Sumber: Overture Maps 2026-12 (OpenStreetMap, Microsoft), NDVI Sentinel-2. Tinggi bangunan dianggarkan daripada luas tapak kerana kebanyakannya tiada dalam data."""
import json
import os
import pickle
import sys
import time
import numpy as np
import shapely
from pyproj import Transformer
from scipy import ndimage as nd

src, out = sys.argv[1:3]
t0 = time.time()
T = Transformer.from_crs(4326, 32637, always_xy=True)
K = np.array(T.transform(39.61214, 24.50228))
OSM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tempat.json'), encoding='utf-8'))
rng = np.random.default_rng(625)
f = np.load(f'{out}/tanah.npz')
kini, padat, gunung = f['kini'], f['padat'], f['gunung']
X0, X1, Y0, Y1, d = f['ekst']
lokal = lambda g: shapely.transform(g, lambda a: np.column_stack(T.transform(a[:, 0], a[:, 1])) - K)
muat = lambda n: pickle.load(open(f'{src}/madinah_{n}.pkl', 'rb'))
tp = np.load(f'{out}/tampal.npz')
from scipy.interpolate import RegularGridInterpolator  # noqa: E402
halus = RegularGridInterpolator((tp['y'], tp['x']), tp['kini'], bounds_error=False, fill_value=np.nan)


def aras(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = nd.map_coordinates(kini, [(y - Y0) / d - .5, (x - X0) / d - .5], order=1, mode='nearest')
    h = halus(np.stack([y, x], -1))
    tepi = np.minimum(np.minimum(x - tp['x'][0], tp['x'][-1] - x), np.minimum(y - tp['y'][0], tp['y'][-1] - y))
    w = np.clip(tepi / 120, 0, 1); w = w * w * (3 - 2 * w)
    return np.where(np.isnan(h), z, z * (1 - w) + np.nan_to_num(h) * w)


V, Lp, ST, MI, UV, WR = [], [], [], [], [], []
nv = nl = 0


def tambah(v_, muka, mi, uv, wr):
    global nv, nl
    V.append(v_)
    for f_, m_, u_ in zip(muka, mi, uv):
        a, k = f_.shape
        Lp.append((f_ + nv).ravel()); ST.append(nl + k * np.arange(a)); MI.append(np.full(a, m_)); UV.append(u_.reshape(-1, 2)); WR.append(np.full(a, wr)); nl += a * k
    nv += len(v_)


def kotak(x0, x1, y0, y1, z0, z1, a, cx, cy, m_, wr):
    co, si = np.cos(a), np.sin(a)
    p = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    p = np.column_stack([cx + p[:, 0] * co - p[:, 1] * si, cy + p[:, 0] * si + p[:, 1] * co])
    tambah(np.column_stack([np.vstack([p, p]), np.repeat([z0, z1], 4)]), [np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])], [m_], [np.zeros((5, 4, 2))], wr)


# ------------------------------------------------------------------ bangunan
B = muat('building')
GB = lokal(shapely.from_wkb([r['geometry'] for r in B]))
C = shapely.centroid(GB)
cx, cy, luas = shapely.get_x(C), shapely.get_y(C), shapely.area(GB)
masjid = shapely.Polygon(OSM['masjid'])
nabawi = np.hypot(cx - OSM['nabawi'][0], cy - OSM['nabawi'][1]) < 420
R = np.hypot(cx, cy)
pilih = (luas > 14) & (R < 7600) & (np.maximum(np.abs(cx), np.abs(cy)) < 7850) & ~((R > 4300) & (luas < 90)) & ~((R > 2600) & (luas < 45))
pilih &= ~shapely.intersects(GB, masjid.buffer(3)) & ~nabawi
i_ = np.flatnonzero(pilih)
GS = shapely.simplify(GB[i_], np.where(R[i_] < 1500, .35, np.where(R[i_] < 3500, .8, 1.6)))
ref = {k: (r.get('height'), r.get('num_floors')) for k, r in enumerate(B)}
bil = 0
for k_, g in zip(i_, GS):
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty or p.geom_type != 'Polygon' or p.area < 12:
            continue
        a = np.array(p.exterior.coords)[:-1]
        if len(a) < 3:
            continue
        if np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]) < 0:
            a = a[::-1]
        A, qq, r = p.area, rng.random(5), R[k_]
        j, i = int((cy[k_] - Y0) / d), int((cx[k_] - X0) / d)
        kota = float(padat[j, i])
        lereng = r < 1700 and cy[k_] > 120                   # rumah lama di kaki Uhud lebih rendah
        nt = 1 if A < 45 else (1 if qq[0] < .3 else 2) if lereng else 2 if qq[0] < .35 or A > 2500 else 3 if qq[0] < .72 or kota < .25 else 4 if qq[0] < .9 else 6
        if r < 430:                                           # sekitar dataran syuhada: kedai, kemudahan dan pejabat rendah
            nt = 1 if A < 420 or qq[0] < .4 else 2
        if cy[k_] < -3100 and abs(cx[k_] + 80) < 900 and A > 350:
            nt = int(8 + 6 * qq[1])                           # hotel di sekeliling Masjid Nabawi
        h, fl = ref[k_]
        h = h if h and h < 120 else 3.4 * fl if fl and fl < 40 else 3.3 * nt + (.7 if nt > 1 else .3) if A > 30 else 2.9
        zz = aras(a[:, 0], a[:, 1])
        zt, zb, k, zg = float(zz.mean()) + h, float(zz.min()) - 2.0, len(a), float(zz.mean())
        e = np.roll(a, -1, 0) - a
        ln = np.hypot(*e.T)
        u0 = np.concatenate([[0], np.cumsum(ln)])
        i, j = np.arange(k), (np.arange(k) + 1) % k
        uvw = np.stack([np.column_stack([u0[:-1], np.full(k, zb - zg)]), np.column_stack([u0[1:], np.full(k, zb - zg)]), np.column_stack([u0[1:], np.full(k, h)]), np.column_stack([u0[:-1], np.full(k, h)])], 1)
        dind = np.column_stack([i, j, j + k, i + k])
        bil += 1
        if A > 45 and k < 40 and r < 2600:                    # tembok tepi bumbung, tangki air dan rumah tangga
            nm = np.column_stack([e[:, 1], -e[:, 0]]) / np.maximum(ln, 1e-6)[:, None]
            mt = np.roll(nm, 1, 0) + nm
            mt /= np.maximum(np.sum(mt * mt, 1, keepdims=True) / 2, .35)
            dl = a - mt * .32
            v_ = np.vstack([np.column_stack([a, np.full(k, zb)]), np.column_stack([a, np.full(k, zt)]), np.column_stack([dl, np.full(k, zt)]), np.column_stack([dl, np.full(k, zt - 1.05)])])
            ats, dlm = np.column_stack([i + k, j + k, j + 2 * k, i + 2 * k]), np.column_stack([i + 2 * k, j + 2 * k, j + 3 * k, i + 3 * k])
            tambah(v_, [dind, ats, dlm, (i + 3 * k)[None]], [0, 1, 1, 1], [uvw, np.zeros((k, 4, 2)), np.zeros((k, 4, 2)), np.zeros((1, k, 2))], qq[2])
            t = int(np.argmax(ln)); ar = np.arctan2(e[t, 1], e[t, 0])
            rp = p.buffer(-2.0)
            if not rp.is_empty and A > 70:
                bx = rp.bounds
                for t in range(min(4, 1 + int(A / 150))):
                    for _ in range(6):
                        x, y = rng.uniform(bx[0], bx[2]), rng.uniform(bx[1], bx[3])
                        if shapely.contains_xy(rp, x, y):
                            z = zt - 1.05
                            kotak(*((-1.6, 1.6, -2.1, 2.1, z, z + 2.8) if t == 0 and nt > 1 else (-.65, .65, -.65, .65, z, z + 1.5)), ar, x, y, 1 if t == 0 and nt > 1 else 2, qq[2] if t == 0 else .9)
                            break
        else:
            tambah(np.vstack([np.column_stack([a, np.full(k, zb)]), np.column_stack([a, np.full(k, zt)])]), [dind, (i + k)[None]], [0, 1], [uvw, np.zeros((1, k, 2))], qq[2])
            if A > 160 and r < 5200:                          # satu kotak tangga di bumbung supaya garis langit tidak rata
                t = int(np.argmax(ln))
                kotak(-1.8, 1.8, -2.3, 2.3, zt, zt + 2.7, np.arctan2(e[t, 1], e[t, 0]), *np.array(p.representative_point().coords[0]), 1, qq[2])
W = np.concatenate(WR).astype(np.float32)
np.savez(f'{out}/bandar.npz', v=np.vstack(V).astype(np.float32), l=np.concatenate(Lp).astype(np.int32), s=np.concatenate(ST).astype(np.int32), m=np.concatenate(MI).astype(np.int32), uv=np.vstack(UV).astype(np.float32), warna=W, jenis=np.zeros_like(W))
print('bangunan', bil, 'bucu', nv, 'muka', len(W), round(time.time() - t0), 's', flush=True)
# ------------------------------------------------------------------ jalan
LEBAR = dict(motorway=22, trunk=15, primary=13, secondary=11, tertiary=9, residential=7, unclassified=6.5, living_street=5.5, service=4.5, unknown=4.5, track=4.0)
KEL = dict(motorway=3, trunk=3, primary=2, secondary=2, tertiary=1)
bukit = shapely.Polygon(OSM['bukit']).buffer(3)
V, Lp, UV, KL = [], [], [], []
nv = 0
for r in muat('segment'):
    k, g = r.get('class'), lokal(shapely.from_wkb(r['geometry']))
    fl = [v for f_ in (r.get('road_flags') or []) for v in (f_.get('values') or [])]
    if k not in LEBAR or 'is_tunnel' in fl or g.length < 8:
        continue
    jr = np.hypot(g.centroid.x, g.centroid.y)
    if (jr > 3200 and k in ('service', 'unknown', 'track')) or (jr > 5600 and k in ('residential', 'unclassified', 'living_street')) or g.intersects(bukit):
        continue
    a = np.array(shapely.segmentize(g, 10.0 if jr < 1800 else 25.0).coords)[:, :2]
    if len(a) < 2 or a.min() < X0 + 40 or a.max() > X1 - 40:
        continue
    lb = LEBAR[k] / 2
    t = np.gradient(a, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
    nn = np.column_stack([-t[:, 1], t[:, 0]])
    ss = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a, axis=0).T))])
    kl = KEL.get(k, 0)
    kiri, kanan = a + nn * lb, a - nn * lb
    zt = aras(*a.T)
    zz = [nd.gaussian_filter1d(np.maximum(aras(*b.T), zt - .4), 1.0, mode='nearest') + (.22 if jr < 1800 else .5) + .10 * kl for b in (kiri, kanan)]
    if 'is_bridge' in fl:
        zb = np.interp(ss, [0, ss[-1]], zt[[0, -1]]) + 1 + 4.0 * np.sin(np.pi * ss / ss[-1])
        zz = [np.maximum(zb, z) for z in zz]
    m_ = len(a)
    V.append(np.vstack([np.column_stack([kiri, zz[0]]), np.column_stack([kanan, zz[1]])]))
    i = np.arange(m_ - 1)
    Lp.append((np.column_stack([i + m_, i + 1 + m_, i + 1, i]) + nv).ravel())
    UV.append(np.stack([np.column_stack([np.full(m_ - 1, -lb), ss[:-1]]), np.column_stack([np.full(m_ - 1, -lb), ss[1:]]), np.column_stack([np.full(m_ - 1, lb), ss[1:]]), np.column_stack([np.full(m_ - 1, lb), ss[:-1]])], 1).reshape(-1, 2))
    KL.append(np.full(m_ - 1, kl)); nv += 2 * m_
np.savez(f'{out}/jalan.npz', v=np.vstack(V).astype(np.float32), l=np.concatenate(Lp).astype(np.int32), uv=np.vstack(UV).astype(np.float32), kelas=np.concatenate(KL).astype(np.float32))
print('jalan', len(KL), 'bucu', nv, round(time.time() - t0), 's', flush=True)
# ------------------------------------------------------------------ pokok (NDVI) dan kebun tamar
ndvi = np.load(f'{out}/warna.npz')['ndvi']
LU = muat('land_use')
GL = lokal(shapely.from_wkb([r['geometry'] for r in LU]))
kebun = shapely.union_all([g for r, g in zip(LU, GL) if r.get('class') == 'orchard' and np.hypot(g.centroid.x, g.centroid.y) < 2600])
kawasan = shapely.union_all([bukit, masjid.buffer(6), shapely.Polygon(OSM['makam']).buffer(2)] + [g for g, r in zip(GB[i_], R[i_]) if r < 2700])
shapely.prepare(kebun); shapely.prepare(kawasan)
gx, gy = np.meshgrid(np.arange(-2600, 2600, 8.4), np.arange(-2600, 2600, 8.4))
x, y = gx.ravel() + rng.normal(0, 1.2, gx.size), gy.ravel() + rng.normal(0, 1.2, gx.size)
nv_ = ndvi[((y - Y0) / d).astype(int), ((x - X0) / d).astype(int)]
w = (nv_ > .22) & shapely.contains_xy(kebun, x, y) & ~shapely.contains_xy(kawasan, x, y)
KP = np.column_stack([x[w], y[w]])
j, i = np.where(ndvi > .22)
x, y = X0 + (i + rng.random(len(i))) * d, Y0 + (j + rng.random(len(j))) * d
w = ~shapely.contains_xy(kebun, x, y) & (np.hypot(x, y) < 6500) & ~shapely.contains_xy(kawasan, x, y) & (rng.random(len(x)) < np.where(np.hypot(x, y) < 3000, .9, .5))
x, y = x[w], y[w]
np.savez(f'{out}/pokok.npz', kurma=np.column_stack([KP, aras(*KP.T), rng.uniform(.8, 1.2, len(KP))]).astype(np.float32), p=np.column_stack([x, y, aras(x, y)]).astype(np.float32), s=(1.6 + 2.0 * rng.random(len(x))).astype(np.float32))
print('kurma', len(KP), 'pokok lain', len(x), round(time.time() - t0), 's')
