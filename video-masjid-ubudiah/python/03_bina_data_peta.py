"""Tukar data mentah (Overture/OSM, DEM Terrarium, Sentinel-2) kepada data padat untuk three.js.
Asal koordinat = pusat Masjid Ubudiah (UTM 47N E716381 N526901). x=timur, y=utara, meter. Tinggi 0 = paras Sungai Perak."""
import json,sys,math,warnings,numpy as np
warnings.filterwarnings('ignore')
import shapely,pyproj
from shapely.geometry import shape,box,Polygon,Point
from shapely.strtree import STRtree
from PIL import Image,ImageDraw
from scipy import ndimage as nd
G=sys.argv[1].rstrip('/')+'/'; OUT='data/'
O=(716381.0,526901.0); TR=pyproj.Transformer.from_crs(4326,32647,always_xy=True); INV=pyproj.Transformer.from_crs(32647,4326,always_xy=True)
loc=lambda g: shapely.transform(g,lambda c:np.column_stack(TR.transform(c[:,0],c[:,1]))-np.array(O))
load=lambda t:[(f['properties'],loc(shape(f['geometry']))) for f in json.load(open(G+t+'.geojson'))['features']]
X0,X1,Y0,Y1=-1900,2100,-1800,1900; ST=10
# ---------- rupa bumi
def sampler(H,z,x0,y0):
    def f(X,Y):
        lo,la=INV.transform(np.asarray(X)+O[0],np.asarray(Y)+O[1]); n=2**z*256
        px=(lo+180)/360*n-x0*256-.5; py=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0*256-.5
        return nd.map_coordinates(H,[py,px],order=1,mode='nearest')
    return f
dem=sampler(np.load(G+'dem.npy'),14,12784,7973)
gx=np.arange(X0,X1+1,ST);gy=np.arange(Y0,Y1+1,ST);GX,GY=np.meshgrid(gx,gy)
RIV=35.0; H=nd.gaussian_filter(dem(GX,GY),4.0)-RIV
river=[g for p,g in load('water') if p.get('class')=='river' and g.geom_type=='Polygon'][0].buffer(0).intersection(box(X0-300,Y0-300,X1+300,Y1+300))
def raster(gs,step=5,x0=X0,x1=X1,y0=Y0,y1=Y1):
    im=Image.new('L',(int((x1-x0)/step)+1,int((y1-y0)/step)+1)); D=ImageDraw.Draw(im); f=lambda c:[((x-x0)/step,(y-y0)/step) for x,y in np.asarray(c)[:,:2]]
    for g in gs:
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type=='Polygon':
                D.polygon(f(q.exterior.coords),fill=255)
                for r in q.interiors: D.polygon(f(r.coords),fill=0)
    return np.array(im)>127
