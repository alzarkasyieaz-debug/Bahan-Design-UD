"""Badar: rupa bumi hari ini dan zaman 2 Hijrah, warna satelit, bangunan, jalan, pokok, Jabal Malaikat resolusi tinggi.
python -I olah_badar.py <folder_mentah> <folder_keluar>
Sumber: Copernicus GLO-30 (DSM), Sentinel-2 L2A 9 Nov 2026, Overture Maps 2026-12 (OpenStreetMap, Microsoft).
Koordinat: meter, asalan 38.7885 T 23.7885 U (UTM 37N), +X timur, +Y utara, z = aras laut. Semua tatasusunan: baris 0 = selatan."""
import pickle
import sys
import time
import cv2
import numba
import numpy as np
import shapely
from pyproj import Transformer
from scipy import ndimage as nd

src, out = sys.argv[1:3]
t0 = time.time()
T, I = Transformer.from_crs(4326, 32637, always_xy=True), Transformer.from_crs(32637, 4326, always_xy=True)
K = np.array(T.transform(38.7885, 23.7885))
c = np.load(f'{src}/cop.npz')
rng = np.random.default_rng(624)
G = nd.gaussian_filter


def sambung():
    """Cantum jubin GLO-30 38-40 T, 23-25 U (baris 0 = utara)."""
    n = 3600
    Z = np.zeros((2 * n, 3 * n), np.float32)
    for i, la in enumerate((24, 23)):
        for j, lo in enumerate((37, 38, 39)):
            Z[i * n:(i + 1) * n, j * n:(j + 1) * n] = c[f'z{la}_{lo}']
    t = c['t24_37']
    return Z, t


Z30, t30 = sambung()


def dem(x, y, order=3, Zp=None):
    lo, la = I.transform(np.ravel(x) + K[0], np.ravel(y) + K[1])
    r, s = (la - t30[5]) / t30[4] - .5, (lo - t30[2]) / t30[0] - .5
    r0, r1, s0, s1 = int(max(0, r.min() - 8)), int(r.max() + 9), int(max(0, s.min() - 8)), int(s.max() + 9)
    return nd.map_coordinates(Z30[r0:r1, s0:s1].astype(np.float64), [r - r0, s - s0], order=order, mode='nearest').reshape(np.shape(x))


lokal = lambda g: shapely.transform(g, lambda a: np.column_stack(T.transform(a[:, 0], a[:, 1])) - K)
muat = lambda n: pickle.load(open(f'{src}/badar_{n}.pkl', 'rb'))
X0, X1, Y0, Y1, d = -8000, 8000, -8000, 8000, 10
n = (X1 - X0) // d
ax = X0 + d * (np.arange(n) + .5)
gx, gy = np.meshgrid(ax, ax)
dsm = dem(gx, gy)
# ------------------------------------------------------------------ topeng bangunan dan jalan
B = muat('building')
GB = lokal(shapely.from_wkb([r['geometry'] for r in B]))
SG = muat('segment')
GS = [(r.get('class'), lokal(shapely.from_wkb(r['geometry'])), [v for f in (r.get('road_flags') or []) for v in (f.get('values') or [])]) for r in SG]
LEBAR = dict(motorway=22, trunk=14, primary=13, secondary=11, tertiary=9, residential=7, unclassified=6.5, living_street=5.5, service=4.5, unknown=4.5, track=4.0)
q = lambda a: np.round((np.array(a)[:, :2] - (X0, Y0)) / (d / 2) * 16 - 8).astype(np.int32)
bina, jln = np.zeros((n * 2, n * 2), np.uint8), np.zeros((n * 2, n * 2), np.uint8)
for g in GB:
    for p in getattr(g, 'geoms', [g]):
        cv2.fillPoly(bina, [q(p.exterior.coords)], 255, cv2.LINE_AA, 4)
for k, g, _ in GS:
    cv2.polylines(jln, [q(g.coords)], False, 255, max(1, int(round(LEBAR.get(k, 5) / 5))), cv2.LINE_AA, 4)
