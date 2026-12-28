"""Tukar data mentah (Overture/OSM, DEM Terrarium, Sentinel-2) kepada data padat untuk three.js.
Asal koordinat = pusat kubah utama Masjid Zahir, Alor Setar (UTM 47N E651062.67 N676700.65 = 6.12035 U, 100.36517 T). x=timur, y=utara, meter. Tinggi 0 = paras air Sungai Anak Bukit."""
import json,sys,math,warnings,numpy as np
warnings.filterwarnings('ignore')
import shapely,pyproj
from shapely.geometry import shape,box,Polygon,Point,LineString
from shapely.strtree import STRtree
from PIL import Image,ImageDraw
from scipy import ndimage as nd
G=sys.argv[1].rstrip('/')+'/'; OUT='data/'
O=(651062.67,676700.65); TR=pyproj.Transformer.from_crs(4326,32647,always_xy=True); INV=pyproj.Transformer.from_crs(32647,4326,always_xy=True)
loc=lambda g: shapely.transform(g,lambda c:np.column_stack(TR.transform(c[:,0],c[:,1]))-np.array(O))
def load(t): return [(p,g) for p,g in ((f['properties'],loc(shape(f['geometry']))) for f in json.load(open(G+t+'.geojson'))['features'] if f['geometry']['type'] in('Polygon','MultiPolygon','LineString')) if not g.is_empty]
X0,X1,Y0,Y1=-2800,2940,-2400,2700; ST=10; TANAH=3.0   # TANAH: halaman masjid kira-kira 3 m di atas paras air (anggaran; DEM bandar bercampur bumbung)
AZ=math.radians(115.4); Uv=np.array([math.sin(AZ),math.cos(AZ)]); Vv=np.array([-Uv[1],Uv[0]])  # paksi masjid: u = hadapan (ESE), v = NNE
def sampler(f,sig=0):
    H=nd.gaussian_filter(f['H'],sig) if sig else f['H']; z,x0,y0=int(f['z']),int(f['x0']),int(f['y0'])
    def g(X,Y):
        lo,la=INV.transform(np.asarray(X)+O[0],np.asarray(Y)+O[1]); n=2**z*256
        px=(lo+180)/360*n-x0*256-.5; py=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0*256-.5
        return nd.map_coordinates(H,[py,px],order=1,mode='nearest')
    return g
dem=sampler(np.load(G+'dem.npz')); gx=np.arange(X0,X1+1,ST);gy=np.arange(Y0,Y1+1,ST);GX,GY=np.meshgrid(gx,gy)
# ---------- topeng air: poligon OSM (Sungai Kedah, Sungai Anak Bukit, Sungai Raja)
bb=box(X0-300,Y0-300,X1+300,Y1+300); W=[(p,g.buffer(0)) for p,g in load('water') if g.geom_type!='LineString']
lain=shapely.union_all([g.intersection(bb) for p,g in W if g.intersects(bb)])
S2=2.5
def raster(gs,step=S2,x0=X0,x1=X1,y0=Y0,y1=Y1):
    im=Image.new('L',(int((x1-x0)/step)+1,int((y1-y0)/step)+1)); D=ImageDraw.Draw(im); f=lambda c:[((x-x0)/step,(y-y0)/step) for x,y in np.asarray(c)[:,:2]]
    for g in gs:
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type=='Polygon':
                D.polygon(f(q.exterior.coords),fill=255)
                for r in q.interiors: D.polygon(f(r.coords),fill=0)
    return np.array(im)>127
