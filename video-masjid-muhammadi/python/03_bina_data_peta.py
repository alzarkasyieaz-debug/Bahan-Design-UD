"""Tukar data mentah (Overture/OSM, DEM Terrarium, Sentinel-2) kepada data padat untuk three.js.
Asal koordinat = pusat dewan asal Masjid Muhammadi (UTM 47N E858264.24 N678909.75 = 6.13229 U, 102.23634 T). x=timur, y=utara, meter. Tinggi 0 = paras Sungai Kelantan."""
import json,sys,math,warnings,numpy as np
warnings.filterwarnings('ignore')
import shapely,pyproj
from shapely.geometry import shape,box,Polygon,Point
from PIL import Image,ImageDraw
from scipy import ndimage as nd
G=sys.argv[1].rstrip('/')+'/'; OUT='data/'
O=(858264.236,678909.747); TR=pyproj.Transformer.from_crs(4326,32647,always_xy=True); INV=pyproj.Transformer.from_crs(32647,4326,always_xy=True)
loc=lambda g: shapely.transform(g,lambda c:np.column_stack(TR.transform(c[:,0],c[:,1]))-np.array(O))
load=lambda t:[(f['properties'],loc(shape(f['geometry']))) for f in json.load(open(G+t+'.geojson'))['features'] if f['geometry']['type'] in('Polygon','MultiPolygon','LineString')]
X0,X1,Y0,Y1=-2000,2000,-1800,1900; ST=10
F=np.array([-.92259,.38579]); S_=np.array([-F[1],F[0]])   # paksi masjid: F = hadapan (barat, menara jam), S_ = selatan
def sampler(f):
    H,z,x0,y0=nd.gaussian_filter(f['H'],0),int(f['z']),int(f['x0']),int(f['y0'])
    def g(X,Y):
        lo,la=INV.transform(np.asarray(X)+O[0],np.asarray(Y)+O[1]); n=2**z*256
        px=(lo+180)/360*n-x0*256-.5; py=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0*256-.5
        return nd.map_coordinates(H,[py,px],order=1,mode='nearest')
    return g
dem=sampler(np.load(G+'dem.npz'))
gx=np.arange(X0,X1+1,ST);gy=np.arange(Y0,Y1+1,ST);GX,GY=np.meshgrid(gx,gy)
# DEM permukaan mengandungi bumbung; tanah = minimum setempat yang dilicinkan. Paras sungai kira-kira 1.5 m
RIV=1.5; raw=dem(GX,GY); H=nd.gaussian_filter(nd.minimum_filter(raw,9),7)-RIV; H=np.clip(H,3.2,7.5)
bb=box(X0-300,Y0-300,X1+300,Y1+300); R0=[g for p,g in load('water') if p.get('class')=='river' and g.geom_type=='Polygon' and g.buffer(0).intersects(bb)]
river=shapely.union_all([g.buffer(0).intersection(bb) for g in R0])
def raster(gs,step=5,x0=X0,x1=X1,y0=Y0,y1=Y1):
    im=Image.new('L',(int((x1-x0)/step)+1,int((y1-y0)/step)+1)); D=ImageDraw.Draw(im); f=lambda c:[((x-x0)/step,(y-y0)/step) for x,y in np.asarray(c)[:,:2]]
    for g in gs:
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type=='Polygon':
                D.polygon(f(q.exterior.coords),fill=255)
                for r in q.interiors: D.polygon(f(r.coords),fill=0)
    return np.array(im)>127
