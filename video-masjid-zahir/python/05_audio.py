"""Muzik, bunyi drone, ambien dan mix akhir. Semuanya disintesis dengan numpy (bebas hak cipta), kecuali suara Shahrul (ElevenLabs)."""
import json,numpy as np,soundfile as sf,subprocess,sys
from scipy import signal as sg
from scipy.ndimage import gaussian_filter1d as _gf
def gf(x,s,axis=0): # penapis Gauss; sigma besar dikira pada kadar rendah supaya pantas
    if s<120 or x.ndim>1: return _gf(x,s,axis=axis)
    q=max(1,int(s/30));n=len(x)//q*q;y=_gf(x[:n].reshape(-1,q).mean(1),s/q);return np.interp(np.arange(len(x)),(np.arange(len(y))+.5)*q-.5,y)
SR=48000;DUR=60;N=SR*DUR;t=np.arange(N)/SR;rng=np.random.default_rng(1915)
BAR=2.7;B0=1.4;bar=lambda i:B0+i*BAR;beat=BAR/4
GEL=17.6;PUN=36.5;LAMPU=52.7
st=lambda:np.zeros((N,2));db=lambda x:10**(x/20)
def add(buf,x,at,g=1,pan=0):
    i=int(at*SR); 
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.0
    a=max(0,-i);i=max(0,i);n=min(len(x)-a,N-i)
    if n>0: buf[i:i+n]+=x[a:a+n]*g
def bp(x,lo,hi,o=2): return sg.sosfilt(sg.butter(o,[lo,min(hi,SR*.49)],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def env(n,a,r): e=np.ones(n);A=int(a*SR);R=int(r*SR);e[:A]=np.sin(np.linspace(0,np.pi/2,A))**2;e[-R:]*=np.cos(np.linspace(0,np.pi/2,R))**2;return e
def ir(sec,dk,lo,hi,seed):
    r=np.random.default_rng(seed);n=int(sec*SR);x=r.standard_normal((n,2))*np.exp(-np.arange(n)/SR*dk)[:,None];x=bp(x,lo,hi);x[:int(.012*SR)]*=np.linspace(0,1,int(.012*SR))[:,None];return x/np.sqrt((x**2).sum(0))
HALL=ir(4.2,1.5,140,7500,1);ROOM=ir(1.2,5,200,9000,2)
rev=lambda x,h:np.stack([sg.fftconvolve(x[:,c],h[:,c])[:N] for c in(0,1)],1)
m2f=lambda m:440*2**((m-69)/12)
def pad(f,d,bright=1100):
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros((n,2))
    for k in range(7):
        det=2**((k-3)*4.2/1200);ph=rng.random();s=sg.sawtooth(2*np.pi*(f*det*tt+ph+.0008*np.sin(2*np.pi*(.13+.05*k)*tt)));p=(k-3)/3.4
        o[:,0]+=s*np.cos((p+1)*np.pi/4);o[:,1]+=s*np.sin((p+1)*np.pi/4)
    return lp(o,bright,2)*env(n,min(1.1,d*.35),min(1.5,d*.45))[:,None]/7
def choir(f,d):
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for k in range(5): o+=sg.sawtooth(2*np.pi*(f*2**((k-2)*7/1200)*tt+rng.random()+.0016*np.sin(2*np.pi*(4.6+.2*k)*tt+k)))
    y=bp(o,560,820)*1.2+bp(o,1050,1300)*.55+bp(o,2500,2900)*.16+lp(o,300)*.35
    return y*env(n,min(1.4,d*.4),min(1.6,d*.4))/5
def piano(f,d=3.2,v=1):
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for h in range(1,11):
        fh=f*h*np.sqrt(1+.00035*h*h)
        if fh<9000: o+=np.sin(2*np.pi*fh*tt+rng.random())*np.exp(-tt*(.9+.55*h))*v**(h*.35)/h**1.25
    o[:int(.004*SR)]*=np.linspace(0,1,int(.004*SR));return o*env(n,.001,.3)
def gong(f,d=4,v=1): # gaya bonang/gamelan
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for r,a,k in((1,1,1.1),(2.01,.42,1.8),(2.74,.30,2.6),(4.12,.14,4.2),(5.43,.09,6)): o+=a*np.sin(2*np.pi*f*r*tt)*np.exp(-tt*k)
    o[:int(.002*SR)]*=np.linspace(0,1,int(.002*SR));return o*v
def rebana(v=1,f=92,open_=True):
    n=int(.9*SR);tt=np.arange(n)/SR;fr=f*(1+.55*np.exp(-tt*38));o=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-tt*(6 if open_ else 15))+.45*np.sin(2*np.pi*np.cumsum(fr*1.59)/SR)*np.exp(-tt*11)
    o+=.34*bp(rng.standard_normal(n),900,4200)*np.exp(-tt*(48 if open_ else 80));return o*v
def boom(f=44,d=3.5,v=1):
    n=int(d*SR);tt=np.arange(n)/SR;o=np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-tt*16)))/SR)*np.exp(-tt*1.35);o+=.4*lp(rng.standard_normal(n),420)*np.exp(-tt*7)*3;o+=.12*hp(rng.standard_normal(n),2500)*np.exp(-tt*4.5);return np.tanh(o*1.3)*v
