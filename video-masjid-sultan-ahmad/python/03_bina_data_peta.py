"""Tukar data mentah (Overture/OSM, DEM Terrarium, Sentinel-2) kepada data padat untuk three.js.
Asal koordinat = pusat dewan solat Masjid Negeri Sultan Ahmad 1, Kuantan (UTM 48N E314316.8 N421081.3 = 3.807970 U, 103.327881 T). x=timur, y=utara, meter. Tinggi 0 = paras Sungai Kuantan."""
import json,sys,math,warnings,numpy as np
warnings.filterwarnings('ignore')
import shapely,pyproj
from shapely.geometry import shape,box,Polygon,Point,LineString
from shapely.strtree import STRtree
from PIL import Image,ImageDraw
from scipy import ndimage as nd
G=sys.argv[1].rstrip('/')+'/'; OUT='data/'
O=(314316.8,421081.3); TR=pyproj.Transformer.from_crs(4326,32648,always_xy=True); INV=pyproj.Transformer.from_crs(32648,4326,always_xy=True); KOTAK=box(103.2979,3.7780,103.3579,3.8380)
loc=lambda g: shapely.transform(g,lambda c:np.column_stack(TR.transform(c[:,0],c[:,1]))-np.array(O))
def load(t):
    L=[]
    for f in json.load(open(G+t+'.geojson'))['features']:
        if f['geometry']['type'] not in('Polygon','MultiPolygon','LineString'): continue
        g=shape(f['geometry'])
        if not KOTAK.contains(box(*g.bounds)): g=(g if g.is_valid else g.buffer(0)).intersection(KOTAK)   # poligon laut dunia dipotong dahulu
        if not g.is_empty: L.append((f['properties'],loc(g)))
    return L
X0,X1,Y0,Y1=-2900,2900,-2900,2900; ST=10; LAUT=0.0; TANAH=4.2   # TANAH: pusat bandar Kuantan di tanah pamah tepi sungai (anggaran; DEM 30 m di sini mengukur bumbung dan pokok, 5-15 m)
AZ=math.radians(112.0); Uv=np.array([math.sin(AZ),math.cos(AZ)]); Vv=np.array([-Uv[1],Uv[0]])  # paksi masjid: u = 112 darjah (menjauhi kiblat 292), v = 22 darjah; -v menghadap Padang MBK 1
def sampler(f,sig=0):
    H=nd.gaussian_filter(f['H'],sig) if sig else f['H']; z,x0,y0=int(f['z']),int(f['x0']),int(f['y0'])
    def g(X,Y):
        lo,la=INV.transform(np.asarray(X)+O[0],np.asarray(Y)+O[1]); n=2**z*256
        px=(lo+180)/360*n-x0*256-.5; py=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0*256-.5
        return nd.map_coordinates(H,[py,px],order=1,mode='nearest')
    return g
# DEM mentah ada sel rosak (hingga -4892 m), dibuang dengan penapis median
DEM=dict(np.load(G+'dem.npz')); DEM['H']=nd.median_filter(np.clip(DEM['H'],-3,600),5); dem=sampler(DEM); gx=np.arange(X0,X1+1,ST);gy=np.arange(Y0,Y1+1,ST);GX,GY=np.meshgrid(gx,gy)
# ---------- topeng air: Sungai Kuantan, Sungai Galing dan laut (poligon OSM)
bb=box(X0-300,Y0-300,X1+300,Y1+300); W=[(p,g.buffer(0)) for p,g in load('water') if g.geom_type!='LineString' and p.get('class') in('ocean','river') and g.intersects(bb) and g.area>3000]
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
# ---------- rupa bumi: tanah pamah. DEM 30 m mengukur bumbung, jadi nilai di bawah 14 m dimampatkan kepada 2.8-4.6 m; bukit sebenar dikekalkan
raw=dem(GX,GY)-LAUT; o_=nd.gaussian_filter(nd.grey_opening(raw,size=(9,9)),3.0); H0=np.clip(2.9+np.clip(o_,0,14)*.12+np.maximum(o_-14,0),2.2,400)
dk=np.maximum(np.hypot(GX+20,GY+60)-330,0); w=1-np.clip(dk/260,0,1); w=w*w*(3-2*w); H0=H0*(1-w)+TANAH*w
def paras(h0,d_): b=np.clip(d_/np.maximum(6.5,h0*3.4),0,1); s=b*b*(3-2*b); return np.where(d_>0,.02+(h0-.02)*s,-np.minimum(-d_*.16,3.5)-.05)
def at(a,X,Y,s=S2):
    r_=nd.map_coordinates(a,[(np.atleast_1d(Y)-Y0)/s,(np.atleast_1d(X)-X0)/s],order=1,mode='nearest'); return r_ if np.ndim(X) else float(r_[0])
