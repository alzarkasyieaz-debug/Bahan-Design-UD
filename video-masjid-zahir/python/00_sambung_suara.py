"""Satukan suara Shahrul (ElevenLabs): rakaman baharu Masjid Zahir + beberapa ayat umum daripada video masjid terdahulu dalam siri ini (suara dan model yang sama)."""
import numpy as np,soundfile as sf
SR=44100
def baca(p): v,r=sf.read(p); assert r==SR; return v if v.ndim==1 else v.mean(1)
baru=baca('audio/vo_shahrul_baru.mp3')
# (fail, mula, tamat, ayat)
GUNA=[('muhammadi',6.90,8.37,'berdiri sebuah masjid'),('kristal',10.80,11.84,'Inilah...'),('ubudiah',32.70,34.60,'Lebih seabad berlalu.'),('kristal',29.76,32.06,'Siang berganti senja.'),('muhammadi',39.50,41.60,'Dan apabila malam tiba...'),('muhammadi',41.70,43.75,'ia kembali bersinar.')]
aras=lambda x:np.sqrt((x[np.abs(x)>.02]**2).mean()); A=aras(baru); out=[baru]; n=len(baru)/SR; sen=np.zeros(int(.4*SR))
for f,a,b,t in GUNA:
    x=baca('../video-masjid-%s/audio/vo_shahrul.mp3'%f)[int(a*SR):int(b*SR)].copy(); q=int(.02*SR); x[:q]*=np.linspace(0,1,q); x[-q:]*=np.linspace(1,0,q); g=A/aras(x); out+=[sen,x*g]; n+=.4; print('%6.2f-%6.2f x%.2f %s (asal %s %.2f)'%(n,n+len(x)/SR,g,t,f,a)); n+=len(x)/SR
sf.write('audio/vo_shahrul.wav',np.concatenate(out),SR,subtype='PCM_16')