def suling(f,d,v=1): # seruling buluh: nada sinus berombak dengan desis nafas
    n=int(d*SR);tt=np.arange(n)/SR;vib=.006*np.sin(2*np.pi*5.3*tt)*np.clip(tt*1.8-.5,0,1);slide=-.035*np.exp(-tt*22);ph=2*np.pi*np.cumsum(f*(1+vib+slide))/SR
    o=np.sin(ph)+.30*np.sin(2*ph+.3)+.13*np.sin(3*ph)+.05*np.sin(4*ph);br=bp(rng.standard_normal(n),f*.9,f*3.2)*(.10+.5*np.exp(-tt*26));return (o*(1+.10*np.sin(2*np.pi*5.3*tt+1))+br)*env(n,.05,min(.45,d*.45))*v
def harmonika(f,d,v=1): # harmonika kaca: jari basah di bibir gelas, serangan lembut dan denyut perlahan
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for r,a,bt in((1,1,.9),(1.0022,.5,1.3),(2.003,.20,1.9),(3.01,.13,2.6),(4.65,.035,3.7)): o+=a*np.sin(2*np.pi*f*r*tt+r)*(1+.16*np.sin(2*np.pi*bt*tt+r*2))
    o+=bp(rng.standard_normal(n),f*1.5,f*5)*.018;return o*env(n,min(.16,d*.3),min(.6,d*.5))*v
def loceng(f,d=2.8,v=1): # loceng kristal: gelas dipetik, separa tidak harmonik yang nyaring
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for r,a,k in((1,1,1.5),(2.32,.36,2.8),(4.25,.20,4.6),(6.63,.10,7.5),(9.38,.05,12)):
        if f*r<16000: o+=a*np.sin(2*np.pi*f*r*tt)*np.exp(-tt*k)
    o[:int(.0015*SR)]*=np.linspace(0,1,int(.0015*SR));return o*v
def akordion(f,d,v=1): # akordion ghazal: dua lidah yang sedikit sumbang dengan ayunan belos
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for dt,g in((1,1),(1.0046,.8),(2.001,.35)):
        for h in range(1,9): o+=g*np.sin(2*np.pi*f*dt*h*tt+h*dt*3)/h**1.15*(1 if h%2 else .7)
    return lp(o*(1+.10*np.sin(2*np.pi*4.9*tt)),3400)*env(n,min(.10,d*.3),min(.35,d*.4))*v*.45
def gambus(f,v=1,d=1.7): # gambus dipetik (Karplus-Strong): tali nilon berkembar dengan badan kayu
    n=int(d*SR);o=np.zeros(n)
    for dt,g in((1,1.),(1.0035,.7)):
        P=SR/(f*dt)-.5;L=int(P);fr=P-L;x=lp(rng.uniform(-1,1,L),5200);x-=x.mean();b=np.zeros(n);b[:L]=x*np.hanning(L)**.15
        a=np.zeros(L+3);a[0]=1;r=.9965**(110/f*2);a[L]=-r*.5*(1-fr);a[L+1]=-r*.5;a[L+2]=-r*.5*fr;o+=g*sg.lfilter([1.],a,b)
    o+=.35*bp(o,180,420);o[-int(.2*SR):]*=np.linspace(1,0,int(.2*SR));return o/np.abs(o).max()*v
