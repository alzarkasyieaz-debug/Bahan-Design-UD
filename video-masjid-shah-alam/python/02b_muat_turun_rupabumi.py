"""DEM Terrarium (AWS Open Data): z14 untuk bandar, z11 untuk bukit di ufuk (Bukit Cherakah, Banjaran Titiwangsa). Guna: python3 python/02b_muat_turun_rupabumi.py <folder>"""
import sys,math,io,concurrent.futures as cf,numpy as np,requests
from PIL import Image
G=sys.argv[1].rstrip('/')+'/';lon,lat=101.52058,3.07872
def ambil(z,r,nm):
    n=2**z;cx=int((lon+180)/360*n);cy=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n);x0,y0=cx-r,cy-r;k=2*r+1
    g=lambda t:np.array(Image.open(io.BytesIO(requests.get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png',timeout=30).content)).convert('RGB')).astype(float)
    with cf.ThreadPoolExecutor(12) as ex:T=list(ex.map(g,[(x0+i,y0+j) for j in range(k) for i in range(k)]))
    M=np.vstack([np.hstack(T[j*k:j*k+k]) for j in range(k)]);H=M[...,0]*256+M[...,1]+M[...,2]/256-32768;np.savez(G+nm,H=H,z=z,x0=x0,y0=y0);print(nm,H.shape,H.min(),H.max())
ambil(14,2,'dem.npz');ambil(11,2,'far.npz')
