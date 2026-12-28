"""Madinah 2 Hijrah: gunung sebenar (Uhud dan sekitarnya) dengan warna satelit; bandar moden dipadam menjadi dataran, kebun tamar dan perkampungan bata lumpur (susunan ilustrasi).
python -I olah_madinah.py <folder_mentah> <folder_keluar>. Asalan: Masjid Nabawi 24.4672 U 39.6112 T, z = 0 di aras masjid."""
import sys
import cv2
import numpy as np
from pyproj import Transformer
from scipy import ndimage as nd

src, out = sys.argv[1:3]
T, I = Transformer.from_crs(4326, 32637, always_xy=True), Transformer.from_crs(32637, 4326, always_xy=True)
K = np.array(T.transform(39.6112, 24.4672))
G = nd.gaussian_filter
rng = np.random.default_rng(622)
s, c = np.load(f'{src}/s2_lain.npz'), np.load(f'{src}/cop.npz')
wb = s['mad_wb'] - np.array([*K, *K])
rgb = np.stack([s[f'mad_B0{k}'] for k in (4, 3, 2)], -1).astype(np.float32)[::-1] / 10000
nir = s['mad_B08'].astype(np.float32)[::-1] / 10000
n = rgb.shape[0]
d = 10.0
print('ekst', wb.round(), rgb.shape)
ax, ay = wb[0] + d * (np.arange(n) + .5), wb[1] + d * (np.arange(n) + .5)
X, Y = np.meshgrid(ax, ay)
N = 3600
Z30 = np.zeros((N, 2 * N), np.float32)
for j, lo in enumerate((38, 39)):
    Z30[:, j * N:(j + 1) * N] = c[f'z24_{lo}']
t = c['t24_38']


def dem(x, y, o=3):
    lo, la = I.transform(np.ravel(x) + K[0], np.ravel(y) + K[1])
    return nd.map_coordinates(Z30, [(la - t[5]) / t[4] - .5, (lo - t[2]) / t[0] - .5], order=o, mode='nearest').reshape(np.shape(x))


z = dem(X, Y)
z0 = float(np.percentile(z[np.hypot(X, Y) < 600], 20))
z -= z0
buka = G(nd.grey_opening(G(z, 1), size=(17, 17)), 6)
cer = np.hypot(*np.gradient(G(z, 5), d))
gunung = np.clip((G(nd.maximum_filter(np.clip((np.hypot(*np.gradient(G(buka, 4), d)) - .07) / .10, 0, 1), 9), 4) - .15) / .55, 0, 1)
gunung = np.maximum(gunung, np.clip((buka - G(buka, 60) - 25) / 30, 0, 1))
zl = z * gunung + G(buka, 5) * (1 - gunung)
r = np.hypot(X, Y - 60)
k = np.clip((r - 350) / 1500, 0, 1); k = k * k * (3 - 2 * k)      # rata di sekitar masjid
zl = zl * k
ndvi = (nir - rgb[..., 0]) / np.maximum(nir + rgb[..., 0], .01)
L = rgb.mean(-1)
gel = G(L, 3)
warna = rgb * gunung[..., None]
# dataran: tanah liat berpasir, lebih gelap di padang lava (harrah) timur dan barat
def fbm(sel, b, okt=6, q=.56):
    g = np.random.default_rng(b)
    o, a, tt = np.zeros((n, n), np.float32), 1.0, 0
    for i in range(okt):
        m = max(3, int(n * d / sel * 2 ** i) + 2)
        o += a * cv2.resize(g.normal(size=(min(m, n), min(m, n))).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC); tt += a * a; a *= q
    return o / np.sqrt(tt)


v1, v2 = fbm(900, 1), fbm(140, 2)
harrah = np.clip((np.abs(X) - 2300 - 500 * v1) / 900, 0, 1) * np.clip((3600 - Y - 400 * v1) / 900, 0, 1)
tanah = np.array([.262, .196, .138]) * (1 + .10 * v1 + .07 * v2)[..., None]
lava = np.array([.112, .094, .080]) * (1 + .12 * v1 + .16 * v2)[..., None]
dat = tanah * (1 - harrah[..., None]) + lava * harrah[..., None]
warna = (rgb * np.array([1.0, 1.0, 1.0])) * gunung[..., None] + dat * (1 - gunung[..., None])
np.savez_compressed(f'{out}/madinah.npz', z=zl.astype(np.float32), rgb=np.clip(warna, 0, 1).astype(np.float16), ax=ax.astype(np.float32), ay=ay.astype(np.float32), gunung=gunung.astype(np.float16), harrah=harrah.astype(np.float16), ekst=wb)
f = np.arange(-34000, 34001, 200.0)
fx, fy = np.meshgrid(f, f)
np.savez_compressed(f'{out}/madinah_jauh.npz', z=(dem(fx, fy, 1) - z0).astype(np.float32), f=f)
gy, gx = np.gradient(zl, d)
q = np.clip((.6 * -gx + .3 * -gy + .6) / np.sqrt(1 + gx ** 2 + gy ** 2) / .9, 0, 1)
b = np.clip(np.clip(warna / .36, 0, 1) ** .5 * (.35 + .8 * q[..., None]), 0, 1)
b = (b * 255).astype(np.uint8)[::-1, :, ::-1]
print('z0', round(z0, 1), 'z', zl.min().round(1), zl.max().round(1), 'pada (0,0) piksel', [int((0 - wb[0]) / d), int((0 - wb[1]) / d)])
cv2.imwrite(f'{out}/m_lama.jpg', cv2.resize(b, (900, 900), interpolation=cv2.INTER_AREA))
