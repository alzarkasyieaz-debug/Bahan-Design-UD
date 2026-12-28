"""Muat turun data peta terbuka: rupa bumi, warna satelit, bangunan dan jalan (kira-kira 850 MB).
python muat_turun.py <folder_mentah> [dem s2 peta]

- Copernicus DEM GLO-30 (AWS Open Data)
- Sentinel-2 L2A (Element 84 / AWS Open Data), imbasan Oktober-Disember 2026
- Overture Maps 2026-12-16.0: bangunan, jalan, guna tanah"""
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
QDG, RDH, QEG, REH = '37/Q/DG/2026/11/S2B_37QDG_20261109_0_L2A', '37/R/DH/2026/11/S2B_37RDH_20261109_0_L2A', '37/Q/EG/2026/11/S2B_37QEG_20261116_0_L2A', '37/R/EH/2026/10/S2A_37REH_20261004_0_L2A'
ISI = ('37/Q/DF/2026/10/S2A_37QDF_20261017_1_L2A', '37/Q/EF/2026/10/S2A_37QEF_20261004_0_L2A', '37/R/EH/2026/11/S2C_37REH_20261104_0_L2A')
OVERTURE = '2026-12-16.0'
LAPIS = {'building': 'buildings', 'building_part': 'buildings', 'infrastructure': 'base', 'land_use': 'base', 'land': 'base', 'segment': 'transportation', 'place': 'places'}
MEDAN = ('id', 'names', 'height', 'min_height', 'num_floors', 'class', 'subtype', 'geometry', 'building_id', 'roof_shape', 'width_rules', 'categories')
KAWASAN = {'badar': (38.705, 23.705, 38.875, 23.875), 'madinah': (39.53, 24.39, 39.70, 24.565)}
utm = Transformer.from_crs(4326, 32637, always_xy=True).transform
BX, BY = utm(38.7885, 23.7885)                                # Badar
MX, MY = 561940.0, 2706090.0                                  # Madinah


def dem():
    def f(a):
        la, lo = a
        with rasterio.open(DEM % (la, lo, la, lo)) as d:
            return la, lo, d.read(1), np.array(d.transform)[:6]
    o = {}
    with ThreadPoolExecutor(6) as e:
        for la, lo, z, t in e.map(f, [(la, lo) for la in (23, 24) for lo in (37, 38, 39, 40)]):
            o[f'z{la}_{lo}'], o[f't{la}_{lo}'] = z, t
    np.savez(f'{OUT}/cop.npz', **o)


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
    laluan, isi = (420000, 2570000, 620000, 2760000, 60), (420000, 2510000, 620000, 2760000, 100)
    J = [('s2_badar', 'badar', QDG, b, BX - 8000, BY - 8000, BX + 8000, BY + 8000, 10) for b in (*RGB, 'B08')]
    J += [('s2_badar', 'badarj', QDG, b, BX - 30000, BY - 30000, BX + 21000, BY + 30000, 50) for b in RGB]
    J += [('s2_lain', 'mad', REH, b, MX - 8000, MY - 8000, MX + 8000, MY + 8000, 10) for b in (*RGB, 'B08')]
    J += [('s2_lain', f'r{i}', s, b, *laluan) for i, s in enumerate((QDG, RDH, QEG, REH)) for b in RGB]
    J += [('s2_isi', s.split('/')[-1], s, b, *isi) for s in ISI for b in RGB]
    o = {}
    with ThreadPoolExecutor(8) as e:
        for j, z in zip(J, e.map(lambda j: potong(*j[2:]), J)):
            f, k, b = j[0], j[1], j[3]
            o.setdefault(f, {})[f'{k}|{b}' if f == 's2_isi' else f'{k}_{b}'] = z
            if f != 's2_isi':
                o[f][f'{k}_{b}_wb' if f == 's2_badar' else f'{k}_wb'] = np.array(j[4:8])
            print('>>', f, k, b, z.shape, flush=True)
    for f, v in o.items():
        np.savez(f'{OUT}/{f}.npz', **v)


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
    with ThreadPoolExecutor(6) as e:
        list(e.map(f, [(n, j) for n in KAWASAN for j in LAPIS]))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in sys.argv[2:] or ('dem', 's2', 'peta'):
        dict(dem=dem, s2=s2, peta=peta)[n]()