H=paras(H0,at(d,GX,GY)).astype(np.float32); H.tofile(OUT+'terrain.f32'); print('julat',H.min(),H.max(),H.shape)
# tampalan halus: laman masjid dan Padang MBK 1 (2 m)
PX0,PX1,PY0,PY1,PS=-250,210,-310,190,2.0; hx=np.arange(PX0,PX1+.1,PS);hy=np.arange(PY0,PY1+.1,PS);HX,HY=np.meshgrid(hx,hy)
Hf=paras(nd.map_coordinates(H0,[(HY-Y0)/ST,(HX-X0)/ST],order=1),at(d,HX,HY))
kas=np.minimum(np.minimum(HX-PX0,PX1-HX),np.minimum(HY-PY0,PY1-HY)); kw=np.clip(kas/10,0,1); Hc=nd.map_coordinates(H,[(HY-Y0)/ST,(HX-X0)/ST],order=1); Hf=(Hf*kw+Hc*(1-kw)).astype(np.float32); Hf.tofile(OUT+'halus.f32')
hs=lambda x,y: nd.map_coordinates(H,[(np.atleast_1d(y)-Y0)/ST,(np.atleast_1d(x)-X0)/ST],order=1,mode='nearest')
def hz(x,y): return np.where((np.asarray(x)>PX0+10)&(np.asarray(x)<PX1-10)&(np.asarray(y)>PY0+10)&(np.asarray(y)<PY1-10),nd.map_coordinates(Hf,[(np.atleast_1d(y)-PY0)/PS,(np.atleast_1d(x)-PX0)/PS],order=1,mode='nearest'),hs(x,y))
# ---------- satelit
s=np.load(G+'tci.npz'); a=np.moveaxis(s['a'],0,2).astype(float); E0,N0=s['tr'][2],s['tr'][5]
def sat(X,Y,order=3,A=a): return np.stack([nd.map_coordinates(A[...,c],[(N0-(np.asarray(Y)+O[1]))/10-.5,(np.asarray(X)+O[0]-E0)/10-.5],order=order,mode='nearest') for c in range(3)],-1)
cx=(np.arange(a.shape[1])+.5)*10+E0-O[0]; cy=N0-(np.arange(a.shape[0])+.5)*10-O[1]; CX,CY=np.meshgrid(cx,cy); dalam=(at(d,CX,CY)<-9)&(CX>X0)&(CX<X1)&(CY>Y0)&(CY<Y1)&(a.sum(-1)<300)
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
LAMAN=Polygon([(-72,-50),(-50,-69),(67,-119),(88,-66),(51,-50),(51,-20),(72,12),(72,36),(56,40),(22,58),(-10,84),(-50,12),(-62,2)])   # sempadan laman masjid (guna tanah "religious" OSM), paksi u,v
def khas(p,g):
    u,v=uv(g.centroid); osm=(p.get('src') or '').startswith('Open')
    if np.hypot(u-127,v+424)<32: return True      # Menara Kuantan 188 dimodelkan dalam src/dunia.js
    if LAMAN.contains(Point(u,v)) and p.get('name')!='Wisma TM': return True      # masjid, gerai klinik dan menara loceng (dimodelkan dalam src/)
    return not osm and np.hypot(u,v)<330 and (g.area<130 or any(g.distance(q)<2.5 for q in DEKAT_OSM))   # kesan pembelajaran mesin pada pokok, khemah dan kereta di kawasan yang sudah dipetakan OSM
