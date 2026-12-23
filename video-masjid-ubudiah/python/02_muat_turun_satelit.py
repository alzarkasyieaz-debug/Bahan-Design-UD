import json,requests,re,concurrent.futures as cf,rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
import numpy as np
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
box=(100.920,4.747,100.970,4.790)
def ls(ym):
    t=requests.get(B,params={'list-type':2,'prefix':f'sentinel-s2-l2a-cogs/47/N/QF/{ym}/','delimiter':'/'}).text
    return re.findall(r'<Prefix>(sentinel-s2-l2a-cogs/47/N/QF/[^<]*/S2[^<]*/)</Prefix>',t)
def score(p):
    try:
        with rasterio.open('/vsicurl/'+B+p+'SCL.tif') as d:
            b=transform_bounds('EPSG:4326',d.crs,*box); a=d.read(1,window=from_bounds(*b,d.transform))
        bad=np.isin(a,[0,1,3,8,9,10]).mean() if a.size else 9; return bad,p,a.shape
    except Exception as e: return 9,p,str(e)[:80]
with cf.ThreadPoolExecutor(16) as ex:
    P=sum(ex.map(ls,[f'{y}/{m}' for y in(2024,2025,2026) for m in range(1,12)]),[])
    r=sorted(ex.map(score,P),key=lambda x:x[0])
for x in r[:8]: print(x)
b0=r[0][1]; from rasterio.enums import Resampling
with rasterio.open('/vsicurl/'+B+b0+'TCI.tif') as d:
    b=transform_bounds('EPSG:4326',d.crs,*box); w=from_bounds(*b,d.transform); a=d.read(window=w); tr=d.window_transform(w); print(a.shape,d.crs)
np.savez('tci.npz',a=a,tr=np.array(tr)[:6],crs=str(d.crs))
import imageio; imageio.imwrite('tci.png',np.moveaxis(a,0,2).repeat(3,0).repeat(3,1))
