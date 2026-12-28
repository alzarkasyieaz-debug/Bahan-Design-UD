"""Tukar data mentah (Overture/OSM, DEM Terrarium, Sentinel-2) kepada data padat untuk three.js.
Asal koordinat = pusat kubah utama Masjid Kristal, Pulau Wan Man (UTM 48N E291736.76 N588606.0 = 5.32228 U, 103.12067 T). x=timur, y=utara, meter. Tinggi 0 = paras air Sungai Terengganu."""
import json,sys,math,warnings,numpy as np
warnings.filterwarnings('ignore')
import shapely,pyproj
from shapely.geometry import shape,box,Polygon,Point,LineString
from shapely.strtree import STRtree
from PIL import Image,ImageDraw
from scipy import ndimage as nd
G=sys.argv[1].rstrip('/')+'/'; OUT='data/'
O=(291736.76,588606.0); TR=pyproj.Transformer.from_crs(4326,32648,always_xy=True); INV=pyproj.Transformer.from_crs(32648,4326,always_xy=True)
loc=lambda g: shapely.transform(g,lambda c:np.column_stack(TR.transform(c[:,0],c[:,1]))-np.array(O))
load=lambda t:[(f['properties'],loc(shape(f['geometry']))) for f in json.load(open(G+t+'.geojson'))['features'] if f['geometry']['type'] in('Polygon','MultiPolygon','LineString')]
load=(lambda L:lambda t:[(p,g) for p,g in L(t) if not g.is_empty])(load)
X0,X1,Y0,Y1=-2800,2940,-2400,2700; ST=10
AZ=math.radians(22.5); Uv=np.array([math.cos(AZ),-math.sin(AZ)]); Vv=np.array([math.sin(AZ),math.cos(AZ)])  # paksi masjid: u menjauhi kiblat (ESE), v = NNE
def sampler(f,sig=0):
    H=nd.gaussian_filter(f['H'],sig) if sig else f['H']; z,x0,y0=int(f['z']),int(f['x0']),int(f['y0'])
    def g(X,Y):
        lo,la=INV.transform(np.asarray(X)+O[0],np.asarray(Y)+O[1]); n=2**z*256
        px=(lo+180)/360*n-x0*256-.5; py=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0*256-.5
        return nd.map_coordinates(H,[py,px],order=1,mode='nearest')
    return g
dem=sampler(np.load(G+'dem.npz')); gx=np.arange(X0,X1+1,ST);gy=np.arange(Y0,Y1+1,ST);GX,GY=np.meshgrid(gx,gy)
# ---------- topeng air: poligon OSM (Sungai Terengganu, kolam taman, laut)
bb=box(X0-300,Y0-300,X1+300,Y1+300); W=[(p,g.buffer(0)) for p,g in load('water') if g.geom_type!='LineString']
laut=shapely.union_all([g.intersection(bb) for p,g in W if p.get('class')=='ocean']); lain=shapely.union_all([g.intersection(bb) for p,g in W if p.get('class')!='ocean' and g.intersects(bb)])
S2=2.5
def raster(gs,step=S2,x0=X0,x1=X1,y0=Y0,y1=Y1):
    im=Image.new('L',(int((x1-x0)/step)+1,int((y1-y0)/step)+1)); D=ImageDraw.Draw(im); f=lambda c:[((x-x0)/step,(y-y0)/step) for x,y in np.asarray(c)[:,:2]]
    for g in gs:
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type=='Polygon':
                D.polygon(f(q.exterior.coords),fill=255)
                for r in q.interiors: D.polygon(f(r.coords),fill=0)
    return np.array(im)>127