DEKAT_OSM=[g for p,g in AB if (p.get('src') or '').startswith('Open') and g.centroid.distance(Point(0,0))<380]
B=[b for i,b in enumerate(B) if i not in buang and not khas(*b) and (b[1].area>28 or np.hypot(b[1].centroid.x,b[1].centroid.y)<900)]; print('bertindih dibuang',len(buang),'bangunan',len(B))
seg=[(p,g) for p,g in load('segment') if g.geom_type=='LineString' and g.intersects(box(X0,Y0,X1,Y1)) and p.get('subtype')=='road']
def anjak(p,g):   # hujung timur Jalan Masjid dalam OSM terlalu rapat ke masjid berbanding foto udara 2024: dianjak 4.5 m ke arah padang
    if p.get('name')!='Jalan Masjid': return g
    c=np.array(g.coords)[:,:2]; u_=c@Uv; v_=c@Vv; w_=np.clip((u_+66)/16,0,1)[:,None]*((v_<-60)&(u_<80))[:,None]; return LineString(c+w_*4.5*(np.array(Uv)*-.3904+np.array(Vv)*-.9207))
seg=[(p,anjak(p,g)) for p,g in seg]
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
# jalur di hadapan masjid diukur daripada foto udara: s_ = sepanjang Jalan Masjid, t_ = jarak ke arah padang
JL=np.array([-50.,-69.]); JA=np.array([.9207,-.3904]); JN=np.array([-.3904,-.9207]); jl=lambda s_,t_: tuple(JL+JA*s_+JN*t_)
SS=(UU-JL[0])*JA[0]+(VV-JL[1])*JA[1]; TT_=(UU-JL[0])*JN[0]+(VV-JL[1])*JN[1]
HDP=uvp([jl(-6,-12),jl(125,-12),jl(125,26),jl(-6,26)])   # dataran hadapan berturap bata, bukan tar: garisan Jalan Masjid dipotong di sini
segF=[(p,h) for p,g in seg for h in ((lambda k:[q for q in (k.geoms if hasattr(k,'geoms') else [k]) if q.geom_type=='LineString' and q.length>1])(g.difference(HDP)) if p.get('name')=='Jalan Masjid' else [g])]
sv=[g for p,g in seg if p.get('class') in('service','unclassified','residential') and g.intersects(box(PX0-40,PY0-40,PX1+40,PY1+40))]
LAMAN_=uvp(list(LAMAN.exterior.coords)[:-1]); DEWAN=uvp([(-48,-40),(-30,-46),(-14,-57),(27,-71),(36,-69),(52,-31),(51,10),(70,10),(70,33),(18,57),(-16,63),(-25,46),(-31,24),(-44,16),(-44,-18)])
PK=[g for p,g in INF if p.get('class')=='parking' and g.geom_type=='Polygon' and g.intersects(ada)]   # kawasan letak kereta OSM
padangP=uvp([(-87,-86),(-128,-174),(-136,-172),(-174,-252),(-77,-295),(-43,-262),(17,-123),(-69,-85)]); tar=shapely.union_all([g.buffer(.5) for g in PK]); parkir=[g for g in (tar.geoms if hasattr(tar,'geoms') else [tar]) if g.area>60]
mk=topeng([padangP]); garis_=.95+.07*(((FX*.34+FY*.94)/9%1)>.5)[...,None]; f=f*(1-mk)+np.array([104,128,56])*(.84+.30*bising(.8)+.16*(n1-.5))[...,None]*garis_*mk
mk=topeng([uvp([(-44,-218),(-36,-214),(0,-141),(-91,-100),(-97,-113),(-30,-147)])])*.28; f=f*(1-mk)+np.array([150,138,96])*(.9+.2*bising(2))[...,None]*mk
mk=topeng(parkir); f=f*(1-mk)+np.array([112,111,109])*(.92+.14*bising(1.8))[...,None]*mk
# laman masjid: turapan kelabu muda, bata merah bercorak di hadapan, taman di barat daya
pv=(np.array([172,166,156]))*(.90+.13*bising(1.6)-.07*((np.abs(((SS/.9)%1)-.5)>.46)|(np.abs(((TT_/.9)%1)-.5)>.46)))[...,None]
bt=(np.array([166,124,110]))*(.86+.20*bising(.7)+.10*((np.floor(SS/1.6)+np.floor(TT_/1.6))%2))[...,None]
mk=topeng([LAMAN_]); f=f*(1-mk)+pv*mk
mk=topeng([uvp([jl(-4,-9),jl(128,-9),jl(128,23),jl(4,23)])]); f=f*(1-mk)+bt*mk
mk=topeng([uvp([(-60,2),(-69,-48),(-50,-66),(-33,-50),(-50,-40),(-50,8)]),uvp([jl(0,23),jl(118,23),jl(118,31),jl(0,31)]),uvp([(-50,20),(-36,20),(-29,42),(-26,62),(-20,72),(-27,76)])]); f=f*(1-mk)+rumput*mk
mk=topeng([uvp([(-58,-30),(-54,-32),(-34,-52),(-38,-56)])]); f=f*(1-mk)+bt*mk
mk=topeng([DEWAN.buffer(2.2)]); f=f*(1-mk)+pv*1.03*mk
im=Image.fromarray(np.clip(f,0,255).astype('uint8')); D=ImageDraw.Draw(im); pf2=lambda c:[((x-PX0)/q,(PY1-y)/q) for x,y in np.asarray(c)[:,:2]]
petak=[]; en=lambda p_: np.array(Uv)*p_[0]+np.array(Vv)*p_[1]
def tambah(c_,a_,garis=True):   # satu petak 2.6 x 5 m, a_ = arah kereta (x timur, y utara)
    petak.append([round(float(c_[0]),1),round(float(c_[1]),1),round(a_,2)])
    if garis:
        h_=np.array([math.cos(a_),math.sin(a_)]); k_=np.array([-h_[1],h_[0]])
        for sg in(-1,1): D.line(pf2([c_+k_*1.32*sg-h_*2.6,c_+k_*1.32*sg+h_*2.6]),fill=(214,208,196),width=1)
