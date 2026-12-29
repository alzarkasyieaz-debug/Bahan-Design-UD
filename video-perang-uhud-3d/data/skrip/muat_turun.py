"""Muat turun data peta terbuka: rupa bumi, warna satelit, bangunan dan jalan (kira-kira 700 MB).
python muat_turun.py <folder_mentah> [dem dem90 s2 laluan peta]

- Copernicus DEM GLO-30 (AWS Open Data): 30 m di Madinah, 90 m di sepanjang jalan Makkah - Madinah
- Sentinel-2 L2A (Element 84 / AWS Open Data), imbasan September-November 2026: 10 m di Uhud dan Madinah, 100 m di sepanjang jalan
- Overture Maps 2026-12-16.0 (OpenStreetMap dan lain-lain): bangunan, jalan, guna tanah"""
import os
import pickle
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.enums import Resampling
from rasterio.windows import Window, from_bounds

OUT = sys.argv[1]
S2 = '/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/%s/%s.tif'
DEM = '/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N%d_00_E0%d_00_DEM/Copernicus_DSM_COG_10_N%d_00_E0%d_00_DEM.tif'
RGB = ('B04', 'B03', 'B02')
# imbasan yang hampir tanpa awan
REH = '37/R/EH/2026/10/S2A_37REH_20261004_0_L2A'
JALAN = ('37/R/EH/2026/10/S2A_37REH_20261004_0_L2A', '37/R/FH/2026/10/S2B_37RFH_20261027_0_L2A', '37/R/DH/2026/11/S2C_37RDH_20261104_0_L2A',
         '37/Q/EG/2026/10/S2C_37QEG_20261012_0_L2A', '37/Q/FG/2026/10/S2C_37QFG_20261022_0_L2A', '37/Q/DG/2026/11/S2C_37QDG_20261104_0_L2A',
         '37/Q/EF/2026/11/S2C_37QEF_20261101_0_L2A', '37/Q/FF/2026/11/S2C_37QFF_20261101_0_L2A', '37/Q/DF/2026/11/S2C_37QDF_20261104_0_L2A',
         '37/Q/EE/2026/11/S2C_37QEE_20261101_0_L2A', '37/Q/FE/2026/10/S2A_37QFE_20261004_0_L2A', '37/Q/DE/2026/11/S2C_37QDE_20261104_0_L2A',
         '37/Q/ED/2026/11/S2C_37QED_20261101_0_L2A', '37/Q/FD/2026/11/S2C_37QFD_20261101_0_L2A', '37/Q/DD/2026/11/S2C_37QDD_20261104_0_L2A',
         '37/R/EH/2026/10/S2B_37REH_20261007_0_L2A', '37/R/EH/2026/11/S2C_37REH_20261104_0_L2A', '37/Q/DE/2026/11/S2C_37QDE_20261101_0_L2A',
         '37/Q/DD/2026/10/S2A_37QDD_20261004_0_L2A')
OVERTURE = '2026-12-16.0'
LAPIS = {'building': 'buildings', 'infrastructure': 'base', 'land_use': 'base', 'land': 'base', 'segment': 'transportation'}
MEDAN = ('id', 'names', 'height', 'min_height', 'num_floors', 'class', 'subtype', 'geometry', 'building_id', 'roof_shape', 'width_rules', 'road_flags')
KAWASAN = {'madinah': (39.53, 24.39, 39.70, 24.565)}
utm = Transformer.from_crs(4326, 32637, always_xy=True).transform
UX, UY = utm(39.61214, 24.50228)                              # Bukit Pemanah (Jabal ar-Rumah)
MX, MY = 561940.0, 2706090.0                                  # Madinah


def dem():
    """30 m, 24-25 U, 38-41 T."""
    def f(lo):
        with rasterio.open(DEM % (24, lo, 24, lo)) as d:
            return lo, d.read(1), np.array(d.transform)[:6]
    o = {}
    with ThreadPoolExecutor(3) as e:
        for lo, z, t in e.map(f, (38, 39, 40)):
            o[f'z24_{lo}'], o[f't24_{lo}'] = z, t
    np.savez(f'{OUT}/cop.npz', **o)