kecil = lambda a: cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
bina, jln = kecil(bina), kecil(jln)
padat = G(bina, 4.0)
# ------------------------------------------------------------------ warna
s = np.load(f'{src}/s2_badar.npz')
rgb = np.stack([s[f'badar_B0{k}'] for k in (4, 3, 2)], -1).astype(np.float32)[::-1] / 10000
nir = s['badar_B08'].astype(np.float32)[::-1] / 10000
ndvi = (nir - rgb[..., 0]) / np.maximum(nir + rgb[..., 0], .01)
L = rgb.mean(-1)
print('pantulan', np.percentile(L, [1, 10, 50, 90, 99]).round(3), 'R/B', np.percentile(rgb[..., 0] / rgb[..., 2], [5, 50, 95]).round(2), 'NDVI', np.percentile(ndvi, [50, 95, 99.5]).round(2))
# topeng benda moden: bangunan, jalan, kebun hari ini, tapak pembinaan
mod = np.maximum(np.clip(G(bina, 1.8) * 14, 0, 1), np.clip(G(jln, 1.3) * 7, 0, 1))
mod = np.maximum(mod, np.clip((G(padat, 3) - .010) / .03, 0, 1))
mod = np.maximum(mod, np.clip((G(ndvi, 1.2) - .13) / .05, 0, 1))
mod = np.clip(nd.maximum_filter(mod, 3), 0, 1)
print('kawasan moden', round(float(mod.mean()), 3))