aN=math.atan2(*(en(JN)[::-1]))
for t_,s0,s1 in((-4.2,6,46),(-4.2,64,104),(12.3,8,112),(17.8,8,112)):      # tiga baris kereta di hadapan masjid (foto 2024)
    for k_ in range(int((s1-s0)/2.7)): tambah(en(jl(s0+k_*2.7,t_)),aN)
for i_ in range(9): tambah(en((-80+i_*2.9,-82+i_*.3)),aN)
for i_ in range(38):                               # petak tepi Jalan Bank di utara masjid (foto udara lama)
    t_=i_/38; p_=np.array([104-96*t_,26.5+43.3*t_]); 
    if not DEWAN.buffer(3.4).contains(Point(*en(p_))): tambah(en(p_),math.atan2(*(en(np.array([.411,.912]))[::-1])))
for g in PK:                                       # petak dalam kawasan letak kereta OSM: baris selari dengan sisi terpanjang
    r_=np.array(g.minimum_rotated_rectangle.exterior.coords); e1=r_[1]-r_[0]; e2=r_[2]-r_[1]
    if np.hypot(*e1)<np.hypot(*e2): r_=r_[1:]; e1,e2=e2,(r_[2]-r_[1] if len(r_)>2 else -e1)
    L1=np.hypot(*e1); e1=e1/L1; e2=np.array([-e1[1],e1[0]]); c0=np.array(g.centroid.coords[0]); G_=g.buffer(-2.2)
    for rw in np.arange(-60,61,8.2):
        for j_ in range(-45,46):
            c_=c0+e2*rw+e1*(j_*2.7)
            if G_.contains(Point(*c_)) and not DEWAN.buffer(4).contains(Point(*c_)): tambah(c_,math.atan2(e2[1],e2[0]))
json.dump(petak,open(OUT+'petak.json','w'),separators=(',',':')); print('petak kereta',len(petak))
for p,g in sorted(segF,key=lambda e:WD.get(e[0].get('class'),4)):
    c=p.get('class')
    if not g.intersects(ada): continue
    if c not in KAKI: D.line(pf2(g.coords),fill=(150,146,136),width=round((WD.get(c,4)+1.6)/q),joint='curve')
