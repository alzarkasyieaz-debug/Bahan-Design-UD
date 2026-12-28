"""Tukar data mentah (Overture/OSM, DEM Terrarium, Sentinel-2) kepada data padat untuk three.js.
Asal koordinat = pusat kubah utama Masjid Sultan Salahuddin Abdul Aziz Shah (UTM 47N E780165.66 N340625.63 = 3.07872 U, 101.52058 T). x=timur, y=utara, meter. Tinggi 0 = paras air Tasik Timur (kira-kira 8 m dari aras laut dalam DEM)."""
import json,sys,math,warnings,numpy as np
warnings.filterwarnings('ignore')
import shapely,pyproj
from shapely.geometry import shape,box,Polygon,Point,LineString
from shapely.strtree import STRtree
from PIL import Image,ImageDraw
from scipy import ndimage as nd
G=sys.argv[1].rstrip('/')+'/'; OUT='data/'
O=(780165.656,340625.631); TR=pyproj.Transformer.from_crs(4326,32647,always_xy=True); INV=pyproj.Transformer.from_crs(32647,4326,always_xy=True)
loc=lambda g: shapely.transform(g,lambda c:np.column_stack(TR.transform(c[:,0],c[:,1]))-np.array(O))
def load(t): return [(p,g) for p,g in ((f['properties'],loc(shape(f['geometry']))) for f in json.load(open(G+t+'.geojson'))['features'] if f['geometry']['type'] in('Polygon','MultiPolygon','LineString')) if not g.is_empty]
X0,X1,Y0,Y1=-2900,2900,-2900,2900; ST=10; LAUT=8.0; TANAH=9.6   # TANAH: halaman masjid kira-kira 9.6 m di atas tasik (DEM di sekeliling masjid: 17-19 m; tasik: 7-9 m)
AZ=math.radians(113.6); Uv=np.array([math.sin(AZ),math.cos(AZ)]); Vv=np.array([-Uv[1],Uv[0]])  # paksi masjid: u = hadapan (ESE), v = NNE
def sampler(f,sig=0):
    H=nd.gaussian_filter(f['H'],sig) if sig else f['H']; z,x0,y0=int(f['z']),int(f['x0']),int(f['y0'])
    def g(X,Y):
        lo,la=INV.transform(np.asarray(X)+O[0],np.asarray(Y)+O[1]); n=2**z*256
        px=(lo+180)/360*n-x0*256-.5; py=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0*256-.5
        return nd.map_coordinates(H,[py,px],order=1,mode='nearest')
    return g
dem=sampler(np.load(G+'dem.npz')); gx=np.arange(X0,X1+1,ST);gy=np.arange(Y0,Y1+1,ST);GX,GY=np.meshgrid(gx,gy)
# ---------- topeng air: tiga tasik Taman Tasik Shah Alam (poligon OSM); kolam lain lebih tinggi daripada paras rujukan dan dibiarkan dalam tekstur satelit
bb=box(X0-300,Y0-300,X1+300,Y1+300); W=[(p,g.buffer(0)) for p,g in load('water') if g.geom_type!='LineString' and p.get('name') in('Tasik Timur','Tasik Tengah','Taman Tasik Shah Alam')]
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
raw=dem(GX,GY)-LAUT; H0=np.clip(nd.gaussian_filter(nd.grey_opening(raw,size=(9,9)),2.6),1.7,300)
UG=GX*Uv[0]+GY*Uv[1]; VG=GX*Vv[0]+GY*Vv[1]; dk=np.hypot(np.maximum(np.maximum(-78-UG,UG-222),0),np.maximum(np.maximum(-128-VG,VG-128),0)); w=1-np.clip(dk/85,0,1); w=w*w*(3-2*w); H0=H0*(1-w)+TANAH*w
def paras(h0,d_): b=np.clip(d_/np.maximum(6.5,h0*3.4),0,1); s=b*b*(3-2*b); return np.where(d_>0,.02+(h0-.02)*s,-np.minimum(-d_*.16,3.5)-.05)
def at(a,X,Y,s=S2):
    r_=nd.map_coordinates(a,[(np.atleast_1d(Y)-Y0)/s,(np.atleast_1d(X)-X0)/s],order=1,mode='nearest'); return r_ if np.ndim(X) else float(r_[0])
