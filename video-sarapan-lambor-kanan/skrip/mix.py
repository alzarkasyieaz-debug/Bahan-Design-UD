import numpy as np, soundfile as sf, subprocess, sys
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000; S='/tmp/claude-0/s/731392810342/scratchpad/'; T=72.5; N=int(T*SR)
import glob
def src(n,a,b,den=0):
    af='highpass=f=95'+(f',afftdn=nr={den}:nf=-45' if den else '')
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',glob.glob(S+f'src/IMG_{n}*.MOV')[0],'-vn','-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
bp=butter(2,[250,5000],'bp',fs=SR,output='sos')
def level(x,q=85):
    y=sosfilt(bp,x.mean(1)); w=int(.4*SR); k=max(1,len(y)//w); r=np.sqrt(np.mean(y[:k*w].reshape(k,w)**2,1)+1e-12); return 20*np.log10(np.percentile(r,q))
nat=np.zeros((N,2)); bed=np.zeros((N,2)); LOG=[]
def put(bus,x,t,db,fi,fo,cap=26):
    g=min(db-level(x),cap); x=x*10**(g/20); n=len(x); e=np.ones(n)
    a,b=min(int(fi*SR),n),min(int(fo*SR),n); e[:a]*=np.sin(np.linspace(0,np.pi/2,a))**2; e[n-b:]*=np.cos(np.linspace(0,np.pi/2,b))**2
    i=int(t*SR); m=min(n,N-i); bus[i:i+m]+=(x*e[:,None])[:m]; return g
# (klip, sumber mula, sumber akhir, masa output, aras dB, fade masuk, fade keluar) - J/L-cut
NAT=[('6735',0.00,6.00, 0.00,-21,.02,1.4,0),   # ketawa spontan, L-cut ke gerai
     ('6716',0.00,6.75, 4.40,-31,.6,.9,6),     # dapur gerai
     ('6819',0.00,8.20,12.55,-28,.5,1.6,6),    # salam di luar, L-cut ke gambar
     ('6808',0.00,6.40,19.75,-27,.7,1.3,0),    # J-cut sebelum salam
     ('6819',7.90,13.20,26.20,-29,.8,1.2,6),
     ('6735',7.20,15.40,32.00,-28,1.0,1.4,0),
     ('6775',0.30,5.70,40.80,-27,.9,.7,0),     # motosikal, J-cut
     ('6747',16.30,22.60,44.80,-29,.6,1.8,0),
     ('6819',20.50,27.20,50.20,-28,.8,1.8,6)]
for n,a,b,t,db,fi,fo,den in NAT: print(n,t,'gain %.1f dB'%put(nat,src(n,a,b,den),t,db,fi,fo))
# lapisan ambien gerai (low-pass: perbualan tidak boleh difahami), termasuk babak akhir yang audionya disenyapkan
A=src('6747',6.2,21.8); lp=butter(4,1500,'lp',fs=SR,output='sos'); A=sosfiltfilt(lp,A,axis=0); t=8.0; L=len(A)/SR
while t<69: put(bed,A[:,::(1 if int(t)%2 else -1)],t,-41,2.2,2.2); t+=L-2.2
m,_=sf.read(S+'build/muzik.wav'); m=np.pad(m,((0,max(0,N-len(m))),(0,0)))[:N]
g_m=np.interp(np.arange(N)/SR,[0,3,4.5,6,12,33,47,49,59,61,72.5],[.0,.75,.85,.9,.86,.80,.86,1.0,1.0,.95,.95])
mus=m*g_m[:,None]*10**(-7.5/20)
env=np.abs(sosfilt(bp,nat.mean(1))); w=int(.05*SR); e=np.sqrt(np.convolve(env**2,np.ones(w)/w,'same'))[::480]
att,rel=np.exp(-1/(.12*100)),np.exp(-1/(.8*100)); o=np.zeros_like(e); s=0
for i,v in enumerate(e): c=att if v>s else rel; s=c*s+(1-c)*v; o[i]=s
db=20*np.log10(o+1e-6); red=np.clip((db+38)*.42,0,6.0); red=np.interp(np.arange(N),np.arange(len(red))*480,red)
mus*=10**(-red/20)[:,None]
mix=mus+nat+bed; f=np.ones(N); a=int(70.6*SR); f[a:]=np.cos(np.linspace(0,np.pi/2,N-a))**1.4; mix*=f[:,None]
sf.write(S+'build/mix_raw.wav',mix.astype(np.float32),SR,subtype='FLOAT')
for k,x in (('muzik',mus),('semula jadi',nat),('ambien',bed)): print(k,'rms %.1f'%(20*np.log10(np.sqrt(np.mean(x**2))+1e-9)))
print('duck max %.1f dB'%red.max(), 'puncak',np.abs(mix).max())
