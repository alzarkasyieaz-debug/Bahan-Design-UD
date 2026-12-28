"""Letak setiap ayat suara Shahrul pada garis masa 60 s dan bina kapsyen mengikut cap masa perkataan sebenar ElevenLabs."""
import json
# (mula_klip, tamat_klip, masa_dalam_video)
AYAT=[(0,1.15,1.30),(1.38,3.95,5.00),(19.28,20.75,8.05),(21.15,22.15,14.30),(4.22,5.62,15.55),(5.86,10.05,20.40),(10.12,12.60,24.75),(13.00,15.35,28.40),(22.59,24.49,33.00),(24.89,27.19,39.60),(27.59,29.69,48.10),(30.09,32.10,51.25),(15.58,17.00,54.80),(17.12,18.88,56.65)]
KATA="""Alor 0 .32|Setar. .4 .96|Di 1.44 1.52|jantung 1.68 2.16|Negeri 2.24 2.52|Jelapang 2.56 3.04|Padi, 3.12 3.7|berdiri 19.34 19.74|sebuah 19.82 20.14|masjid. 20.22 20.70|Inilah... 21.31 22.05|Masjid 4.4 4.8|Zahir. 4.88 5.5|Dirasmikan 5.92 6.64|pada 6.72 6.96|15 7.04 7.16|Oktober 7.2 8|1915, 8.16 9.92|oleh 10.16 10.4|Sultan 10.48 10.88|Abdul 11.04 11.28|Hamid 11.36 11.68|Halim 11.76 12|Shah. 12.08 12.5|Di 13.04 13.12|tapak 13.2 13.6|makam 13.68 14.08|pahlawan 14.16 14.64|Kedah. 14.72 15.3|Lebih 22.69 22.93|seabad 23.01 23.57|berlalu. 23.65 24.29|Siang 25.13 25.53|berganti 25.85 26.41|senja. 26.49 27.03|Dan 27.69 28.01|apabila 28.09 28.49|malam 28.57 28.81|tiba... 28.89 29.49|ia 30.15 30.31|kembali 30.39 30.95|bersinar. 30.99 31.59|Masjid 15.68 16.16|Zahir. 16.24 16.9|Warisan 17.2 17.76|Darul 17.84 18.16|Aman. 18.24 18.8"""
K=[(a,float(b),float(c)) for a,b,c in (k.split() for k in KATA.split('|'))]
EMAS={'Setar.','Jelapang','Padi,','Zahir.','15','Oktober','1915,','Sultan','Abdul','Hamid','Halim','Shah.','Kedah.','bersinar.','Darul','Aman.'}
CAP="""Alor Setar.|Di jantung/Negeri Jelapang Padi,|berdiri sebuah masjid.|Inilah...|Masjid Zahir.|Dirasmikan pada/15 Oktober 1915,|oleh Sultan/Abdul Hamid Halim Shah.|Di tapak makam/pahlawan Kedah.|Lebih seabad berlalu.|Siang berganti senja.|Dan apabila malam tiba...|ia kembali bersinar.|Masjid Zahir.|Warisan Darul Aman."""
# penanda dalam mod imbasan: e = [timur, utara, tinggi] dari kubah utama; uv = paksi masjid (tinggi dari aras sungai). Tinggi Menara Alor Setar rasmi; tinggi masjid anggaran foto.
PENANDA=[{'n':'SUNGAI KEDAH','k':'KE SELAT MELAKA','e':[-640,-345,2],'a':.7,'b':2.4},{'n':'MASJID ZAHIR','k':'\u00b135 M','uv':[0,0,38.4],'a':4.9,'b':7.1},{'n':'MENARA ALOR SETAR','k':'165.5 M','e':[261.4,460.6,150],'a':7.4,'b':9.2},{'n':'BALAI NOBAT','k':'DIUBAH SUAI 1906','uv':[109.8,132,23],'a':10.9,'b':12.4},{'n':'BALAI BESAR','k':'DIBINA 1893','uv':[152,15,16],'a':12.9,'b':14.7},{'n':'KUBAH UTAMA','k':'GARIS PUSAT 13.7 M','uv':[0,0,34],'a':15.7,'b':17.4}]
def ke(t):
    a,b,v=[x for x in AYAT if x[0]-.05<=t<=x[1]+.05][0]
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