def dem90():
    """90 m (1200 piksel sedarjah), 20-26 U, 37-42 T; jubin yang tiada ialah laut."""
    LA, LO = range(20, 26), range(37, 42)
    Z = np.zeros((len(LA) * 1200, len(LO) * 1200), np.float32)          # baris 0 = selatan

    def f(a):
        la, lo = a
        try:
            with rasterio.open(DEM % (la, lo, la, lo)) as d:
                return la, lo, d.read(1, out_shape=(1200, 1200), resampling=Resampling.average)[::-1]
        except rasterio.errors.RasterioIOError as e:
            print('!! tiada jubin', la, lo, str(e)[:80], flush=True)
            return la, lo, None
    with ThreadPoolExecutor(8) as e:
        for la, lo, z in e.map(f, [(la, lo) for la in LA for lo in LO]):
            if z is not None:
                Z[(la - 20) * 1200:(la - 19) * 1200, (lo - 37) * 1200:(lo - 36) * 1200] = z
    np.savez(f'{OUT}/dem90.npz', z=Z, asal=np.array([37.0, 20.0, 1 / 1200]))
    print('>> dem90', Z.shape, Z.min(), Z.max(), flush=True)


def potong(s, b, x0, y0, x1, y1, r):
    """Satu jalur Sentinel-2 dipotong pada kotak UTM 37N dengan piksel r meter; luar jubin = 0."""
    with rasterio.open(S2 % (s, b)) as d:
        o = (int(round((y1 - y0) / r)), int(round((x1 - x0) / r)))
        w = from_bounds(x0, y0, x1, y1, d.transform)
        iw, k = w.intersection(Window(0, 0, d.width, d.height)), d.res[0] / r
        ox, oy = int(round((iw.col_off - w.col_off) * k)), int(round((iw.row_off - w.row_off) * k))
        t = d.read(1, window=iw, out_shape=(int(round(iw.height * k)), int(round(iw.width * k))), resampling=Resampling.average)[:o[0] - oy, :o[1] - ox]
    z = np.zeros(o, np.uint16)
    z[oy:oy + t.shape[0], ox:ox + t.shape[1]] = t
    return z


def s2():
    J = [('s2_uhud', 'uhud', REH, b, UX - 8000, UY - 8000, UX + 8000, UY + 8000, 10) for b in (*RGB, 'B08')]
    J += [('s2_lain', 'mad', REH, b, MX - 8000, MY - 8000, MX + 8000, MY + 8000, 10) for b in (*RGB, 'B08')]
    o = {}
    with ThreadPoolExecutor(8) as e:
        for j, z in zip(J, e.map(lambda j: potong(*j[2:]), J)):
            f, k, b = j[0], j[1], j[3]
            o.setdefault(f, {})[f'{k}_{b}'] = z
            o[f][f'{k}_wb'] = np.array(j[4:8])
            print('>>', f, k, b, z.shape, 'kosong', int((z == 0).sum()), flush=True)
    for f, v in o.items():
        np.savez(f'{OUT}/{f}.npz', **v)


def laluan():
    """Setiap imbasan pada piksel 100 m, dengan sudut barat laut jubinnya."""
    def f(a):
        s, b = a
        with rasterio.open(S2 % (s, b)) as d:
            return s.split('/')[-1], b, d.read(1, out_shape=(1098, 1098), resampling=Resampling.average), np.array([d.bounds.left, d.bounds.top])
    o, p = {}, f'{OUT}/s2_laluan.npz'
    if os.path.exists(p):                                     # hanya imbasan yang belum ada
        with np.load(p) as q:
            o = {k: q[k] for k in q.files}
    with ThreadPoolExecutor(8) as e:
        for s, b, z, t in e.map(f, [(s, b) for s in JALAN for b in RGB if f"{s.split('/')[-1]}|{b}" not in o]):
            o[f'{s}|{b}'], o[f'{s}|t'] = z, t
    np.savez(p, **o)
    print('>> laluan', len(JALAN), 'imbasan', flush=True)


def peta():
    import pyarrow.compute as pc
    import pyarrow.dataset as ds
    import pyarrow.fs as fs
    s3 = fs.S3FileSystem(anonymous=True, region='us-west-2')

    def f(a):
        n, j = a
        x0, y0, x1, y1 = KAWASAN[n]
        d = ds.dataset(f'overturemaps-us-west-2/release/{OVERTURE}/theme={LAPIS[j]}/type={j}/', filesystem=s3, format='parquet')
        q = (pc.field('bbox', 'xmin') < x1) & (pc.field('bbox', 'xmax') > x0) & (pc.field('bbox', 'ymin') < y1) & (pc.field('bbox', 'ymax') > y0)
        t = d.to_table(filter=q, columns=[c for c in MEDAN if c in d.schema.names])
        with open(f'{OUT}/{n}_{j}.pkl', 'wb') as w:
            pickle.dump(t.to_pylist(), w)
        print('>>', n, j, t.num_rows, flush=True)
    with ThreadPoolExecutor(5) as e:
        list(e.map(f, [(n, j) for n in KAWASAN for j in LAPIS]))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in sys.argv[2:] or ('dem', 'dem90', 's2', 'laluan', 'peta'):
        dict(dem=dem, dem90=dem90, s2=s2, laluan=laluan, peta=peta)[n]()
