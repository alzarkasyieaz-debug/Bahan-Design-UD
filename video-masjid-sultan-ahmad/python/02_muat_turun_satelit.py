"""Imej warna sebenar Sentinel-2 L2A untuk Kuantan, Pahang: 4 tarikh digabung supaya bebas awan (topeng awan rasmi SCL). Guna: python3 python/02_muat_turun_satelit.py <folder>"""
import sys,rasterio,numpy as np,concurrent.futures as cf
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
from scipy import ndimage as nd
G=sys.argv[1].rstrip('/')+'/'
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/48/N/UK/";box=(103.2979,3.7780,103.3579,3.8380)
T=['2025/8/S2C_48NUK_20250807_0_L2A/','2026/8/S2C_48NUK_20260822_0_L2A/','2026/6/S2C_48NUK_20260613_0_L2A/','2025/7/S2C_48NUK_20250728_0_L2A/']   # ikut keutamaan
def ambil(p):
    with rasterio.open('/vsicurl/'+B+p+'TCI.tif') as d:
        b=transform_bounds('EPSG:4326',d.crs,*box);w=from_bounds(*b,d.transform).round_offsets().round_lengths();a=d.read(window=w).astype(float);tr=d.window_transform(w);crs=str(d.crs)
    with rasterio.open('/vsicurl/'+B+p+'SCL.tif') as d: s=d.read(1,window=from_bounds(*b,d.transform).round_offsets().round_lengths(),out_shape=a.shape[1:])
    m=np.isin(s,(3,8,9,10))|(a.min(0)>225); m=nd.binary_opening(m,iterations=2); return a,nd.binary_dilation(m,iterations=9),tr,crs
with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(ambil,T))
o=R[0][0].copy();kurang=R[0][1].copy();print(T[0],'awan/bayang %.1f%%'%(kurang.mean()*100))
for (a,m,_,_),n in zip(R[1:],T[1:]):
    sah=~(R[0][1]|m); g=[np.polyfit(a[c][sah],R[0][0][c][sah],1) for c in range(3)]; isi=kurang&~m; w=np.clip(nd.gaussian_filter(isi.astype(float),2.0)*2,0,1)*(~m)
    for c in range(3): o[c]=o[c]*(1-w)+np.polyval(g[c],a[c])*w
    kurang&=~isi; print(n,'isi %.1f%%, tinggal %.2f%%'%(isi.mean()*100,kurang.mean()*100))
np.savez(G+'tci.npz',a=o.clip(0,255).astype('uint8'),tr=np.array(R[0][2])[:6],crs=R[0][3]);print(o.shape,R[0][3])
