"""Muzik, bunyi drone, ambien dan mix akhir. Semuanya disintesis dengan numpy (bebas hak cipta), kecuali suara Shahrul (ElevenLabs)."""
import json,re,numpy as np,soundfile as sf,subprocess,sys
from scipy import signal as sg
from scipy.ndimage import gaussian_filter1d as _gf
def gf(x,s,axis=0): # penapis Gauss; sigma besar dikira pada kadar rendah supaya pantas
    if s<120 or x.ndim>1: return _gf(x,s,axis=axis)
    q=max(1,int(s/30));n=len(x)//q*q;y=_gf(x[:n].reshape(-1,q).mean(1),s/q);return np.interp(np.arange(len(x)),(np.arange(len(y))+.5)*q-.5,y)
SR=48000;DUR=60;N=SR*DUR;t=np.arange(N)/SR;rng=np.random.default_rng(1994)
BAR=2.6;B0=2.0;bar=lambda i:B0+i*BAR;beat=BAR/4 # 92 denyut seminit: bar 6 = gelombang cahaya (17.6 s), bar 17 = junaman (46.2 s), bar 19 = lampu menyala (51.4 s)
GEL=17.6;PUN=35.8;LAMPU=51.4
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
def loceng(f,d=2.8,v=1): # loceng kristal: gelas dipetik, separa tidak harmonik yang nyaring
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for r,a,k in((1,1,1.5),(2.32,.36,2.8),(4.25,.20,4.6),(6.63,.10,7.5),(9.38,.05,12)):
        if f*r<16000: o+=a*np.sin(2*np.pi*f*r*tt)*np.exp(-tt*k)
    o[:int(.0015*SR)]*=np.linspace(0,1,int(.0015*SR));return o*v
def gesek(f,d,v=1): # gesekan bertali (biola/cello): gigi gergaji berganda, getaran lambat masuk, badan kayu
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros(n);vib=.0045*np.sin(2*np.pi*5.1*tt)*np.clip(tt*1.6-.35,0,1)
    for k,dt in enumerate((-.0025,0,.0028)): o+=sg.sawtooth(2*np.pi*np.cumsum(f*(1+dt+vib+.0012*np.sin(2*np.pi*(.31+.1*k)*tt+k)))/SR+k)
    y=lp(o,2600)*.55+bp(o,260,520)*.5+bp(o,900,1500)*.35+bp(o,2300,3300)*.18+bp(rng.standard_normal(n),1500,5000)*.03;return y/3*env(n,min(.16,d*.3),min(.45,d*.45))*v
def denyut(f,v=1,d=.55): # denyut synth digital: harmonik tinggi padam dahulu
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for h in range(1,13):
        if f*h<12000: o+=np.sin(2*np.pi*f*h*tt+h*.7)/h*np.exp(-tt*(5+2.6*h))
    o[:36]*=np.linspace(0,1,36);return o*env(n,.001,.08)*v
def marwas(v=1,dalam=True): # gendang kecil zapin: dum (dalam) dan tak (tepi)
    n=int(.35*SR);tt=np.arange(n)/SR;f=(205 if dalam else 390)*(1+.25*np.exp(-tt*60))
    o=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*(15 if dalam else 30))+.35*np.sin(2*np.pi*np.cumsum(f*1.62)/SR)*np.exp(-tt*28)+(.18 if dalam else .5)*bp(rng.standard_normal(n),1500,6500)*np.exp(-tt*(80 if dalam else 60));o[:40]*=np.linspace(0,1,40);return o*v
