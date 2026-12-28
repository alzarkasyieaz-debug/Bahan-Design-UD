"""Letak setiap ayat suara Shahrul pada garis masa 60 s dan bina kapsyen mengikut cap masa perkataan sebenar ElevenLabs."""
import json
# (mula_klip, tamat_klip, masa_dalam_video)
AYAT=[(0.05,2.62,1.30),(4.18,13.06,5.20),(13.98,17.30,14.45),(18.00,21.30,20.20),(21.55,29.45,23.90),(30.08,34.60,32.20),(35.50,37.70,39.60),(38.62,40.99,48.20),(41.00,43.85,51.30),(44.62,48.00,54.45)]
KATA="""Kuala .16 .48|Ibai. .56 1.32|Terengganu. 1.52 2.44|Tidak 4.28 4.48|jauh 4.56 4.88|dari 4.96 5.12|Pantai 5.2 5.52|Batu 5.6 5.84|Buruk, 5.96 6.56|di 6.64 6.72|sebuah 6.8 7.12|lagun 7.2 7.52|yang 7.6 7.68|tenang, 7.84 8.6|berdiri 8.88 9.28|sebuah 9.36 9.68|masjid 9.76 10.24|yang 10.32 10.48|seolah-olah 10.56 11.28|terapung 11.36 12.08|di 12.12 12.16|atas 12.24 12.48|air. 12.56 13|Inilah... 14.08 14.7|Masjid 15.04 15.6|Tengku 15.68 16.08|Tengah 16.16 16.48|Zaharah. 16.56 17.16|Antara 18.12 18.4|masjid 18.48 18.8|terapung 18.88 19.36|yang 19.44 19.52|pertama 19.6 20.16|di 20.24 20.32|Malaysia. 20.4 21.1|Ia 21.6 21.76|dinamakan 21.84 22.48|sempena 22.56 22.96|nama 23.04 23.28|bonda 23.36 23.68|Sultan 23.76 24.16|Mahmud, 24.24 24.8|dan 25.04 25.12|dirasmikan 25.2 25.92|pada 26 26.16|Julai 26.32 26.72|1995. 26.8 29.2|Menaranya 30.16 30.72|menjulang, 30.84 31.5|setinggi 31.68 32.16|kira-kira 32.32 32.8|38 32.96 33.84|meter. 33.92 34.4|Siang 35.6 36|berganti 36.4 36.88|senja. 36.96 37.5|Dan 38.72 39.04|apabila 39.2 39.6|malam 39.68 39.92|tiba... 40 40.5|cahayanya 41.04 41.68|menari 41.84 42.32|di 42.4 42.48|permukaan 42.56 43.04|air. 43.12 43.6|Masjid 44.72 45.12|Terapung. 45.2 45.95|Permata 46.32 46.96|Kuala 47.04 47.36|Ibai. 47.44 47.9"""
K=[(a,float(b),float(c)) for a,b,c in (k.split() for k in KATA.split('|'))]
EMAS={'Ibai.','Terengganu.','Pantai','Batu','Buruk,','Terapung.','Tengku','Tengah','Zaharah.','Malaysia.','Sultan','Mahmud,','Julai','1995.','38','meter.','air.','Permata'}
CAP="""Kuala Ibai.|Terengganu.|Tidak jauh dari/Pantai Batu Buruk,|di sebuah lagun yang tenang,|berdiri sebuah masjid|yang seolah-olah terapung/di atas air.|Inilah...|Masjid Tengku Tengah/Zaharah.|Antara masjid terapung/yang pertama di Malaysia.|Ia dinamakan sempena nama/bonda Sultan Mahmud,|dan dirasmikan pada/Julai 1995.|Menaranya menjulang,|setinggi kira-kira/38 meter.|Siang berganti senja.|Dan apabila malam tiba...|cahayanya menari/di permukaan air.|Masjid Terapung.|Permata Kuala Ibai."""
# penanda dalam mod imbasan: e = [timur, utara, tinggi] dari kubah; uv = paksi masjid. Jarak 0.93 km dikira daripada poligon pantai OSM (way 584341836).
PENANDA=[{'n':'PANTAI BATU BURUK','k':'0.93 KM DARI MASJID','e':[193,914,3],'a':.7,'b':2.5},{'n':'MASJID TERAPUNG','k':'TENGKU TENGAH ZAHARAH','uv':[6.9,15.3,38.4],'a':5.4,'b':9.3},{'n':'MENARA','k':'\u00b138 M','uv':[6.9,15.3,38.4],'a':14.9,'b':17.4}]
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