def gambang(f,v=1): # bilah kayu nyaring
    n=int(.9*SR);tt=np.arange(n)/SR;o=np.sin(2*np.pi*f*tt)*np.exp(-tt*8.5)+.30*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*26)+.10*np.sin(2*np.pi*f*5.4*tt)*np.exp(-tt*50)+.22*bp(rng.standard_normal(n),700,3200)*np.exp(-tt*170);o[:48]*=np.linspace(0,1,48);return o*v
def agung(v=1,f=55): # gong agung: dengung dalam yang beralun perlahan
    n=int(5.5*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for r,a,k in((1,1,.55),(1.006,.55,.6),(1.51,.34,1.1),(2.02,.30,1.3),(2.98,.14,2.4),(4.07,.07,3.6)): o+=a*np.sin(2*np.pi*f*r*tt+r)*np.exp(-tt*k)
    o+=.12*lp(rng.standard_normal(n),500)*np.exp(-tt*30);return o*np.minimum(1,tt/.012)*v
def ubi(v=1): # gendang besar
    n=int(1.6*SR);tt=np.arange(n)/SR;o=np.sin(2*np.pi*np.cumsum(61*(1+.4*np.exp(-tt*30)))/SR)*np.exp(-tt*3.4)+.4*np.sin(2*np.pi*np.cumsum(97*(1+.3*np.exp(-tt*30)))/SR)*np.exp(-tt*6)+.25*bp(rng.standard_normal(n),500,2600)*np.exp(-tt*60);o[:60]*=np.linspace(0,1,60);return o*v
# ===== MUZIK =====
# D minor / F major: gambus, akordion dan rebana gaya ghazal utara; lagu baharu, lain daripada video sebelumnya
CH={'Dm':[38,50,57,62,65,69],'Gm':[43,55,58,62,67,70],'Bb':[46,53,58,62,65,70],'F':[41,53,57,60,65,69],'C':[36,48,55,60,64,67],'Asus':[45,52,57,62,64,69],'A':[45,52,57,61,64,69],'Am':[45,52,57,60,64,69],'Fadd':[41,53,57,60,67,69],'Glow':[38,50,57,62,66,69],'Gadd':[43,55,59,62,69,71]}
SEQ=['Dm','Dm','Bb','Gm','Gm','A','F','C','Dm','Bb','F','Gm','A','Dm','Bb','Gm','Asus','Dm','A','Glow','Gadd','Glow']
padb=st();chb=st();pn=st();sl=st();kc=st();kt=st();bl=st();bs=st();dr=st();sfx=st()
for i,c in enumerate(SEQ):
    at=bar(i);d=BAR+1.1;L=CH[c]; g=.55 if i<6 else 1. if i<13 else .8 if i<17 else .62 if i<19 else 1.12; br=700+130*i if i<6 else 2300 if i<13 else 1500 if i<17 else 800 if i<19 else 2700
    if at>=60: break
    for k,m in enumerate(L[1:]): add(padb,pad(m2f(m),d,br),at-.25,g*(.8 if k<2 else .55))
    n=int((BAR+.15)*SR);tt=np.arange(n)/SR;f=m2f(L[0] if L[0]>31 else L[0]+0);add(bs,(np.sin(2*np.pi*f*tt)+.35*np.sin(4*np.pi*f*tt)+.12*np.sin(6*np.pi*f*tt))*env(n,.05,.3),at,.55*g)
    if 6<=i<13 or i>=19:
        for m in L[3:]: add(chb,choir(m2f(m),d),at-.2,.7 if i<13 else .95,rng.uniform(-.5,.5))
    if i<6: # titik data
        for k in range(8): add(bl,loceng(m2f(L[2+(k*3+i)%4]+24),1.8,.15+.1*(k==0)),at+k*beat/2,.55,rng.uniform(-.8,.8))
    elif i<13:
        P=[0,2,3,4,5,4,3,2]
        for k,q in enumerate(P): add(pn,piano(m2f(L[1:][min(q,4)]+12),3,.8),at+k*beat/2,.30+.12*(k%4==0),(-.3+.08*k))
        add(bl,loceng(m2f(L[4]+12),4,.5),at,.6,.35)
    elif i<17:
        for k in range(16): add(pn,piano(m2f(L[1:][(k*2+i)%5]+12+(12 if k%8>5 else 0)),1.6,.6),at+k*beat/4,.17+.09*(k%4==0),np.sin(k)*.5)
    elif i>=19:
        for k,q in enumerate([1,2,3,4]): add(pn,piano(m2f(L[1:][q]+12),4.5,.9),at+k*beat,.42,(-.3+.2*k)); 
        add(bl,gong(m2f(L[3]+12),5,.6),at,.7,-.3)
MEL=[(6,0,1.4,72),(6,1.5,.5,74),(6,2,1,77),(6,3,1,81),(7,0,1.9,79),(7,2,.5,77),(7,2.5,1.5,76),(8,0,1.4,77),(8,1.5,.5,79),(8,2,1,81),(8,3,1,84),(9,0,2.4,82),(9,2.5,.5,81),(9,3,1,79),(10,0,1.9,81),(10,2,1,77),(10,3,1,79),(11,0,1.4,82),(11,1.5,.5,81),(11,2,1,79),(11,3,1,77),(12,0,1.9,76),(12,2,1,73),(12,3,1,76),
 (14,2,2,74),(15,2,1,74),(15,3,1,77),(19,0,1.9,78),(19,2,2,81),(20,0,1.9,83),(20,2,1,81),(20,3,1,79),(21,0,3.6,78)]
for i,b,l,m in MEL:
    v=.8 if i<13 else .55 if i<17 else .9
    add(kc,akordion(m2f(m-(0 if i<17 else 0)),l*beat*1.12,v),bar(i)+b*beat,.42,.12); add(bl,loceng(m2f(m+12),2.8,.30 if i<13 else .24),bar(i)+b*beat,.6,-.28)
    if 9<=i<13: add(sl,suling(m2f(m-12),l*beat*1.1,.55),bar(i)+b*beat,.5,-.2)
for i in range(6,17): # gambus berjalan dalam nada kord
    T5=[50,53,57,60,62,65,69,72]; base=[0,2,4,3,1,3,5,4,2,4,6,5,3,5,4,2]
    for k in range(16):
        if (k*5+i*3)%16 in (1,6,13): continue
        m=T5[min(7,base[k]+(i%3))]; c=CH[SEQ[i]]; m=min((q+12*o for q in c for o in(0,1)),key=lambda q:abs(q-m)) if k%4==0 else m
        add(kt,gambus(m2f(m),.50+.34*(k%4==0),1.3),bar(i)+k*beat/4+rng.uniform(-.006,.006),.62 if i<13 else .42,-.35+.12*(k%4))
for i in (0,3,6,8,10,12,13,15,19,21): add(bl,agung(.9 if i in(6,19) else .55,m2f(CH[SEQ[i]][0]+(12 if CH[SEQ[i]][0]<36 else 0))),bar(i),.75,.1)
for i,L_ in enumerate([[62,65,69,74],[62,69,65,62]]): # petikan gambus pembuka di atas dengung
    for k,m in enumerate(L_): add(kt,gambus(m2f(m),.6,2.6),bar(3+i)+k*beat,.5,-.2+.1*k)
for k,m in enumerate([62,66,69,74,78,74,69,66]*2): add(kt,gambus(m2f(m),.55,2.4),bar(19)+k*beat/2,.55,-.3+.08*(k%8))
# rebana
for i in range(6,17):
    v=.8 if i<13 else .62
    for b,o,q in((0,1,1),(.75,0,.5),(1.5,0,.6),(2,1,.8),(2.75,0,.5),(3.25,0,.45),(3.5,0,.6)): add(dr,rebana(q*v,92 if o else 150,bool(o)),bar(i)+b*beat,.8,-.25 if o else .3)
    add(dr,ubi((.95 if i%2==0 else .6)*v),bar(i),1);add(dr,ubi(.55*v),bar(i)+2.5*beat,1)
for i in range(3,6):
    for b in(0,2): add(dr,boom(40,1.5,.26+.05*i),bar(i)+b*beat,.8)
for k in range(12): add(dr,rebana(.25+.05*k,96,k%2==0),47.3+k*beat/2,.7,(-1)**k*.3)
add(dr,boom(38,5,1.25),GEL,1);add(dr,boom(42,3,.7),PUN,1);add(dr,boom(36,6,1.35),LAMPU,1)
def riser(d,lo,hi): n=int(d*SR);tt=np.linspace(0,1,n);x=rng.standard_normal((n,2));o=np.zeros((n,2));S=24
for (at,d) in((GEL-3.2,3.2),(LAMPU-2.6,2.6),(PUN-1.6,1.6)):
    n=int(d*SR);u=np.linspace(0,1,n);x=rng.standard_normal((n,2));lo_=lp(x,900)*(1-u)[:,None]*2+bp(x,900,5000)*(u**1.5)[:,None]+hp(x,5000)*(u**3)[:,None]*.7;tone=np.sin(2*np.pi*np.cumsum(140*2**(u*3))/SR)*u**2*.16
    add(sfx,(lo_*(u**2.4)[:,None]*.34+tone[:,None])*np.minimum(1,(1-u)*60)[:,None],at,.9)
# bunyi gelombang cahaya: kilauan
for k in range(70): add(sfx,loceng(m2f(rng.choice([81,84,86,89,91,93,96,98])),1.8,.10),GEL+rng.exponential(.8),.8*np.exp(-k/60),rng.uniform(-1,1))
# imbasan: denyut sonar + detik data
for k in range(8):
    at=.10+k/.30
    if at<GEL: n=int(1.6*SR);tt=np.arange(n)/SR;add(sfx,np.sin(2*np.pi*(1180*tt-190*tt**2))*np.exp(-tt*3.4)*.12,at,.8,.0)
for k in range(260):
    at=rng.uniform(.2,GEL);n=int(.018*SR);tt=np.arange(n)/SR;add(sfx,np.sin(2*np.pi*rng.choice([2400,3100,3900,5200])*tt)*np.exp(-tt*260)*.05,at,.55,rng.uniform(-1,1))
# suis lampu menyala bertingkat
for k,at in enumerate((51.35,51.65,51.95,52.25,52.5,52.7)):
    n=int(.35*SR);tt=np.arange(n)/SR;add(sfx,(bp(rng.standard_normal(n),700,3800)*np.exp(-tt*70)*1.1+np.sin(2*np.pi*88*tt)*np.exp(-tt*18)*.7),at,.34+.03*k,(-1)**k*.45)
# detik jam semasa masa berlalu
at=37.7
while at<46.3: n=int(.05*SR);tt=np.arange(n)/SR;add(sfx,bp(rng.standard_normal(n),1800,5200)*np.exp(-tt*150),at,.13,.3);u=(at-37.7)/8.6;at+=.45-.33*np.sin(np.pi*u)
music=padb*.17+chb*.085+pn*.15+bl*.14+bs*.21+dr*.30+kc*.085+sl*.055+kt*.075
music=music+rev(padb*.05+chb*.06+pn*.10+bl*.13+dr*.09+kc*.095+sl*.06+kt*.04,HALL)*1.25
# ===== DRONE ===== daripada laluan sebenar
P=np.array(json.load(open('data/laluan.json')));ft=np.arange(len(P))/30;pos=P[:,:3];sp=gf(P[:,3],3)
vel=np.gradient(pos,1/30,axis=0);acc=gf(np.gradient(gf(vel,4,axis=0),1/30,axis=0),4,axis=0);thr=np.linalg.norm(acc+np.array([0,9.81,0]),axis=1)
up=lambda x:np.interp(t,ft,x);S=up(sp);TH=up(thr);thn=np.clip(TH/9.81,.3,3.2)
drone=st()
for k in range(4):
    w=.012*np.interp(t,np.arange(0,61,.09),gf(rng.standard_normal(len(np.arange(0,61,.09))),1.2)*2.2);f=(158+k*2.7)*np.sqrt(thn)*(1+w)*(1+S*.0016);ph=2*np.pi*np.cumsum(f)/SR
    o=np.sin(ph)*.6+np.sin(2*ph)*.55+np.sin(3*ph+.4)*.62+np.sin(4*ph)*.28+np.sin(6*ph)*.30+np.sin(9*ph)*.13+np.sin(12*ph)*.07;p=[-.7,.7,-.35,.35][k];drone[:,0]+=o*np.cos((p+1)*np.pi/4);drone[:,1]+=o*np.sin((p+1)*np.pi/4)
nz=rng.standard_normal((N,2));drone=drone/4*(.35+.65*np.clip(thn-.4,0,2))[:,None]+bp(nz,1800,7000)*(.10*thn)[:,None]
wind=(lp(nz,520)*2.4+bp(nz,520,1700)*.7)*np.clip((S/48)**1.7,0,1.8)[:,None]
g_dr=np.interp(t,[0,1.2,16.5,17.6,18.6,21,35,37.5,46.3,47.4,49.6,51.2,53,58.5,60],[0,.62,.70,.45,.7,.85,.62,.16,.16,1.25,1.3,.65,.17,.13,0])
flight=drone*g_dr[:,None]*.20+wind*np.minimum(g_dr*1.2,1.4)[:,None]*.115
# ===== AMBIEN =====
# jarak drone ke air sungai daripada topeng air sebenar (data/air.png); sungai di belakang masjid; laut belasan kilometer jauhnya, jadi tiada bunyi ombak
from PIL import Image
from scipy.ndimage import distance_transform_edt
MT=json.load(open('data/meta.json'));I=np.array(Image.open('data/air.png'));Hh,Ww=I.shape[:2];sungai=I[...,0]<126;yy=((MT['y1']+pos[:,2])/(MT['y1']-MT['y0'])*(Hh-1)).astype(int).clip(0,Hh-1);xx=((pos[:,0]-MT['x0'])/(MT['x1']-MT['x0'])*(Ww-1)).astype(int).clip(0,Ww-1)
sel=(MT['x1']-MT['x0'])/Ww;jd=gf((distance_transform_edt(~sungai)*sel)[yy,xx],6);py=up(pos[:,1]);print('air sungai di bawah drone %.0f%% masa'%(100*(jd<4).mean()))
def goyang(per,a): return 1+a*np.interp(t,np.arange(0,62,per),rng.standard_normal(len(np.arange(0,62,per))))
arus=(lp(rng.standard_normal((N,2)),260)*1.8+bp(rng.standard_normal((N,2)),260,900)*.6)*np.clip(goyang(1.7,.25),.3,2)[:,None] # arus sungai yang perlahan
kocak=bp(rng.standard_normal((N,2)),320,2400)*np.clip(goyang(.23,.55),.1,3)[:,None]
dekat=np.exp(-np.maximum(py-4,0)/22)*np.exp(-up(jd)/30);amb=arus*(np.exp(-np.maximum(py-6,0)/45)*np.exp(-up(jd)/60)*.12+.012)[:,None]+kocak*(dekat*.10)[:,None]
# kereta di Jalan Raja: kedudukan sebenar daripada src/kawasan.js (data/kereta.json, 10 Hz); bunyi tayar dan enjin ikut jarak ke drone
KR=np.array(json.load(open('data/kereta.json')));tk=np.arange(len(KR))/10;pk=np.stack([np.interp(tk,ft,pos[:,j]) for j in range(3)],1);jr=np.sqrt((KR[:,:,0]-pk[:,None,0])**2+(KR[:,:,1]+pk[:,None,2])**2+(pk[:,None,1]-3.5)**2)
kuat=np.interp(t,tk,(1/(1+(jr/16)**2)).sum(1));kn=np.interp(t,tk,((KR[:,:,0]-pk[:,None,0])/(1+(jr/16)**2)/jr).sum(1).clip(-.7,.7));tyr=bp(rng.standard_normal(N),160,1500)*.6+lp(rng.standard_normal(N),180)*1.6
amb+=np.stack([tyr*(1-kn*.5),tyr*(1+kn*.5)],1)*(kuat*.075*np.interp(t,[0,17.2,18.8,37,39,46,47.5,60],[0,0,1,1,.3,.3,1,.7]))[:,None]
day=np.interp(t,[0,17.6,19.5,37,41,45,47,60],[.0,.0,1,1,.45,.22,0,0]);nite=np.interp(t,[0,44,47.5,60],[0,0,1,1])
birds=st()
for _ in range(95):
    at=rng.uniform(18.4,46);f0=rng.uniform(2100,4600);typ=rng.integers(0,3);pan=rng.uniform(-1,1);v=rng.uniform(.25,1)
    for r in range(rng.integers(2,6)):
        d=[.09,.16,.05][typ];n=int(d*SR);u=np.linspace(0,1,n);f=f0*(1+[.22*np.sin(np.pi*u),-.25*u,.12*np.sin(6*np.pi*u)][typ]);add(birds,np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*u)**1.4,at+r*[.17,.26,.09][typ],v*.09,pan)
