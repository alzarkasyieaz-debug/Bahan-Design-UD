"""Langkah 1: muat turun data peta sekitar Masjid Quba daripada Overture Maps (sumber utama OpenStreetMap, lesen ODbL).
python muat_peta.py     -> building.pkl, infrastructure.pkl, land_use.pkl, segment.pkl dalam folder semasa (perlu: pip install pyarrow)"""
import pickle
from concurrent.futures import ThreadPoolExecutor
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.fs as fs

KELUARAN = '2026-12-16.0'
TEMA = {'building': 'buildings', 'infrastructure': 'base', 'land_use': 'base', 'segment': 'transportation'}
LAJUR = ('id', 'names', 'height', 'min_height', 'num_floors', 'class', 'subtype', 'geometry', 'sources', 'building_id')
X0, Y0, X1, Y1 = 39.6010, 24.4255, 39.6335, 24.4530
s3 = fs.S3FileSystem(anonymous=True, region='us-west-2')


def muat(jenis):
    d = ds.dataset(f'overturemaps-us-west-2/release/{KELUARAN}/theme={TEMA[jenis]}/type={jenis}/', filesystem=s3, format='parquet')
    f = (pc.field('bbox', 'xmin') < X1) & (pc.field('bbox', 'xmax') > X0) & (pc.field('bbox', 'ymin') < Y1) & (pc.field('bbox', 'ymax') > Y0)
    tb = d.to_table(filter=f, columns=[c for c in LAJUR if c in d.schema.names])
    pickle.dump(tb.to_pylist(), open(f'{jenis}.pkl', 'wb'))
    return jenis, tb.num_rows


with ThreadPoolExecutor(4) as ex:
    for r in ex.map(muat, TEMA):
        print('>>', *r)