H=paras(H0,at(d,GX,GY)).astype(np.float32); H.tofile(OUT+'terrain.f32'); print('julat',H.min(),H.max(),H.shape)
# tampalan halus sekitar masjid dan tebing utara Tasik Timur (2 m)
PX0,PX1,PY0,PY1,PS=-230,250,-250,190,2.0; hx=np.arange(PX0,PX1+.1,PS);hy=np.arange(PY0,PY1+.1,PS);HX,HY=np.meshgrid(hx,hy)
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
SENDIRI=()   # masjid dikenal melalui kedudukan (khas) dan dimodelkan dalam src/
def khas(p,g):
    u,v=uv(g.centroid); return -70<u<146 and -92<v<92   # bangunan utama, serambi, dataran air pancut, kanopi dan empat menara
B=[b for i,b in enumerate(B) if i not in buang and not khas(*b) and (b[1].area>28 or np.hypot(b[1].centroid.x,b[1].centroid.y)<900)]; print('bertindih dibuang',len(buang),'bangunan',len(B))
seg=[(p,g) for p,g in load('segment') if g.geom_type=='LineString' and g.intersects(box(X0,Y0,X1,Y1)) and p.get('subtype')=='road']
rel=[(p,g) for p,g in load('segment') if g.geom_type=='LineString' and g.intersects(box(X0,Y0,X1,Y1)) and p.get('subtype')=='rail']
WD={'motorway':16,'trunk':14,'primary':12,'secondary':10,'tertiary':8,'residential':6,'unclassified':6,'service':4.5,'footway':2,'track':3,'path':2}
KAKI=('footway','path','steps','cycleway','pedestrian')
sm=nd.gaussian_filter(S,(6,6,0)); green=(S[...,1]>S[...,0]*1.05)&(S[...,1]>S[...,2]*1.05); terang=S.min(-1)>150
agak=(np.clip((S[...,1]-np.maximum(S[...,0],S[...,2])*.94)/10,0,1)*np.clip((150-S.max(-1))/30,0,1))[...,None]; kelabu=0.45*sm+0.55*np.array([112,106,92]); base=np.where(green[...,None],S*.95,kelabu*(1-.8*agak)+.8*agak*(S*.5+np.array([40,54,24]))); base=np.where(terang[...,None],np.clip(S*.93,0,238),base)
img=Image.fromarray(np.clip(base,0,255).astype('uint8')); D=ImageDraw.Draw(img); pf=lambda c:[((x-X0)/PX,(Y1-y)/PX) for x,y in np.asarray(c)[:,:2]]
for p,g in B: D.polygon(pf(g.buffer(1.2).exterior.coords),fill=(138,130,112))
for p,g in rel: D.line(pf(g.coords),fill=(122,112,100),width=4)
for kk,col in ((1.8,(150,142,124)),(0,(86,87,90))):
    for p,g in sorted(seg,key=lambda e:WD.get(e[0].get('class'),4)):
        if p.get('class') in KAKI and kk: continue
        D.line(pf(g.coords),fill=col if p.get('class') not in KAKI+('track',) else (172,140,116),width=max(1,round((WD.get(p.get('class'),4)+kk)/PX)),joint='curve')
