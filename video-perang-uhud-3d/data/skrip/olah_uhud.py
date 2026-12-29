"""Uhud: rupa bumi dan warna satelit hari ini serta 3 Hijrah, dan tampalan halus medan, Bukit Pemanah dan muka selatan Uhud.
python -I olah_uhud.py <folder_mentah> <folder_keluar>
Sumber: Copernicus GLO-30, Sentinel-2 L2A 4 Okt 2026, Overture Maps 2026-12 (OpenStreetMap, Microsoft), garis bukit dan wadi daripada OpenStreetMap.
Koordinat: meter, asalan puncak Bukit Pemanah 39.61214 T 24.50228 U (UTM 37N), +X timur, +Y utara, z = 0 di aras medan (600 m dari aras laut). Baris 0 = selatan.
Zaman 3 Hijrah: bandar dipadam menjadi dataran tanah liat, padang lava dan kebun (susunan ilustrasi); gunung kekal seperti satelit; bentuk asal Bukit Pemanah ialah tafsiran."""
import heapq
import json
import os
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
K = np.array(T.transform(39.61214, 24.50228))
OSM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tempat.json'), encoding='utf-8'))
ARAS0 = 600.0
G = nd.gaussian_filter
c = np.load(f'{src}/cop.npz')
Z30, t30 = np.concatenate([c[f'z24_{lo}'] for lo in (38, 39, 40)], 1), c['t24_38']
lic = lambda a, b, v: (lambda k: k * k * (3 - 2 * k))(np.clip((v - a) / (b - a), 0, 1))


def dem(x, y, order=3):
    lo, la = I.transform(np.ravel(x) + K[0], np.ravel(y) + K[1])
    r, s = (la - t30[5]) / t30[4] - .5, (lo - t30[2]) / t30[0] - .5
    r0, r1, s0, s1 = int(max(0, r.min() - 8)), int(r.max() + 9), int(max(0, s.min() - 8)), int(s.max() + 9)
    return nd.map_coordinates(Z30[r0:r1, s0:s1].astype(np.float64), [r - r0, s - s0], order=order, mode='nearest').reshape(np.shape(x)) - ARAS0


def fbm(ny, nx, h, sel, okt=5, r=.55, b=0):
    """Hingar berlapis, sisihan piawai ~1; sel = saiz terbesar (m), h = saiz piksel (m)."""
    q = np.random.default_rng(b)
    o, a, tot = np.zeros((ny, nx), np.float32), 1.0, 0.0
    for k in range(okt):
        s = sel / 2 ** k
        if s < 1.6 * h:
            break
        o += a * cv2.resize(q.normal(size=(int(ny * h / s) + 4, int(nx * h / s) + 4)).astype(np.float32), (nx, ny), interpolation=cv2.INTER_CUBIC)
        tot += a * a; a *= r
    return o / np.sqrt(tot) * 1.35


lokal = lambda g: shapely.transform(g, lambda a: np.column_stack(T.transform(a[:, 0], a[:, 1])) - K)
muat = lambda n: pickle.load(open(f'{src}/madinah_{n}.pkl', 'rb'))
X0, X1, Y0, Y1, d = -8000, 8000, -8000, 8000, 10
n = (X1 - X0) // d
ax = X0 + d * (np.arange(n) + .5)
gx, gy = np.meshgrid(ax, ax)
dsm = dem(gx, gy)
# ------------------------------------------------------------------ topeng bangunan dan jalan
GB = lokal(shapely.from_wkb([r['geometry'] for r in muat('building')]))
LEBAR = dict(motorway=26, trunk=18, primary=14, secondary=11, tertiary=9, residential=7, unclassified=6.5, living_street=5.5, service=4.5, unknown=4.5, track=4.0)
q = lambda a: np.round((np.array(a)[:, :2] - (X0, Y0)) / (d / 2) * 16 - 8).astype(np.int32)
bina, jln = np.zeros((n * 2, n * 2), np.uint8), np.zeros((n * 2, n * 2), np.uint8)
for g in GB:
    for p in getattr(g, 'geoms', [g]):
        cv2.fillPoly(bina, [q(p.exterior.coords)], 255, cv2.LINE_AA, 4)
for r in muat('segment'):
    if r.get('class') in LEBAR:
        cv2.polylines(jln, [q(lokal(shapely.from_wkb(r['geometry'])).coords)], False, 255, max(1, int(round(LEBAR[r['class']] / 5))), cv2.LINE_AA, 4)