for p,g in sorted(segF,key=lambda e:WD.get(e[0].get('class'),4)):
    c=p.get('class')
    if not g.intersects(ada): continue
    D.line(pf2(g.coords),fill=(182,164,148) if c in KAKI else (88,88,90),width=round((WD.get(c,4)+(.6 if c in KAKI else .4))/q),joint='curve')
for p,g in B:
    if g.intersects(ada): D.polygon(pf2(g.buffer(1.3).exterior.coords),fill=(150,144,132))
f=nd.gaussian_filter(np.array(im).astype(float),(.7,.7,0))*(.94+.12*bising(.9))[...,None]; tb=np.clip(1-np.abs(fd-1.6)/2.4,0,1)[...,None]*.9; f=f*(1-tb)+tebing*tb*(.85+.3*bising(1.3))[...,None]
Image.fromarray(f.clip(0,255).astype('uint8')).save(OUT+'halus.jpg',quality=90); print('halus',im.size,'parkir',len(parkir))
# ---------- bangunan. Tinggi: atribut Overture, bilangan tingkat OSM x 3.4 m, atau anggaran (senarai bernama di bawah)
# tinggi: atribut OSM/Overture dahulu; yang bertanda * diukur daripada foto 2024 melalui kamera yang diselesaikan (README); selebihnya anggaran
# Merdeka Residensi (kemudiannya 33 tingkat) masih dalam pembinaan pada foto Mei 2024, kira-kira 36 m; model mengikut rupa 2024
TG={'Wisma Sri Pahang':29.6,'Blok C Wisma Sri Pahang':12,'Wisma Persekutuan':47,'Dewan Undangan Negeri Pahang':18,'Wisma TM':16.5,'Mahkota Square':20,'Blok D':10,'UMNO Kuantan':16,'Merdeka Residensi':36,'Hotel Grand Continental':32,'Berjaya Megamall':30,'Kuantan Parade':22,'Kompleks Teruntum':30,'Shahzan Hotel':34,'Mega View Hotel':38,'Hotel Sentral Kuantan':32,'Bangunan LKNP':20,'Seasons View Hotel':24,'Kuantan Plaza':24,'Bangunan PKNP':26,'Pejabat Pos Besar Kuantan':14,'Muzium Tunku Azizah':9,'Museum of Contemporary Art (MOCA)':9,'Muzium Kesenian Pahang':9,'Pejabat Warden Pelancongan':4}
KED={(36,118):51.4,(33,234):36,(-69,341):22.4,(-83,288):10,(97,14):19,(-133,151):18,(138,-54):11}   # bangunan tanpa nama: kedudukan pusat (u,v)
WARNA={'Wisma Sri Pahang':('#8b8d8c','#55585a',1),'Wisma Persekutuan':('#d8c48c','#8f8d86',1),'Mahkota Square':('#d8a392','#3f8a76',2),'Wisma TM':('#dfe3df','#5b564d',3),'Merdeka Residensi':('#e4e6e6','#9aa0a3',0),'Hotel Grand Continental':('#e6cf6a','#a06a4a',0),'Pejabat Pos Besar Kuantan':('#d9d6cd','#8a8a86',0),'Muzium Tunku Azizah':('#e6dfcf','#7c4a38',2)}
WKED={(36,118):('#eceded','#a8a6a0',4),(33,234):('#e6ebf0','#4a6fae',1),(97,14):('#c6c9c8','#8f9497',1)}
rng=np.random.default_rng(1900); out=[];dekat=[]
for p,g in B:
    c=g.centroid; r_=g.minimum_rotated_rectangle
    if r_.geom_type!='Polygon' or at(d,c.x,c.y)<0: continue
    col=sat(np.array([c.x]),np.array([c.y]),1)[0]; r=np.array(r_.exterior.coords); e1=r[1]-r[0];e2=r[2]-r[1];L1,L2=np.hypot(*e1),np.hypot(*e2)
    if L1<L2: e1,e2,L1,L2=e2,e1,L2,L1
    A=g.area; nm=p.get('name'); nf=p.get('num_floors') or (3 if A>900 else 2 if A>220 or rng.random()<.30 else 1); u,v=uv(c); kd=next((k_ for k_ in KED if math.hypot(u-k_[0],v-k_[1])<4),None); h=KED.get(kd) or TG.get(nm) or p.get('height') or nf*3.4+rng.uniform(0,.9); red=col[0]>col[2]*1.18 and col[0]>75; bright=col.mean()>150; blue=col[2]>col[0]*1.12
    kind=0 if red else 2 if blue else 1 if (bright or h>13) else (0 if rng.random()<.60 else 3); u,v=uv(c)
    if A<60 and np.hypot(c.x,c.y)<260: h=min(h,3.2+.4*float(rng.random()))
    rc=r_.centroid; fill=math.sqrt(A/(L1*L2)); rn=round(float(rng.random()),3); z=float(hz(c.x,c.y)[0])
    if np.hypot(c.x,c.y)<560 and (fill<.93 or A>350 or nm):   # bangunan dekat: tapak sebenar, bukan segi empat
        s_=g.simplify(.5); P=np.round(np.array(s_.exterior.coords)[:-1],2); P=P if s_.exterior.is_ccw else P[::-1]; wr=WARNA.get(nm) or next((WKED[k_] for k_ in WKED if math.hypot(u-k_[0],v-k_[1])<4),None); dekat.append([P.tolist(),round(z,2),round(h,2),kind,rn,nm or '',wr]); continue
    out.append([round(x_,2) for x_ in (rc.x,rc.y,z,L1*fill,L2*fill,h,math.atan2(e1[1],e1[0]))]+[kind,rn])