base2=nd.gaussian_filter(np.array(img).astype(float),(.8,.8,0)); Image.fromarray(base2.astype('uint8')).save(OUT+'tanah.jpg',quality=88); print('tex',img.size)
# ---------- tekstur halus (0.25 m/px): halaman masjid, bulatan air pancut, laman rumput dan tempat letak kereta
q=.25; fx=np.arange(PX0+q/2,PX1,q);fy=np.arange(PY1-q/2,PY0,-q);FX,FY=np.meshgrid(fx,fy); rng=np.random.default_rng(1988)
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
hj=[g for p,g in LU if p.get('class') in('grass','garden','flowerbed') and g.intersects(ada)]
uvp=lambda P:Polygon([np.array(p_[0])*Uv+np.array(p_[1])*Vv for p_ in P])
f=simen*1.0; satG=np.clip(sat(FX,FY,1),0,255); hsat=np.maximum(np.clip((satG[...,1]-np.maximum(satG[...,0],satG[...,2])*.97)/8,0,1),np.clip((165-satG.max(-1))/25,0,1))[...,None]; f=f*(1-hsat)+rumput*hsat
UU=FX*Uv[0]+FY*Uv[1]; VV=FX*Vv[0]+FY*Vv[1]
# kawasan letak kereta dan jalan dalaman: garisan servis OSM dikembangkan lalu ditutup menjadi hamparan tar
sv=[g for p,g in seg if p.get('class') in('service','unclassified','residential') and g.intersects(box(PX0-40,PY0-40,PX1+40,PY1+40))]
bina=uvp([(-47,-60),(-47,60),(-14,60),(-14,86),(14,86),(14,60),(86,60),(86,33),(144,33),(144,-33),(86,-33),(86,-60),(14,-60),(14,-86),(-14,-86),(-14,-60)])
tar=shapely.union_all([g.buffer(5.2) for g in sv]).buffer(5).buffer(-5).difference(bina.buffer(3)); parkir=[g for g in (tar.geoms if hasattr(tar,'geoms') else [tar]) if g.area>60]
lap=uvp([(-52,-65),(-52,65),(-19,65),(-19,91),(19,91),(19,65),(91,65),(100,40),(128,40),(128,-40),(100,-40),(91,-65),(19,-65),(19,-91),(-19,-91),(-19,-65)]); bul=uvp([(173,1.5)]*3) if 0 else Point(*(173*Uv+1.5*Vv)).buffer(45)
mk=topeng(hj+[uvp([(20,66),(90,66),(90,104),(20,104)]),uvp([(20,-66),(90,-66),(90,-82),(20,-82)]),uvp([(-68,-60),(-53,-60),(-53,60),(-68,60)]),uvp([(93,42),(126,42),(126,100),(93,100)]),uvp([(93,-42),(126,-42),(126,-80),(93,-80)])]); f=f*(1-mk)+rumput*mk
mk=topeng(parkir); f=f*(1-mk)+np.array([108,107,106])*(.92+.14*bising(1.8))[...,None]*mk
jt=((np.abs(((UU/1.2)%1)-.5)>.46)|(np.abs(((VV/1.2)%1)-.5)>.46))*.08; pt_=((np.floor(UU/6.6)+np.floor(VV/6.6))%2)[...,None]; pv=(np.array([188,180,170])*(1-pt_)+np.array([204,198,190])*pt_)*(.93+.10*bising(1.6)-jt)[...,None]
mk=topeng([lap]); f=f*(1-mk)+pv*mk
rr=np.hypot(UU-173,VV-1.5); cin=((np.floor(rr/4.4))%2)[...,None]; pv=(np.array([170,150,136])*(1-cin)+np.array([192,180,168])*cin)*(.92+.12*bising(1.6)-jt)[...,None]
mk=topeng([bul]); f=f*(1-mk)+pv*mk
im=Image.fromarray(np.clip(f,0,255).astype('uint8')); D=ImageDraw.Draw(im); pf2=lambda c:[((x-PX0)/q,(PY1-y)/q) for x,y in np.asarray(c)[:,:2]]
petak=[]   # petak letak kereta di kedua-dua sisi lorong servis pendek (kecuali bulatan dan jalan akses panjang)
for g in sv:
    if g.length>190 or g.length<18 or Point(*(173*Uv+1.5*Vv)).distance(g)<52: continue
    for i in range(int(g.length/2.7)):
        a0,a1=g.interpolate(i*2.7+1),g.interpolate(i*2.7+2); dx,dy=a1.x-a0.x,a1.y-a0.y; l=math.hypot(dx,dy) or 1
        for sg in(-1,1):
            nx_,ny_=-dy/l*sg,dx/l*sg; A=(a0.x+nx_*3.1,a0.y+ny_*3.1); Z=(a0.x+nx_*8,a0.y+ny_*8)
            if tar.contains(Point((A[0]+Z[0])/2,(A[1]+Z[1])/2)): D.line(pf2([A,Z]),fill=(205,204,198),width=1); petak.append([round(a0.x+nx_*5.6+dx/l*1.3,1),round(a0.y+ny_*5.6+dy/l*1.3,1),round(math.atan2(ny_,nx_),2)])
json.dump(petak,open(OUT+'petak.json','w'),separators=(',',':')); print('petak kereta',len(petak))
for p,g in sorted(seg,key=lambda e:WD.get(e[0].get('class'),4)):
    c=p.get('class')
    if not g.intersects(ada): continue
    if c not in KAKI: D.line(pf2(g.coords),fill=(150,146,136),width=round((WD.get(c,4)+1.6)/q),joint='curve')