R=raster([river],2.5); d=nd.distance_transform_edt(~R)*2.5-nd.distance_transform_edt(R)*2.5   # jarak ke tebing (+ darat)
d10=nd.zoom(d,(H.shape[0]/d.shape[0],H.shape[1]/d.shape[1]),order=1)
bank=np.clip(d10/45,0,1); land=np.maximum(H,2.2+np.minimum(np.abs(d10)*.03,3)); H=np.where(d10>0,(1-bank**.8)*0.3+bank**.8*land,-np.minimum(-d10*.12,4)-.4)
# teres rata: masjid & istana
rr=np.hypot(GX,GY); hm=float(H[np.argmin(abs(gy)),np.argmin(abs(gx))]); w=1/(1+np.exp((rr-85)/9)); H=H*(1-w)+hm*w
q=np.hypot((GX-430),(GY+225)); hi=float(H[np.argmin(abs(gy+225)),np.argmin(abs(gx-430))]); w=1/(1+np.exp((q-95)/12)); H=H*(1-w)+hi*w
H=H.astype(np.float32); print('masjid',hm,'istana',hi,'range',H.min(),H.max(),H.shape)
H.tofile(OUT+'terrain.f32'); hs=lambda x,y: nd.map_coordinates(H,[(np.atleast_1d(y)-Y0)/ST,(np.atleast_1d(x)-X0)/ST],order=1,mode='nearest')
# ---------- satelit
s=np.load(G+'tci.npz'); a=np.moveaxis(s['a'],0,2).astype(float); E0,N0=s['tr'][2],s['tr'][5]
def sat(X,Y,order=3): return np.stack([nd.map_coordinates(a[...,c],[(N0-(Y+O[1]))/10-.5,(X+O[0]-E0)/10-.5],order=order,mode='nearest') for c in range(3)],-1)
PX=2; tx=np.arange(X0+PX/2,X1,PX);ty=np.arange(Y1-PX/2,Y0,-PX);TX,TY=np.meshgrid(tx,ty); S=np.clip(sat(TX,TY),0,255)
B=[(p,g) for p,g in load('building') if g.is_valid and g.geom_type=='Polygon' and g.area>12 and box(X0+60,Y0+60,X1-60,Y1-60).contains(g.centroid)]
seg=[(p,g) for p,g in load('segment') if g.geom_type=='LineString' and g.intersects(box(X0,Y0,X1,Y1)) and p.get('subtype')=='road']
WD={'trunk':12,'primary':10,'secondary':9,'tertiary':7.5,'residential':5.5,'unclassified':5.5,'service':4,'footway':2,'track':3}
# tekstur tanah: imej satelit + jalan sebenar
sc=2; im=Image.fromarray(S.astype('uint8')).resize((S.shape[1]*1,S.shape[0]*1)); lum=S.mean(-1); sm=nd.gaussian_filter(S,(6,6,0))
green=(S[...,1]>S[...,0]*1.08)&(S[...,1]>S[...,2]*1.05); base=np.where(green[...,None],S,0.55*sm+0.45*np.array([92,104,62])); img=Image.fromarray(np.clip(base*1.0,0,255).astype('uint8')); D=ImageDraw.Draw(img)
pf=lambda c:[((x-X0)/PX,(Y1-y)/PX) for x,y in np.asarray(c)[:,:2]]
for p,g in B:
    D.polygon(pf(g.buffer(3.5).exterior.coords),fill=(128,122,108))
for k,col in ((1.8,(150,142,124)),(0,(86,87,90))):
    for p,g in sorted(seg,key=lambda e:WD.get(e[0].get('class'),4)):
        if p.get('class')=='footway' and k: continue
        D.line(pf(g.coords),fill=col if p.get('class') not in('footway','track') else (168,150,118),width=max(1,round((WD.get(p.get('class'),4)+k)/PX)),joint='curve')
pw=[(p,g) for p,g in load('land_use')]
img.save(OUT+'tanah.jpg',quality=90); print('tex',img.size)
Image.fromarray((np.clip(-d/40,-1,1)*127+128).astype('uint8')[::-1]).save(OUT+'sungai.png')
# ---------- bangunan: kotak berputar + poligon
rng=np.random.default_rng(1917); SP={}; out=[]
names={'Masjid Ubudiah':'masjid'}
ist=box(300,-300,520,-150)
for p,g in B:
    c=g.centroid
    if p.get('name')=='Masjid Ubudiah': SP['masjid']=np.round(np.array(g.exterior.coords),2).tolist(); continue
    if p.get('name')=='Muzium Diraja Perak': SP['muzium']=np.round(np.array(g.exterior.coords),2).tolist(); continue
    if ist.contains(c) and g.area>150: SP.setdefault('istana',[]).append(np.round(np.array(g.exterior.coords),2).tolist()); continue
    if np.hypot(c.x,c.y)<48: SP.setdefault('dekat',[]).append(np.round(np.array(g.exterior.coords),2).tolist()); continue
    col=sat(np.array([c.x]),np.array([c.y]),1)[0]; r=np.array(g.minimum_rotated_rectangle.exterior.coords) if g.minimum_rotated_rectangle.geom_type=='Polygon' else None
    if r is None: continue
    e1=r[1]-r[0];e2=r[2]-r[1];L1,L2=np.hypot(*e1),np.hypot(*e2)
    if L1<L2: e1,e2,L1,L2=e2,e1,L2,L1
    A=g.area; nf=p.get('num_floors') or (3 if A>900 and c.x<-800 else 2 if A>300 or rng.random()<.22 else 1); h=p.get('height') or nf*3.3+rng.uniform(0,.8)
    red=col[0]>col[2]*1.25 and col[0]>75; bright=col.mean()>150; blue=col[2]>col[0]*1.12
    kind=0 if red else 2 if blue else 1 if bright else (0 if rng.random()<.55 else 3)
    rr_=g.minimum_rotated_rectangle.centroid; fill=math.sqrt(A/(L1*L2))
    out.append([round(v,2) for v in (rr_.x,rr_.y,float(hs(c.x,c.y)[0]),L1*fill,L2*fill,h,math.atan2(e1[1],e1[0]))]+[kind,round(float(rng.random()),3)])