air=raster([lain]);lt=raster([laut]); R=air|lt
def sdf(m,s): return nd.distance_transform_edt(~m)*s-nd.distance_transform_edt(m)*s   # + darat, - air
d=nd.gaussian_filter(sdf(R,S2),1.2); dl=sdf(lt,S2)
KOL=[g for p,g in W if p.get('class') in('pond','water','lake')]; lag=raster(KOL); lagun_poly=sorted([g for g in KOL if g.contains(Point(-346,-177)) or g.distance(Point(-346,-177))<60],key=lambda g:-g.area)   # kolam Taman Tamadun Islam
# ---------- rupa bumi
raw=dem(GX,GY); rendah=nd.gaussian_filter(nd.minimum_filter(np.clip(raw,0,400),7),4); bukit=nd.gaussian_filter(np.clip(raw,0,400),1.6)-3
k=np.clip((nd.gaussian_filter(np.clip(raw,0,400),4)-13)/9,0,1); H0=np.clip(rendah*(1-k)+bukit*k,2.4,None); H0=np.where(k>0,H0,np.minimum(H0,6.5))
rr=np.hypot((GX+250)*.62,GY+110); w=1/(1+np.exp((rr-230)/18)); H0=H0*(1-w)+2.2*w      # Pulau Wan Man: tambakan rata, kira-kira 1 m di bawah dek masjid
def paras(h0,d_,dl_):
    lebar=5.5+34*np.exp(-np.maximum(dl_,0)/45); b=np.clip(d_/lebar,0,1); s=b*b*(3-2*b)
    return np.where(d_>0,.02+(h0-.02)*s,-np.minimum(-d_*.16,4)-.05)
def at(a,X,Y,s=S2):
    r_=nd.map_coordinates(a,[(np.atleast_1d(Y)-Y0)/s,(np.atleast_1d(X)-X0)/s],order=1,mode='nearest'); return r_ if np.ndim(X) else float(r_[0])
H=paras(H0,at(d,GX,GY),at(dl,GX,GY)).astype(np.float32); H.tofile(OUT+'terrain.f32'); print('julat',H.min(),H.max(),H.shape)
# tampalan halus hujung timur Pulau Wan Man (2.5 m)
PX0,PX1,PY0,PY1,PS=-430,130,-330,60,2.5; hx=np.arange(PX0,PX1+.1,PS);hy=np.arange(PY0,PY1+.1,PS);HX,HY=np.meshgrid(hx,hy)
Hf=paras(nd.map_coordinates(H0,[(HY-Y0)/ST,(HX-X0)/ST],order=1),at(d,HX,HY),at(dl,HX,HY)); 
kas=np.minimum(np.minimum(HX-PX0,PX1-HX),np.minimum(HY-PY0,PY1-HY)); kw=np.clip(kas/10,0,1); Hc=nd.map_coordinates(H,[(HY-Y0)/ST,(HX-X0)/ST],order=1); Hf=(Hf*kw+Hc*(1-kw)).astype(np.float32); Hf.tofile(OUT+'halus.f32')
hs=lambda x,y: nd.map_coordinates(H,[(np.atleast_1d(y)-Y0)/ST,(np.atleast_1d(x)-X0)/ST],order=1,mode='nearest')
# ---------- satelit
s=np.load(G+'tci.npz'); a=np.moveaxis(s['a'],0,2).astype(float); E0,N0=s['tr'][2],s['tr'][5]
def sat(X,Y,order=3,A=a): return np.stack([nd.map_coordinates(A[...,c],[(N0-(np.asarray(Y)+O[1]))/10-.5,(np.asarray(X)+O[0]-E0)/10-.5],order=order,mode='nearest') for c in range(3)],-1)
# warna badan air: isi piksel darat dengan air terdekat, supaya tebing tidak bocor
cx=(np.arange(a.shape[1])+.5)*10+E0-O[0]; cy=N0-(np.arange(a.shape[0])+.5)*10-O[1]; CX,CY=np.meshgrid(cx,cy); dalam=(at(d,CX,CY)<-9)&(CX>X0)&(CX<X1)&(CY>Y0)&(CY<Y1)&(a.sum(-1)<330)
med=np.stack([nd.median_filter(np.where(dalam,a[...,c],np.nan_to_num(np.median(a[...,c][dalam]))),41) for c in range(3)],-1); dalam&=(np.abs(a-med).max(-1)<16)&(np.abs(a-np.median(a[dalam],0)).max(-1)<42)   # buang jambatan, bot dan beting daripada warna air
ix=nd.distance_transform_edt(~dalam,return_distances=False,return_indices=True); Aw=np.stack([nd.gaussian_filter(a[...,c][ix[0],ix[1]],3.2) for c in range(3)],-1)
wx=np.arange(X0+4,X1,8);wy=np.arange(Y1-4,Y0,-8);WX,WY=np.meshgrid(wx,wy); Image.fromarray(np.clip(sat(WX,WY,1,Aw)*1.9,0,255).astype('uint8')).save(OUT+'warna_air.jpg',quality=92)
dd=np.clip(d/40,-1,1)*127+128; ls=nd.gaussian_filter(lt.astype(float),4)*255; lgm=nd.gaussian_filter(lag.astype(float),2)*255; Image.fromarray(np.stack([dd,ls,lgm],-1).astype('uint8')[::-1]).save(OUT+'air.png')
PX=2; tx=np.arange(X0+PX/2,X1,PX);ty=np.arange(Y1-PX/2,Y0,-PX);TX,TY=np.meshgrid(tx,ty); S=np.clip(sat(TX,TY),0,255)
AB=load('building'); B=[(p,g) for p,g in AB if g.is_valid and g.geom_type=='Polygon' and g.area>12 and box(X0+60,Y0+60,X1-60,Y1-60).contains(g.centroid)]
B.sort(key=lambda e:(-(1 if (e[0].get('src') or '').startswith('Open') else 0),-e[1].area)); T_=STRtree([g for _,g in B]); buang=set()
for i,(p,g) in enumerate(B):
    if i in buang: continue
    for j in T_.query(g):
        if j>i and j not in buang and B[j][1].intersection(g).area>.45*min(B[j][1].area,g.area): buang.add(int(j))
