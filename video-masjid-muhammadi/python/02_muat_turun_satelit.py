"""Potong imej warna sebenar Sentinel-2 L2A (tanpa awan) untuk Kota Bharu. Guna: python3 python/02_muat_turun_satelit.py <folder>"""
import sys,rasterio,numpy as np
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
G=sys.argv[1].rstrip('/')+'/'
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/";p='sentinel-s2-l2a-cogs/47/N/RG/2026/8/S2A_47NRG_20260827_0_L2A/';box=(102.207,6.103,102.267,6.161)
with rasterio.open('/vsicurl/'+B+p+'TCI.tif') as d:
    b=transform_bounds('EPSG:4326',d.crs,*box);w=from_bounds(*b,d.transform).round_offsets().round_lengths();a=d.read(window=w);tr=d.window_transform(w)
np.savez(G+'tci.npz',a=a,tr=np.array(tr)[:6],crs=str(d.crs));print(a.shape,d.crs)
