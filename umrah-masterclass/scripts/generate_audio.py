"""Jana bunyi ambien & SFX secara sintesis (bebas hak cipta). Tiada muzik berirama/melodi
supaya tidak mengganggu penerangan hukum. Output: public/audio/*.wav (48 kHz stereo)."""
import numpy as np, wave, os
SR=48000
OUT=os.path.join(os.path.dirname(__file__),"..","public","audio")
os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(7)
def save(name,x):
    x=np.clip(x,-1,1); st=np.stack([x,x],1) if x.ndim==1 else x
    with wave.open(os.path.join(OUT,name),"wb") as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes())
def lp(x,a):
    y=np.empty_like(x);acc=0.0
    for i,v in enumerate(x): acc+=a*(v-acc);y[i]=acc
    return y
# 1) Pad ambien lembut (drone D + A, perlahan berdenyut) 60 s, boleh diulang
T=60;t=np.arange(T*SR)/SR
pad=sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))*g for f,g in [(73.42,.5),(110,.35),(146.83,.25),(220,.12),(293.66,.06)])
pad*=0.6+0.4*np.sin(2*np.pi*t/12)**2
air=np.convolve(rng.normal(0,1,len(t)),np.ones(400)/400,'same')
pad=pad/np.abs(pad).max()*0.5+air*0.6
fade=np.minimum(1,np.minimum(t,T-t)/2.0);pad*=fade
save("ambien.wav",pad*0.5)
# 2) Whoosh lembut 0.9 s
n=int(.9*SR);tt=np.arange(n)/SR;nz=rng.normal(0,1,n)
env=np.sin(np.pi*tt/.9)**2
wh=np.convolve(nz,np.ones(30)/30,'same')*env
save("whoosh.wav",wh/np.abs(wh).max()*0.5)
# 3) Impak lembut (sub boom + shimmer) 1.6 s
n=int(1.6*SR);tt=np.arange(n)/SR
boom=np.sin(2*np.pi*(55+30*np.exp(-tt*8))*tt)*np.exp(-tt*3)
shim=sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*2.5)*.15 for f in (880,1320,1760))
save("impact.wav",(boom*.7+shim)*0.6)
# 4) Ding pembukaan kad (chime) 1.2 s
n=int(1.2*SR);tt=np.arange(n)/SR
ch=sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*4)*g for f,g in ((1046.5,.5),(1568,.25),(2093,.12)))
save("chime.wav",ch*0.5)
print("ok")
