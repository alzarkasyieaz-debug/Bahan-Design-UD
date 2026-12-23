"""Muat turun data mentah (±90 MB) untuk Makkah: peta bangunan dan jalan, warna tanah dan rupa bumi.
python muat_turun.py <folder_mentah>
- Overture Maps 2026-12-16.0 (sumber utama OpenStreetMap, ODbL): building, building_part, infrastructure, land_use, land, segment (.pkl)
- Copernicus Sentinel-2 L2A, imbasan 20 Mei 2026 tanpa awan: s2.npz
- Copernicus DEM GLO-30: cop.npz
Selepas itu jalankan: olah_bumi.py -> olah_bandar.py -> olah_haram.py -> olah_nur.py, setiap satu dengan <folder_mentah> <folder_olah>."""
import os
import pickle
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.fs as fs
import rasterio
from pyproj import Transformer
from rasterio.enums import Resampling
from rasterio.windows import from_bounds

KELUARAN = '2026-12-16.0'
TEMA = {'building': 'buildings', 'building_part': 'buildings', 'infrastructure': 'base', 'land_use': 'base', 'land': 'base', 'segment': 'transportation'}
LAJUR = ('id', 'names', 'height', 'min_height', 'num_floors', 'class', 'subtype', 'geometry', 'sources', 'building_id', 'roof_shape', 'roof_height', 'facade_color',
         'roof_color', 'level', 'has_parts', 'width_rules', 'road_flags', 'elevation')
X0, Y0, X1, Y1 = 39.755, 21.375, 39.925, 21.500                # darjah: Masjidil Haram, bandar dan Jabal Nur
S2 = '/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/37/Q/ED/2026/5/S2B_37QED_20260520_0_L2A/%s.tif'
DEM = '/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N21_00_E0%d_00_DEM/Copernicus_DSM_COG_10_N21_00_E0%d_00_DEM.tif'


def peta(s3, j, out):
    d = ds.dataset(f'overturemaps-us-west-2/release/{KELUARAN}/theme={TEMA[j]}/type={j}/', filesystem=s3, format='parquet')
    f = (pc.field('bbox', 'xmin') < X1) & (pc.field('bbox', 'xmax') > X0) & (pc.field('bbox', 'ymin') < Y1) & (pc.field('bbox', 'ymax') > Y0)
    t = d.to_table(filter=f, columns=[c for c in LAJUR if c in d.schema.names])
    with open(f'{out}/{j}.pkl', 'wb') as g:
        pickle.dump(t.to_pylist(), g)
    print('>>', j, t.num_rows, flush=True)


def warna(a):
    n, r, s, cx, cy = a
    with rasterio.open(S2 % n) as d:
        w = from_bounds(cx - r, cy - r, cx + r, cy + r, d.transform)
        o = int(2 * r / s)
        return n, r, d.read(1, window=w, out_shape=(o, o), resampling=Resampling.average), np.array(d.window_bounds(w))


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    s3 = fs.S3FileSystem(anonymous=True, region='us-west-2')
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda j: peta(s3, j, out), TEMA))
    T = Transformer.from_crs(4326, 32637, always_xy=True)
    K, H = T.transform(39.8262, 21.4225), T.transform(39.8592, 21.4575)    # Kaabah, Gua Hira'
    cx, cy = (K[0] + H[0]) / 2, (K[1] + H[1]) / 2
    J = [(n, 9000, 10, cx, cy) for n in ('B04', 'B03', 'B02', 'B08')] + [(n, 21000, 40, cx, cy) for n in ('B04', 'B03', 'B02')]
    o = {}
    with ThreadPoolExecutor(7) as ex:
        for n, r, z, wb in ex.map(warna, J):
            o[f'{n}_{r}'], o[f'wb_{r}'] = z, wb
    np.savez_compressed(f'{out}/s2.npz', **o)
    o = {}
    for e, (a, b) in {39: (39.55, 40.0), 40: (40.0, 40.12)}.items():
        with rasterio.open(DEM % (e, e)) as d:
            w = from_bounds(a, 21.2, b, 21.72, d.transform).round_offsets().round_lengths()
            o[f'z{e}'], o[f't{e}'] = d.read(1, window=w), np.array(d.window_transform(w))[:6]
    np.savez_compressed(f'{out}/cop.npz', **o)
    print('>> siap', flush=True)


if __name__ == '__main__':
    main()
