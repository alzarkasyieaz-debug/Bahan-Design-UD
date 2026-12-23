"""Rupa bumi 30 x 30 km sekeliling Masjid Quba (Gunung Uhud di utara, Gunung Ayr di barat daya) daripada AWS Terrain Tiles.
python muat_bumi.py ../bumi.npz     Rangka sama dengan peta.json (asal di pusat masjid, diputar 4.03 darjah)."""
import concurrent.futures as cf
import io
import math
import sys
import urllib.request
import numpy as np
from PIL import Image

LON0, LAT0, Z, R = 39.61725, 24.43925, 12, 16500
PUSAT, PUTAR = (.522, 12.665), math.radians(4.03)
n = 2 ** Z
fx = lambda lon: (lon + 180) / 360 * n
fy = lambda lat: (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
KX, KY = 111320 * math.cos(math.radians(LAT0)), 110850
x0, x1 = int(fx(LON0 - R / KX)), int(fx(LON0 + R / KX))
y0, y1 = int(fy(LAT0 + R / KY)), int(fy(LAT0 - R / KY))


def jubin(k):
    d = urllib.request.urlopen(f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{Z}/{k[0]}/{k[1]}.png', timeout=30).read()
    a = np.asarray(Image.open(io.BytesIO(d)).convert('RGB'), float)
    return k, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


H = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256))
with cf.ThreadPoolExecutor(12) as ex:
    for (x, y), a in ex.map(jubin, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]):
        H[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a


def aras(X, Y):
    """Ketinggian pada titik rangka model."""
    c, s = math.cos(PUTAR), math.sin(PUTAR)
    X, Y = X * c + Y * s + PUSAT[0], -X * s + Y * c + PUSAT[1]
    lon, lat = LON0 + X / KX, LAT0 + Y / KY
    u = ((lon + 180) / 360 * n - x0) * 256 - .5
    v = ((1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n - y0) * 256 - .5
    i, j = np.clip(u.astype(int), 0, H.shape[1] - 2), np.clip(v.astype(int), 0, H.shape[0] - 2)
    a, b = u - i, v - j
    return (H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b


z0 = float(np.median(aras(*np.meshgrid(np.linspace(-300, 300, 20), np.linspace(-300, 300, 20)))))
gx = np.unique(np.concatenate([np.linspace(-15000, -8500, 45), np.arange(-8500, 9000, 64), np.linspace(9000, 15000, 30)]).round(1))
gy = np.unique(np.concatenate([np.linspace(-15000, -9000, 50), np.arange(-9000, -2000, 64), np.arange(-2000, 5500, 150), np.arange(5500, 11500, 50), np.linspace(11500, 15000, 24)]).round(1))
E = aras(*np.meshgrid(gx, gy)) - z0
np.savez_compressed(sys.argv[1], E=np.round(E).astype(np.int16), gx=gx.astype(np.float32), gy=gy.astype(np.float32))
print('>>', E.shape, 'aras masjid', round(z0), 'm; puncak +', round(E.max()), 'm')
