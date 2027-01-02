"""Skrip suara, letak setiap ayat pada garis masa 60 s dan bina kapsyen.

Gaya skrip kali ini: kisah dua masjid pada satu tapak (dahulu dan kini). Separuh pertama, dalam imbasan biru, tentang masjid 1964 yang sudah tiada; masjid hari ini muncul bersama gelombang cahaya.
Jika audio/vo_kata.json wujud (cap masa perkataan sebenar ElevenLabs: [[perkataan, mula, tamat], ...]) kapsyen ikut suara;
jika belum, masa setiap perkataan dianggarkan daripada kelajuan suara Shahrul dalam video terdahulu (kira-kira 14 aksara sesaat)."""
import json,os
# (masa mula dalam video, had tamat, teks; '/' = baris baharu, *kata* = emas)
SKRIP=[(1.35,6.9,"Di tapak ini dahulu,/ada masjid *zaman* *angkasa.*"),
 (6.15,13.9,"Kubahnya *lima* *puluh* *meter,*/menaranya bagai *roket...*"),(None,13.9,"tapi bumbungnya/*selalu* *bocor.*"),
 (14.60,17.3,"Maka ia *dirobohkan.*"),
 (18.60,21.0,"Lalu *lahir* yang *baharu.*"),
 (21.90,26.4,"*Masjid* *Negeri* *Pahang,*|Kuantan."),
 (27.40,31.9,"Empat menara/setinggi *lima* *puluh* *lima* *meter.*"),
 (32.70,36.9,"Kubahnya *biru* *diraja,*/berjalin *berlian* *putih.*"),
 (38.60,41.6,"Siang berlalu/di *Sungai* *Kuantan...*"),
 (43.20,46.2,"dan *Maghrib* pun tiba."),
 (50.10,52.4,"Toleh sekali lagi."),
 (54.90,59.3,"Dahulu roket...|kini *cahaya.*")]
# teks yang dihantar ke ElevenLabs (satu penjanaan sahaja)
TEKS="Di tapak ini dahulu, ada masjid zaman angkasa. ... Kubahnya lima puluh meter, menaranya bagai roket... tapi bumbungnya selalu bocor. ... Maka ia dirobohkan. ... Lalu lahir yang baharu. ... Masjid Negeri Pahang, Kuantan. ... Empat menara setinggi lima puluh lima meter. ... Kubahnya biru diraja, berjalin berlian putih. ... Siang berlalu di Sungai Kuantan... dan Maghrib pun tiba. ... Toleh sekali lagi. ... Dahulu roket... kini cahaya."
# penanda dalam mod imbasan: uv = paksi masjid (tinggi dari aras sungai; laman masjid = 4.2 m); ukuran daripada foto udara yang diselesaikan sebagai kamera, Mosqpedia (180 kaki) dan laman Menara Kuantan 188
PENANDA=[{'n':'SUNGAI KUANTAN','k':'0 M','uv':[178,-500,1],'a':.9,'b':2.9},{'n':'MENARA KUANTAN 188','k':'188 M','uv':[127,-424,20],'a':2.2,'b':4.2},{'n':'PADANG MBK 1','k':'2.2 HEKTAR','uv':[-45,-170,5],'a':5.4,'b':7.6},{'n':'KUBAH BAHARU','k':'40 M','uv':[0,0,45],'a':15.9,'b':17.5},{'n':'MENARA BAHARU','k':'180 KAKI ≈ 55 M','uv':[-21.2,-21.2,59],'a':15.4,'b':17.5}]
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