def isi(a, m, aras=9):
    """Isi kawasan bertopeng (m = 1) daripada kawasan semula jadi di sekelilingnya (tolak-tarik berperingkat)."""
    w = (1 - m)[..., None].astype(np.float32)
    P = [(a * w, w)]
    for _ in range(aras):
        x, y = P[-1]
        sz = ((x.shape[1] + 1) // 2, (x.shape[0] + 1) // 2)
        P.append((cv2.resize(x, sz, interpolation=cv2.INTER_AREA).reshape(sz[1], sz[0], -1), cv2.resize(y, sz, interpolation=cv2.INTER_AREA).reshape(sz[1], sz[0], 1)))
    r = P[-1][0] / np.maximum(P[-1][1], 1e-6)
    for x, y in P[-2::-1]:
        r = cv2.resize(r, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_LINEAR).reshape(x.shape)
        k = np.clip(y * 1.0, 0, 1)
        r = r * (1 - k) + np.where(y > 1e-6, x / np.maximum(y, 1e-6), 0) * k
    return r


mod = np.maximum(mod, np.clip(1 - (shapely.distance(shapely.LineString([(1060, -2560), (1230, -2800), (1420, -3130), (1570, -3440)]), shapely.points(gx, gy)) - 40) / 30, 0, 1)).astype(np.float32)      # denai kenderaan yang tiada dalam peta
lama = isi(rgb, mod)
pas0 = np.clip((G(lama.mean(-1), 2) - .185) / .02, 0, 1) * np.clip((lama[..., 0] / lama[..., 2] - 1.85) / .08, 0, 1)
# tekstur semula jadi: sisa frekuensi tinggi daripada dataran bersih (tiada bangunan, jalan atau kebun), disusun berjubin dengan tepi kabur
m = 72
cer = np.hypot(*np.gradient(G(dsm, 3), d))
calon = [(float(cer[y:y + m, x:x + m].mean()), y, x) for y in range(40, n - m - 40, 24) for x in range(40, n - m - 40, 24) if mod[y:y + m, x:x + m].max() < .04 and cer[y:y + m, x:x + m].mean() < .10 and .16 < L[y:y + m, x:x + m].mean() < .225]
calon = sorted(calon, key=lambda v: abs(v[0] - .05))[:24]
print('donor tekstur', len(calon))
res, wt = np.zeros_like(rgb), np.zeros((n, n, 1), np.float32)
jen = (np.hanning(m)[:, None] * np.hanning(m)[None] + 1e-3)[..., None].astype(np.float32)
for y in range(-m // 2, n, m // 2):
    for x in range(-m // 2, n, m // 2):
        a, b, e_, f_ = max(0, y), min(n, y + m), max(0, x), min(n, x + m)
        if a < b and e_ < f_ and mod[a:b, e_:f_].any():
            _, dy, dx = calon[int(rng.integers(len(calon)))]
            e = rgb[dy:dy + m, dx:dx + m]
            e = np.rot90(np.clip(e / np.maximum(G(e, (6, 6, 0)), .02) - 1, -.25, .25), int(rng.integers(4)))
            z = np.s_[a - y:b - y, e_ - x:f_ - x]
            res[a:b, e_:f_] += (e * jen)[z]; wt[a:b, e_:f_] += jen[z]
lama = lama * (1 + 1.5 * (mod * (1 - .92 * G(pas0, 2)))[..., None] * res / np.maximum(wt, 1e-3))
# tompok kelembapan dan alur wadi kering di dasar lembah zaman dahulu
def fbm(sz, sel, okt=5, r=.55, b=0):
    q_ = np.random.default_rng(b)
    o, a, tot = np.zeros((sz, sz), np.float32), 1.0, 0
    for k in range(okt):
        m_ = max(2, int(sz / sel * 2 ** k) + 2)
        o += a * cv2.resize(q_.normal(size=(m_, m_)).astype(np.float32), (sz, sz), interpolation=cv2.INTER_CUBIC); tot += a * a; a *= r
    return o / np.sqrt(tot)


v = fbm(n, 60, 5, .6, 1)
lama = lama * (1 + .055 * (mod * v)[..., None])
# ------------------------------------------------------------------ aras tanah
w = G(np.clip((padat - .012) / .10, 0, 1), 2.0)
buka = G(nd.grey_opening(G(dsm, 1.0), size=(13, 13)), 4.0)
kini = dsm * (1 - w) + np.minimum(buka, dsm + 1) * w
# zaman dahulu: tambakan jalan, bangunan dan kebun dilicinkan mengikut lembah asal
wl = G(np.clip(mod * 1.4, 0, 1), 1.5)
lic = isi(np.minimum(kini, G(kini, 3) + .5)[..., None].astype(np.float32), np.clip(nd.maximum_filter(np.clip(G(jln, 1) * 4, 0, 1) * 1.0, 3), 0, 1), 6)[..., 0]
lic = G(np.minimum(lic, G(kini, 6) + 2), 5)
rata = G(np.clip(1 - np.hypot(*np.gradient(G(kini, 4), d)) / .10, 0, 1), 3)      # hanya di dasar lembah yang landai
zl = kini * (1 - wl * rata) + lic * wl * rata
# ------------------------------------------------------------------ butiran pasir daripada bayang satelit (bentuk daripada teduhan)
az, el = np.radians(152.5), np.radians(44.9)                  # matahari ketika satelit lalu
sx, sy = np.sin(az), np.cos(az)
kr = rgb[..., 0] / np.maximum(rgb[..., 2], .01)
pasir = np.clip((G(lama.mean(-1), 1.5) - .172) / .030, 0, 1) * np.clip((G(lama[..., 0] / np.maximum(lama[..., 2], .01), 2) - 1.76) / .16, 0, 1)
kas = np.sqrt(G((L - G(L, 6)) ** 2, 6)) / G(L, 6)
pasir = G(pasir * np.clip((.19 - kas) / .08, 0, 1), 2)
r_ = np.clip(L / G(L, 7) - 1, -.30, .30) * pasir * (1 - np.clip(mod * 2, 0, 1))
F = np.fft.fft2(r_)
kx, ky = np.meshgrid(2 * np.pi * np.fft.fftfreq(n, d), 2 * np.pi * np.fft.fftfreq(n, d))
ks = kx * sx + ky * sy
eps = 2 * np.pi / 170
sfs = np.real(np.fft.ifft2(1j * np.tan(el) * F * ks / (ks ** 2 + eps ** 2)))
sfs = sfs - G(sfs, 9)
print('butiran pasir (m)', np.percentile(sfs[pasir > .5], [1, 25, 75, 99]).round(2), 'kawasan pasir', round(float((pasir > .5).mean()), 3))
kini, zl = kini + sfs, zl + sfs
# batuan gunung: kekasaran 20-60 m yang hilang dalam DEM 30 m, hanya di cerun berbatu
cr = np.hypot(*np.gradient(G(zl, 2), d))
bk = sum(a_ * cv2.resize(np.random.default_rng(i_).normal(size=(int(n * d / s_),) * 2).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC) for i_, (a_, s_) in enumerate(((1.0, 62), (.8, 34), (.55, 19))))
bk = (np.abs(bk) * -1.35 + .9) * np.clip((cr - .06) / .30, 0, 1) * (1 - np.clip(pasir * 1.2, 0, 1)) * 4.2
bk = bk * (1 - np.clip(G(np.maximum(bina, jln), 1.5) * 6, 0, 1))
kini, zl = kini + bk, zl + bk
np.savez(f'{out}/tanah.npz', kini=kini.astype(np.float32), lama=zl.astype(np.float32), ekst=np.array([X0, X1, Y0, Y1, d]), padat=padat.astype(np.float32), bina=bina, pasir=pasir.astype(np.float32), mod=mod.astype(np.float32))
# buang teduhan satelit pada pasir supaya tidak berganda dengan cahaya babak
ted = (1 + .85 * pasir * (G(L, 9) / np.maximum(G(L, .7), .02) - 1))[..., None]
np.savez(f'{out}/warna.npz', kini=(rgb * ted).astype(np.float32), lama=np.clip(lama * ted, .005, 1).astype(np.float32), ndvi=ndvi.astype(np.float32), ekst=np.array([X0, Y0, X1, Y1]))
# ------------------------------------------------------------------ kawasan jauh
f = np.arange(-40000, 40001, 100.0)
fx, fy = np.meshgrid(f, f)
np.savez(f'{out}/jauh.npz', z=dem(fx, fy, 1).astype(np.float32), f=f)
wb = s['badarj_B04_wb'] - np.array([*K, *K])
np.savez(f'{out}/warnajauh.npz', rgb=(np.stack([s[f'badarj_B0{k}'] for k in (4, 3, 2)], -1).astype(np.float32)[::-1] / 10000), ekst=wb)
# ------------------------------------------------------------------ tampalan Jabal Malaikat 2.5 m
u, vv = np.arange(-3500, -899, 2.5), np.arange(500, 3601, 2.5)
px, py = np.meshgrid(u, vv)
sam = lambda a, o=3: nd.map_coordinates(a, [(py - Y0) / d - .5, (px - X0) / d - .5], order=o, mode='nearest')
zm = sam(zl)
p_ = np.clip(sam(pasir, 1), 0, 1)
tj = zm - G(zm, 7)                                            # tajamkan puncak permatang pasir
zm = zm + p_ * 1.1 * tj
hd = np.hypot(*np.gradient(G(zm, 2), 2.5))
kasar = sum(a * cv2.resize(rng.normal(size=(int(3100 / s_), int(2600 / s_))).astype(np.float32), (len(u), len(vv)), interpolation=cv2.INTER_CUBIC) for a, s_ in ((1.5, 26), (1.0, 13), (.55, 6.5)))
zm = zm + (1 - p_) * np.clip(hd / .35, 0, 1) * kasar


@numba.njit(cache=False)
def kon(z, s, h, ulang=2):
    """Naikkan permukaan supaya tiada cerun lebih curam daripada s di sekeliling titik puncak yang ditinggikan (rabung pasir menjadi tajam)."""
    ny, nx = z.shape
    dd = np.array([[0, 1, 1.0], [1, 0, 1.0], [1, 1, 2 ** .5], [1, -1, 2 ** .5], [1, 2, 5 ** .5], [2, 1, 5 ** .5], [1, -2, 5 ** .5], [2, -1, 5 ** .5]])
    for _ in range(ulang):
        for ar in (1, -1):
            for jj in range(ny):
                j = jj if ar == 1 else ny - 1 - jj
                for ii in range(nx):
                    i = ii if ar == 1 else nx - 1 - ii
                    m = z[j, i]
                    for k in range(8):
                        a, b = j - ar * int(dd[k, 0]), i - ar * int(dd[k, 1])
                        if 0 <= a < ny and 0 <= b < nx:
                            v = z[a, b] - s * h * dd[k, 2]
                            if v > m:
                                m = v
                    z[j, i] = m
    return z


def rabung(zz, h, sg=9.0, naik=6.0, s=.40, had=.0045, top=1.0):
    """Kesan garis rabung (kelengkungan cembung paling kuat) dan tajamkan menjadi lipatan seperti gumuk pasir sebenar."""
    g = G(zz, sg / h)
    gy_, gx_ = np.gradient(g, h)
    gyy_, gyx = np.gradient(gy_, h)
    gxy, gxx_ = np.gradient(gx_, h)
    tr, dt_ = gxx_ + gyy_, np.sqrt(((gxx_ - gyy_) / 2) ** 2 + gxy ** 2)
    lam = tr / 2 - dt_                                        # kelengkungan utama paling negatif
    ang = .5 * np.arctan2(2 * gxy, gxx_ - gyy_) + np.pi / 2   # arah merentas rabung
    ex, ey = np.cos(ang), np.sin(ang)
    lin = np.abs(gx_ * ex + gy_ * ey) / np.maximum(-lam, 1e-4)  # jarak (m) ke garis rabung
    kuat = np.clip((-lam - had) / .010, 0, 1) * top
    a = np.where((lin < 1.0 * h) & (lam < -had), kuat, 0)
    a = np.minimum(nd.maximum_filter(a, 3), kuat)
    b = zz + 0
    b[a > .02] += naik * np.sqrt(a[a > .02])
    out_ = kon(b.copy(), s, h)
    return np.maximum(out_, zz), a


zm, ga = rabung(zm, 2.5, top=np.clip(p_ * 1.3, 0, 1))
zm = G(zm, .55)
print('rabung tajam', int((ga > .02).sum()), 'sel')
np.savez(f'{out}/malaikat.npz', z=zm.astype(np.float32), x=u, y=vv, pasir=p_.astype(np.float32))
print('tampalan', zm.shape, 'z', zm.min().round(1), zm.max().round(1), 'puncak', [float(a) for a in (px.ravel()[zm.argmax()], py.ravel()[zm.argmax()])], round(time.time() - t0), 's', flush=True)
# ------------------------------------------------------------------ medan 2 Hijrah: tampalan 2 m, bukit kecil al-'Arish, alur wadi kering
def bising(ny, nx, h, sel, b):
    g = np.random.default_rng(b)
    return cv2.resize(g.normal(size=(int(ny * h / sel) + 3, int(nx * h / sel) + 3)).astype(np.float32), (nx, ny), interpolation=cv2.INTER_CUBIC)


mu, mv = np.arange(-900, 1501, 2.0), np.arange(-2800, -899, 2.0)
mx, my = np.meshgrid(mu, mv)
zd = nd.map_coordinates(G(zl, 2.5), [(my - Y0) / d - .5, (mx - X0) / d - .5], order=3, mode='nearest')
ny_, nx_ = zd.shape
sal = np.array([(1500, -650), (1240, -980), (980, -1330), (905, -1700), (800, -2050), (640, -2420), (520, -2800)], float)      # wadi kering di timur medan (ikut imej satelit)
sl = shapely.LineString(np.column_stack([np.interp(np.linspace(0, 6, 60), range(7), sal[:, k]) for k in (0, 1)]))
dw = shapely.distance(sl, shapely.points(mx, my)) + 26 * bising(ny_, nx_, 2, 120, 3) + 9 * bising(ny_, nx_, 2, 34, 4)
zd = zd - 2.4 * np.clip(1 - np.maximum(dw - 26, 0) / 34, 0, 1) ** 1.5
rt = np.clip(1 - np.maximum(np.hypot((mx - 300) / 1.25, my + 1830) - 260) / 220, 0, 1) if False else np.clip(1 - np.maximum(np.hypot((mx - 300) / 1.25, my + 1830) - 260, 0) / 220, 0, 1)
zd = zd * (1 - .85 * rt) + (109.0 + .004 * (my + 1830) + .001 * (mx - 300)) * .85 * rt
zd += (.55 * bising(ny_, nx_, 2, 70, 5) * (1 - .6 * rt) + .24 * bising(ny_, nx_, 2, 21, 6) + .09 * bising(ny_, nx_, 2, 7, 7))
HUT = (502.0, -1473.0)
rh = np.hypot((mx - HUT[0]) / 1.35, my - HUT[1])
buk = np.exp(-(rh / 46) ** 2) * 7.5
zd = zd + buk
zt_ = float(nd.map_coordinates(zd, [[(HUT[1] - mv[0]) / 2], [(HUT[0] - mu[0]) / 2]], order=1)[0])
w_ = np.clip(1 - np.maximum(rh - 7, 0) / 7, 0, 1); w_ = w_ * w_ * (3 - 2 * w_)
zd = zd * (1 - w_) + zt_ * w_
print('medan', zd.shape, 'z', zd.min().round(1), zd.max().round(1), "aras al-'Arish", round(zt_, 2))
np.savez(f'{out}/medan.npz', z=zd.astype(np.float32), x=mu, y=mv, arish=np.array([*HUT, zt_]), wadi=np.array(sl.coords))
# ------------------------------------------------------------------ bangunan hari ini
aras = lambda x, y: nd.map_coordinates(kini, [(np.asarray(y) - Y0) / d - .5, (np.asarray(x) - X0) / d - .5], order=1, mode='nearest')
V, Lp, ST, MI, UV, WR, JN = [], [], [], [], [], [], []
nv = nl = 0


def tambah(v_, muka, mi, uv, wr, jn):
    global nv, nl
    V.append(v_)
    for f_, m_, u_ in zip(muka, mi, uv):
        a, k = f_.shape
        Lp.append((f_ + nv).ravel()); ST.append(nl + k * np.arange(a)); MI.append(np.full(a, m_)); UV.append(u_.reshape(-1, 2))
        WR.append(np.full(a, wr)); JN.append(np.full(a, jn)); nl += a * k
    nv += len(v_)


def kotak(x0, x1, y0, y1, z0, z1, a, cx, cy, m_, wr):
    co, si = np.cos(a), np.sin(a)
    p = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    p = np.column_stack([cx + p[:, 0] * co - p[:, 1] * si, cy + p[:, 0] * si + p[:, 1] * co])
    tambah(np.column_stack([np.vstack([p, p]), np.repeat([z0, z1], 4)]), [np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])], [m_], [np.zeros((5, 4, 2))], wr, 0)


ARISH = shapely.Point(502, -1473)
bil = 0
for g in GB:
    for p in getattr(g, 'geoms', [g]):
        cc = p.centroid
        if p.area < 14 or not (X0 + 60 < cc.x < X1 - 60 and Y0 + 60 < cc.y < Y1 - 60) or p.contains(ARISH):
            continue
        a = np.array(shapely.simplify(p, .35).exterior.coords)[:-1]
        if len(a) < 3:
            continue
        if np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]) < 0:
            a = a[::-1]
        A, qq = p.area, rng.random(5)
        kota = float(padat[int((cc.y - Y0) / d), int((cc.x - X0) / d)])
        nt = 1 if A < 45 or qq[0] < .22 else 2 if qq[0] < .80 or kota < .15 or A > 900 else 3
        h = 3.3 * nt + (.7 if nt > 1 else .3) if A > 30 else 2.9
        zz = aras(a[:, 0], a[:, 1])
        zt, zb, k = float(zz.mean()) + h, float(zz.min()) - 2.0, len(a)
        e = np.roll(a, -1, 0) - a
        ln = np.hypot(*e.T)
        u0 = np.concatenate([[0], np.cumsum(ln)])
        i, j, zg = np.arange(k), (np.arange(k) + 1) % k, float(zz.mean())
        uvw = np.stack([np.column_stack([u0[:-1], np.full(k, zb - zg)]), np.column_stack([u0[1:], np.full(k, zb - zg)]), np.column_stack([u0[1:], np.full(k, h)]), np.column_stack([u0[:-1], np.full(k, h)])], 1)
        dind = np.column_stack([i, j, j + k, i + k])
        bil += 1
        if A > 45 and k < 40:                                 # tembok tepi bumbung, tangki air dan rumah tangga
            nm = np.column_stack([e[:, 1], -e[:, 0]]) / np.maximum(ln, 1e-6)[:, None]
            mt = np.roll(nm, 1, 0) + nm
            mt /= np.maximum(np.sum(mt * mt, 1, keepdims=True) / 2, .35)
            dl = a - mt * .32
            v_ = np.vstack([np.column_stack([a, np.full(k, zb)]), np.column_stack([a, np.full(k, zt)]), np.column_stack([dl, np.full(k, zt)]), np.column_stack([dl, np.full(k, zt - 1.05)])])
            ats = np.column_stack([i + k, j + k, j + 2 * k, i + 2 * k]); dlm = np.column_stack([i + 2 * k, j + 2 * k, j + 3 * k, i + 3 * k])
            tambah(v_, [dind, ats, dlm, (i + 3 * k)[None]], [0, 1, 1, 1], [uvw, np.zeros((k, 4, 2)), np.zeros((k, 4, 2)), np.zeros((1, k, 2))], qq[2], 0)
            t = int(np.argmax(ln)); ar = np.arctan2(e[t, 1], e[t, 0])
            rp = p.buffer(-2.0)
            if not rp.is_empty and A > 70:
                bx = rp.bounds
                for t in range(min(4, 1 + int(A / 150))):
                    for _ in range(6):
                        x, y = rng.uniform(bx[0], bx[2]), rng.uniform(bx[1], bx[3])
                        if rp.contains(shapely.Point(x, y)):
                            z = zt - 1.05
                            kotak(*((-1.6, 1.6, -2.1, 2.1, z, z + 2.8) if t == 0 and nt > 1 else (-.65, .65, -.65, .65, z, z + 1.5)), ar, x, y, 1 if t == 0 and nt > 1 else 2, qq[2] if t == 0 else .9)
                            break
        else:
            tambah(np.vstack([np.column_stack([a, np.full(k, zb)]), np.column_stack([a, np.full(k, zt)])]), [dind, (i + k)[None]], [0, 1], [uvw, np.zeros((1, k, 2))], qq[2], 0)
