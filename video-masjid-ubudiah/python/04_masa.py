"""Letak setiap ayat suara Shahrul pada garis masa 60 s dan bina kapsyen mengikut cap masa perkataan sebenar ElevenLabs."""
import json
# (mula_klip, tamat_klip, masa_dalam_video)
AYAT=[(0.00,4.95,1.20),(5.12,12.0,6.70),(12.25,17.0,14.95),(17.20,26.3,21.90),(26.50,32.5,31.60),(32.72,37.4,38.30),(37.62,41.4,47.75),(41.62,45.04,53.70)]
KATA="""Kuala .16 .48|Kangsar. .56 1.44|Bandar 1.68 2|Diraja 2.08 2.64|Negeri 2.8 3.12|Perak. 3.2 4.36|Di 5.2 5.28|sini, 5.36 6.08|Sungai 6.16 6.4|Perak 6.56 6.88|mengalir 6.96 7.36|tenang, 7.44 8.24|melewati 8.28 8.8|Istana 8.84 9.2|Iskandariah 9.28 10.16|di 10.24 10.32|Bukit 10.36 10.64|Chandan. 10.68 11.35|Dan 12.32 12.56|di 12.64 12.72|bukit 12.8 13.04|yang 13.12 13.2|sama... 13.28 14.16|berdirinya 14.24 14.88|Masjid 15.04 15.44|Ubudiah. 15.6 16.24|Dititahkan 17.28 17.92|oleh 18 18.2|Sultan 18.24 18.56|Idris, 18.64 19.52|direka 19.6 20.08|oleh 20.16 20.4|Arthur 20.48 20.8|Benison 20.96 21.36|Hubback, 21.48 22.24|dan 22.32 22.4|siap 22.56 22.88|pada 22.96 23.12|tahun 23.2 23.44|1917. 23.6 25.52|Kubah 26.56 26.8|emasnya 26.88 27.44|dikawal 27.52 28.08|empat 28.24 28.48|menara, 28.56 29.36|setinggi 29.44 29.92|126 30 31.2|kaki. 31.28 31.86|Lebih 32.8 33.04|seabad 33.12 33.68|berlalu. 33.76 34.4|Siang 34.96 35.36|berganti 35.68 36.16|senja. 36.28 36.72|Namun 37.68 38|cahayanya... 38.08 39.2|tidak 39.32 39.52|pernah 39.68 40.08|padam. 40.16 40.79|Masjid 41.84 42.16|Ubudiah. 42.32 43.08|Permata 43.28 43.84|Kuala 44 44.24|Kangsar. 44.32 45.12"""
K=[(a,float(b),float(c)) for a,b,c in (k.split() for k in KATA.split('|'))]
EMAS={'Kangsar.','Iskandariah','Ubudiah.','1917.','126','kaki.','padam.','Diraja','Sungai','Perak','Istana','Masjid','Kuala'}
CAP=[[[ 'Kuala','Kangsar.']],[['Bandar','Diraja'],['Negeri','Perak.']],[['Di','sini,','Sungai','Perak'],['mengalir','tenang,']],[['melewati'],['Istana','Iskandariah']],[['di','Bukit','Chandan.']],[['Dan','di','bukit','yang','sama...']],[['berdirinya'],['Masjid','Ubudiah.']],
 [['Dititahkan','oleh'],['Sultan','Idris,']],[['direka','oleh'],['Arthur','Benison','Hubback,']],[['dan','siap','pada'],['tahun','1917.']],[['Kubah','emasnya'],['dikawal','empat','menara,']],[['setinggi','126','kaki.']],[['Lebih','seabad','berlalu.']],[['Siang','berganti','senja.']],[['Namun','cahayanya...']],[['tidak','pernah','padam.']],[['Masjid','Ubudiah.']],[['Permata'],['Kuala','Kangsar.']]]
def ke(t):
    a,b,v=[x for x in AYAT if x[0]<=t+.05][-1]
    return t-a+v
i=0;out=[]
for c in CAP:
    L=[]
    for ln in c:
        r=[]
        for w in ln:
            assert K[i][0]==w,(K[i],w); r.append({'t':w,'s':round(ke(K[i][1]),3),'f':round(ke(K[i][2]),3),'e':w in EMAS}); i+=1
        L.append(r)
    out.append({'a':L[0][0]['s']-.05,'b':L[-1][-1]['f']+.35,'t':L})
assert i==len(K)
for p,q in zip(out,out[1:]): p['b']=min(p['b'],q['a']-.30) if q['a']-p['b']<.6 else p['b']
json.dump({'vo':AYAT,'kapsyen':out},open('data/masa.json','w'),ensure_ascii=False)
for o in out: print('%.2f-%.2f'%(o['a'],o['b']),' / '.join(' '.join(w['t'] for w in l) for l in o['t']))
