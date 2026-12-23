"""Rupa bumi Makkah: Copernicus GLO-30 (DSM) -> aras tanah tanpa bonjolan bangunan, warna tanah Sentinel-2, ketumpatan bangunan dan tumbuhan.
python -I olah_bumi.py <folder_mentah> <folder_keluar>
Koordinat keluaran: meter, asalan = Kaabah (39.8262 T, 21.4225 U), +X timur, +Y utara (UTM 37N); z = aras laut tolak aras mataf."""
import pickle, sys, time
import numpy as np, shapely, cv2
from pyproj import Transformer
from scipy import ndimage as nd
src, out = sys.argv[1:3]
t0 = time.time()
T, I = Transformer.from_crs(4326, 32637, always_xy=True), Transformer.from_crs(32637, 4326, always_xy=True)
K = np.array(T.transform(39.8262, 21.4225))
c = np.load(f'{src}/cop.npz')
z39, z40, t39, t40 = c['z39'], c['z40'], c['t39'], c['t40']
lebar = int(round((40.0 - t39[2]) / t39[0]))
Z = np.concatenate([z39[:, :lebar], z40[:z39.shape[0]]], 1).astype(np.float64)
print('DEM', Z.shape, 'sambungan', round(float(np.abs(Z[:, lebar - 1] - Z[:, lebar]).mean()), 2), 'm')


def dem(x, y, order=3):
    lo, la = I.transform(np.ravel(x) + K[0], np.ravel(y) + K[1])
    return nd.map_coordinates(Z, [(la - t39[5]) / t39[4] - .5, (lo - t39[2]) / t39[0] - .5], order=order, mode='nearest').reshape(np.shape(x))


def lokal(g):
    return shapely.transform(g, lambda a: np.column_stack(T.transform(a[:, 0], a[:, 1])) - K)


# ---- ketumpatan bangunan pada grid 10 m
X0, X1, Y0, Y1, d = -6600, 9400, -6600, 9400, 10
nx, ny = (X1 - X0) // d, (Y1 - Y0) // d
B = pickle.load(open(f'{src}/building.pkl', 'rb'))
G = lokal(shapely.from_wkb([r['geometry'] for r in B]))
bina = np.zeros((ny * 2, nx * 2), np.uint8)
pts = [np.round((np.array(p.exterior.coords) - (X0, Y0)) / (d / 2) * 16 - 8).astype(np.int32) for g in G for p in getattr(g, 'geoms', [g])]
for p in pts:
    cv2.fillPoly(bina, [p], 255, cv2.LINE_AA, 4)
bina = cv2.resize(bina, (nx, ny), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
# ---- aras tanah: bukaan morfologi hanya di kawasan berbangunan
gx, gy = np.meshgrid(X0 + d * (np.arange(nx) + .5), Y0 + d * (np.arange(ny) + .5))
dsm = dem(gx, gy)
padat = nd.gaussian_filter(bina, 4.0)
w = np.clip((padat - .02) / .13, 0, 1)
w = nd.gaussian_filter(w, 2.0)
buka = nd.grey_opening(nd.gaussian_filter(dsm, 1.0), size=(15, 15))
buka = nd.gaussian_filter(buka, 4.0)
tanah = dsm * (1 - w) + np.minimum(buka, dsm + 1) * w
ndsm = np.clip(dsm - tanah, 0, None)
H = np.hypot(gx, gy)
print('sekitar Haram: DSM p5', np.percentile(dsm[H < 450], [2, 5, 10, 25, 50, 75]).round(1), 'tanah', np.percentile(tanah[H < 450], [5, 50, 95]).round(1))
print('nDSM kawasan padat', np.percentile(ndsm[(padat > .3)], [10, 50, 90, 99]).round(1))
np.savez_compressed(f'{out}/raster.npz', tanah=tanah.astype(np.float32), dsm=dsm.astype(np.float32), bina=bina, padat=padat.astype(np.float32), ekst=np.array([X0, X1, Y0, Y1, d]))
# ---- warna Sentinel-2 (pantulan permukaan)
s = np.load(f'{src}/s2.npz')
for r in (9000, 21000):
    a = np.stack([s[f'B0{k}_{r}'] for k in (4, 3, 2)], -1).astype(np.float32) / 10000
    wb = s[f'wb_{r}'] - np.array([K[0], K[1], K[0], K[1]])
    o = dict(rgb=a.astype(np.float32), ekst=wb)
    if r == 9000:
        n, m = s['B08_9000'].astype(np.float32), s['B04_9000'].astype(np.float32)
        o['ndvi'] = ((n - m) / np.maximum(n + m, 1)).astype(np.float32)
        print('NDVI>0.3', int((o['ndvi'] > .3).sum()), 'piksel')
    np.savez_compressed(f'{out}/warna_{r}.npz', **o)
# ---- grid jauh 100 m
f = np.arange(-30000, 30001, 100.0)
fx, fy = np.meshgrid(f, f)
np.savez_compressed(f'{out}/jauh.npz', z=dem(fx, fy, 1).astype(np.float32), f=f)
# ---- tampalan Jabal Nur 2.5 m daripada DEM (dihalusi kemudian)
P = np.array(T.transform(39.85973, 21.45778)) - K
u = np.arange(-1000, 1201, 2.5); v = np.arange(-1000, 1001, 2.5)
px, py = np.meshgrid(P[0] + u, P[1] + v)
np.savez_compressed(f'{out}/nur.npz', z=dem(px, py).astype(np.float32), u=u, v=v, P=P)
print('selesai', round(time.time() - t0), 's')


def bayang(z, d, f):
    gy_, gx_ = np.gradient(z, d)
    n = np.stack([-gx_, -gy_, np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    q = np.clip(n @ np.array([-.55, .45, .70]), 0, 1)
    cv2.imwrite(f, cv2.resize((q * 255).astype(np.uint8)[::-1], (900, int(900 * z.shape[0] / z.shape[1])), interpolation=cv2.INTER_AREA))


bayang(tanah, 10, f'{out}/b_tanah.png'); bayang(dsm, 10, f'{out}/b_dsm.png'); bayang(np.load(f'{out}/nur.npz')['z'], 2.5, f'{out}/b_nur.png')
