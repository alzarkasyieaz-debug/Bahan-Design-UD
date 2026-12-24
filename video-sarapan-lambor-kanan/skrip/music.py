# Runut asal "Sarapan di Lambor" - piano + gitar akustik + bes + cello. 80 BPM, 1 bar = 3.0 s
import numpy as np, soundfile as sf, glob, re, os, sys, json
from scipy.signal import fftconvolve, butter, sosfilt, resample_poly
import librosa
SR=48000; S='/tmp/claude-0/s/731392810342/scratchpad'; rng=np.random.default_rng(7)
PC={'C':0,'Cs':1,'C#':1,'D':2,'Ds':3,'D#':3,'E':4,'F':5,'Fs':6,'F#':6,'G':7,'Gs':8,'A':9,'As':10,'B':11}
def midi(n):
    m=re.match(r'^([A-G](?:s|#)?)(\d)',n); return PC[m[1]]+12*(int(m[2])+1)
def load(pattern, strip='', tune=True):
    out={}
    for f in sorted(glob.glob(pattern)):
        b=os.path.basename(f).replace('.mp3','')
        if 'v2' in b and ' ' in b: continue
        name=re.sub(strip,'',b) if strip else b
        k=midi(name)
        if k in out: continue
        a,_=librosa.load(f,sr=SR,mono=True,duration=9.0)
        env=np.abs(a); th=env.max()*0.02; on=np.argmax(env>th); a=a[max(0,on-96):]
        cents=0.0
        if tune:
            seg=a[int(.12*SR):int(1.2*SR)]; f0=440*2**((k-69)/12)
            sp=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),n=2**19)); fr=np.fft.rfftfreq(2**19,1/SR)
            cs=[]
            for h in (1,2,3):
                w=(fr>f0*h*2**(-60/1200))&(fr<f0*h*2**(60/1200)); i=np.argmax(sp*w); cs.append((sp[i],1200*np.log2(fr[i]/(f0*h))))
            cents=max(cs)[1]
        rms=np.sqrt(np.mean(a[:SR]**2))+1e-9
        out[k]=(a/rms*0.05,cents)
    return out
cache=S+'/build/inst.npy'
if os.path.exists(cache): INST=np.load(cache,allow_pickle=True).item()
else:
    I=S+'/inst/'
    INST={'gtr':load(I+'tonejs-instrument-guitar-acoustic-mp3-1.1.2/**/*.mp3'.replace('**/*','package/*')),
          'pno':load(I+'audio-samples-piano-mp3-velocity4-1.0.5/package/audio/*.mp3','v4$',False),
          'pn8':load(I+'audio-samples-piano-mp3-velocity8-1.0.5/package/audio/*.mp3','v8$',False),
          'bas':load(I+'tonejs-instrument-contrabass-mp3-1.1.2/package/*.mp3'),
          'cel':load(I+'tonejs-instrument-cello-mp3-1.1.1/package/*.mp3')}
    np.save(cache,INST,allow_pickle=True)
if '--tune' in sys.argv:
    for n in INST: print(n,{k:round(v[1]) for k,v in INST[n].items()})
BPM=80; BT=60/BPM; BAR=4*BT; NB=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 26
N=int((NB*BAR+6)*SR); bus={k:np.zeros((N,2)) for k in ('gtr','pno','bas','cel')}
def note(inst,name,t,dur,vel,pan=0.,rel=.25,att=0.,b=None):
    k=midi(name) if isinstance(name,str) else name
    src=INST[inst]; near=min(src,key=lambda x:(abs(x-k),x)); a,c=src[near]
    r=2**((k-near-c/100)/12); n=int(min((dur+rel)*SR,(len(a)-2)/r)); idx=np.arange(n)*r
    x=np.interp(idx,np.arange(len(a)),a)
    e=np.ones(n); R=int(rel*SR); R=min(R,n); e[-R:]*=np.cos(np.linspace(0,np.pi/2,R))**2
    if att: A=min(int(att*SR),n); e[:A]*=np.sin(np.linspace(0,np.pi/2,A))**2
    x=x*e*vel; i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    m=min(len(x),N-i); th=(pan+1)*np.pi/4
    B=bus[b or inst]; B[i:i+m,0]+=x[:m]*np.cos(th)*1.414; B[i:i+m,1]+=x[:m]*np.sin(th)*1.414
CH={'G':['G2','D3','G3','B3','G4'],'D/F#':['F#2','D3','A3','D4','F#4'],'Em7':['E2','B2','G3','D4','G4'],
    'Cadd9':['C3','G3','C4','D4','G4'],'Am7':['A2','E3','G3','C4','E4'],'G/B':['B2','D3','G3','D4','G4'],
    'Dsus':['D3','A3','D4','G4','G4'],'D':['D3','A3','D4','F#4','F#4'],'C':['C3','G3','C4','E4','G4'],'Gadd9':['G2','D3','A3','B3','G4']}
LOW={'G':'G','D/F#':'F#','Em7':'E','Cadd9':'C','C':'C','Am7':'A','G/B':'B','Dsus':'D','D':'D','Gadd9':'G'}
PAT=[0,2,3,2,1,3,4,3]
def h(s=.007): return rng.normal(0,s)
def pick(bar,ch,v=1.,pat=PAT,sel=range(8)):
    for i in sel:
        s=CH[ch][pat[i]]; acc=1.0 if i in(0,4) else .74
        note('gtr',s,(bar*4+i*.5)*BT+h(),1.6 if pat[i]<2 else 1.1,v*acc*rng.uniform(.88,1.06),pan=-.28+.05*pat[i],rel=.35)