R=raster([lain])
def sdf(m,s): return nd.distance_transform_edt(~m)*s-nd.distance_transform_edt(m)*s   # + darat, - air
d=nd.gaussian_filter(sdf(R,S2),1.2)
# ---------- rupa bumi: dataran aluvium yang rata; bumbung dalam DEM dibuang dengan penapis minimum
raw=dem(GX,GY); H0=np.clip(nd.gaussian_filter(nd.minimum_filter(np.clip(raw,0,60),7),4),2.5,4.2)
w=1/(1+np.exp((np.hypot(GX-40,GY+20)-420)/40)); H0=H0*(1-w)+TANAH*w
def paras(h0,d_): b=np.clip(d_/6.5,0,1); s=b*b*(3-2*b); return np.where(d_>0,.02+(h0-.02)*s,-np.minimum(-d_*.16,3.5)-.05)
def at(a,X,Y,s=S2):
    r_=nd.map_coordinates(a,[(np.atleast_1d(Y)-Y0)/s,(np.atleast_1d(X)-X0)/s],order=1,mode='nearest'); return r_ if np.ndim(X) else float(r_[0])
H=paras(H0,at(d,GX,GY)).astype(np.float32); H.tofile(OUT+'terrain.f32'); print('julat',H.min(),H.max(),H.shape)
# tampalan halus sekitar masjid, tebing sungai, Medan Bandar dan Balai Besar (2 m)
PX0,PX1,PY0,PY1,PS=-170,290,-250,190,2.0; hx=np.arange(PX0,PX1+.1,PS);hy=np.arange(PY0,PY1+.1,PS);HX,HY=np.meshgrid(hx,hy)
Hf=paras(nd.map_coordinates(H0,[(HY-Y0)/ST,(HX-X0)/ST],order=1),at(d,HX,HY))
kas=np.minimum(np.minimum(HX-PX0,PX1-HX),np.minimum(HY-PY0,PY1-HY)); kw=np.clip(kas/10,0,1); Hc=nd.map_coordinates(H,[(HY-Y0)/ST,(HX-X0)/ST],order=1); Hf=(Hf*kw+Hc*(1-kw)).astype(np.float32); Hf.tofile(OUT+'halus.f32')
hs=lambda x,y: nd.map_coordinates(H,[(np.atleast_1d(y)-Y0)/ST,(np.atleast_1d(x)-X0)/ST],order=1,mode='nearest')
def hz(x,y): return np.where((np.asarray(x)>PX0+10)&(np.asarray(x)<PX1-10)&(np.asarray(y)>PY0+10)&(np.asarray(y)<PY1-10),nd.map_coordinates(Hf,[(np.atleast_1d(y)-PY0)/PS,(np.atleast_1d(x)-PX0)/PS],order=1,mode='nearest'),hs(x,y))
# ---------- satelit
s=np.load(G+'tci.npz'); a=np.moveaxis(s['a'],0,2).astype(float); E0,N0=s['tr'][2],s['tr'][5]
def sat(X,Y,order=3,A=a): return np.stack([nd.map_coordinates(A[...,c],[(N0-(np.asarray(Y)+O[1]))/10-.5,(np.asarray(X)+O[0]-E0)/10-.5],order=order,mode='nearest') for c in range(3)],-1)
cx=(np.arange(a.shape[1])+.5)*10+E0-O[0]; cy=N0-(np.arange(a.shape[0])+.5)*10-O[1]; CX,CY=np.meshgrid(cx,cy); dalam=(at(d,CX,CY)<-9)&(CX>X0)&(CX<X1)&(CY>Y0)&(CY<Y1)&(a.sum(-1)<330)
med=np.stack([nd.median_filter(np.where(dalam,a[...,c],np.nan_to_num(np.median(a[...,c][dalam]))),21) for c in range(3)],-1); dalam&=(np.abs(a-med).max(-1)<16)
ix=nd.distance_transform_edt(~dalam,return_distances=False,return_indices=True); Aw=np.stack([nd.gaussian_filter(a[...,c][ix[0],ix[1]],3.2) for c in range(3)],-1); print('warna sungai',a[dalam].mean(0).round())
wx=np.arange(X0+4,X1,8);wy=np.arange(Y1-4,Y0,-8);WX,WY=np.meshgrid(wx,wy); Image.fromarray(np.clip(sat(WX,WY,1,Aw)*1.9,0,255).astype('uint8')).save(OUT+'warna_air.jpg',quality=92)
dd=np.clip(d/40,-1,1)*127+128; Image.fromarray(np.stack([dd,0*dd,0*dd],-1).astype('uint8')[::-1]).save(OUT+'air.png')
PX=2; tx=np.arange(X0+PX/2,X1,PX);ty=np.arange(Y1-PX/2,Y0,-PX);TX,TY=np.meshgrid(tx,ty); S=np.clip(sat(TX,TY),0,255)
AB=load('building'); B=[(p,g) for p,g in AB if g.is_valid and g.geom_type=='Polygon' and g.area>12 and box(X0+60,Y0+60,X1-60,Y1-60).contains(g.centroid)]
B.sort(key=lambda e:(-(1 if (e[0].get('src') or '').startswith('Open') else 0),-e[1].area)); T_=STRtree([g for _,g in B]); buang=set()
for i,(p,g) in enumerate(B):
    if i in buang: continue
    for j in T_.query(g):
        if j>i and j not in buang and B[j][1].intersection(g).area>.45*min(B[j][1].area,g.area): buang.add(int(j))