np.savez(f'{out}/bandar.npz', v=np.vstack(V).astype(np.float32), l=np.concatenate(Lp).astype(np.int32), s=np.concatenate(ST).astype(np.int32), m=np.concatenate(MI).astype(np.int32),
         uv=np.vstack(UV).astype(np.float32), warna=np.concatenate(WR).astype(np.float32), jenis=np.concatenate(JN).astype(np.float32))
print('bangunan', bil, 'bucu', nv, round(time.time() - t0), 's', flush=True)
# ------------------------------------------------------------------ jalan
KEL = dict(motorway=3, trunk=3, primary=2, secondary=2, tertiary=1)
V, Lp, UV, KL, UT = [], [], [], [], []
nv = 0
for k, g, fl in GS:
    if k not in LEBAR or 'is_tunnel' in fl or g.length < 8:
        continue
    a = np.array(shapely.segmentize(g, 12.0).coords)
    if len(a) < 2 or a.min() < X0 + 40 or a.max() > X1 - 40:
        continue
    lb = LEBAR[k] / 2
    t = np.gradient(a, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
    nn = np.column_stack([-t[:, 1], t[:, 0]])
    ss = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a, axis=0).T))])
    kl = KEL.get(k, 0)
    kiri, kanan = a + nn * lb, a - nn * lb
    zz = [nd.gaussian_filter1d(np.maximum(aras(*b.T), aras(*a.T) - .4), 1.0, mode='nearest') + .45 + .10 * kl for b in (kiri, kanan)]
    if 'is_bridge' in fl:
        zb = np.interp(ss, [0, ss[-1]], aras(a[[0, -1], 0], a[[0, -1], 1])) + 1 + 4.5 * np.sin(np.pi * ss / ss[-1])
        zz = [np.maximum(zb, z) for z in zz]
    m_ = len(a)
    V.append(np.vstack([np.column_stack([kiri, zz[0]]), np.column_stack([kanan, zz[1]])]))
    i = np.arange(m_ - 1)
    Lp.append((np.column_stack([i + m_, i + 1 + m_, i + 1, i]) + nv).ravel())
    UV.append(np.stack([np.column_stack([np.full(m_ - 1, -lb), ss[:-1]]), np.column_stack([np.full(m_ - 1, -lb), ss[1:]]), np.column_stack([np.full(m_ - 1, lb), ss[1:]]), np.column_stack([np.full(m_ - 1, lb), ss[:-1]])], 1).reshape(-1, 2))
    KL.append(np.full(m_ - 1, kl)); nv += 2 * m_
    if kl:
        UT.append(np.column_stack([a, (zz[0] + zz[1]) / 2]))
