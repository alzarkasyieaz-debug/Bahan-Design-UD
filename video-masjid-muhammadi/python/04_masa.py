"""Letak setiap ayat suara Shahrul pada garis masa 60 s dan bina kapsyen mengikut cap masa perkataan sebenar ElevenLabs."""
import json
# (mula_klip, tamat_klip, masa_dalam_video)
AYAT=[(0.075,2.90,1.20),(4.42,11.45,5.90),(12.02,14.75,15.25),(15.70,27.05,20.60),(27.58,33.55,32.35),(34.27,38.80,39.20),(39.55,43.75,48.45),(44.18,47.95,53.95)]
KATA="""Kota .08 .40|Bharu. .44 1.16|Ibu 1.36 1.6|negeri 1.68 2.04|Kelantan. 2.08 2.76|Tidak 4.48 4.72|jauh 4.8 5.04|dari 5.12 5.28|tebing 5.36 5.68|Sungai 5.76 5.96|Kelantan, 6 6.76|berdiri 6.96 7.36|sebuah 7.44 7.76|masjid 7.84 8.32|yang 8.4 8.56|turut 8.72 8.96|dikenali 9.04 9.6|sebagai 9.68 10.08|Masjid 10.16 10.56|Batu. 10.64 11.27|Inilah... 12.08 12.84|Masjid 13.04 13.6|Muhammadi. 13.68 14.44|Batu 15.84 16.16|asasnya 16.24 16.8|diletakkan 16.84 17.52|pada 17.6 17.76|tahun 17.84 18.16|1922, 18.24 20.5|dan 20.88 21.04|masjid 21.16 21.44|ini 21.52 21.76|dirasmikan 21.88 22.64|pada 22.68 22.88|31 23.04 23.2|Julai 23.28 24.32|1931. 24.4 26.6|Empat 27.84 28|menara 28.08 28.48|berdiri 28.56 29.04|di 29.12 29.28|setiap 29.4 29.68|sisinya, 29.76 30.4|setinggi 30.72 31.28|kira-kira 31.36 31.92|21 32.08 32.72|meter. 32.8 33.25|Hampir 34.32 34.72|seabad 34.8 35.36|berlalu. 35.44 36.1|Siang 36.6 37.12|berganti 37.44 37.92|senja. 38 38.5|Dan 39.6 39.92|apabila 40 40.4|malam 40.48 40.72|tiba... 40.8 41.4|ia 41.76 41.92|kembali 42 42.56|bersinar. 42.6 43.2|Masjid 44.24 44.8|Muhammadi. 44.88 45.65|Warisan 46.08 46.72|Serambi 46.8 47.28|Mekah. 47.32 47.8"""
K=[(a,float(b),float(c)) for a,b,c in (k.split() for k in KATA.split('|'))]
EMAS={'Kota','Bharu.','Kelantan.','Sungai','Kelantan,','Masjid','Batu.','Muhammadi.','1922,','31','Julai','1931.','21','meter.','bersinar.','Serambi','Mekah.'}
CAP="""Kota Bharu.|Ibu negeri Kelantan.|Tidak jauh dari tebing/Sungai Kelantan,|berdiri sebuah masjid|yang turut dikenali sebagai/Masjid Batu.|Inilah...|Masjid Muhammadi.|Batu asasnya diletakkan/pada tahun 1922,|dan masjid ini dirasmikan/pada 31 Julai 1931.|Empat menara berdiri/di setiap sisinya,|setinggi kira-kira/21 meter.|Hampir seabad berlalu.|Siang berganti senja.|Dan apabila malam tiba...|ia kembali bersinar.|Masjid Muhammadi.|Warisan Serambi Mekah."""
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
for (a,b,v),(_,_,w) in zip(AYAT,AYAT[1:]): assert v+b-a<w,(v,b-a,w)
for p,q in zip(out,out[1:]): p['b']=min(p['b'],q['a']-.30) if q['a']-p['b']<.6 else p['b']
json.dump({'vo':AYAT,'kapsyen':out},open('data/masa.json','w'),ensure_ascii=False)
for o in out: print('%.2f-%.2f'%(o['a'],o['b']),' / '.join(' '.join(w['t'] for w in l) for l in o['t']))