def agung(v=1,f=55): # gong agung: dengung dalam yang beralun perlahan
    n=int(5.5*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for r,a,k in((1,1,.55),(1.006,.55,.6),(1.51,.34,1.1),(2.02,.30,1.3),(2.98,.14,2.4),(4.07,.07,3.6)): o+=a*np.sin(2*np.pi*f*r*tt+r)*np.exp(-tt*k)
    o+=.12*lp(rng.standard_normal(n),500)*np.exp(-tt*30);return o*np.minimum(1,tt/.012)*v
def ubi(v=1): # gendang besar
    n=int(1.6*SR);tt=np.arange(n)/SR;o=np.sin(2*np.pi*np.cumsum(61*(1+.4*np.exp(-tt*30)))/SR)*np.exp(-tt*3.4)+.4*np.sin(2*np.pi*np.cumsum(97*(1+.3*np.exp(-tt*30)))/SR)*np.exp(-tt*6)+.25*bp(rng.standard_normal(n),500,2600)*np.exp(-tt*60);o[:60]*=np.linspace(0,1,60);return o*v
# ===== MUZIK =====
# G minor -> B-flat major, 92 denyut seminit. Imbasan (masjid lama "zaman angkasa"): synth analog 1960-an dan theremin; selepas gelombang cahaya tema yang sama dimainkan gesekan bertali, choir dan vibrafon dengan rebana joget (tiga lawan dua). Lagu baharu, lain daripada tujuh video sebelumnya
CH={'Gm':[43,50,55,58,62,67],'Eb':[39,51,55,58,63,67],'Cm':[36,48,55,60,63,67],'D':[38,50,57,62,66,69],'Bb':[46,53,58,62,65,70],'F':[41,53,57,60,65,69],'Ebj':[39,51,55,58,62,67],'Dm':[38,50,57,62,65,69],'Fsus':[41,53,58,60,65,70],'Bb9':[46,53,58,62,65,72]}
SEQ=['Gm','Gm','Eb','Cm','Gm','D','Bb','F','Gm','Ebj','Bb','Cm','F','Ebj','Dm','Cm','D','Gm','Fsus','Bb','Ebj','Bb9']
E8=BAR/8;TR=BAR/12
def theremin(nota,d,v=1): # satu garis bersambung: nada meluncur antara not, getaran tangan, hampir sinus
    n=int(d*SR);tt=np.arange(n)/SR;p=np.zeros(n);g=np.zeros(n)
    for a,l,m in nota: i,j=int(a*SR),min(n,int((a+l)*SR));p[i:]=m;g[i:j]=1;g[max(i,j-int(.05*SR)):j]=.72
    p[:max(1,int(nota[0][0]*SR))]=nota[0][2];p=gf(p,SR*.045);g=gf(g,SR*.07);f=m2f(p+.28*np.sin(2*np.pi*5.6*tt)*np.clip(gf(g,SR*.15)*1.3-.3,0,1));ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)+.22*np.sin(2*ph+.4)+.10*np.sin(3*ph)+.03*np.sin(5*ph))*g*env(n,.05,.3)*v
def vibra(f,d=3.2,v=1): # vibrafon: bar logam, motor berputar perlahan
    n=int(d*SR);tt=np.arange(n)/SR;o=(np.sin(2*np.pi*f*tt)*np.exp(-tt*1.3)+.28*np.sin(2*np.pi*f*4*tt)*np.exp(-tt*5)+.10*np.sin(2*np.pi*f*10*tt)*np.exp(-tt*14))*(1+.22*np.sin(2*np.pi*4.3*tt));o[:60]*=np.linspace(0,1,60);return o*env(n,.001,.3)*v
def analog(f,c,v=1,d=.30): # denyut synth analog: gergaji melalui penapis rendah yang menutup cepat
    n=int(d*SR);tt=np.arange(n)/SR;o=np.zeros(n)
    for h in range(1,24):
        if f*h<9000: o+=np.sin(2*np.pi*f*h*tt)/h/(1+((f*h)/(c*(.35+1.1*np.exp(-tt*16))))**3)
    o[:30]*=np.linspace(0,1,30);return o*env(n,.001,.09)*v