tapak=lambda q:(-39<np.array([q.x,q.y])@Uv<41) and (-68<np.array([q.x,q.y])@Vv<32)   # masjid dan bangunan masuk dimodelkan sendiri
B=[b for i,b in enumerate(B) if i not in buang and not tapak(b[1].centroid) and not (b[0].get('height') or 0)>80 and (b[1].area>28 or np.hypot(b[1].centroid.x,b[1].centroid.y)<900)]; print('bertindih dibuang',len(buang),'bangunan',len(B))
seg=[(p,g) for p,g in load('segment') if g.geom_type=='LineString' and g.intersects(box(X0,Y0,X1,Y1)) and p.get('subtype')=='road']
WD={'trunk':14,'primary':12,'secondary':10,'tertiary':8,'residential':6,'unclassified':6,'service':4.5,'footway':2,'track':3,'path':2}
pasir=[g for p,g in load('land') if p.get('class')=='beach']
sm=nd.gaussian_filter(S,(6,6,0)); green=(S[...,1]>S[...,0]*1.05)&(S[...,1]>S[...,2]*1.05); terang=S.min(-1)>150
base=np.where(green[...,None],S*.95,0.45*sm+0.55*np.array([112,106,92])); base=np.where(terang[...,None],np.clip(S*.93,0,238),base)
dT=at(d,TX,TY); dlT=at(dl,TX,TY); pas=np.clip(1-np.abs(dlT-14)/26,0,1)[...,None]; base=base*(1-pas)+np.array([232,214,178])*pas   # jalur pasir di tepi laut
img=Image.fromarray(np.clip(base,0,255).astype('uint8')); D=ImageDraw.Draw(img); pf=lambda c:[((x-X0)/PX,(Y1-y)/PX) for x,y in np.asarray(c)[:,:2]]
for g in pasir:
    for q in (g.geoms if hasattr(g,'geoms') else [g]): D.polygon(pf(q.exterior.coords),fill=(234,218,184))
for p,g in B: D.polygon(pf(g.buffer(1.2).exterior.coords),fill=(138,130,112))
for kk,col in ((1.8,(150,142,124)),(0,(86,87,90))):
    for p,g in sorted(seg,key=lambda e:WD.get(e[0].get('class'),4)):
        if p.get('class') in('footway','path') and kk: continue
        D.line(pf(g.coords),fill=col if p.get('class') not in('footway','track','path') else (172,140,116),width=max(1,round((WD.get(p.get('class'),4)+kk)/PX)),joint='curve')