uv=lambda q:(float(np.array([q.x,q.y])@Uv),float(np.array([q.x,q.y])@Vv))
SENDIRI=('Masjid Zahir','Balai Besar','Balai Nobat','Bangunan Jam Besar, Alor Setar','Menara Alor Setar')   # dimodelkan khas dalam src/
def khas(p,g):
    u,v=uv(g.centroid); return p.get('name') in SENDIRI or (-19<u<30 and -88<v<27) or (-57<u<-31 and -13<v<36) or (-24<u<0 and 17<v<61)   # masjid, sayap madrasah, bangunan kuning, bangunan kecil di halaman
B=[b for i,b in enumerate(B) if i not in buang and not khas(*b) and (b[1].area>28 or np.hypot(b[1].centroid.x,b[1].centroid.y)<900)]; print('bertindih dibuang',len(buang),'bangunan',len(B))
seg=[(p,g) for p,g in load('segment') if g.geom_type=='LineString' and g.intersects(box(X0,Y0,X1,Y1)) and p.get('subtype')=='road']
rel=[(p,g) for p,g in load('segment') if g.geom_type=='LineString' and g.intersects(box(X0,Y0,X1,Y1)) and p.get('subtype')=='rail']
WD={'motorway':16,'trunk':14,'primary':12,'secondary':10,'tertiary':8,'residential':6,'unclassified':6,'service':4.5,'footway':2,'track':3,'path':2}
KAKI=('footway','path','steps','cycleway','pedestrian')
sm=nd.gaussian_filter(S,(6,6,0)); green=(S[...,1]>S[...,0]*1.05)&(S[...,1]>S[...,2]*1.05); terang=S.min(-1)>150
base=np.where(green[...,None],S*.95,0.45*sm+0.55*np.array([112,106,92])); base=np.where(terang[...,None],np.clip(S*.93,0,238),base)
img=Image.fromarray(np.clip(base,0,255).astype('uint8')); D=ImageDraw.Draw(img); pf=lambda c:[((x-X0)/PX,(Y1-y)/PX) for x,y in np.asarray(c)[:,:2]]
for p,g in B: D.polygon(pf(g.buffer(1.2).exterior.coords),fill=(138,130,112))
for p,g in rel: D.line(pf(g.coords),fill=(122,112,100),width=4)
for kk,col in ((1.8,(150,142,124)),(0,(86,87,90))):
    for p,g in sorted(seg,key=lambda e:WD.get(e[0].get('class'),4)):
        if p.get('class') in KAKI and kk: continue
        D.line(pf(g.coords),fill=col if p.get('class') not in KAKI+('track',) else (172,140,116),width=max(1,round((WD.get(p.get('class'),4)+kk)/PX)),joint='curve')