padb=st();cho=st();th=st();gs=st();pn=st();bl=st();kt=st();bs=st();dr=st();sfx=st()
add(padb,pad(m2f(43),3.2,420),-.2,.5);add(padb,pad(m2f(50),3.2,420),-.2,.35)
for i,c in enumerate(SEQ):
    at=bar(i);d=BAR+1.0 if i<21 else 4.6;L=CH[c];g=.55 if i<6 else .95 if i<13 else .8 if i<17 else .55 if i<19 else 1.05;br=520+90*i if i<6 else 2000 if i<13 else 1300 if i<17 else 700 if i<19 else 2300
    for k,m in enumerate(L[1:]): add(padb,pad(m2f(m),d,br),at-.25,g*(.8 if k<2 else .5))
    n=int((BAR+.12 if i<21 else 3.9)*SR);tt=np.arange(n)/SR;f=m2f(L[0]);add(bs,(np.sin(2*np.pi*f*tt)+.35*np.sin(4*np.pi*f*tt)+.12*np.sin(6*np.pi*f*tt))*env(n,.04,.3),at,.55*g)
    if 6<=i<13 or i>=19:
        for m in L[2:]: add(cho,choir(m2f(m),d),at-.12,.8 if i<13 else 1.,-.4+.16*(m%6))
    if i<6: # imbasan: jujukan synth angkasa, penapis terbuka sedikit demi sedikit
        for k in range(16): m=L[[1,3,2,4,1,5,3,4,1,3,2,5,4,3,5,2][k]];add(kt,analog(m2f(m),620+260*i+240*(k%4==0),.6+.4*(k%4==0)),at+k*E8/2,.55+.05*i,.7*np.sin(k*1.3+i))
        for k in range(0,8,2): add(kt,analog(m2f(L[0]),420+90*i,.9,.5),at+k*E8,.65)
        add(bl,loceng(m2f(L[4]+24),2.6,.16),at+[0,4,2,6][i%4]*E8,.45,(-1)**i*.6)
    elif i<17: # vibrafon: arpeggio tiga-tiga
        for k,q in enumerate([1,3,4,5,4,3,2,4,5,4,3,4]): add(pn,vibra(m2f(L[q]+12),2.,.7),at+k*TR+rng.uniform(-.005,.005),(.40 if i<13 else .30)*(1.25 if k%3==0 else .8),-.35+.14*(k%6))
    elif i>=19:
        for k,q in enumerate([1,2,3,4,5,4,3,4,5,4,3,2] if i<21 else [1,2,3,4,5]): add(pn,piano(m2f(L[q]+(12 if q>2 else 0)),4.,.85),at+k*TR*(1 if i<21 else 1.6),.38,-.3+.09*(k%7))
# tema: theremin semasa imbasan
TEMA=[(1,0,3,67),(1,3,1,69),(1,4,4,70),(2,0,3,70),(2,3,1,72),(2,4,4,74),(3,0,3,72),(3,3,1,70),(3,4,4,67),(4,0,3,70),(4,3,1,69),(4,4,4,62),(5,0,3,69),(5,3,1,70),(5,4,2,72),(5,6,2,78)]
add(th,theremin([((i-1)*BAR+b*E8,l*E8,m) for i,b,l,m in TEMA],5*BAR+.3),bar(1),1.,.12)
add(th,theremin([(0,3*E8,82),(3*E8,E8,81),(4*E8,4*E8,77),(BAR,3*E8,79),(BAR+3*E8,E8,81),(BAR+4*E8,4*E8,82),(2*BAR,8.5*E8,86)],2*BAR+3.2,.55),bar(19),1.,-.25) # kembali sayup di hujung: "dahulu roket"
# tema yang sama, kini major: gesekan bertali
MEL=[(6,0,3,74),(6,3,1,75),(6,4,4,77),(7,0,3,77),(7,3,1,79),(7,4,4,81),(8,0,3,82),(8,3,1,81),(8,4,4,79),(9,0,3,79),(9,3,1,77),(9,4,4,74),(10,0,3,77),(10,3,1,79),(10,4,2,82),(10,6,2,86),(11,0,3,84),(11,3,1,82),(11,4,2,79),(11,6,2,75),(12,0,3,77),(12,3,1,79),(12,4,4,81),
 (13,0,4,79),(13,4,4,74),(14,0,4,77),(14,4,4,69),(15,0,3,75),(15,3,1,74),(15,4,4,72),(16,0,4,74),(16,4,2,78),(16,6,2,81),(19,0,3,74),(19,3,1,75),(19,4,4,77),(20,0,3,79),(20,3,1,81),(20,4,2,82),(20,6,2,79),(21,0,9,82)]
for i,b,l,m in MEL:
    v=.9 if i<13 else .62 if i<17 else .95;at=bar(i)+b*E8
    add(gs,gesek(m2f(m),l*E8*1.14,v),at,.46,.18);add(gs,gesek(m2f(m-12),l*E8*1.14,v*.75),at,.36,-.24)
    if 13<=i<17: add(bl,loceng(m2f(m+12),2.6,.2),at,.5,-.3)
for b,l,m in((0,8,51),(8,8,48),(16,8,50),(24,6,50)): add(gs,gesek(m2f(m),l*E8*1.1,.7),bar(2)+b*E8,.32,-.1) # selo rendah menjelang gelombang
for i in(0,6,13,19): add(bl,agung(.9 if i in(6,19) else .45,m2f(CH[SEQ[i]][0]+(12 if CH[SEQ[i]][0]<41 else 0))),bar(i) if i else .3,.66,.1)
# rebana joget: pukulan tiga-tiga di atas denyut dua
def joget(at,v,isi=False):
    j=lambda k:at+k*TR+rng.uniform(-.004,.004)
    for k,x in((0,1.),(4,.6),(6,.85),(10,.6)): add(dr,rebana(1.,88),j(k),.62*x*v,-.2)
    for k,x in((2,.8),(3,1.),(5,.65),(8,.8),(9,1.),(11,.7)): add(dr,marwas(1.,False),j(k),.40*x*v,.3)
    for k in(1,7): add(dr,marwas(1.,True),j(k),.30*v,.15)
    if isi:
        for k in np.arange(6,12,.5): add(dr,marwas(1.,int(k*2)%3==0),j(k),(.16+.03*(k-6))*v,.3)