base2=nd.gaussian_filter(np.array(img).astype(float),(.8,.8,0)); Image.fromarray(base2.astype('uint8')).save(OUT+'tanah.jpg',quality=88); print('tex',img.size)
# ---------- tekstur halus taman (0.4 m/px): rumput, tebing, laluan pejalan kaki, dataran parkir (OSM)
q=.4; fx=np.arange(PX0+q/2,PX1,q);fy=np.arange(PY1-q/2,PY0,-q);FX,FY=np.meshgrid(fx,fy); rng=np.random.default_rng(2008)
def bising(sc): n=rng.random((int((PY1-PY0)/sc)+3,int((PX1-PX0)/sc)+3)); return nd.map_coordinates(n,[(PY1-FY)/sc,(FX-PX0)/sc],order=3)
n1=.5*bising(22)+.3*bising(7)+.2*bising(2.2); fd=at(d,FX,FY); hijau=np.array([90,106,50]);kering=np.array([140,126,80]);tebing=np.array([150,132,104])
t=np.clip((n1-.58)*3.6,0,.75)[...,None]; f=hijau*(1-t)+kering*t; f=f*(.82+.36*bising(.9))[...,None]; tb=np.clip(1-np.abs(fd-.4)/2.0,0,1)[...,None]*.85; f=f*(1-tb)+tebing*tb*(.85+.3*bising(1.3))[...,None]
# siar kaki berturap di tebing sungai (sisi utara pulau) dan dataran di hadapan bangunan masuk
UU=FX*Uv[0]+FY*Uv[1]; VV=FX*Vv[0]+FY*Vv[1]; pave=np.array([188,168,146]); jt=((np.abs(((UU/1.2)%1)-.5)>.46)|(np.abs(((VV/1.2)%1)-.5)>.46))*.10
sk=np.clip((fd-1.2)/.4,0,1)*np.clip((6.2-fd)/.4,0,1)*np.clip((VV+175+.32*(UU+240))/4,0,1); pl=np.clip((UU+34)/.6,0,1)*np.clip((37-UU)/.6,0,1)*np.clip((VV+101)/.6,0,1)*np.clip((-35-VV)/.6,0,1)*(fd>.6); pv=np.maximum(sk,pl)[...,None]
f=f*(1-pv)+pave*pv*(.93+.12*bising(1.6)-jt)[...,None]
im=Image.fromarray(np.clip(f,0,255).astype('uint8')); D=ImageDraw.Draw(im); pf2=lambda c:[((x-PX0)/q,(PY1-y)/q) for x,y in np.asarray(c)[:,:2]]
import xml.etree.ElementTree as ET
osm=ET.parse(G+'osm2.xml').getroot(); N={x.get('id'):tuple(np.array(TR.transform(float(x.get('lon')),float(x.get('lat'))))-np.array(O)) for x in osm.iter('node')}; parkir=[]
for w_ in osm.iter('way'):
    tg={k_.get('k'):k_.get('v') for k_ in w_.findall('tag')}
    if tg.get('amenity')=='parking':
        P=[N[z.get('ref')] for z in w_.findall('nd')]
        if len(P)>3 and -620<np.mean([p_[0] for p_ in P])<120 and -330<np.mean([p_[1] for p_ in P])<60: parkir.append(Polygon(P))
for g in parkir: D.polygon(pf2(g.exterior.coords),fill=(98,96,94))
for p,g in sorted(seg,key=lambda e:WD.get(e[0].get('class'),4)):
    c=p.get('class'); 
    if not g.intersects(box(PX0,PY0,PX1,PY1)): continue
    D.line(pf2(g.coords),fill=(176,128,104) if c in('footway','path') else (92,91,91),width=round((WD.get(c,4)+(.6 if c in('footway','path') else .8))/q),joint='curve')
for p,g in B:
    if g.intersects(box(PX0,PY0,PX1,PY1)): D.polygon(pf2(g.buffer(1.6).exterior.coords),fill=(168,150,132))