base2=nd.gaussian_filter(np.array(img).astype(float),(.8,.8,0)); Image.fromarray(base2.astype('uint8')).save(OUT+'tanah.jpg',quality=88); print('tex',img.size)
# ---------- tekstur halus (0.25 m/px): halaman masjid, Medan Bandar, taman Balai Besar, tempat letak kereta (poligon OSM)
q=.25; fx=np.arange(PX0+q/2,PX1,q);fy=np.arange(PY1-q/2,PY0,-q);FX,FY=np.meshgrid(fx,fy); rng=np.random.default_rng(1912)
def bising(sc): n=rng.random((int((PY1-PY0)/sc)+3,int((PX1-PX0)/sc)+3)); return nd.map_coordinates(n,[(PY1-FY)/sc,(FX-PX0)/sc],order=1 if sc>2 else 1)
n1=.5*bising(22)+.3*bising(7)+.2*bising(2.2); fd=at(d,FX.ravel(),FY.ravel()).reshape(FX.shape)
hijau=np.array([84,108,48]);kering=np.array([132,130,76]);tepu=np.array([148,142,130]);tebing=np.array([128,118,98])
t=np.clip((n1-.56)*3.2,0,.6)[...,None]; rumput=(hijau*(1-t)+kering*t)*(.84+.32*bising(.9))[...,None]
simen=tepu*(.90+.16*bising(2.6)+.08*bising(.6)-.10*np.clip(bising(9)-.6,0,1))[...,None]
def topeng(gs): 
    im=Image.new('L',(len(fx),len(fy)));D=ImageDraw.Draw(im)
    for g in gs:
        for z_ in (g.geoms if hasattr(g,'geoms') else [g]):
            if z_.geom_type=='Polygon': D.polygon([((x-PX0)/q,(PY1-y)/q) for x,y in np.asarray(z_.exterior.coords)[:,:2]],fill=255)
    return nd.gaussian_filter(np.array(im).astype(float)/255,.7)[...,None]
LU=load('land_use'); INF=load('infrastructure'); ada=box(PX0,PY0,PX1,PY1)
hj=[g for p,g in LU if p.get('class') in('grass','garden','park','flowerbed') and g.intersects(ada)]; plaza=[g for p,g in LU if p.get('class')=='plaza' and g.intersects(ada)]; parkir=[g for p,g in INF if p.get('class')=='parking' and g.geom_type=='Polygon']
uvp=lambda P:Polygon([np.array(p_[0])*Uv+np.array(p_[1])*Vv for p_ in P]); hij2=[uvp([(-31,-70),(-23,-70),(-23,-31),(-31,-37)]),uvp([(60.4,-200),(62,-200),(61.6,66),(60.4,66)])]
f=simen*1.0; satG=np.clip(sat(FX,FY,1),0,255); hsat=np.clip((satG[...,1]-np.maximum(satG[...,0],satG[...,2])*1.0)/10,0,1)[...,None]; f=f*(1-hsat)+rumput*hsat*1.0+0
mk=topeng(plaza); 
UU=FX*Uv[0]+FY*Uv[1]; VV=FX*Vv[0]+FY*Vv[1]
jt=((np.abs(((UU/1.0)%1)-.5)>.46)|(np.abs(((VV/1.0)%1)-.5)>.46))*.08; pt_=((np.floor(UU/6)+np.floor(VV/6))%2)[...,None]; pv=(np.array([176,150,130])*(1-pt_)+np.array([190,176,156])*pt_)*(.92+.12*bising(1.6)-jt)[...,None]
f=f*(1-mk)+pv*mk; rm=topeng([uvp([(82.5,-60),(121,-60),(121,-126),(82.5,-126)])]); 
mk=topeng(hj+hij2); f=f*(1-mk)+rumput*mk
# padang di tengah Medan Bandar (hijau pada imej satelit)
mk=topeng(parkir); f=f*(1-mk)+np.array([98,97,96])*(.92+.14*bising(1.8))[...,None]*mk
im=Image.fromarray(np.clip(f,0,255).astype('uint8')); D=ImageDraw.Draw(im); pf2=lambda c:[((x-PX0)/q,(PY1-y)/q) for x,y in np.asarray(c)[:,:2]]
for g in parkir:   # garisan petak kereta
    r_=np.array(g.minimum_rotated_rectangle.exterior.coords); e1,e2=r_[1]-r_[0],r_[2]-r_[1]
    if np.hypot(*e1)<np.hypot(*e2): r_=np.roll(r_[:-1],-1,0); e1,e2=r_[1]-r_[0],r_[2]-r_[1]
    L1,L2=np.hypot(*e1),np.hypot(*e2)
    for off in (.6,L2-5.6):
        for i in range(int(L1/2.6)):
            A=r_[0]+e1/L1*(i*2.6+1)+e2/L2*off; Z=A+e2/L2*5
            if g.contains(Point(*(A+Z)/2)): D.line(pf2([A,Z]),fill=(212,210,200),width=1)
