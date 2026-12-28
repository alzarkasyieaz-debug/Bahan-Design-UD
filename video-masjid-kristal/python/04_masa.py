"""Letak setiap ayat suara Shahrul pada garis masa 60 s dan bina kapsyen mengikut cap masa perkataan sebenar ElevenLabs."""
import json
# (mula_klip, tamat_klip, masa_dalam_video)
AYAT=[(0.05,1.75,1.30),(3.10,10.05,5.00),(10.80,13.38,14.70),(14.16,17.00,20.30),(17.70,25.34,24.10),(26.00,29.05,33.00),(29.76,32.06,39.60),(32.78,35.00,48.20),(35.64,37.88,51.30),(38.64,42.40,54.75)]
KATA="""Kuala .16 .56|Terengganu. .64 1.56|Di 3.28 3.44|Pulau 3.52 3.76|Wan 3.84 4|Man, 4.16 4.56|di 4.64 4.72|tepi 4.8 5.04|Sungai 5.12 5.44|Terengganu, 5.52 6.16|berdiri 6.56 6.96|sebuah 7.04 7.28|masjid 7.36 7.84|yang 7.92 8|berkilau 8.08 8.88|bagai 8.96 9.2|permata. 9.32 9.84|Inilah... 10.96 11.7|Masjid 11.92 12.4|Kristal. 12.56 13.2|Kubah 14.28 14.64|dan 14.72 14.88|menaranya 14.96 15.6|dibalut 15.68 16.24|kaca. 16.32 16.9|Ia 17.84 18|dirasmikan 18.08 18.8|pada 18.88 19.04|8 19.12 19.44|Februari 19.6 20.24|2008 20.28 21.3|oleh 21.52 21.76|Yang 21.84 22|di-Pertuan 22.04 22.48|Agong, 22.56 23.12|Sultan 23.2 23.6|Mizan 23.68 24.08|Zainal 24.16 24.48|Abidin. 24.56 25.14|Empat 26.2 26.4|menara 26.48 27.04|mengiringi 27.12 27.68|kubah 27.76 28.16|utamanya. 28.24 28.9|Siang 30 30.4|berganti 30.72 31.28|senja. 31.36 31.9|Dan 32.88 33.12|apabila 33.52 34|malam 34.08 34.32|tiba... 34.4 34.9|kaca 35.76 36.08|itu 36.28 36.48|bertukar 36.72 37.2|warna. 37.28 37.72|Masjid 38.96 39.28|Kristal. 39.44 40.1|Permata 40.48 41.12|Kuala 41.28 41.52|Terengganu. 41.6 42.3"""
K=[(a,float(b),float(c)) for a,b,c in (k.split() for k in KATA.split('|'))]
EMAS={'Terengganu.','Pulau','Wan','Man,','permata.','Kristal.','kaca.','8','Februari','2008','Sultan','Mizan','Zainal','Abidin.','warna.','Permata'}
CAP="""Kuala Terengganu.|Di Pulau Wan Man,/di tepi Sungai Terengganu,|berdiri sebuah masjid|yang berkilau bagai permata.|Inilah...|Masjid Kristal.|Kubah dan menaranya/dibalut kaca.|Ia dirasmikan pada/8 Februari 2008|oleh Yang di-Pertuan Agong,|Sultan Mizan Zainal Abidin.|Empat menara mengiringi/kubah utamanya.|Siang berganti senja.|Dan apabila malam tiba...|kaca itu bertukar warna.|Masjid Kristal.|Permata Kuala Terengganu."""
# penanda dalam mod imbasan: e = [timur, utara, tinggi] dari kubah utama; uv = paksi masjid (tinggi dari aras sungai). Jarak jambatan 0.48 km dikira daripada garis OSM (way 1466842781).
PENANDA=[{'n':'JAMBATAN SULTAN MAHMUD','k':'0.48 KM DARI MASJID','e':[325,415,10],'a':.7,'b':2.9},{'n':'MASJID KRISTAL','k':'PULAU WAN MAN','uv':[0,0,31.2],'a':5.4,'b':9.2},{'n':'MENARA UTAMA','k':'\u00b135 M','uv':[25.8,-12.9,39.7],'a':15.0,'b':17.4}]
def ke(t):
    a,b,v=[x for x in AYAT if x[0]<=t+.05][-1]; assert t<=b+.05,(t,a,b)
    return t-a+v
i=0;out=[]
for c in CAP.split('|'):
    L=[]
    for ln in c.split('/'):
        r=[]
        for w in ln.split():
            assert K[i][0]==w,(K[i],w); r.append({'t':w,'s':round(ke(K[i][1]),3),'f':round(ke(K[i][2]),3),'e':w in EMAS}); i+=1
        L.append(r)
    out.append({'a':L[0][0]['s']-.05,'b':L[-1][-1]['f']+.35,'t':L})
assert i==len(K)
for (a,b,v),(_,_,w) in zip(AYAT,AYAT[1:]): assert v+b-a<w+.02,(v,b-a,w)
for p,q in zip(out,out[1:]): p['b']=min(p['b'],q['a']-.30) if q['a']-p['b']<.6 else p['b']
json.dump({'vo':AYAT,'kapsyen':out,'penanda':PENANDA},open('data/masa.json','w'),ensure_ascii=False)
for o in out: print('%.2f-%.2f'%(o['a'],o['b']),' / '.join(' '.join(w['t'] for w in l) for l in o['t']))