Image.fromarray((nd.gaussian_filter(np.array(im).astype(float),(.7,.7,0))*(.93+.14*bising(.9))[...,None]).clip(0,255).astype('uint8')).save(OUT+'halus.jpg',quality=90); print('halus',im.size,'parkir',len(parkir))
# ---------- bangunan
rng=np.random.default_rng(2008); out=[]
for p,g in B:
    c=g.centroid; r_=g.minimum_rotated_rectangle
    if r_.geom_type!='Polygon' or at(d,c.x,c.y)<0: continue
    col=sat(np.array([c.x]),np.array([c.y]),1)[0]; r=np.array(r_.exterior.coords); e1=r[1]-r[0];e2=r[2]-r[1];L1,L2=np.hypot(*e1),np.hypot(*e2)
    if L1<L2: e1,e2,L1,L2=e2,e1,L2,L1
    A=g.area; nf=p.get('num_floors') or (2 if A>300 or rng.random()<.18 else 1); h=p.get('height') or nf*3.3+rng.uniform(0,.8); red=col[0]>col[2]*1.18 and col[0]>75; bright=col.mean()>150; blue=col[2]>col[0]*1.12
    if p.get('name')=='Pusat Konvensyen': h=13; bright=True; red=blue=False
    elif c.x<60 and c.x>-900 and -330<c.y<40 and at(d,c.x,c.y)>0 and np.hypot((c.x+250)*.62,c.y+110)<250: h=min(h,5.4)
    kind=0 if red else 2 if blue else 1 if (bright or nf>=4) else (0 if rng.random()<.60 else 3); rc=r_.centroid; fill=math.sqrt(A/(L1*L2))
    out.append([round(v,2) for v in (rc.x,rc.y,float(hs(c.x,c.y)[0]),L1*fill,L2*fill,h,math.atan2(e1[1],e1[0]))]+[kind,round(float(rng.random()),3)])
