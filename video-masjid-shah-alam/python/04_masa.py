"""Skrip suara, letak setiap ayat pada garis masa 60 s dan bina kapsyen.

Gaya skrip kali ini: berbual terus dengan penonton (soalan, teka-teki, arahan), bukan narasi dokumentari seperti video sebelumnya.
Jika audio/vo_kata.json wujud (cap masa perkataan sebenar ElevenLabs: [[perkataan, mula, tamat], ...]) kapsyen ikut suara;
jika belum, masa setiap perkataan dianggarkan daripada kelajuan suara Shahrul dalam video terdahulu (kira-kira 14 aksara sesaat)."""
import json,os
# (masa mula dalam video, had tamat, teks; '/' = baris baharu, *kata* = emas)
SKRIP=[(1.35,6.9,"Pada hari yang cerah,/kubah ini boleh dilihat"),(None,6.9,"dari *Kuala* *Lumpur.*"),
 (7.55,13.6,"*Empat* *menara.*"),(None,13.6,"Setiap satu,/*seratus* *empat* *puluh* *dua* *meter.*"),
 (14.10,17.2,"Boleh teka...|masjid mana?"),
 (18.75,21.0,"Ya.|*Masjid* *Biru.*"),
 (21.70,26.4,"Nama penuhnya,/*Masjid* *Sultan* *Salahuddin*/*Abdul* *Aziz* *Shah.*"),
 (27.10,30.0,"Masjid *terbesar*/di *Malaysia.*"),
 (31.00,35.8,"Lebar kubahnya sahaja,/*lima* *puluh* *satu* *meter.*"),
 (38.10,41.6,"Sekarang,/tunggu matahari turun..."),
 (43.30,46.2,"betul-betul/di belakangnya."),
 (49.70,52.0,"Cuba toleh semula."),
 (55.10,59.3,"Siang atau malam...|mana pilihan anda?")]
# teks yang dihantar ke ElevenLabs (satu penjanaan sahaja)
TEKS="Pada hari yang cerah, kubah ini boleh dilihat dari Kuala Lumpur. ... Empat menara. ... Setiap satu, seratus empat puluh dua meter. ... Boleh teka... masjid mana? ... Ya. Masjid Biru. ... Nama penuhnya, Masjid Sultan Salahuddin Abdul Aziz Shah. ... Masjid terbesar di Malaysia. ... Lebar kubahnya sahaja, lima puluh satu meter. ... Sekarang, tunggu matahari turun... betul-betul di belakangnya. ... Cuba toleh semula. ... Siang atau malam... mana pilihan anda?"
# penanda dalam mod imbasan: uv = paksi masjid (tinggi dari aras tasik; lantai masjid = 9.6 m); ukuran daripada Mosqpedia
PENANDA=[{'n':'MENARA','k':'142.3 M','uv':[-54.7,-52.2,122],'a':5.0,'b':7.2},{'n':'KUBAH','k':'Ø 51.2 M','uv':[0,0,72],'a':8.6,'b':9.8},{'n':'PUNCAK KUBAH','k':'106.7 M','uv':[0,0,114],'a':9.9,'b':11.1}]
def huraian(s): return [[(w.strip('*'),w.startswith('*')) for w in ln.split()] for ln in s.split('/')]
AP='audio/vo_kata.json'; ada=os.path.exists(AP) and os.path.exists('audio/vo_shahrul.wav')
K=[tuple(k) for k in json.load(open(AP))] if ada else None
vo=[];out=[];i=0;akhir=0
for mula,had,teks in SKRIP:
    for bahagian in teks.split('|'):
        L=huraian(bahagian); W=[w for l in L for w in l]
        if ada:
            klip=K[i:i+len(W)]; assert [k[0] for k in klip]==[w[0] for w in W],(klip,W)
            a,b=klip[0][1],klip[-1][2]
            at=mula if mula is not None else akhir+min(.7,max(.12,a-K[i-1][2]))
            vo.append([round(max(0,a-.06),3),round(b+.14,3),round(at-.06,3)]); T=[(at+k[1]-a,at+k[2]-a) for k in klip]
        else:
            at=mula if mula is not None else akhir+.42; T=[];u=at
            for w,_ in W: d=(len(w)+1)/14.2; T.append((u,u+d-.06)); u+=d+(.28 if w[-1] in ',.' and w!=W[-1][0] else 0)
        i+=len(W);akhir=T[-1][1];mula=None; assert akhir<=had+.01,(bahagian,akhir,had)
        it=iter(T);G=[]
        for l in L:
            r=[]
            for w,e in l: s,f=next(it); r.append({'t':w,'s':round(s,3),'f':round(f,3),'e':e})
            G.append(r)
        out.append({'a':G[0][0]['s']-.05,'b':akhir+.55,'t':G})
for p,q in zip(out,out[1:]): p['b']=min(p['b'],q['a']-.30) if q['a']-p['b']<.6 else p['b']
json.dump({'vo':vo,'anggaran':not ada,'kapsyen':out,'penanda':PENANDA},open('data/masa.json','w'),ensure_ascii=False)
print('suara sebenar' if ada else 'ANGGARAN (suara belum dijana)','| aksara untuk ElevenLabs:',len(TEKS))
for o in out: print('%.2f-%.2f'%(o['a'],o['b']),' / '.join(' '.join(w['t'] for w in l) for l in o['t']))