for i in range(6,17): joget(bar(i),1. if i<13 else .62,i in(9,12,16))
for i in range(6,13): add(dr,ubi(.75 if i%2==0 else .5),bar(i),.8)
for i in range(19,21): joget(bar(i),.45)
for k in range(24): add(dr,marwas(1.,k%3==0),47.2+k*.172,(.12+.016*k),.3*(-1)**k) # rebana berlari semasa junaman
for k in range(8): add(dr,rebana(1.,80),47.2+k*.5,.18+.04*k,-.2)
add(dr,boom(38,5,1.2),GEL,1);add(dr,boom(42,3,.6),PUN,1);add(dr,boom(36,6,1.25),LAMPU,1)
for (at,d) in((GEL-3.2,3.2),(LAMPU-2.6,2.6),(PUN-1.6,1.6)):
    n=int(d*SR);u=np.linspace(0,1,n);x=rng.standard_normal((n,2));lo_=lp(x,900)*(1-u)[:,None]*2+bp(x,900,5000)*(u**1.5)[:,None]+hp(x,5000)*(u**3)[:,None]*.7;tone=np.sin(2*np.pi*np.cumsum(140*2**(u*3))/SR)*u**2*.16
    add(sfx,(lo_*(u**2.4)[:,None]*.34+tone[:,None])*np.minimum(1,(1-u)*60)[:,None],at,.9)
# bunyi gelombang cahaya: kilauan
for k in range(70): add(sfx,loceng(m2f(rng.choice([74,77,79,82,84,86,89,91,94])),1.8,.10),GEL+rng.exponential(.8),.8*np.exp(-k/60),rng.uniform(-1,1))
# imbasan: denyut sonar + detik data
for k in range(8):
    at=.10+k/.30
    if at<GEL: n=int(1.6*SR);tt=np.arange(n)/SR;add(sfx,np.sin(2*np.pi*(1180*tt-190*tt**2))*np.exp(-tt*3.4)*.12,at,.7,.0)
for k in range(200):
    at=rng.uniform(.2,GEL);n=int(.018*SR);tt=np.arange(n)/SR;add(sfx,np.sin(2*np.pi*rng.choice([2400,3100,3900,5200])*tt)*np.exp(-tt*260)*.05,at,.5,rng.uniform(-1,1))
# kesan kecil mengikut kata sebenar: roket berlepas jauh, titisan air dari bumbung bocor, runtuhan rendah
KATA={re.sub(r'\W','',w['t'].lower()):w for o in reversed(json.load(open('data/masa.json'))['kapsyen']) for l in o['t'] for w in l}
at=KATA['menaranya']['f'];n=int(2.6*SR);u=np.linspace(0,1,n);add(sfx,(lp(rng.standard_normal((n,2)),260)*3.0+bp(rng.standard_normal((n,2)),260,1400)*.5*u[:,None])*(np.sin(np.pi*u**.6)**2)[:,None],at,.20)
for k,(dt,f) in enumerate(((.12,1250),(.47,980),(.95,1430),(1.25,1120))): # titisan: nada naik pendek dalam ruang
    n=int(.16*SR);tt=np.arange(n)/SR;add(sfx,np.sin(2*np.pi*np.cumsum(f*(1+1.1*np.clip(tt/.05,0,1)))/SR)*np.exp(-tt*38)*np.minimum(1,tt/.002),KATA['bocor']['f']+dt,.26-.03*k,(-1)**k*.5)
add(sfx,boom(40,3.2,.8),KATA['dirobohkan']['f']-.25,.45)
# suis lampu menyala bertingkat
for k,at in enumerate((51.4,51.66,51.92,52.18,52.45,52.75)):
    n=int(.35*SR);tt=np.arange(n)/SR;add(sfx,(bp(rng.standard_normal(n),700,3800)*np.exp(-tt*70)*1.1+np.sin(2*np.pi*88*tt)*np.exp(-tt*18)*.7),at,.34+.03*k,(-1)**k*.45)