for p,g in sorted(seg,key=lambda e:WD.get(e[0].get('class'),4)):
    c=p.get('class')
    if not g.intersects(ada): continue
    if c not in KAKI: D.line(pf2(g.coords),fill=(150,146,136),width=round((WD.get(c,4)+1.6)/q),joint='curve')
for p,g in sorted(seg,key=lambda e:WD.get(e[0].get('class'),4)):
    c=p.get('class')
    if not g.intersects(ada): continue
    D.line(pf2(g.coords),fill=(176,150,128) if c in KAKI else (88,88,88),width=round((WD.get(c,4)+(.6 if c in KAKI else .4))/q),joint='curve')
for p,g in B:
    if g.intersects(ada): D.polygon(pf2(g.buffer(1.3).exterior.coords),fill=(150,144,132))
f=nd.gaussian_filter(np.array(im).astype(float),(.7,.7,0))*(.94+.12*bising(.9))[...,None]; tb=np.clip(1-np.abs(fd-1.6)/2.4,0,1)[...,None]*.9; f=f*(1-tb)+tebing*tb*(.85+.3*bising(1.3))[...,None]
Image.fromarray(f.clip(0,255).astype('uint8')).save(OUT+'halus.jpg',quality=90); print('halus',im.size,'parkir',len(parkir))
# ---------- bangunan. Tinggi: atribut Overture, bilangan tingkat OSM x 3.3 m, atau anggaran (nama di bawah = anggaran daripada foto dari Menara Alor Setar)
TG={'Wisma Persekutuan Alor Setar':36,'Bangunan KWSP - Peladang':40,'Menara Sentosa':39,'Bangunan Sultan Abdul Halim':47,'Bangunan Tunku UMNO Negeri Kedah':32,'Wisma Negeri':26,'Wisma Negeri Blok B':8,'Aman Central':36,'Plaza Sentosa':16,'Grand Crystal':27,'Star City Hotel':29,'Royale Signature Hotel':33,'City Plaza':38,'Menara Syarikat Air Darul Aman':34,'Sentosa Regency Hotel':26,"Galeri Sultan Abdul Halim Mu'adzam Shah":10,'Balai Seni Negeri':8,'Istana Kota Setar':7,'Bangunan Wan Mat Saman':10,'Pusat Transformasi Bandar Kedah':14,'Pekan Rabu':15,"De' Mall":14,'UKIR Mall':14,'Putra Medical Centre':18,'Pangsapuri Angsana':30,'Kompleks Kristal':20,'OCBC Bank Alor Setar':14,'Perpustakaan Awam Negeri Kedah':16}
rng=np.random.default_rng(1915); out=[];dekat=[]
for p,g in B:
    c=g.centroid; r_=g.minimum_rotated_rectangle
    if r_.geom_type!='Polygon' or at(d,c.x,c.y)<0: continue
    col=sat(np.array([c.x]),np.array([c.y]),1)[0]; r=np.array(r_.exterior.coords); e1=r[1]-r[0];e2=r[2]-r[1];L1,L2=np.hypot(*e1),np.hypot(*e2)
    if L1<L2: e1,e2,L1,L2=e2,e1,L2,L1
    A=g.area; nm=p.get('name'); nf=p.get('num_floors') or (3 if A>900 else 2 if A>220 or rng.random()<.30 else 1); h=TG.get(nm) or p.get('height') or nf*3.5+rng.uniform(0,.9); red=col[0]>col[2]*1.18 and col[0]>75; bright=col.mean()>150; blue=col[2]>col[0]*1.12
    kind=0 if red else 2 if blue else 1 if (bright or h>13) else (0 if rng.random()<.60 else 3); u,v=uv(c)
    if nm in('Balai Seni Negeri','Istana Kota Setar',"Galeri Sultan Abdul Halim Mu'adzam Shah"): kind=0
    if 38>u>16 and v<-90 and v>-155: h,kind=11,1      # kompleks pejabat di selatan masjid
    if A<70 and np.hypot(c.x,c.y)<260: h=min(h,3.2+.4*float(rng.random()))   # pondok dan gerai kecil di sekeliling masjid
    if -45<u<-18 and -58<v<-38: h=3.6                                        # bumbung rendah di tempat letak kereta selatan
    rc=r_.centroid; fill=math.sqrt(A/(L1*L2)); rn=round(float(rng.random()),3); z=float(hz(c.x,c.y)[0])
    if np.hypot(c.x-60,c.y)<430 and (fill<.93 or A>500):   # bangunan dekat: tapak sebenar, bukan segi empat
        s_=g.simplify(.5); P=np.round(np.array(s_.exterior.coords)[:-1],2); P=P if s_.exterior.is_ccw else P[::-1]; dekat.append([P.tolist(),round(z,2),round(h,2),kind,rn,nm or '']); continue
    out.append([round(x_,2) for x_ in (rc.x,rc.y,z,L1*fill,L2*fill,h,math.atan2(e1[1],e1[0]))]+[kind,rn])