np.savez(f'{out}/jalan.npz', v=np.vstack(V).astype(np.float32), l=np.concatenate(Lp).astype(np.int32), uv=np.vstack(UV).astype(np.float32), kelas=np.concatenate(KL).astype(np.float32))
np.savez(f'{out}/kereta.npz', p=np.vstack(UT).astype(np.float32), o=np.concatenate([[0], np.cumsum([len(a) for a in UT])]))
print('jalan', len(KL), round(time.time() - t0), 's', flush=True)
# ------------------------------------------------------------------ pokok hari ini (NDVI) dan kebun tamar
LU = muat('land_use')
GL = lokal(shapely.from_wkb([r['geometry'] for r in LU]))
kebun = [g for r, g in zip(LU, GL) if r.get('class') == 'orchard' and abs(g.centroid.x) < 8000]
kubur = next(g for r, g in zip(LU, GL) if r.get('class') == 'cemetery')
KP = []
for g in kebun[:1]:
    b = g.bounds
    for y in np.arange(b[1], b[3], 8.6):
        for x in np.arange(b[0], b[2], 8.6):
            a = (x + rng.normal(0, 1.3), y + rng.normal(0, 1.3))
            j, i = int((a[1] - Y0) / d), int((a[0] - X0) / d)
            if ndvi[j, i] > .20 and shapely.contains_xy(g, *a):
                KP.append((*a, rng.uniform(.75, 1.2)))