def mel(bar,ev,v=1.):
    for n,b,d in ev:
        t=(bar*4+b)*BT+h(.009); x=v*rng.uniform(.92,1.05)
        note('pno',n,t,d*BT+.5,x*.62,pan=.12,rel=.7); note('pn8',n,t,d*BT+.5,x*.38,pan=.16,rel=.7,b='pno')
def pad(bar,ch,v=.5,bars=1):
    for j,s in enumerate(CH[ch][:4]): note('pno',s,(bar*4)*BT+j*.045+h(.004),bars*BAR,v*(.8 if j else 1),pan=-.05+.1*j,rel=1.)
def bass(bar,ch,v=.8):
    p=LOW[ch]; o='2' if p in('C','D') else '1' if p in ('G','A','F#','B') else '1'
    note('bas',p+('2' if p in('C','D','E','F#') else '1'),bar*BAR+h(.004),BAR*.92,v,rel=.4,att=.02)
def cello(bar,n,beats,v=.5,b0=0): note('cel',n,(bar*4+b0)*BT,beats*BT,v,pan=.25,rel=.9,att=.55)
A1=[('D5',0,1.5),('B4',1.5,.5),('G4',2,2)]; A2=[('A4',0,1.5),('B4',1.5,.5),('A4',2,2)]
A3=[('G4',0,1),('A4',1,.5),('B4',1.5,1),('D5',2.5,1.5)]; A4=[('E5',0,1.5),('D5',1.5,2.5)]
B1=[('D5',0,1),('E5',1,.5),('G5',1.5,2.5)]; B2=[('F#5',0,1),('E5',1,.5),('D5',1.5,2.5)]
B3=[('E5',0,1.5),('D5',1.5,.5),('B4',2,1),('G4',3,1)]; B4=[('A4',0,3.5)]
C1=[('G4',.5,.5),('B4',1,1),('D5',2,2)]; C2=[('E5',0,1.5),('D5',1.5,1),('C5',2.5,1.5)]
C3=[('B4',0,1.5),('D5',1.5,.5),('G5',2,2)]; C4=[('F#5',0,2),('D5',2,2)]
# --- struktur 26 bar ---
prog={1:'Cadd9',2:'G',3:'D/F#',4:'G',5:'D/F#',6:'Em7',7:'Cadd9',8:'G/B',9:'C',10:'Dsus',11:'Em7',12:'C',13:'G/B',14:'Am7',15:'D',
      16:'G',17:'D/F#',18:'Em7',19:'Cadd9',20:'C',21:'G/B',22:'Am7',23:'Gadd9'}
pad(1,'Cadd9',.42); mel(1,[('G4',0,1),('B4',1,1),('D5',2,2)],.5)
for b in range(2,20): pick(b,prog[b],{2:.62,3:.7}.get(b,.85 if b<11 else .78 if b<16 else .92))
for b in range(4,20): bass(b,prog[b],.62 if b<11 else .55 if b<16 else .7)
mel(3,[('D5',2,1),('G4',3,1)],.5)
for b,m in zip(range(4,11),(A1,A2,A3,A4,B1,B3,B4)): mel(b,m,.82)
for b,m in zip(range(11,16),(C1,C2,C3,[('C5',0,1.5),('B4',1.5,.5),('A4',2,2)],C4)): mel(b,m,.66)
for b,n in ((11,'B2'),(12,'C3'),(13,'D3'),(14,'C3'),(15,'A2')): cello(b,n,4.4,.40)
for b,m in zip(range(16,20),(B1,B2,A3,A4)): mel(b,m,.95)
for b,n in ((16,'B3'),(17,'A3'),(18,'G3'),(19,'E3')): cello(b,n,4.4,.5)
for b in (16,17,18,19): pad(b,prog[b],.34)
for b,v in ((20,.5),(21,.48),(22,.42)): pad(b,prog[b],v); pick(b,prog[b],.5,sel=(0,2,4,6)); cello(b,{20:'E3',21:'D3',22:'C3'}[b],4.4,.36)
mel(20,B3,.7); mel(21,[('D5',0,1.5),('B4',1.5,2.5)],.62); mel(22,[('C5',0,1),('B4',1,1),('A4',2,2)],.55)
pad(23,'Gadd9',.5,1.6); mel(23,[('B4',.5,1),('D5',1.5,1),('G5',2.5,3)],.5); note('gtr','G2',23*BAR,4,.6,rel=1.5); note('bas','G1',23*BAR,3.6,.45,rel=1.2)
def filt(x,lo=None,hi=None):
    if lo: x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x
bus['gtr']=filt(bus['gtr'],85,9000); bus['pno']=filt(bus['pno'],60,7500); bus['bas']=filt(bus['bas'],35,900); bus['cel']=filt(bus['cel'],70,4200)
g={'gtr':.95,'pno':1.0,'bas':.55,'cel':.5}; dry=sum(bus[k]*g[k] for k in bus)
L=int(2.4*SR); tt=np.arange(L)/SR; ir=np.stack([rng.normal(size=L),rng.normal(size=L)],1)*np.exp(-tt/.52)[:,None]
ir=filt(ir,220,5200); ir[:int(.018*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
send=bus['gtr']*.55+bus['pno']*.9+bus['cel']*.9
wet=np.stack([fftconvolve(send[:,c],ir[:,c])[:N] for c in(0,1)],1)
mix=dry+wet*.30; mix/=np.abs(mix).max(); mix=np.tanh(mix*1.25)/np.tanh(1.25)*.8
fo=int(2.5*SR); end=int((NB*BAR+1.0)*SR); mix[end-fo:end]*=np.cos(np.linspace(0,np.pi/2,fo))[:,None]**1.5; mix=mix[:end]
sf.write(S+'/build/muzik.wav',mix,SR,subtype='PCM_24'); print('ok',len(mix)/SR)
