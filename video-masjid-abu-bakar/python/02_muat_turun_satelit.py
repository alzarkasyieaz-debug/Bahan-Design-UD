"""Potong imej warna sebenar Sentinel-2 L2A (tanpa awan) untuk Johor Bahru, Johor. Guna: python3 python/02_muat_turun_satelit.py <folder>"""
import sys,rasterio,numpy as np
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
G=sys.argv[1].rstrip('/')+'/'
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/";p='sentinel-s2-l2a-cogs/48/N/UG/2026/3/S2C_48NUG_20260325_0_L2A/';box=(103.7213,1.4268,103.7813,1.4868)
with rasterio.open('/vsicurl/'+B+p+'TCI.tif') as d:
    b=transform_bounds('EPSG:4326',d.crs,*box);w=from_bounds(*b,d.transform).round_offsets().round_lengths();a=d.read(window=w);tr=d.window_transform(w)
np.savez(G+'tci.npz',a=a,tr=np.array(tr)[:6],crs=str(d.crs));print(a.shape,d.crs)