birds=birds+rev(birds,ROOM)*.6
# dengung jalan raya pada waktu siang, jauh dan perlahan
city=lp(bp(rng.standard_normal((N,2)),70,480),420)*(1+.4*np.interp(t,np.arange(0,62,1.3),rng.standard_normal(len(np.arange(0,62,1.3)))).clip(-1,1.5))[:,None]
cr=st()
for k,(f,rate) in enumerate(((4350,17),(4720,21),(5150,14.5),(3900,24))):
    gate=np.clip(np.sin(2*np.pi*rate*t+k),0,1)**2*(np.sin(2*np.pi*(.52+.11*k)*t+k*1.3)>-.25);gate=gf(gate.astype(float),60);p=[-.8,.6,-.2,.9][k];x=np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*rate*t))*gate;cr[:,0]+=x*np.cos((p+1)*np.pi/4);cr[:,1]+=x*np.sin((p+1)*np.pi/4)
air=lp(rng.standard_normal((N,2)),700)*.5
amb+=city*(day*.032+nite*.014)[:,None]+birds*day[:,None]*.55+cr*nite[:,None]*.020+air*.016
# ===== SUARA =====
v,vs=sf.read('audio/vo_shahrul.wav');v=v if v.ndim==1 else v.mean(1);v=sg.resample_poly(v,160,147);vo=np.zeros(N)
GV={}
for kk,(a,b,at) in enumerate(json.load(open('data/masa.json'))['vo']):
    s=v[int(a*SR):int(min(b,len(v)/SR)*SR)].copy();q=int(.03*SR);s[:q]*=np.linspace(0,1,q);q=int(.08*SR);s[-q:]*=np.linspace(1,0,q);i=int(at*SR);n=min(len(s),N-i);vo[i:i+n]+=s[:n]*GV.get(kk,1)