KP = np.array(KP)
j, i = np.where((ndvi > .20))
x, y = X0 + (i + rng.random(len(i))) * d, Y0 + (j + rng.random(len(j))) * d
ok = ~shapely.contains_xy(kebun[0].buffer(4), x, y) & (np.abs(x) < 7900) & (np.abs(y) < 7900)
x, y = x[ok], y[ok]
np.savez(f'{out}/pokok.npz', kurma=np.column_stack([KP[:, :2], aras(KP[:, 0], KP[:, 1]), KP[:, 2]]).astype(np.float32), p=np.column_stack([x, y, aras(x, y)]).astype(np.float32), s=(1.6 + 2.0 * rng.random(len(x))).astype(np.float32),
         kubur=np.array(kubur.exterior.coords), arish=np.array(next(g for g in GB if g.contains(ARISH)).exterior.coords))
print('kurma', len(KP), 'pokok lain', len(x), round(time.time() - t0), 's')
pv = lambda a, k: (np.clip(a / k, 0, 1) ** .5 * 255).astype(np.uint8)[::-1, :, ::-1]
cv2.imwrite(f'{out}/b_warna.jpg', np.hstack([pv(rgb * ted, .42)[500:1300, 400:1200], pv(np.clip(lama * ted, 0, 1), .42)[500:1300, 400:1200]]))
gyy, gxx = np.gradient(zl, d)
q_ = np.clip((.55 * -gxx + .35 * -gyy + .6) / np.sqrt(1 + gxx ** 2 + gyy ** 2) / .87, 0, 1)
cv2.imwrite(f'{out}/b_lama.jpg', (q_ * 255).astype(np.uint8)[::-1][400:1400, 300:1300])
gyy, gxx = np.gradient(zm, 2.5)
q_ = np.clip((.55 * -gxx + .35 * -gyy + .6) / np.sqrt(1 + gxx ** 2 + gyy ** 2) / .87, 0, 1)
cv2.imwrite(f'{out}/b_malaikat.jpg', (q_ * 255).astype(np.uint8)[::-1])
