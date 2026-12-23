import math,subprocess,concurrent.futures as cf,numpy as np
from PIL import Image
z=11;lon,lat=100.9515,4.7645;n=2**z
cx=(lon+180)/360*n;cy=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n;print(cx,cy)
x0,y0=int(cx)-2,int(cy)-2
def g(t):
    f=f'far_{t[0]}_{t[1]}.png';subprocess.run(['curl','-s','-o',f,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png']);return np.array(Image.open(f).convert('RGB')).astype(float)
with cf.ThreadPoolExecutor(8) as ex: T=list(ex.map(g,[(x0+i,y0+j) for j in range(5) for i in range(5)]))
M=np.vstack([np.hstack(T[j*5:j*5+5]) for j in range(5)]);H=M[...,0]*256+M[...,1]+M[...,2]/256-32768
np.savez('far.npz',H=H,z=z,x0=x0,y0=y0);print(H.shape,H.min(),H.max())
