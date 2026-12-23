"""Jabal Nur resolusi tinggi: DEM satelit 30 m ditajamkan, dihakis air (simulasi titisan) dan diberi lapisan batu; laluan mendaki OSM dipahat.
python -I olah_nur.py <folder_mentah> <folder_olah>        (jalankan selepas olah_bandar.py)
Bentuk besar ikut data satelit; butiran lebih halus daripada 30 m ialah tafsiran prosedur."""
import pickle, sys, time
import cv2, numba as nb, numpy as np, shapely
from pyproj import Transformer
from scipy import ndimage as nd
src, out = sys.argv[1:3]
t0 = time.time()
Z0, d = 293.0, 2.5
T = Transformer.from_crs(4326, 32637, always_xy=True)
K = np.array(T.transform(39.8262, 21.4225))
q = np.load(f'{out}/nur.npz'); z, u, v, P = q['z'].astype(np.float64) - Z0, q['u'], q['v'], q['P']
ny, nx = z.shape
U, V = np.meshgrid(u, v)
GUA = np.array(T.transform(39.8592, 21.45737)) - K - P                 # relatif kepada puncak OSM
tn = np.load(f'{out}/tanah.npz'); X0, X1, Y0, Y1, dd = tn['ekst']
amb = lambda a, x, y, o=1: nd.map_coordinates(a, [(y - Y0) / dd - .5, (x - X0) / dd - .5], order=o, mode='nearest')
dasar = amb(tn['z'], U + P[0], V + P[1]); padat = amb(tn['padat'], U + P[0], V + P[1])


