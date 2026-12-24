# LUT filem hangat: lengkung-S lembut, hitam terangkat sedikit, hijau/biru dikawal, tona kulit dilindungi
import numpy as np, colorsys
N=33; g=np.linspace(0,1,N); b,gr,r=np.meshgrid(g,g,g,indexing='ij'); x=np.stack([r,gr,b],-1).reshape(-1,3)
def S(v): c=.46+(v-.46)*1.36; return np.where(v<.46, v+(c-v)*.75*(v/.46), v+(c-v)*.45*((1-v)/.54))
L=(x*[.2126,.7152,.0722]).sum(1,keepdims=True); y=S(np.clip(x,0,1)); 
mx,mn=x.max(1),x.min(1); d=mx-mn+1e-9; R,G,B=x.T
hue=np.where(mx==R,((G-B)/d)%6,np.where(mx==G,(B-R)/d+2,(R-G)/d+4))*60
def band(c,w): dh=np.abs((hue-c+180)%360-180); return np.clip(1-dh/w,0,1)**.8
satm=.97-.20*band(120,60)-.14*band(75,35)-.10*band(215,50)-.10*band(330,40)-.05*band(0,18)
l2=(y*[.2126,.7152,.0722]).sum(1,keepdims=True); y=l2+(y-l2)*satm[:,None]
gw=(band(110,60)*np.clip(d*2,0,1))[:,None]; y=y+gw*np.array([.028,.0,-.012])      # hijau -> zaitun
sh=(1-l2)**2; hi=l2**2; y=y+sh*np.array([.004,.004,.012])+hi*np.array([.014,.004,-.020])
y=.012+y*(.985-.012); y=np.clip(y,0,1)
with open('/tmp/claude-0/s/731392810342/scratchpad/build/film.cube','w') as f:
    f.write('LUT_3D_SIZE 33\n'); [f.write('%.5f %.5f %.5f\n'%tuple(v)) for v in y]