json.dump(out,open(OUT+'bangunan.json','w'),separators=(',',':')); print('bangunan',len(out))
lamps=[]
for p,g in seg:
    k_=p.get('class')
    if k_ in('footway','track','path') or not k_: continue
    if k_=='service' and not g.intersects(box(PX0,PY0,PX1,PY1)): continue
    for i in range(int(g.length//38)):
        s0=g.interpolate(i*38+10); s1=g.interpolate(i*38+12); dx,dy=s1.x-s0.x,s1.y-s0.y; l=math.hypot(dx,dy) or 1; o=WD.get(k_,5)/2+1; x,y=s0.x-dy/l*o,s0.y+dx/l*o
        if X0<x<X1 and Y0<y<Y1:
            if at(d,x,y)>1: lamps.append([round(x,1),round(y,1),round(float(hs(x,y)[0]),1)])
            elif k_ in('trunk','primary'): lamps.append([round(x,1),round(y,1),8.6])   # lampu di atas jambatan
json.dump(lamps,open(OUT+'lampu.json','w'),separators=(',',':'))
json.dump([[WD.get(p.get('class'),4),np.round(np.array(g.simplify(1).coords)[:,:2],1).tolist()] for p,g in seg if p.get('class') in('trunk','primary','secondary','tertiary') and g.length>120],open(OUT+'jalan.json','w'),separators=(',',':'))
json.dump([[WD.get(p.get('class'),4),np.round(np.array(g.simplify(.4).coords)[:,:2],1).tolist()] for p,g in seg if p.get('class') not in('footway','path','steps','cycleway')],open(OUT+'jalan_semua.json','w'),separators=(',',':'))
# ---------- pokok: pokok teduhan, bakau/nipah di pulau, nyiur/palma di tebing
bm=raster([g.buffer(3.5) for p,g in B]+[g.buffer(WD.get(p.get('class'),4)/2+2.5) for p,g in seg]+[g.buffer(1) for g in parkir]); padang=raster([g for p,g in load('land_use') if p.get('class') in('pitch',) and g.area>4000]+pasir+[Polygon([np.array(q)@np.array([Uv,Vv]) for q in((-41,-100),(46,-100),(46,34),(-41,34))])])
def ok_(x,y): ix=((x-X0)/S2).astype(int);iy=((y-Y0)/S2).astype(int); return ~bm[iy,ix]&~padang[iy,ix]&(d[iy,ix]>4)&(dl[iy,ix]>8)
def tree(n,x0,x1,y0,y1,dens):
    x=rng.uniform(x0,x1,n);y=rng.uniform(y0,y1,n); c=sat(x,y,1); g=(c[:,1]>c[:,0]*1.0)&(c[:,1]>c[:,2]*1.02); dark=np.clip((104-c[:,1])/48,0.05,1); ok=g&ok_(x,y)&(rng.random(n)<dark*dens); return x[ok],y[ok],dark[ok],c[ok]
xs,ys,dk,cc=map(np.concatenate,zip(tree(26000,-900,200,-520,120,.95),tree(16000,-700,1100,380,1650,.9),tree(120000,X0+40,X1-40,Y0+40,Y1-40,.42)))
hgt=np.where(dk>.6,rng.uniform(8,15,len(xs)),rng.uniform(5,10,len(xs))); jenis=(rng.random(len(xs))<.28).astype(float)
# palma sebaris mengikut tebing pulau dan kolam taman
pulau=max([g for p,g in load('land') if p.get('name')=='Pulau Wan Man'],key=lambda g:g.area); L=[]
for ring in [LineString(pulau.exterior.coords)]+[LineString(g.exterior.coords) for g in lagun_poly]:
  for j,sx in enumerate(np.arange(0,ring.length,9.5)):
      p0,p1=ring.interpolate(sx),ring.interpolate(sx+1); tx_,ty_=p1.x-p0.x,p1.y-p0.y; l=math.hypot(tx_,ty_) or 1
      for sg in(-1,1):
          x,y=p0.x-ty_/l*6.8*sg+rng.normal(0,.5),p0.y+tx_/l*6.8*sg+rng.normal(0,.5)
          if 3<float(at(d,x,y))<11 and not(-41<np.array([x,y])@Uv<46 and -100<np.array([x,y])@Vv<34) and -900<x<200 and not bm[int((y-Y0)/S2),int((x-X0)/S2)]: L.append([x,y])
L=np.array(L); xs=np.r_[xs,L[:,0]];ys=np.r_[ys,L[:,1]];hgt=np.r_[hgt,rng.uniform(5.5,8.5,len(L))];jenis=np.r_[jenis,np.ones(len(L))];cc=np.r_[cc,np.tile([62,92,44],(len(L),1))]
zt=np.where((xs>PX0+10)&(xs<PX1-10)&(ys>PY0+10)&(ys<PY1-10),nd.map_coordinates(Hf,[(ys-PY0)/PS,(xs-PX0)/PS],order=1,mode='nearest'),hs(xs,ys))
np.stack([xs,ys,zt,hgt,jenis,cc[:,0]/255,cc[:,1]/255,cc[:,2]/255],1).astype(np.float32).tofile(OUT+'pokok.f32'); print('pokok',len(xs),'palma tebing',len(L),'lampu',len(lamps))
pk=max(parkir,key=lambda g:g.area).simplify(.5); pc=np.array(pk.exterior.coords); pe=np.diff(pc,axis=0); pl=np.hypot(*pe.T).argmax(); json.dump({'parkir':np.round(pc[:-1],1).tolist(),'ang':round(math.atan2(pe[pl][1],pe[pl][0]),4),'x0':X0,'x1':X1,'y0':Y0,'y1':Y1,'step':ST,'nx':len(gx),'ny':len(gy),'hx0':PX0,'hx1':PX1,'hy0':PY0,'hy1':PY1,'hs':PS,'hnx':len(hx),'hny':len(hy)},open(OUT+'meta.json','w'))
f=np.load(G+'far.npz'); hf=sampler(f,1); g=np.arange(-160,161)*200.0; FX,FY=np.meshgrid(g,g); FF=np.maximum(hf(FX,FY)-1.5,-5).astype(np.float32); FF.tofile(OUT+'jauh.f32'); print('jauh',FF.shape,FF.max())
print('terdekat',sorted((round(math.hypot(b[0],b[1])),round(b[5],1)) for b in out)[:8])