def bising(benih, wl, bentuk=(ny, nx), langkah=d, asal=(-1000.0, -1000.0)):
    """Hingar licin; panjang gelombang wl meter; tetap mengikut koordinat dunia."""
    r = np.random.default_rng(benih).normal(size=(1400 // int(max(wl, 4)) * 2 + 40, 1500 // int(max(wl, 4)) * 2 + 40)) if wl >= 4 else np.random.default_rng(benih).normal(size=(1024, 1024))
    yy = (np.arange(bentuk[0]) * langkah + asal[1] + 1010) / wl + 4; xx = (np.arange(bentuk[1]) * langkah + asal[0] + 1010) / wl + 4
    g = nd.map_coordinates(r, np.meshgrid(yy % (r.shape[0] - 1), xx % (r.shape[1] - 1), indexing='ij'), order=3, mode='grid-wrap')
    return g


def blok(benih, sel, x, y, condong=.35):
    """Permukaan bongkah: setiap sel Voronoi ialah satah condong rawak dengan retakan di sempadannya (-1..1)."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(benih); lo, hi = np.array([x.min(), y.min()]) - 3 * sel, np.array([x.max(), y.max()]) + 3 * sel
    p = r.uniform(lo, hi, (int(np.prod(hi - lo) / sel ** 2), 2)); a, m, o = r.uniform(0, 6.283, len(p)), r.uniform(0, condong, len(p)), r.uniform(-1, 1, len(p))
    dd_, k = cKDTree(p).query(np.column_stack([x.ravel(), y.ravel()]), k=2)
    i = k[:, 0]; q = np.column_stack([x.ravel(), y.ravel()]) - p[i]
    h = o[i] * .6 + (q[:, 0] * np.cos(a[i]) + q[:, 1] * np.sin(a[i])) * m[i] / sel * 4 - .55 * np.exp(-((dd_[:, 1] - dd_[:, 0]) / (.16 * sel)) ** 2)
    return h.reshape(x.shape)


R = np.hypot(U, V)
# ---- tajamkan bonggol puncak yang diratakan oleh piksel 30 m
a = np.radians(37)                                                     # rabung puncak menghala TL-BD
s, c_ = (U + 8) * np.cos(a) + (V + 8) * np.sin(a), -(U + 8) * np.sin(a) + (V + 8) * np.cos(a)
el = np.sqrt((s / 92) ** 2 + (c_ / 46) ** 2)
tajam = z - nd.gaussian_filter(z, 46 / d)
z = z + .55 * tajam * np.exp(-(R / 330) ** 4)
print('puncak selepas tajam', round(z[R < 60].max() + Z0, 1))
bonggol = 22 * np.clip((1.18 - el) / .42, 0, 1) ** .8                  # dinding curam di sekeliling bonggol
bonggol = nd.gaussian_filter(bonggol * np.clip(1 + .55 * bising(5, 22), .3, 1.6), 1.2)
z = z + bonggol
# ---- hingar rabung sebelum hakisan
gy, gx = np.gradient(nd.gaussian_filter(z, 6), d); cerun = np.hypot(gx, gy)
kuat = np.clip(cerun / .45, 0, 1) * np.clip(1 - padat / .10, 0, 1)
rab = lambda n: 1 - 2 * np.abs(np.tanh(n * .8))
z = z + kuat * (5.0 * rab(bising(11, 95)) + 3.2 * rab(bising(12, 42)) + 1.7 * rab(bising(13, 19)) + .8 * bising(14, 9))


@nb.njit(cache=False)
def hakis(z, n, benih, langkah=48, inersia=.06, kap=5.0, larut=.32, mendap=.28, sejat=.02, had=.05):
    np.random.seed(benih); ny, nx = z.shape
    for _ in range(n):
        x, y = np.random.random() * (nx - 3) + 1, np.random.random() * (ny - 3) + 1
        dx = dy = 0.0; laju, air, sed = 1.0, 1.0, 0.0
        for k in range(langkah):
            i, j = int(x), int(y); fx, fy = x - i, y - j
            a, b, c, e = z[j, i], z[j, i + 1], z[j + 1, i], z[j + 1, i + 1]
            gx = (b - a) * (1 - fy) + (e - c) * fy; gy = (c - a) * (1 - fx) + (e - b) * fx
            h = a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + e * fx * fy
            dx = dx * inersia - gx * (1 - inersia); dy = dy * inersia - gy * (1 - inersia)
            l = (dx * dx + dy * dy) ** .5
            if l < 1e-6:
                break
            dx /= l; dy /= l; x2, y2 = x + dx, y + dy
            if x2 < 1 or y2 < 1 or x2 > nx - 3 or y2 > ny - 3:
                break
            i2, j2 = int(x2), int(y2); px, py = x2 - i2, y2 - j2
            h2 = z[j2, i2] * (1 - px) * (1 - py) + z[j2, i2 + 1] * px * (1 - py) + z[j2 + 1, i2] * (1 - px) * py + z[j2 + 1, i2 + 1] * px * py
            dh = h2 - h; ka = max(-dh, .02) * laju * air * kap
            if dh > 0 or sed > ka:
                m = min(dh, sed) if dh > 0 else (sed - ka) * mendap
                sed -= m; z[j, i] += m * (1 - fx) * (1 - fy); z[j, i + 1] += m * fx * (1 - fy); z[j + 1, i] += m * (1 - fx) * fy; z[j + 1, i + 1] += m * fx * fy
            else:
                m = min((ka - sed) * larut, -dh, had); sed += m
                for q in range(-1, 3):
                    for p in range(-1, 3):
                        w = max(0.0, 1.6 - ((p - fx) ** 2 + (q - fy) ** 2) ** .5) / 5.2
                        if 0 <= j + q < ny and 0 <= i + p < nx:
                            z[j + q, i + p] -= m * w
            laju = max(.05, laju * laju - dh * 3.0) ** .5; air *= 1 - sejat; x, y = x2, y2


zl = z.copy(); hakis(z, 420000, 7)
print('hakisan', round(time.time() - t0, 1), 's; beza rms', round(float(np.std(z - zl)), 2), 'm', flush=True)
# ---- teres batu di cerun paling curam dan singkapan
gy, gx = np.gradient(nd.gaussian_filter(z, 2), d); cerun = np.hypot(gx, gy)
tebing = np.clip((cerun - .62) / .5, 0, 1) * np.clip(1 - padat / .08, 0, 1)
lap = 5.5; ph = z / lap + .8 * bising(21, 60) + .35 * bising(22, 17)
z = z + tebing * lap * .30 * (nd.gaussian_filter(np.abs((ph % 1) - .5) * 2, .6) - .5) * -1
z += np.clip(cerun / .5, 0, 1) * np.clip(1 - padat / .1, 0, 1) * (.55 * bising(23, 6.5) + .8 * np.clip(bising(24, 12) - .7, 0, 2))
gy, gx = np.gradient(nd.gaussian_filter(z, 2), d); cerun = np.hypot(gx, gy)
ux, vy = U + 7 * bising(41, 30), V + 7 * bising(42, 30)
z += np.clip((cerun - .42) / .40, 0, 1) * np.clip(1 - padat / .08, 0, 1) * np.clip(1.25 - R / 800, .25, 1) * (2.3 * blok(43, 25, ux, vy) + 1.0 * blok(44, 11, ux, vy))
# ---- laluan mendaki
SG = pickle.load(open(f'{src}/segment.pkl', 'rb'))
lal = []
for r in SG:
    g = shapely.transform(shapely.from_wkb(r['geometry']), lambda a: np.column_stack(T.transform(a[:, 0], a[:, 1])) - K - P)
    if r['class'] in ('path', 'footway', 'steps') and g.distance(shapely.Point(0, 0)) < 420 and g.length > 200:
        lal.append(np.array(shapely.segmentize(g, 2.0).coords))
Zi = lambda A, x, y, o=1: nd.map_coordinates(A, [(np.asarray(y) - v[0]) / d, (np.asarray(x) - u[0]) / d], order=o, mode='nearest')
LAL = []
topeng, sasar = np.zeros_like(z), np.zeros_like(z)
for a in lal:
    a = np.column_stack([nd.gaussian_filter1d(a[:, i], 2.0, mode='nearest') for i in (0, 1)])
    h = nd.gaussian_filter1d(Zi(nd.gaussian_filter(z, 1.0), *a.T), 4.0, mode='nearest')
    LAL.append(np.column_stack([a, h]))
    pj = np.hypot(*np.diff(a, axis=0).T).sum(); print('laluan', len(a), 'titik', round(pj), 'm; naik dari', round(h[0] + Z0), 'ke', round(h[-1] + Z0), a[0].round(), a[-1].round())
ln = shapely.MultiLineString([a[:, :2] for a in LAL]); semua = np.vstack(LAL)
dk = np.hypot(U, V) < 1050
jr = np.full(z.shape, 99.0)
t = cv2.distanceTransform((1 - cv2.polylines(np.zeros((ny, nx), np.uint8), [np.round((a[:, :2] - (u[0], v[0])) / d).astype(np.int32) for a in LAL], False, 1, 1)).astype(np.uint8), cv2.DIST_L2, 5) * d
from scipy.spatial import cKDTree
kd = cKDTree(semua[:, :2]); jd, ix = kd.query(np.column_stack([U.ravel(), V.ravel()]), distance_upper_bound=14)
ix = np.minimum(ix, len(semua) - 1); jd = jd.reshape(z.shape); hz = semua[ix, 2].reshape(z.shape)
w = np.clip(1 - (jd - 2.6) / 6.0, 0, 1); w[~np.isfinite(jd)] = 0; w = w * w * (3 - 2 * w)
z = z * (1 - w) + (hz - .25) * w
# ---- pelantar kecil di puncak dan di hadapan gua
# ---- cantum ke rupa bumi sekeliling
tp = np.minimum(np.minimum(U - u[0], u[-1] - U), np.minimum(V - v[0], v[-1] - V)); w = np.clip(tp / 160, 0, 1); w = w * w * (3 - 2 * w)
bd = np.clip((padat - .015) / .06, 0, 1); bd = nd.gaussian_filter(bd, 6)
halus = dasar * bd + z * (1 - bd)
Z = dasar * (1 - w) + halus * w
# ---- pelantar gua: tanah dirata di hadapan pintu (arah keluar = timur laut, menjauhi Kaabah)
KEL = -(P + GUA) / np.hypot(*(P + GUA)) * -1                          # vektor satuan dari Kaabah ke gua = arah keluar pintu
dg = np.hypot(U - GUA[0] - KEL[0] * 2.0, V - GUA[1] - KEL[1] * 2.0)
zg = float(nd.map_coordinates(Z, [[(GUA[1] - v[0]) / d], [(GUA[0] - u[0]) / d]], order=1)[0])
i = np.unravel_index(np.where(R < 120, Z, -1e9).argmax(), Z.shape)
print('puncak akhir', round(Z[i] + Z0, 1), 'm pada', u[i[1]], v[i[0]], '| gua', GUA.round(1), 'aras', round(float(Zi(Z, [GUA[0]], [GUA[1]])[0]) + Z0, 1), '| kaki 700 m', np.percentile(Z[(R > 650) & (R < 750)] + Z0, [5, 50, 95]).round())
# ---- tampalan puncak 0.4 m dengan tekstur batu halus
h4 = .4
u4, v4 = np.arange(-112, 112.1, h4), np.arange(-104, 112.1, h4)
A, B_ = np.meshgrid(u4, v4)
z4 = nd.map_coordinates(Z, [(B_ - v[0]) / d, (A - u[0]) / d], order=3, mode='nearest')
gy4, gx4 = np.gradient(z4, h4); c4 = np.clip(np.hypot(gx4, gy4) / .50, .42, 1)
b4 = lambda s, wl: bising(s, wl, z4.shape, h4, (u4[0], v4[0]))
z4s = z4 + c4 * (.95 * rab(b4(36, 9.5)) + .85 * rab(b4(31, 4.6)) + .46 * rab(b4(32, 2.1)) + .15 * b4(33, 1.0))
ax, ay = A + .9 * b4(37, 5.0), B_ + .9 * b4(38, 5.0)
z4s = nd.gaussian_filter(z4s + c4 * (1.15 * blok(45, 6.0, ax, ay, .5) + .50 * blok(46, 2.3, ax, ay, .5)), .55)
ph = z4s / 1.9 + .5 * b4(34, 9.0)
z4s += c4 * .42 * (np.abs((ph % 1) - .5) * 2 - .5)
jl4, _ = kd.query(np.column_stack([A.ravel(), B_.ravel()]), distance_upper_bound=9)
jl4 = np.minimum(jl4, 9).reshape(z4.shape)
wl4 = np.clip((jl4 - 1.4) / 2.2, 0, 1)
dg4 = np.hypot(A - GUA[0] - KEL[0] * 2.2, B_ - GUA[1] - KEL[1] * 2.2)
wg = np.clip((dg4 - 3.6) / 7.0, 0, 1); wg = wg * wg * (3 - 2 * wg)
t4 = np.minimum(np.minimum(A - u4[0], u4[-1] - A), np.minimum(B_ - v4[0], v4[-1] - B_)); wt = np.clip(t4 / 9, 0, 1)
z4 = z4 + (z4s - z4) * wl4 * wt
z4 = (zg + .05 * b4(35, 1.6)) * (1 - wg) + z4 * wg
np.savez_compressed(f'{out}/puncak.npz', z=z4.astype(np.float32), u=u4, v=v4, zg=zg, kel=KEL)
np.savez_compressed(f'{out}/nur3.npz', z=Z.astype(np.float32), u=u, v=v, P=P, gua=GUA, puncak=np.array([u[i[1]], v[i[0]], Z[i]]), lal=np.vstack(LAL), lo=np.cumsum([0] + [len(a) for a in LAL]))


def bayang(z, d, f, w=1100):
    gy_, gx_ = np.gradient(z, d); n = np.stack([-gx_, -gy_, np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    cv2.imwrite(f, cv2.resize((np.clip(n @ np.array([.55, -.40, .73]), 0, 1) * 255).astype(np.uint8)[::-1], (w, int(w * z.shape[0] / z.shape[1])), interpolation=cv2.INTER_AREA))


bayang(Z, d, f'{out}/b_nur3.png'); k = R < 9e9
bayang(Z[280:520, 280:560], d, f'{out}/b_nur3b.png')
print('siap', round(time.time() - t0, 1), 's')