for p,g in sorted(seg,key=lambda e:WD.get(e[0].get('class'),4)):
    c=p.get('class')
    if not g.intersects(ada): continue
    D.line(pf2(g.coords),fill=(182,164,148) if c in KAKI else (88,88,90),width=round((WD.get(c,4)+(.6 if c in KAKI else .4))/q),joint='curve')
for p,g in B:
    if g.intersects(ada): D.polygon(pf2(g.buffer(1.3).exterior.coords),fill=(150,144,132))
f=nd.gaussian_filter(np.array(im).astype(float),(.7,.7,0))*(.94+.12*bising(.9))[...,None]; tb=np.clip(1-np.abs(fd-1.6)/2.4,0,1)[...,None]*.9; f=f*(1-tb)+tebing*tb*(.85+.3*bising(1.3))[...,None]
Image.fromarray(f.clip(0,255).astype('uint8')).save(OUT+'halus.jpg',quality=90); print('halus',im.size,'parkir',len(parkir))
# ---------- bangunan. Tinggi: atribut Overture, bilangan tingkat OSM x 3.4 m, atau anggaran (senarai bernama di bawah)
TG={'Bangunan Sultan Idris Shah':52,'Menara Utara':58,'Menara Selatan':58,'Bangunan Mahkamah Syariah Sultan Idris Shah':20,'Dewan Jamuan Masjid Sultan Salahuddin Abdul Aziz Shah':13,'Bangunan Sultan Salahuddin Abdul Aziz Shah':46,'Bangunan Annex':30,'Dewan Negeri Selangor':22,'Dewan Jubli Perak Sultan Abdul Aziz':20,'Bangunan Darul Ehsan':30,'Wisma MBSA':70,'Majlis Bandaraya Shah Alam':26,'Hotel Mardhiyyah':38,'Wisma Audit Negeri Selangor':22,'Plaza Alam Sentral':34,'Grand Mercure Shah Alam':58,'Menara MRCB':62,'Bank Negara Malaysia':18,'SACC Mall':24,'Anggerik Mall':24,'Plaza Azalea':38,'Plaza Shah Alam':22,'Plaza Masalam':46,'Kompleks PKNS':26,'Galeria SA Sentral':20,'Wisma PKPS':32,'Maybank':22,'Tenaga Nasional Berhad':18,'Wisma TM':20,'Shah Alam Convention Centre':22,"Dato' Menteri":40,'Mahkamah Tinggi & Mahkamah Rendah Shah Alam':26,'Tugu Negeri Selangor':3}
rng=np.random.default_rng(1983); out=[];dekat=[]
for p,g in B:
    c=g.centroid; r_=g.minimum_rotated_rectangle
    if r_.geom_type!='Polygon' or at(d,c.x,c.y)<0: continue
    col=sat(np.array([c.x]),np.array([c.y]),1)[0]; r=np.array(r_.exterior.coords); e1=r[1]-r[0];e2=r[2]-r[1];L1,L2=np.hypot(*e1),np.hypot(*e2)
    if L1<L2: e1,e2,L1,L2=e2,e1,L2,L1
    A=g.area; nm=p.get('name'); nf=p.get('num_floors') or (3 if A>900 else 2 if A>220 or rng.random()<.30 else 1); h=TG.get(nm) or p.get('height') or nf*3.4+rng.uniform(0,.9); red=col[0]>col[2]*1.18 and col[0]>75; bright=col.mean()>150; blue=col[2]>col[0]*1.12
    kind=0 if red else 2 if blue else 1 if (bright or h>13) else (0 if rng.random()<.60 else 3); u,v=uv(c)
    if -20<u<110 and -160<v<-84: h,kind=8.6 if A>1000 else 5.,1        # bangunan tambahan berbumbung putih di selatan masjid (foto udara)
    if A<60 and np.hypot(c.x,c.y)<260: h=min(h,3.2+.4*float(rng.random()))
    rc=r_.centroid; fill=math.sqrt(A/(L1*L2)); rn=round(float(rng.random()),3); z=float(hz(c.x,c.y)[0])
    if np.hypot(c.x-20,c.y)<560 and (fill<.93 or A>500):   # bangunan dekat: tapak sebenar, bukan segi empat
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
bm=raster([g.buffer(3.5) for p,g in B]+[g.buffer(WD.get(p.get('class'),4)/2+2.5) for p,g in seg]+[g.buffer(1) for g in parkir]+[g.buffer(3) for p,g in AB if p.get('name') in SENDIRI]); padang=raster([g for p,g in LU if p.get('class') in('pitch',) and g.area>4000]+[bina.buffer(8),bul.buffer(3),uvp([(-70,-62),(-45,-62),(-45,62),(-70,62)]),uvp([(140,-9),(235,-9),(235,12),(140,12)])])
def ok_(x,y): ix=((x-X0)/S2).astype(int);iy=((y-Y0)/S2).astype(int); return ~bm[iy,ix]&~padang[iy,ix]&(d[iy,ix]>4)
def tree(n,x0,x1,y0,y1,dens):
    x=rng.uniform(x0,x1,n);y=rng.uniform(y0,y1,n); c=sat(x,y,1); g=(c[:,1]>c[:,0]*1.0)&(c[:,1]>c[:,2]*1.02); dark=np.clip((112-c[:,1])/48,0.07,1); ok=g&ok_(x,y)&(rng.random(n)<dark*dens); return x[ok],y[ok],dark[ok],c[ok]