kecil = lambda a: cv2.resize(a, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
bina, jln = kecil(bina), kecil(jln)
padat = G(bina, 4.0)
# ------------------------------------------------------------------ warna satelit
s = np.load(f'{src}/s2_uhud.npz')
rgb = np.stack([s[f'uhud_B0{k}'] for k in (4, 3, 2)], -1).astype(np.float32)[::-1] / 10000
nir = s['uhud_B08'].astype(np.float32)[::-1] / 10000
ndvi = (nir - rgb[..., 0]) / np.maximum(nir + rgb[..., 0], .01)
L = rgb.mean(-1)
# ------------------------------------------------------------------ gunung: cerun tanah selepas bangunan dibuang
buka = G(nd.grey_opening(G(dsm, 1), size=(15, 15)), 5)
bl = np.clip(G(np.maximum(bina, jln * .5), 1.5) * 10, 0, 1)
bumi_ = dsm * (1 - bl) + np.minimum(dsm, G(nd.grey_opening(dsm, size=(9, 9)), 2) + .5) * bl
cer = np.hypot(*np.gradient(G(bumi_, 2), d))
gunung = lic(.085, .19, cer) * lic(6, 16, bumi_ - nd.minimum_filter(G(bumi_, 3), 61))
gunung = nd.binary_opening(gunung > .35, iterations=2) * 1.0
gunung = np.clip(G(nd.binary_fill_holes(nd.binary_closing(gunung > 0, iterations=3)) * 1.0, 1.3), 0, 1).astype(np.float32)
mod = np.maximum(np.clip(G(bina, 1.5) * 12, 0, 1), np.clip(G(jln, 1.2) * 6, 0, 1))
mod = np.maximum(mod, np.clip((G(padat, 2) - .012) / .03, 0, 1))
mod = np.maximum(mod, np.clip((G(ndvi, 1.2) - .14) / .05, 0, 1)).astype(np.float32)
alami = np.maximum(gunung, np.clip((.42 - G(mod, 14)) / .18, 0, 1)) * (1 - np.clip(G(mod, .8) * 1.6, 0, 1))      # masih semula jadi hari ini: gunung dan kipas aluvium di utara Uhud
print('gunung', round(float(gunung.mean()), 3), 'moden', round(float(mod.mean()), 3), 'semula jadi', round(float(alami.mean()), 3))


def isi(a, m, aras=9):
    """Isi kawasan bertopeng (m = 1) daripada sekelilingnya (tolak-tarik berperingkat)."""
    w = (1 - m)[..., None].astype(np.float32)
    P = [(a * w, w)]
    for _ in range(aras):
        x, y = P[-1]
        sz = ((x.shape[1] + 1) // 2, (x.shape[0] + 1) // 2)
        P.append((cv2.resize(x, sz, interpolation=cv2.INTER_AREA).reshape(sz[1], sz[0], -1), cv2.resize(y, sz, interpolation=cv2.INTER_AREA).reshape(sz[1], sz[0], 1)))
    r = P[-1][0] / np.maximum(P[-1][1], 1e-6)
    for x, y in P[-2::-1]:
        r = cv2.resize(r, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_LINEAR).reshape(x.shape)
        k = np.clip(y, 0, 1)
        r = r * (1 - k) + np.where(y > 1e-6, x / np.maximum(y, 1e-6), 0) * k
    return r


# kesan cerun yang tertinggal dalam pembetulan topografi L2A diratakan supaya tidak berganda dengan cahaya babak
az, el = np.radians(148.0), np.radians(56.0)
gyy, gxx = np.gradient(G(dsm, 1.2), d)
ted = np.clip((-gxx * np.sin(az) * np.cos(el) - gyy * np.cos(az) * np.cos(el) + np.sin(el)) / np.sqrt(1 + gxx ** 2 + gyy ** 2), .05, 1)
bersih = (gunung > .8) & (mod < .05)
k = np.polyfit(ted[bersih], L[bersih], 1)
print('teduhan satelit: L =', k.round(3), 'sampel', int(bersih.sum()))
nis = np.clip((k[0] * ted + k[1]) / (k[0] * np.sin(el) + k[1]), .45, 1.35)
rgbd = rgb / (1 + (nis - 1) * .75 * gunung)[..., None]
# ------------------------------------------------------------------ hakisan: isi lekuk, arah alir dan luas tadahan
@numba.njit(cache=False)
def limpah(z):
    """Banjir keutamaan supaya setiap sel mengalir keluar; pulangkan permukaan, urutan sel dan sel tujuan."""
    ny, nx = z.shape
    f, siap, ke = z.copy(), np.zeros((ny, nx), np.bool_), np.full(ny * nx, -1, np.int64)
    h = [(0.0, 0)]
    h.pop()
    for j in range(ny):
        for i in range(nx):
            if j in (0, ny - 1) or i in (0, nx - 1):
                heapq.heappush(h, (z[j, i], j * nx + i)); siap[j, i] = True
    urut, m = np.empty(ny * nx, np.int64), 0
    while h:
        v, a = heapq.heappop(h)
        urut[m] = a; m += 1
        j, i = a // nx, a % nx
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                y, x = j + dj, i + di
                if 0 <= y < ny and 0 <= x < nx and not siap[y, x]:
                    siap[y, x] = True
                    f[y, x] = max(z[y, x], v + 1e-3)
                    ke[y * nx + x] = a
                    heapq.heappush(h, (f[y, x], y * nx + x))
    return f, urut, ke


@numba.njit(cache=False)
def kumpul(urut, ke):
    a = np.ones(len(ke), np.float64)
    for k in range(len(urut) - 1, -1, -1):
        if ke[urut[k]] >= 0:
            a[ke[urut[k]]] += a[urut[k]]
    return a


def tadah(z, h):
    """log10 luas tadahan (m2) setiap sel."""
    _, ur, ke = limpah(z.astype(np.float64))
    return np.log10(kumpul(ur, ke).reshape(z.shape) * h * h)


# ------------------------------------------------------------------ aras tanah
wadi = shapely.LineString(OSM['wadi'])
pt = shapely.points(gx, gy)
dw = shapely.distance(wadi, pt) + 9 * fbm(n, n, d, 260, 4, .55, 11)
w = G(np.clip((padat - .012) / .10, 0, 1), 2.0)
kini = dsm * (1 - w) + np.minimum(buka, dsm + 1) * w
sg = G(1 - np.maximum(gunung, alami), 3) * (1 - gunung)
zl = dsm * (1 - sg) + G(buka, 6) * sg
zl = zl - 3.0 * lic(46, 15, dw) * (1 - gunung)
print('medan: aras hari ini', kini[(np.hypot(gx + 200, gy - 150) < 200)].mean().round(2), 'lama', zl[(np.hypot(gx + 200, gy - 150) < 200)].mean().round(2))
# ------------------------------------------------------------------ warna 3 Hijrah
v1, v2, v3 = fbm(n, n, d, 1300, 6, .56, 1), fbm(n, n, d, 150, 4, .56, 2), fbm(n, n, d, 420, 5, .6, 3)
al = tadah(zl + .22 * fbm(n, n, d, 120, 4, .7, 5), d)          # alur air di dataran: pola bercabang yang menuju wadi
alur = G(np.clip((al - 4.0) / 1.7, 0, 1) ** 1.3, .7)
harrah = lic(.25, .75, np.clip((np.abs(gx + 80) - 3300 - 600 * v1) / 900, 0, 1) * np.clip((-1900 - gy - 500 * v1) / 900, 0, 1))
tanah = np.array([.262, .193, .134]) * (1 + .045 * v1 + .045 * v3)[..., None]
lava = np.array([.122, .101, .084]) * (1 + .10 * v1 + .14 * v2)[..., None]
dat = tanah * (1 - harrah[..., None]) + lava * harrah[..., None]
# tekstur sebenar: sisa frekuensi tinggi daripada dataran semula jadi di utara Uhud, diputar dan dicermin rawak supaya tiada corak berulang
m = 60
calon = []
for y in range(20, n - m - 20, 10):
    for x in range(20, n - m - 20, 10):
        if mod[y:y + m, x:x + m].mean() < .05 and gunung[y:y + m, x:x + m].mean() < .04:
            e = rgb[y:y + m, x:x + m]
            e = np.clip(e / np.maximum(G(e, (6, 6, 0)), .02) - 1, -.16, .16)
            calon.append((float(np.abs(e).max((0, 1)).mean() + 6 * e.std()), e))
calon = [e for _, e in sorted(calon, key=lambda a: a[0])[:max(24, int(len(calon) * .6))]]
rng = np.random.default_rng(3)
res, wt = np.zeros((n, n, 3), np.float32), np.zeros((n, n, 1), np.float32)
jen = (np.hanning(m)[:, None] * np.hanning(m)[None] + 1e-3)[..., None].astype(np.float32)
for y in range(-m // 2, n, m // 3):
    for x in range(-m // 2, n, m // 3):
        a, b, e_, f_ = max(0, y), min(n, y + m), max(0, x), min(n, x + m)
        if a < b and e_ < f_:
            e = np.rot90(calon[int(rng.integers(len(calon)))], int(rng.integers(4)))
            e = e[:, ::-1] if rng.random() < .5 else e
            z = np.s_[a - y:b - y, e_ - x:f_ - x]
            res[a:b, e_:f_] += (e * jen)[z]; wt[a:b, e_:f_] += jen[z] ** 2
res = res / np.sqrt(np.maximum(wt, 1e-4))                     # purata wajaran yang mengekalkan kontras asal
print('donor tekstur dataran', len(calon), 'sp', res.std().round(4))
dat = dat * (1 + 1.15 * res) * (1 + .13 * alur - .035)[..., None]
dasar = lic(44, 20, dw)
dat = dat * (1 + .16 * dasar * (1 - .5 * harrah))[..., None] * (1 - np.array([0, .015, .04]) * dasar[..., None])      # dasar wadi berpasir
tebing = lic(26, 40, dw) * lic(92, 50, dw)
dat = dat * (1 - .17 * tebing * np.clip(.6 + .5 * v2, 0, 1.4))[..., None]                                             # semak dan tanah lembap di tebing
tani = np.clip((fbm(n, n, d, 520, 3, .5, 21) - .10) / .35, 0, 1) * np.clip((430 - np.abs(dw - 330)) / 160, 0, 1) * (1 - gunung)
tani *= 1 - lic(1150, 760, np.hypot(gx + 190, (gy - 60) * 1.25))      # tiada kebun di medan
petak_ = .75 + .25 * np.sign(np.sin(gx / 19 + 2 * v3) * np.sin(gy / 27 + 2 * v1))
dat = dat * (1 - .55 * tani[..., None]) + np.array([.085, .088, .040]) * (.55 * tani * petak_)[..., None]
bt = isi(rgbd, np.clip(1 - alami, 0, 1).astype(np.float32))
jr = nd.distance_transform_edt(alami < .5) * d                 # jauh dari kawasan yang masih semula jadi
dekat = np.maximum(alami, .85 * np.exp(-jr / 170.0) * (1 - .3 * dasar))[..., None]
lama = bt * dekat + dat * (1 - dekat)
lama = lama * (1 + .9 * (dekat * (1 - alami[..., None])) * res)
bk = sum(a_ * cv2.resize(np.random.default_rng(i_).normal(size=(int(n * d / s_),) * 2).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC) for i_, (a_, s_) in enumerate(((1.0, 62), (.8, 34), (.55, 19))))
cr = np.hypot(*np.gradient(G(dsm, 2), d))
bk = (np.abs(bk) * -1.35 + .9) * np.clip((cr - .06) / .30, 0, 1) * gunung * 4.4 * (1 - np.clip(G(np.maximum(bina, jln), 1.5) * 6, 0, 1))
kini, zl = kini + bk, zl + bk

# ------------------------------------------------------------------ tampalan halus (2 m di medan, 4 m di gunung): alur air, batuan dan Bukit Pemanah
h4 = 4.0
u4, v4 = np.arange(-1800, 2401, h4), np.arange(-1000, 3401, h4)
PX, PY = np.meshgrid(u4, v4)
sam = lambda a, o=3, x=PX, y=PY: nd.map_coordinates(a, [(y - Y0) / d - .5, (x - X0) / d - .5], order=o, mode='nearest')
ny, nx = PX.shape
g4 = np.clip(sam(gunung, 1), 0, 1)
m4 = np.clip(sam(mod, 1), 0, 1)
raw = sam(zl + 3.0 * lic(46, 15, dw) * (1 - gunung))
cr0 = np.clip((np.hypot(*np.gradient(G(raw, 3), h4)) - .06) / .34, 0, 1)
Lg = G(L, .6) - G(L, 5)
Lg = np.tanh(Lg / (1.3 * np.sqrt(G(Lg ** 2, 12)) + 1e-4))      # singkapan batu dan alur yang memang kelihatan dalam satelit dijadikan timbul
z4 = raw + g4 * (cr0 * (1.5 * fbm(ny, nx, h4, 80, 3, .6, 31) + 2.6 * sam(Lg)) + .5 * fbm(ny, nx, h4, 40, 3, .6, 32))
ukir = np.zeros_like(z4)
for ulang in range(2):                                        # dua pusingan hakisan: alur besar kemudian alur halus
    al = np.clip((tadah(z4 + .30 * fbm(ny, nx, h4, 14, 2, .6, 40 + ulang), h4) - 2.45) / 2.6, 0, 1)
    al = G(nd.maximum_filter(al * (al > .30), 3), .8) * .55 + G(al, .7) * .45
    gl = (6.5, 3.8)[ulang] * al ** 1.15 * np.clip(cr0 * 1.3, 0, 1) * g4
    z4, ukir = z4 - gl, ukir + gl
z4 = z4 + .93 * g4 * (limpah(z4.astype(np.float64))[0] - z4)      # lekuk tertutup (hingar DEM) diisi: di lereng sebenar air sentiasa ada jalan keluar
cr4 = cr0 * g4
z4 = z4 + cr4 * (.55 * fbm(ny, nx, h4, 22, 2, .7, 51) + .5 * np.minimum(0, 1 - 1.6 * np.abs(fbm(ny, nx, h4, 34, 2, .7, 52))))
relief = z4 - G(z4, 5)
print('gunung 4 m: ukiran (m) p50/p95/maks', np.percentile(ukir[g4 > .9], [50, 95]).round(2), ukir.max().round(1), round(time.time() - t0), 's', flush=True)


def tekstur(a, kk):
    """Warna 4 m: satelit + rabung cerah dan alur gelap mengikut ukiran, supaya butiran warna sepadan dengan bentuk."""
    e = np.stack([sam(a[..., k_], 3) for k_ in range(3)], -1)
    r = np.tanh(relief / 2.0) * .20 + .05 * fbm(ny, nx, h4, 30, 3, .7, 61)
    return np.clip(e * (1 + r * g4 + kk * (1 - g4))[..., None], .008, 1)


# ---- Bukit Pemanah
BK = shapely.Polygon(OSM['bukit'])
xs = np.concatenate([np.arange(-1500, -760, h4), np.arange(-760, 560, 2.0), np.arange(560, 1701, h4)])
ys = np.concatenate([np.arange(-760, -420, h4), np.arange(-420, 560, 2.0), np.arange(560, 3001, h4)])
HX, HY = np.meshgrid(xs, ys)


def bukit(x, y, zaman):
    """Tinggi bukit di atas dataran. 3 Hijrah: lebih tinggi, lebar dan bersudut; hari ini: haus dan bulat."""
    lamaq = zaman == 'lama'
    P = BK.buffer(15 if lamaq else 4)
    p = shapely.points(x, y)
    jr = np.where(shapely.contains(P, p), 1, -1) * shapely.distance(P.exterior, p)
    a = np.clip((x + 760) / 2, 0, None), np.clip((y + 420) / 2, 0, None)
    f1, f2, f3, f4 = (nd.map_coordinates(fbm(560, 700, 2.0, s_, o_, .6, b_), [a[1].ravel(), a[0].ravel()], order=1, mode='nearest').reshape(np.shape(x)) for s_, o_, b_ in ((46, 2, 71), (17, 2, 72), (8, 1, 73), (90, 1, 74)))
    jr = jr + (5.5 * f1 + 2.4 * f2) * (1 if lamaq else .5) * lic(-9, 7, jr)
    H, lb = (19.0, 19.0) if lamaq else (11.0, 17.0)
    t = 1 - np.exp(-(np.maximum(jr, 0) / lb) ** 1.35)
    z = H * t * (1 + .10 * f4)
    if lamaq:
        s_ = 2.6                                              # lapisan batu: teres kecil yang tidak sekata
        g = (z + .8 * f2 * np.clip(jr / 6, 0, 1)) / s_        # hingar hanya di atas bukit, jika tidak teres melimpah ke medan
        z = z * .45 + .55 * s_ * (np.floor(g) + lic(.30, .95, g - np.floor(g)))
    w_ = np.clip(jr / 6, 0, 1)
    return np.maximum(z, 0) + w_ * ((1.0 - 1.3 * np.abs(f2)) * (1.3 if lamaq else .5) + (.45 if lamaq else .18) * f3), np.clip(jr / 9 + .35, 0, 1)


def ambil(a, x, y, o=3):
    return nd.map_coordinates(a, [(y - v4[0]) / h4, (x - u4[0]) / h4], order=o, mode='nearest')


rata4 = sam(zl) + .16 * fbm(ny, nx, h4, 60, 4, .7, 91)
alur4 = np.clip((tadah(rata4, h4) - 3.35) / 1.9, 0, 1)
alur4 = G(np.maximum(alur4 * (alur4 > .22), .4 * alur4), .8) * (1 - g4)
alP = lambda x, y: ambil(alur4, x, y, 1)


def permukaan(x, y, zaman):
    """Ketinggian penuh (dataran + wadi + gunung berukir + bukit) pada titik x, y."""
    gm = np.clip(ambil(g4, x, y, 1), 0, 1)
    ny_, nx_ = x.shape
    if zaman == 'lama':
        dsr = nd.map_coordinates(G(zl, 2.0), [(y - Y0) / d - .5, (x - X0) / d - .5], order=3, mode='nearest')
        D = shapely.distance(wadi, shapely.points(x, y)) + 8 * ambil(fbm(ny, nx, h4, 120, 3, .55, 81), x, y, 1)
        dsr = dsr - .9 * lic(33, 19, D) - .16 * alP(x, y)      # tebing wadi dan alur air halus
        hl = .30 * ambil(fbm(ny, nx, h4, 110, 3, .5, 83), x, y, 1) + .03 * ambil(fbm(ny, nx, h4, 16, 2, .6, 84), x, y, 1)
    else:
        dsr = nd.map_coordinates(G(kini, 1.6), [(y - Y0) / d - .5, (x - X0) / d - .5], order=3, mode='nearest')
        rt = lic(330, 250, np.hypot(x + 60, (y - 110) * 1.05)) * lic(12, 40, shapely.distance(wadi, shapely.points(x, y)))      # dataran pelawat yang rata
        dsr = dsr * (1 - rt) + nd.map_coordinates(G(np.minimum(kini, buka + .6), 7), [(y - Y0) / d - .5, (x - X0) / d - .5], order=1, mode='nearest') * rt
        hl = 0
    z = dsr * (1 - gm) + ambil(z4, x, y) * gm + hl * (1 - gm)
    dk = (np.abs(x - 10) < 230) & (np.abs(y + 15) < 230)
    b_ = np.zeros_like(z), np.zeros_like(z)
    hb, wb_ = bukit(x[dk], y[dk], zaman)
    asas = nd.map_coordinates(G(buka, 9), [(y[dk] - Y0) / d - .5, (x[dk] - X0) / d - .5], order=1, mode='nearest')
    t_ = lic(105, 60, shapely.distance(BK, shapely.points(x[dk], y[dk])))
    z[dk] = z[dk] * (1 - .85 * t_) + asas * .85 * t_ + hb      # tapak bukit rata (timbunan DSM diganti model)
    b_[0][dk] = wb_ * (hb > .15)
    return z, b_[0]


Z = {}
for zm in ('lama', 'kini'):
    Z[zm], Z['b' + zm] = permukaan(HX, HY, zm)
    print('tampalan', zm, Z[zm].shape, 'julat', Z[zm].min().round(1), Z[zm].max().round(1), 'puncak bukit', Z[zm][(np.abs(HX - 10) < 80) & (np.abs(HY + 15) < 90)].max().round(1), round(time.time() - t0), 's', flush=True)
np.savez(f'{out}/tampal.npz', x=xs, y=ys, lama=Z['lama'].astype(np.float32), kini=Z['kini'].astype(np.float32), gunung=ambil(g4, HX, HY, 1).astype(np.float32), bukit_lama=Z['blama'].astype(np.float32), bukit_kini=Z['bkini'].astype(np.float32))
# ---- Bukit Pemanah 0.35 m: blok batu retak yang condong mengikut lapisan


def blok(x, y, saiz, amp, b, nisbah=1.7, arah=-50.0):
    """Permukaan batu pecah (Worley): setiap blok mempunyai tinggi dan condong sendiri, dengan retakan di antaranya."""
    from scipy.spatial import cKDTree
    q_ = np.random.default_rng(b)
    c_, s_ = np.cos(np.radians(arah)), np.sin(np.radians(arah))
    U = np.column_stack([(x * c_ + y * s_).ravel() / nisbah, (-x * s_ + y * c_).ravel()]) / saiz
    lo_, hi_ = U.min(0) - 2, U.max(0) + 2
    A, B = np.meshgrid(np.arange(lo_[0], hi_[0]), np.arange(lo_[1], hi_[1]))
    C = np.column_stack([A.ravel(), B.ravel()]) + q_.uniform(-.42, .42, (A.size, 2))
    d_, i = cKDTree(C).query(U, k=2)
    i0 = i[:, 0]
    h_ = q_.uniform(-.5, .5, len(C)); t_ = q_.normal(0, .55, (len(C), 2))
    z = h_[i0] + ((U - C[i0]) * t_[i0]).sum(1) - .55 * np.exp(-(d_[:, 1] - d_[:, 0]) / .07)
    return (amp * z).reshape(x.shape)


bx_, by_ = np.arange(-75, 100.1, .35), np.arange(-122, 84.1, .35)
BX, BY = np.meshgrid(bx_, by_)
from scipy.interpolate import RegularGridInterpolator  # noqa: E402
jrb = np.where(shapely.contains_xy(BK, BX, BY), 1, -1) * shapely.distance(BK.exterior, shapely.points(BX, BY))
BH = {}
for zm, kk, lb_ in (('lama', 1.0, 15), ('kini', .42, 4)):
    e = RegularGridInterpolator((ys, xs), Z[zm])(np.stack([BY, BX], -1))
    m = lic(-lb_ - 5, -lb_ + 9, jrb + 4 * np.sin(BX * .19) * np.sin(BY * .23))
    e = e + m * kk * (blok(BX, BY, 8.5, 1.9, 1) + blok(BX, BY, 3.4, 1.15, 2) + blok(BX, BY, 1.6, .62, 3) + blok(BX, BY, .85, .26, 4))
    BH[zm] = G(e, .62)
np.savez(f'{out}/bukit.npz', x=bx_, y=by_, lama=BH['lama'].astype(np.float32), kini=BH['kini'].astype(np.float32))
print('bukit 0.35 m', BH['lama'].shape, 'puncak', BH['lama'].max().round(1), BH['kini'].max().round(1), round(time.time() - t0), 's', flush=True)
mu, mv = np.arange(-1100, 701, 2.0), np.arange(-700, 1301, 2.0)      # grid sekata untuk penanda (gabung.py)
zd, _ = permukaan(*np.meshgrid(mu, mv), 'lama')
np.savez(f'{out}/medan.npz', z=zd.astype(np.float32), x=mu, y=mv)
# ---- tampal bukit ke dalam grid 10 m supaya bayang jauh sepadan, kemudian simpan
bL, wL = bukit(gx, gy, 'lama')
dk = np.hypot(gx - 10, gy + 15) < 130
warnaB = np.array([.235, .165, .112])
wl_ = np.where(dk, wL * (bL > .5), 0)[..., None]
lama = lama * (1 - .8 * wl_) + warnaB * (1 + .16 * v2)[..., None] * .8 * wl_
np.savez(f'{out}/tanah.npz', kini=kini.astype(np.float32), lama=zl.astype(np.float32), ekst=np.array([X0, X1, Y0, Y1, d]), padat=padat.astype(np.float32), bina=bina, pasir=np.zeros((n, n), np.float32), mod=mod.astype(np.float32), gunung=gunung, tani=tani.astype(np.float32), harrah=harrah.astype(np.float32))
def warna_bukit(e, zaman):
    """Warna batu Bukit Pemanah pada 4 m: coklat kemerahan dengan rabung cerah."""
    dk_ = (np.abs(PX - 10) < 130) & (np.abs(PY + 15) < 130)
    z_, w_ = bukit(PX[dk_], PY[dk_], zaman)
    w_ = w_ * np.clip(z_ / 1.2, 0, 1)
    zz = np.zeros_like(PX); zz[dk_] = z_
    r_ = np.tanh((zz - G(zz, 2.5)) / 1.2)[dk_]
    c_ = np.array([.262, .178, .118]) * (1 + .22 * r_ + .10 * fbm(ny, nx, h4, 26, 3, .7, 63)[dk_])[:, None]
    e[dk_] = e[dk_] * (1 - .85 * w_[:, None]) + c_ * .85 * w_[:, None]
    return e


np.savez(f'{out}/warna.npz', kini=np.clip(rgb * (1 - gunung[..., None]) + rgbd * gunung[..., None], .005, 1).astype(np.float32), lama=np.clip(lama, .005, 1).astype(np.float32), ndvi=ndvi.astype(np.float32), ekst=np.array([X0, Y0, X1, Y1]),
         lamaP=warna_bukit(tekstur(lama, .10 * alur4 + .035 * fbm(ny, nx, h4, 26, 3, .7, 62)), 'lama').astype(np.float32), kiniP=warna_bukit(tekstur(rgb * (1 - gunung[..., None]) + rgbd * gunung[..., None], 0.0), 'kini').astype(np.float32), ekstP=np.array([u4[0] - 2, v4[0] - 2, u4[-1] + 2, v4[-1] + 2]))
f = np.arange(-36000, 36001, 100.0)
fx, fy = np.meshgrid(f, f)
np.savez(f'{out}/jauh.npz', z=dem(fx, fy, 1).astype(np.float32), f=f)
sl = np.load(f'{src}/s2_laluan.npz')
u = np.arange(-40000, 40000, 100.0) + 50
ux, uy = np.meshgrid(u + K[0], u + K[1])
wj, ad = np.zeros((len(u), len(u), 3), np.float32), np.zeros((len(u), len(u)), bool)
for nm in sorted({k_.split('|')[0] for k_ in sl.files}):
    t_ = sl[f'{nm}|t']
    c_, r_ = (ux - t_[0]) / 100 - .5, (t_[1] - uy) / 100 - .5
    if c_.max() < 0 or r_.max() < 0 or c_.min() > 1097 or r_.min() > 1097:
        continue
    a_ = np.stack([sl[f'{nm}|B0{k_}'] for k_ in (4, 3, 2)], -1).astype(np.float32) / 10000
    ok = (c_ >= 0) & (c_ <= 1097) & (r_ >= 0) & (r_ <= 1097) & ~ad
    e = np.stack([nd.map_coordinates(a_[..., k_], [r_[ok], c_[ok]], order=1) for k_ in range(3)], -1)
    sah = e.min(-1) > 0
    q_ = np.zeros_like(ad); q_[ok] = sah
    wj[q_] = e[sah]; ad |= q_
print('warna jauh', round(float(ad.mean()), 3))
np.savez(f'{out}/warnajauh.npz', rgb=np.clip(wj, .005, 1), ekst=np.array([-40000, -40000, 40000, 40000]))
print('simpan', round(time.time() - t0), 's', flush=True)
# ------------------------------------------------------------------ gambar semakan
pv = lambda a, k_: (np.clip(a / k_, 0, 1) ** .5 * 255).astype(np.uint8)[::-1, :, ::-1]
gyy, gxx = np.gradient(Z['lama'], ys, xs)
q_ = np.clip((.50 * gxx * -1 + .30 * gyy + .62) / np.sqrt(1 + gxx ** 2 + gyy ** 2) / .9, 0, 1)
lt = cv2.remap(tekstur(lama, .10 * alur4).astype(np.float32), ((HX - u4[0]) / h4).astype(np.float32), ((HY - v4[0]) / h4).astype(np.float32), cv2.INTER_LINEAR)
im = pv(lt * (.35 + .85 * q_[..., None]), .36)
cv2.imwrite(f'{out}/c_tampal.jpg', im)
cv2.imwrite(f'{out}/c_warna.jpg', np.hstack([pv(rgb, .36)[300:1300, 300:1300], pv(lama, .36)[300:1300, 300:1300]]))
cv2.imwrite(f'{out}/c_jauh.jpg', pv(wj, .36))
cv2.imwrite(f'{out}/c_topeng.jpg', (np.stack([gunung, alami, np.clip(alur, 0, 1)], -1) * 255).astype(np.uint8)[::-1][300:1300, 300:1300])
print('siap', round(time.time() - t0), 's')
