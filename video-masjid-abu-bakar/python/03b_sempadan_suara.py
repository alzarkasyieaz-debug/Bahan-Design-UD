"""Betulkan cap masa di sempadan klip suara mengikut senyap sebenar dalam rakaman (cap masa ElevenLabs boleh lari ~0.1 s).

Guna: python3 python/03b_sempadan_suara.py --baru   (sekali sahaja, selepas vo_shahrul.mp3 dan cap masa asal diletakkan dalam audio/).
Tanpa --baru, skrip hanya menyediakan audio/vo_shahrul.wav daripada MP3; vo_kata.json dalam repo sudah dibetulkan."""
import json,re,os,sys,numpy as np,soundfile as sf
if '--baru' in sys.argv or not os.path.exists('audio/vo_shahrul.wav'): sf.write('audio/vo_shahrul.wav',*sf.read('audio/vo_shahrul.mp3'),subtype='PCM_16')
if '--baru' not in sys.argv: print('wav sedia'); sys.exit()
v,r=sf.read('audio/vo_shahrul.wav');m=v if v.ndim==1 else v.mean(1);K=json.load(open('audio/vo_kata.json'))
S=re.search(r'SKRIP=\[(.*?)\]\n',open('python/04_masa.py').read(),re.S)[1];B=[];n=0
for q in re.findall(r'"([^"]*)"',S):
    for k in q.split('|'): n+=len(k.replace('/',' ').split());B.append(n)
assert B[-1]==len(K),(B[-1],len(K))
e=lambda t:20*np.log10(np.sqrt((m[int(max(0,t-.01)*r):int((t+.01)*r)]**2).mean())+1e-6)
for i in B[:-1]:
    a,b=K[i-1][2],K[i][1];g=np.arange(max(K[i-1][1]+.1,a-.4),min(b+.28,K[i][2]-.05),.005);h=np.array([e(t)<-45 for t in g]);lari=[];j=0
    while j<len(g):
        if h[j]:
            k=j
            while k+1<len(g) and h[k+1]: k+=1
            lari.append((g[k]-g[j],g[j],g[k]));j=k
        j+=1
    lari=[x for x in lari if x[0]>.04 and x[1]<b+.02] # jeda pendek di tengah perkataan tidak dikira
    if not lari: w=min(np.arange(a-.05,b+.05,.005),key=e);lari=[(0,w,w)] # tiada senyap penuh: potong di titik paling perlahan
    _,p,q=max(lari);print(K[i-1][0].ljust(11),K[i][0].ljust(11),'%.3f-%.3f -> %.3f-%.3f'%(a,b,p,q));K[i-1][2]=round(float(p),3);K[i][1]=round(float(q),3)
json.dump(K,open('audio/vo_kata.json','w'),ensure_ascii=False)