xs,ys,dk,cc=map(np.concatenate,zip(tree(21000,-700,700,-650,700,.95),tree(140000,X0+40,X1-40,Y0+40,Y1-40,.44)))
hgt=np.where(dk>.6,rng.uniform(8,15,len(xs)),rng.uniform(5,10,len(xs))); jenis=(rng.random(len(xs))<.24).astype(float); L=[]
# palma sebaris: tepi jalan utama berhampiran, keliling bulatan air pancut dan sisi serambi (foto)
for p,g in seg:
    if p.get('class') in('primary','trunk','secondary') and np.hypot(g.centroid.x,g.centroid.y)<620:
        for sx in np.arange(6,g.length,19):
            p0,p1=g.interpolate(sx),g.interpolate(min(sx+1,g.length)); tx_,ty_=p1.x-p0.x,p1.y-p0.y; l=math.hypot(tx_,ty_) or 1; o=WD.get(p.get('class'))/2+4
            for sg in(-1,1): L.append([p0.x-ty_/l*o*sg,p0.y+tx_/l*o*sg])
jb=173*Uv+1.5*Vv; khusus=[(u_,sg*72) for u_ in range(24,92,9) for sg in(-1,1)]+[(u_,sg*46) for u_ in(99,108,117,126) for sg in(-1,1)]+[(173+math.cos(t_)*49,1.5+math.sin(t_)*49) for t_ in np.arange(20)*math.pi/10+.157]
K_=[(np.array(Uv)*a_+np.array(Vv)*b_).tolist() for a_,b_ in khusus]; nK=len(K_)
L=np.array(L); L=L[ok_(L[:,0],L[:,1])]; K_=np.array(K_); K_=K_[[not tar.buffer(1).contains(Point(*q_)) for q_ in K_]]; L=np.r_[K_,L]; k=[]; 
for i in range(len(L)):
    if all(np.hypot(*(L[i]-L[j]))>7 for j in k): k.append(i)
L=L[k]; xs=np.r_[xs,L[:,0]];ys=np.r_[ys,L[:,1]];hgt=np.r_[hgt,rng.uniform(7,10.5,len(L))];jenis=np.r_[jenis,np.ones(len(L))];cc=np.r_[cc,np.tile([62,92,44],(len(L),1))]
zt=hz(xs,ys)
np.stack([xs,ys,zt,hgt,jenis,cc[:,0]/255,cc[:,1]/255,cc[:,2]/255],1).astype(np.float32).tofile(OUT+'pokok.f32'); print('pokok',len(xs),'palma sebaris',len(L),'lampu',len(lamps))
json.dump({'x0':X0,'x1':X1,'y0':Y0,'y1':Y1,'step':ST,'nx':len(gx),'ny':len(gy),'hx0':PX0,'hx1':PX1,'hy0':PY0,'hy1':PY1,'hs':PS,'hnx':len(hx),'hny':len(hy),'js':250},open(OUT+'meta.json','w'))
f=np.load(G+'far.npz'); hf=sampler(f,1); g=np.arange(-160,161)*250.0; FX,FY=np.meshgrid(g,g); FF=np.maximum(hf(FX,FY)-LAUT,-7).astype(np.float32); FF.tofile(OUT+'jauh.f32'); print('jauh',FF.shape,FF.max())
print('terdekat',sorted((round(math.hypot(b[0],b[1])),round(b[5],1)) for b in out)[:8])