json.dump(out,open(OUT+'bangunan.json','w'),separators=(',',':')); json.dump(dekat,open(OUT+'dekat.json','w'),separators=(',',':'),ensure_ascii=False); print('bangunan',len(out),'dekat',len(dekat))
lamps=[]
for p,g in seg:
    k_=p.get('class')
    if k_ in KAKI+('track',) or not k_: continue
    if k_=='service' and (not g.intersects(ada) or g.distance(Point(0,0))<60): continue   # laman masjid ada tiang lampunya sendiri
    for i in range(int(g.length//36)):
        s0=g.interpolate(i*36+10); s1=g.interpolate(i*36+12); dx,dy=s1.x-s0.x,s1.y-s0.y; l=math.hypot(dx,dy) or 1; o=WD.get(k_,5)/2+1; x,y=s0.x-dy/l*o,s0.y+dx/l*o
        if X0<x<X1 and Y0<y<Y1:
            if at(d,x,y)>1: lamps.append([round(x,1),round(y,1),round(float(hz(x,y)[0]),1)])
            elif k_ in('trunk','primary','secondary'): lamps.append([round(x,1),round(y,1),4.6])
json.dump(lamps,open(OUT+'lampu.json','w'),separators=(',',':'))
json.dump([[WD.get(p.get('class'),4),np.round(np.array(g.simplify(1).coords)[:,:2],1).tolist()] for p,g in seg if p.get('class') in('trunk','primary','secondary','tertiary') and g.length>120],open(OUT+'jalan.json','w'),separators=(',',':'))
json.dump([[WD.get(p.get('class'),4),np.round(np.array(g.simplify(.4).coords)[:,:2],1).tolist()] for p,g in segF if p.get('class') not in KAKI],open(OUT+'jalan_semua.json','w'),separators=(',',':'))
# ---------- pokok
bm=raster([g.buffer(3.5) for p,g in B]+[g.buffer(WD.get(p.get('class'),4)/2+2.5) for p,g in seg]+[g.buffer(1) for g in parkir]+[g.buffer(3) for p,g in AB if p.get('name') in SENDIRI]); padang=raster([g for p,g in LU if p.get('class') in('pitch',) and g.area>1500]+[padangP.buffer(1),LAMAN_.buffer(1),tar.buffer(-1),uvp([jl(-6,-10),jl(126,-10),jl(126,24),jl(-6,24)])])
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
# pokok besar sebenar: pangkal (u,v) dan tinggi diunjur daripada foto udara 2024
FOTO=[(-90.8,-17,14.4),(-80.7,-24.2,15.6),(-71,-33.1,13),(-69,-20.6,16.3),(-72.7,7,11.7),(-71.5,23.2,6.5),(-60,19.5,8.7),(-49,31,7.2),(-30.2,142,11.7),(-61.9,120.6,11.8),(13.7,124,7.4),(36.4,96,10.5),(46.2,87.2,12.9),(56,86,12.1),(3.8,-81.3,16.8),(10.9,-86.1,22),(-22.8,-77,5.7),(16.2,-78.7,5.4),(-1.3,-79.8,6.1),(36,-124.3,12.4),(53.5,-118.6,7.3),(75,-88,8.6),(41.5,-94.4,4.5),(-82.7,-56.4,5.6),(-78.9,-56.4,5)]
FOTO+=[(135-133*t_,21+60*t_+7.5,9.5+2*(i_%3)) for i_,t_ in enumerate(np.linspace(.06,.94,11))]+[(-66+i_,-58+i_*9,5+i_%3) for i_ in (1,3,5)]+[(-52,40+i_*9,5.5+i_%2) for i_ in range(4)]+[(-34,68,6),(-58,-20,7),(-56,-6,6)]   # deretan pokok di Jalan Bank dan taman sisi kiblat (foto udara lama)
K_=np.array([np.array(Uv)*a_+np.array(Vv)*b_ for a_,b_,_ in FOTO]); nK=len(K_)
L=np.array(L); L=L[ok_(L[:,0],L[:,1])]; L=np.r_[K_,L]; k=[]
for i in range(len(L)):
    if i<nK or all(np.hypot(*(L[i]-L[j]))>7 for j in k): k.append(i)
L=L[k]; n2=len(L)-nK; xs=np.r_[xs,L[:,0]];ys=np.r_[ys,L[:,1]];hgt=np.r_[hgt,[h_ for *_,h_ in FOTO],rng.uniform(7,10.5,n2)];jenis=np.r_[jenis,np.zeros(nK),(rng.random(n2)<.45).astype(float)];cc=np.r_[cc,np.tile([62,92,44],(len(L),1))]
zt=hz(xs,ys)
np.stack([xs,ys,zt,hgt,jenis,cc[:,0]/255,cc[:,1]/255,cc[:,2]/255],1).astype(np.float32).tofile(OUT+'pokok.f32'); print('pokok',len(xs),'palma sebaris',len(L),'lampu',len(lamps))
json.dump({'x0':X0,'x1':X1,'y0':Y0,'y1':Y1,'step':ST,'nx':len(gx),'ny':len(gy),'hx0':PX0,'hx1':PX1,'hy0':PY0,'hy1':PY1,'hs':PS,'hnx':len(hx),'hny':len(hy),'js':250},open(OUT+'meta.json','w'))
f=np.load(G+'far.npz'); hf=sampler(f,1); g=np.arange(-160,161)*250.0; FX,FY=np.meshgrid(g,g); FF=np.maximum(hf(FX,FY)-LAUT,-7).astype(np.float32); FF.tofile(OUT+'jauh.f32'); print('jauh',FF.shape,FF.max())
print('terdekat',sorted((round(math.hypot(b[0],b[1])),round(b[5],1)) for b in out)[:8])
# ---------- jalan bernama yang dilalui kereta bergerak (paksi OSM digabung)
from shapely.ops import linemerge
R_=[]
for nm,kl in(('Jalan Mahkota','trunk'),('Jalan Besar','trunk'),('Jalan Masjid','unclassified'),('Jalan Bank','unclassified'),('Jalan Gambut','tertiary')):
    L_=[g for p,g in seg if p.get('name')==nm and p.get('class')==kl and g.distance(Point(0,0))<900]; m_=linemerge(L_) if len(L_)>1 else L_[0]; m_=max(m_.geoms,key=lambda g:g.length) if hasattr(m_,'geoms') else m_
    R_.append([nm,WD.get(kl,4),np.round(np.array(m_.simplify(.3).coords)[:,:2],1).tolist()])
json.dump(R_,open(OUT+'rantai.json','w'),separators=(',',':')); print('rantai',[(a,len(c)) for a,b,c in R_])