R=raster([river],2.5); d=nd.distance_transform_edt(~R)*2.5-nd.distance_transform_edt(R)*2.5
d10=nd.zoom(d,(H.shape[0]/d.shape[0],H.shape[1]/d.shape[1]),order=1)
bank=np.clip(d10/26,0,1); H=np.where(d10>0,(1-bank**.8)*0.3+bank**.8*H,-np.minimum(-d10*.12,4)-.4)
rr=np.hypot(GX,GY); hm=float(H[np.argmin(abs(gy)),np.argmin(abs(gx))]); w=1/(1+np.exp((rr-135)/14)); H=H*(1-w)+hm*w
H=H.astype(np.float32); print('masjid',hm,'julat',H.min(),H.max(),H.shape)
H.tofile(OUT+'terrain.f32'); hs=lambda x,y: nd.map_coordinates(H,[(np.atleast_1d(y)-Y0)/ST,(np.atleast_1d(x)-X0)/ST],order=1,mode='nearest')
s=np.load(G+'tci.npz'); a=np.moveaxis(s['a'],0,2).astype(float); E0,N0=s['tr'][2],s['tr'][5]
def sat(X,Y,order=3): return np.stack([nd.map_coordinates(a[...,c],[(N0-(Y+O[1]))/10-.5,(X+O[0]-E0)/10-.5],order=order,mode='nearest') for c in range(3)],-1)
PX=2; tx=np.arange(X0+PX/2,X1,PX);ty=np.arange(Y1-PX/2,Y0,-PX);TX,TY=np.meshgrid(tx,ty); S=np.clip(sat(TX,TY),0,255)
AB=load('building'); B=[(p,g) for p,g in AB if g.is_valid and g.geom_type=='Polygon' and g.area>12 and box(X0+60,Y0+60,X1-60,Y1-60).contains(g.centroid)]
# buang tapak bertindih (Google Open Buildings di atas OSM)
from shapely.strtree import STRtree
B.sort(key=lambda e:(-(1 if (e[0].get('src') or '').startswith('Open') else 0),-e[1].area)); T_=STRtree([g for _,g in B]); buang=set()
for i,(p,g) in enumerate(B):
    if i in buang: continue
    for j in T_.query(g):
        if j>i and j not in buang and B[j][1].intersection(g).area>.45*min(B[j][1].area,g.area): buang.add(int(j))
B=[b for i,b in enumerate(B) if i not in buang]; print('bertindih dibuang',len(buang))
seg=[(p,g) for p,g in load('segment') if g.geom_type=='LineString' and g.intersects(box(X0,Y0,X1,Y1)) and p.get('subtype')=='road']
WD={'trunk':14,'primary':12,'secondary':10,'tertiary':8,'residential':6,'unclassified':6,'service':4,'footway':2,'track':3}
sm=nd.gaussian_filter(S,(6,6,0)); green=(S[...,1]>S[...,0]*1.05)&(S[...,1]>S[...,2]*1.05); base=np.where(green[...,None],S*.95,0.45*sm+0.55*np.array([112,106,92])); img=Image.fromarray(np.clip(base,0,255).astype('uint8')); D=ImageDraw.Draw(img)
pf=lambda c:[((x-X0)/PX,(Y1-y)/PX) for x,y in np.asarray(c)[:,:2]]
for p,g in B: D.polygon(pf(g.buffer(3.0).exterior.coords),fill=(130,125,114))
for k,col in ((1.8,(150,142,124)),(0,(86,87,90))):
    for p,g in sorted(seg,key=lambda e:WD.get(e[0].get('class'),4)):
        if p.get('class')=='footway' and k: continue
        D.line(pf(g.coords),fill=col if p.get('class') not in('footway','track') else (168,150,118),width=max(1,round((WD.get(p.get('class'),4)+k)/PX)),joint='curve')
img.save(OUT+'tanah.jpg',quality=90); print('tex',img.size)
Image.fromarray((np.clip(-d/40,-1,1)*127+128).astype('uint8')[::-1]).save(OUT+'sungai.png')
rng=np.random.default_rng(1931); SP={}; out=[]
# kompleks masjid + Muzium Islam dimodelkan khas (paksi masjid: f ke hadapan, s ke selatan)
fs=lambda x,y:(x*F[0]+y*F[1],x*S_[0]+y*S_[1])
def khas(g):
    f,s=fs(g.centroid.x,g.centroid.y); return -58<f<36 and -60<s<62 and (f<30 or s<0 or s<62)
for p,g in B:
    c=g.centroid; f,s=fs(c.x,c.y); nm=p.get('name') or ''
    # tekaan automatik (ML) di atas dataran parkir barat: tiada dalam OSM, foto 2006 menunjukkan kawasan terbuka
    if not (p.get('src') or '').startswith('Open') and -45<s<31.5 and 36<f<80: print('dataran: tapak ML diabaikan',round(s),round(f),round(g.area)); continue
    if khas(g): SP.setdefault('dekat',[]).append([nm,round(f,1),round(s,1),round(g.area)]); continue
    r=g.minimum_rotated_rectangle
    if r.geom_type!='Polygon': continue
    col=sat(np.array([c.x]),np.array([c.y]),1)[0]; r=np.array(r.exterior.coords); e1=r[1]-r[0];e2=r[2]-r[1];L1,L2=np.hypot(*e1),np.hypot(*e2)
    if L1<L2: e1,e2,L1,L2=e2,e1,L2,L1
    A=g.area; pusat=np.hypot(c.x-150,c.y+350)<750
    nf=p.get('num_floors') or (3 if A>260 and pusat else 2 if A>300 or rng.random()<(.5 if pusat else .16) else 1); nf={'Pelangi Kondominium Blok A':22}.get(nm,nf)
    h=p.get('height') or nf*3.3+rng.uniform(0,.8); red=col[0]>col[2]*1.22 and col[0]>75; bright=col.mean()>150; blue=col[2]>col[0]*1.12
    kind=0 if red else 2 if blue else 1 if (bright or nf>=4) else (0 if rng.random()<(.35 if pusat else .62) else 3)
    rr_=g.minimum_rotated_rectangle.centroid; fill=math.sqrt(A/(L1*L2))
    out.append([round(v,2) for v in (rr_.x,rr_.y,float(hs(c.x,c.y)[0]),L1*fill,L2*fill,h,math.atan2(e1[1],e1[0]))]+[kind,round(float(rng.random()),3)])
