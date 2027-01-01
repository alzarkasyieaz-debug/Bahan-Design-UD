"""Skrip suara, letak setiap ayat pada garis masa 60 s dan bina kapsyen.

Gaya skrip kali ini: masjid itu sendiri yang bercerita ("aku"), bukan narasi dokumentari dan bukan teka-teki seperti video sebelumnya.
Jika audio/vo_kata.json wujud (cap masa perkataan sebenar ElevenLabs: [[perkataan, mula, tamat], ...]) kapsyen ikut suara;
jika belum, masa setiap perkataan dianggarkan daripada kelajuan suara Shahrul dalam video terdahulu (kira-kira 14 aksara sesaat)."""
import json,os
# (masa mula dalam video, had tamat, teks; '/' = baris baharu, *kata* = emas)
SKRIP=[(1.35,6.9,"Dari bukit ini,/aku memandang *Selat* *Johor*"),(None,6.9,"lebih *seratus* *tahun.*"),
 (7.55,13.7,"*Sultan* *Abu* *Bakar*/memulakan aku..."),(None,13.7,"tetapi baginda mangkat/sebelum aku siap."),
 (14.35,17.3,"Tahun *seribu*/*sembilan* *ratus...*"),
 (18.75,20.9,"aku *berdiri.*"),
 (21.70,26.6,"*Masjid* *Negeri*/*Sultan* *Abu* *Bakar,*|Johor Bahru."),
 (27.40,31.9,"Menaraku mengingatkan orang/pada *menara* *jam* *Inggeris.*"),
 (32.60,36.2,"Kubahku gelap...|dindingku krim."),
 (38.30,41.4,"Siang datang,/siang pergi..."),
 (43.00,46.2,"matahari tenggelam/di *hujung* *selat.*"),
 (50.00,52.2,"Pandang aku semula."),
 (55.00,59.3,"Lampuku menyala...|*singgahlah.*")]
# teks yang dihantar ke ElevenLabs (satu penjanaan sahaja)
TEKS="Dari bukit ini, aku memandang Selat Johor lebih seratus tahun. ... Sultan Abu Bakar memulakan aku... tetapi baginda mangkat sebelum aku siap. ... Tahun seribu sembilan ratus... aku berdiri. ... Masjid Negeri Sultan Abu Bakar, Johor Bahru. ... Menaraku mengingatkan orang pada menara jam Inggeris. ... Kubahku gelap... dindingku krim. ... Siang datang, siang pergi... matahari tenggelam di hujung selat. ... Pandang aku semula. ... Lampuku menyala... singgahlah."
# penanda dalam mod imbasan: uv = paksi masjid (tinggi dari aras laut; halaman masjid = 19.6 m); ukuran daripada pelan KALAM dan foto MIT 1986
PENANDA=[{'n':'SELAT JOHOR','k':'0 M','uv':[10,-205,1],'a':2.6,'b':4.9},{'n':'MENARA SELATAN','k':'± 26.6 M','uv':[0,-20,46],'a':5.4,'b':7.5},{'n':'DEWAN SOLAT','k':'40.7 × 30 M','uv':[3,0,33],'a':8.2,'b':10.0},{'n':'MENARA UTARA','k':'SIAP 1900','uv':[0,20,46],'a':16.0,'b':17.6}]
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
            lepas=K[i+len(W)][1] if i+len(W)<len(K) else 1e9; vo.append([round(max(0,a-.06),3),round(min(b+.14,lepas-.015),3),round(at-min(.06,a),3)]); T=[(at+k[1]-a,at+k[2]-a) for k in klip]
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