json.dump(out,open(OUT+'bangunan.json','w'),separators=(',',':')); json.dump(dekat,open(OUT+'dekat.json','w'),separators=(',',':'),ensure_ascii=False); print('bangunan',len(out),'dekat',len(dekat))
lamps=[]
for p,g in seg:
    k_=p.get('class')
    if k_ in KAKI+('track',) or not k_: continue
    if k_=='service' and not g.intersects(ada): continue
    for i in range(int(g.length//36)):
        s0=g.interpolate(i*36+10); s1=g.interpolate(i*36+12); dx,dy=s1.x-s0.x,s1.y-s0.y; l=math.hypot(dx,dy) or 1; o=WD.get(k_,5)/2+1; x,y=s0.x-dy/l*o,s0.y+dx/l*o
        if X0<x<X1 and Y0<y<Y1:
            if at(d,x,y)>1: lamps.append([round(x,1),round(y,1),round(float(hz(x,y)[0]),1)])
            elif k_ in('trunk','primary','secondary'): lamps.append([round(x,1),round(y,1),4.6])
json.dump(lamps,open(OUT+'lampu.json','w'),separators=(',',':'))
json.dump([[WD.get(p.get('class'),4),np.round(np.array(g.simplify(1).coords)[:,:2],1).tolist()] for p,g in seg if p.get('class') in('trunk','primary','secondary','tertiary') and g.length>120],open(OUT+'jalan.json','w'),separators=(',',':'))
json.dump([[WD.get(p.get('class'),4),np.round(np.array(g.simplify(.4).coords)[:,:2],1).tolist()] for p,g in seg if p.get('class') not in KAKI],open(OUT+'jalan_semua.json','w'),separators=(',',':'))
# ---------- pokok
bm=raster([g.buffer(3.5) for p,g in B]+[g.buffer(WD.get(p.get('class'),4)/2+2.5) for p,g in seg]+[g.buffer(1) for g in parkir]+[g.buffer(3) for p,g in AB if p.get('name') in SENDIRI]); padang=raster([g for p,g in LU if p.get('class') in('pitch',) and g.area>4000]+[uvp([(-60,-90),(62,-90),(62,48),(-60,48)]),uvp([(80,-126),(124,-126),(124,50),(80,50)])])
def ok_(x,y): ix=((x-X0)/S2).astype(int);iy=((y-Y0)/S2).astype(int); return ~bm[iy,ix]&~padang[iy,ix]&(d[iy,ix]>4)
def tree(n,x0,x1,y0,y1,dens):
    x=rng.uniform(x0,x1,n);y=rng.uniform(y0,y1,n); c=sat(x,y,1); g=(c[:,1]>c[:,0]*1.0)&(c[:,1]>c[:,2]*1.02); dark=np.clip((104-c[:,1])/48,0.05,1); ok=g&ok_(x,y)&(rng.random(n)<dark*dens); return x[ok],y[ok],dark[ok],c[ok]
xs,ys,dk,cc=map(np.concatenate,zip(tree(15000,-700,700,-650,700,.95),tree(120000,X0+40,X1-40,Y0+40,Y1-40,.42)))
hgt=np.where(dk>.6,rng.uniform(8,15,len(xs)),rng.uniform(5,10,len(xs))); jenis=(rng.random(len(xs))<.24).astype(float); L=[]
# palma sebaris: median dan tepi jalan utama, bulatan Jam Besar (foto), tebing sungai dekat masjid
for p,g in seg:
    if p.get('class') in('primary','trunk') and np.hypot(g.centroid.x,g.centroid.y)<700:
        for sx in np.arange(6,g.length,17):
            p0,p1=g.interpolate(sx),g.interpolate(min(sx+1,g.length)); tx_,ty_=p1.x-p0.x,p1.y-p0.y; l=math.hypot(tx_,ty_) or 1
            for sg in(-1,1): L.append([p0.x-ty_/l*9.5*sg,p0.y+tx_/l*9.5*sg])
jb=np.array([83.0-1.7,75-2.6]); L+=[(jb+[math.cos(t_)*13,math.sin(t_)*13]).tolist() for t_ in np.arange(8)*math.pi/4+.2]
L=np.array(L); L=L[ok_(L[:,0],L[:,1])|(np.hypot(*(L-jb).T)<14)]; k=[]; 
for i in range(len(L)):
    if all(np.hypot(*(L[i]-L[j]))>7 for j in k): k.append(i)
L=L[k]; xs=np.r_[xs,L[:,0]];ys=np.r_[ys,L[:,1]];hgt=np.r_[hgt,rng.uniform(7,10.5,len(L))];jenis=np.r_[jenis,np.ones(len(L))];cc=np.r_[cc,np.tile([62,92,44],(len(L),1))]
zt=hz(xs,ys)
np.stack([xs,ys,zt,hgt,jenis,cc[:,0]/255,cc[:,1]/255,cc[:,2]/255],1).astype(np.float32).tofile(OUT+'pokok.f32'); print('pokok',len(xs),'palma sebaris',len(L),'lampu',len(lamps))
json.dump({'x0':X0,'x1':X1,'y0':Y0,'y1':Y1,'step':ST,'nx':len(gx),'ny':len(gy),'hx0':PX0,'hx1':PX1,'hy0':PY0,'hy1':PY1,'hs':PS,'hnx':len(hx),'hny':len(hy),'js':250},open(OUT+'meta.json','w'))
f=np.load(G+'far.npz'); hf=sampler(f,1); g=np.arange(-160,161)*250.0; FX,FY=np.meshgrid(g,g); FF=np.maximum(hf(FX,FY)-1.5,-5).astype(np.float32); FF.tofile(OUT+'jauh.f32'); print('jauh',FF.shape,FF.max())
print('terdekat',sorted((round(math.hypot(b[0],b[1])),round(b[5],1)) for b in out)[:8])