json.dump(out,open(OUT+'bangunan.json','w'),separators=(',',':')); json.dump({'masjid_y':hm,**SP},open(OUT+'khas.json','w'),separators=(',',':'),ensure_ascii=False)
print('bangunan',len(out),'khas',SP)
lamps=[]
for p,g in seg:
    k=p.get('class')
    if k in('footway','track','service') or not k: continue
    for i in range(int(g.length//38)):
        s0=g.interpolate(i*38+10); s1=g.interpolate(i*38+12); dx,dy=s1.x-s0.x,s1.y-s0.y; l=math.hypot(dx,dy) or 1; o=WD.get(k,5)/2+1
        x,y=s0.x-dy/l*o,s0.y+dx/l*o
        if X0<x<X1 and Y0<y<Y1: lamps.append([round(x,1),round(y,1),round(float(hs(x,y)[0]),1)])
json.dump(lamps,open(OUT+'lampu.json','w'),separators=(',',':'))
json.dump([[WD.get(p.get('class'),4),np.round(np.array(g.simplify(1).coords)[:,:2],1).tolist()] for p,g in seg if p.get('class') in('trunk','primary','secondary','tertiary') and g.length>120],open(OUT+'jalan.json','w'),separators=(',',':'))
json.dump([[WD.get(p.get('class'),4),np.round(np.array(g.simplify(.4).coords)[:,:2],1).tolist()] for p,g in seg if p.get('class') not in('footway','path','steps','cycleway')],open(OUT+'jalan_semua.json','w'),separators=(',',':'))
bm=raster([g.buffer(4) for p,g in B]+[g.buffer(WD.get(p.get('class'),4)/2+3) for p,g in seg],2.5); rm=d<6
def tree(n,x0,x1,y0,y1,dens):
    x=rng.uniform(x0,x1,n);y=rng.uniform(y0,y1,n); c=sat(x,y,1); ix=((x-X0)/2.5).astype(int);iy=((y-Y0)/2.5).astype(int)
    g=(c[:,1]>c[:,0]*1.02)&(c[:,1]>c[:,2]*1.04); dark=np.clip((100-c[:,1])/45,0.06,1)
    ok=g&~bm[iy,ix]&~rm[iy,ix]&(rng.random(n)<dark*dens)&(np.hypot(x,y)>64)
    return x[ok],y[ok],dark[ok],c[ok]
xs,ys,dk,cc=map(np.concatenate,zip(tree(34000,-420,800,-650,650,.95),tree(76000,X0+40,X1-40,Y0+40,Y1-40,.50)))
hgt=np.where(dk>.6,rng.uniform(8,15,len(xs)),rng.uniform(5,10,len(xs))); palm=(rng.random(len(xs))<.30).astype(float)
T=np.stack([xs,ys,hs(xs,ys),hgt,palm,cc[:,0]/255,cc[:,1]/255,cc[:,2]/255],1).astype(np.float32); T.tofile(OUT+'pokok.f32'); print('pokok',len(T),'lampu',len(lamps))
json.dump({'x0':X0,'x1':X1,'y0':Y0,'y1':Y1,'step':ST,'nx':len(gx),'ny':len(gy),'river_level':0},open(OUT+'meta.json','w'))
f=np.load(G+'far.npz'); hf=sampler({'H':nd.gaussian_filter(f['H'],1),'z':f['z'],'x0':f['x0'],'y0':f['y0']}); g=np.arange(-160,161)*200.0; FX,FY=np.meshgrid(g,g)
FF=np.maximum(hf(FX,FY)-RIV,-5).astype(np.float32); FF.tofile(OUT+'jauh.f32'); print('jauh',FF.shape,FF.max())
# jarak bandar terdekat untuk semakan
print('terdekat',sorted((round(math.hypot(b[0],b[1])),round(b[5],1)) for b in out)[:12],'tinggi',sorted((round(b[5]),round(b[0]),round(b[1])) for b in out if math.hypot(b[0],b[1])<450)[-10:])