music=padb*.155+cho*.10+th*.075+pn*.12+bl*.14+bs*.21+dr*.25+gs*.095+kt*.085
music=music+rev(padb*.05+cho*.08+th*.085+pn*.09+bl*.13+dr*.07+gs*.095+kt*.05,HALL)*1.2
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
# jarak drone ke Sungai Kuantan daripada topeng air sebenar (data/air.png): sungai lebar yang tenang, arus dan kocak kecil sahaja
from PIL import Image
from scipy.ndimage import distance_transform_edt
MT=json.load(open('data/meta.json'));I=np.array(Image.open('data/air.png'));Hh,Ww=I.shape[:2];tasik=I[...,0]<126;yy=((MT['y1']+pos[:,2])/(MT['y1']-MT['y0'])*(Hh-1)).astype(int).clip(0,Hh-1);xx=((pos[:,0]-MT['x0'])/(MT['x1']-MT['x0'])*(Ww-1)).astype(int).clip(0,Ww-1)
sel=(MT['x1']-MT['x0'])/Ww;jd=gf((distance_transform_edt(~tasik)*sel)[yy,xx],6);py=up(pos[:,1]);print('air sungai di bawah drone %.0f%% masa'%(100*(jd<4).mean()))
def goyang(per,a): return 1+a*np.interp(t,np.arange(0,62,per),rng.standard_normal(len(np.arange(0,62,per))))
arus=(lp(rng.standard_normal((N,2)),260)*1.2+bp(rng.standard_normal((N,2)),260,900)*.4)*np.clip(goyang(1.7,.25),.3,2)[:,None]
kocak=bp(rng.standard_normal((N,2)),320,2400)*np.clip(goyang(.23,.55),.1,3)[:,None]
dekat=np.exp(-np.maximum(py-4,0)/22)*np.exp(-up(jd)/30);amb=arus*(np.exp(-np.maximum(py-6,0)/45)*np.exp(-up(jd)/60)*.12+.012)[:,None]+kocak*(dekat*.10)[:,None]
# kereta di Jalan Mahkota, Jalan Besar dan Jalan Masjid: kedudukan sebenar daripada src/kawasan.js (data/kereta.json, 10 Hz); bunyi tayar dan enjin ikut jarak ke drone
KR=np.array(json.load(open('data/kereta.json')));tk=np.arange(len(KR))/10;pk=np.stack([np.interp(tk,ft,pos[:,j]) for j in range(3)],1);jr=np.sqrt((KR[:,:,0]-pk[:,None,0])**2+(KR[:,:,1]+pk[:,None,2])**2+(pk[:,None,1]-5.)**2)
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
import os
ADA=os.path.exists('audio/vo_shahrul.wav') and len(json.load(open('data/masa.json'))['vo'])>0; vo=np.zeros(N) # tanpa fail suara, mix dibuat tanpa narator (versi pratonton)
if ADA:
    v,vs=sf.read('audio/vo_shahrul.wav');v=v if v.ndim==1 else v.mean(1);v=sg.resample_poly(v,SR,vs)
GV={}
for kk,(a,b,at) in enumerate(json.load(open('data/masa.json'))['vo']):
    s=v[int(a*SR):int(min(b,len(v)/SR)*SR)].copy();q=int(.03*SR);s[:q]*=np.linspace(0,1,q);q=int(.08*SR);s[-q:]*=np.linspace(1,0,q);i=int(at*SR);n=min(len(s),N-i);vo[i:i+n]+=s[:n]*GV.get(kk,1)
vo=hp(vo,85);vo+=.22*bp(vo,2800,6000);vo-=.18*bp(vo,240,420);e=np.sqrt(gf(vo**2,SR*.012)+1e-9);thr_=.075;vo*=np.minimum(1,(np.maximum(e,1e-4)/thr_)**(-.45)*1.0)*1.0;vo/=max(np.abs(vo).max(),1e-9);vo2=np.stack([vo,vo],1);vox=vo2*1.02+rev(vo2,ROOM)*.035+rev(vo2,HALL)*.028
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
NAMA='mix' if ADA else 'mix_tanpa_suara'
sf.write(f'audio/{NAMA}.wav',mix,SR,subtype='PCM_24')
subprocess.run(['fdkaac','-S','-b','256000','-f','2','-o',f'audio/{NAMA}.aac',f'audio/{NAMA}.wav'],check=True);print('aac ok',NAMA)