vo=hp(vo,85);vo+=.22*bp(vo,2800,6000);vo-=.18*bp(vo,240,420);e=np.sqrt(gf(vo**2,SR*.012)+1e-9);thr_=.075;vo*=np.minimum(1,(np.maximum(e,1e-4)/thr_)**(-.45)*1.0)*1.0;vo/=np.abs(vo).max();vo2=np.stack([vo,vo],1);vox=vo2*1.02+rev(vo2,ROOM)*.035+rev(vo2,HALL)*.028
duck=gf(np.clip(gf((np.abs(vo)>.03).astype(float),SR*.10)*2.2,0,1),SR*.11)
bus=music*(1-.62*duck)[:,None]*1.0+flight*(1-.60*duck)[:,None]+amb*(1-.35*duck)[:,None]+(sfx*.62+rev(sfx,HALL)*.22)*(1-.62*duck)[:,None]
fade=np.interp(t,[0,.25,58.0,60],[0,1,1,0])**1.3;mix=(bus*1.0+vox)*fade[:,None];mix=hp(mix,28)
import pyloudnorm as pl
M=pl.Meter(SR);L=M.integrated_loudness(mix);mix*=db(-14-L)
def limit(x,c): # had puncak dengan pandangan ke hadapan
    o=sg.resample_poly(x,4,1,axis=0);pk=np.abs(o).max(1).reshape(-1,4).max(1);g=np.minimum(1,c/np.maximum(pk,1e-9));w=int(.004*SR);from_=__import__('scipy.ndimage',fromlist=['x']).minimum_filter1d(g,2*w+1);return x*gf(from_,w/2.5)[:,None]
for _ in range(3): mix=limit(mix,db(-1.6));L=M.integrated_loudness(mix);mix*=db(min(0.8,-14-L))
mix=limit(mix,db(-1.5));tp=20*np.log10(np.abs(sg.resample_poly(mix,4,1,axis=0)).max());print('LUFS %.2f  TP %.2f dB'%(M.integrated_loudness(mix),tp))
for n,x in(('suara',vox),('muzik',music),('drone',flight),('ambien',amb),('sfx',sfx)):
    print(n.ljust(7),' '.join('%6.1f'%(20*np.log10(np.sqrt((x[int(a*SR):int((a+5)*SR)]**2).mean())+1e-9)) for a in range(0,60,5)))
sf.write('audio/mix.wav',mix,SR,subtype='PCM_24')
subprocess.run(['fdkaac','-S','-b','256000','-f','2','-o','audio/mix.aac','audio/mix.wav'],check=True);print('aac ok')