json.dump(out,open(OUT+'bangunan.json','w'),separators=(',',':')); json.dump({'istana_y':hi,'masjid_y':hm,**SP},open(OUT+'khas.json','w'),separators=(',',':'))
print('bangunan',len(out),{k:len(v) for k,v in SP.items()})
# ---------- jalan raya (lampu jalan & kereta)
lamps=[];cars=[]
for p,g in seg:
    k=p.get('class')
    if k in('footway','track','service') or not k: continue
    n=int(g.length//38)
    for i in range(n):
        s0=g.interpolate(i*38+10); s1=g.interpolate(i*38+12); dx,dy=s1.x-s0.x,s1.y-s0.y; l=math.hypot(dx,dy) or 1; o=WD.get(k,5)/2+1
        x,y=s0.x-dy/l*o,s0.y+dx/l*o
        if X0<x<X1 and Y0<y<Y1: lamps.append([round(x,1),round(y,1),round(float(hs(x,y)[0]),1)])
json.dump(lamps,open(OUT+'lampu.json','w'),separators=(',',':'))
json.dump([[WD.get(p.get('class'),4),np.round(np.array(g.simplify(1).coords),1).tolist()] for p,g in seg if p.get('class') in('trunk','primary','secondary','tertiary') and g.length>120],open(OUT+'jalan.json','w'),separators=(',',':'))
# semua jalan (untuk jejaring jalan yang tajam)
json.dump([[WD.get(p.get('class'),4),np.round(np.array(g.simplify(.4).coords)[:,:2],1).tolist()] for p,g in seg if p.get('class') not in('footway','path','steps','cycleway')],open(OUT+'jalan_semua.json','w'),separators=(',',':'))
# ---------- pokok dari tumbuhan sebenar dalam satelit
bm=raster([g.buffer(4) for p,g in B]+[g.buffer(WD.get(p.get('class'),4)/2+3) for p,g in seg],2.5); rm=d<6
def tree(n,x0,x1,y0,y1,dens):
    x=rng.uniform(x0,x1,n);y=rng.uniform(y0,y1,n); c=sat(x,y,1); ix=((x-X0)/2.5).astype(int);iy=((y-Y0)/2.5).astype(int)
    g=(c[:,1]>c[:,0]*1.12)&(c[:,1]>c[:,2]*1.1); dark=np.clip((95-c[:,1])/45,0.05,1)  # hutan gelap = padat, rumput cerah = jarang
    ok=g&~bm[iy,ix]&~rm[iy,ix]&(rng.random(n)<dark*dens)&(np.hypot(x,y)>62)&(np.hypot(x-430,y+225)>98)
    return x[ok],y[ok],dark[ok],c[ok]
xs,ys,dk,cc=map(np.concatenate,zip(tree(60000,-650,1150,-700,700,.62),tree(70000,X0+40,X1-40,Y0+40,Y1-40,.42)))
hgt=np.where(dk>.6,rng.uniform(9,19,len(xs)),rng.uniform(5,11,len(xs))); palm=(rng.random(len(xs))<np.where(dk>.7,.10,.22)).astype(float)
T=np.stack([xs,ys,hs(xs,ys),hgt,palm,cc[:,0]/255,cc[:,1]/255,cc[:,2]/255],1).astype(np.float32); T.tofile(OUT+'pokok.f32'); print('pokok',len(T),'lampu',len(lamps))
json.dump({'x0':X0,'x1':X1,'y0':Y0,'y1':Y1,'step':ST,'nx':len(gx),'ny':len(gy),'river_level':0},open(OUT+'meta.json','w'))

# ---------- banjaran sebenar di ufuk (DEM z11, 60 km)
f=np.load(G+'far.npz'); hf=sampler(nd.gaussian_filter(f['H'],1),int(f['z']),int(f['x0']),int(f['y0'])); g=np.arange(-160,161)*200.0; FX,FY=np.meshgrid(g,g)
F=np.maximum(hf(FX,FY)-RIV,-5).astype(np.float32); F.tofile(OUT+'jauh.f32'); print('jauh',F.shape,F.max())
