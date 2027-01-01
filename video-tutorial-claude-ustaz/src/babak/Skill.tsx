import React from 'react';
import { useCurrentFrame } from 'remotion';
import { BODY, C, DISPLAY, Emas, Ikon, K, L, Muncul, NamaIkon, Nota, Tajuk, Pembuka, Taip, kad, mula, ramp, tamat } from '../inti';

const BAHAN: [string, NamaIkon, string][] = [['Slaid', 'slaid', 'slaid'], ['Nota peserta', 'fail', 'nota'], ['Kuiz', 'kuiz', 'kuiz']];
const ISI: [string, string, string][] = [['Gaya tulisan saya', 'Mesra, ringkas, ayat pendek', 'gaya'], ['Format slaid', 'Satu idea satu slaid', 'format'], ['Senarai semak', 'Ejaan, nama, tarikh', 'perkara']];

export const Skill: React.FC = () => {
  const f = useCurrentFrame(); const id = 'skill' as const; const s = mula(id), z = tamat(id) - 2;
  if (f < s - 4 || f > z + 12) return null;
  const a1 = L(id, 1), a2 = L(id, 2), a4 = L(id, 4), a5 = L(id, 5), a6 = L(id, 6), taip = K(id, 4, 'taip'), jadi = K(id, 4, 'claude'), tekan = K(id, 5, 'tekan'), sch = K(id, 5, 'scheduled');
  const baru = ramp(f, tekan, tekan + 10), hs = ramp(f, sch, sch + 12);
  return <>
    <Tajuk a={s} z={z} kecil="TABIAT 2" besar="SKILL YANG BOLEH DIULANG" />
    <Pembuka a={s + 12} z={K(id, 0, 'panduan') - 18} no="2" ikon="ulang" baris={['Simpan cara kerja anda,', 'guna semula bila perlu']} />
    {/* apa itu skill */}
    <Muncul a={K(id, 0, 'panduan') - 10} z={a1 - 4} style={{ ...kad, left: 96, top: 330, width: 530, height: 330, boxSizing: 'border-box', padding: '44px 44px' }}>
      <Ikon n="fail" s={76} /><div style={{ fontFamily: DISPLAY, fontSize: 82, lineHeight: 1, color: C.cream, marginTop: 24 }}>TULIS SEKALI</div><div style={{ fontFamily: BODY, fontSize: 31, color: C.mute, marginTop: 8 }}>Panduan kerja anda</div>
    </Muncul>
    <Muncul a={K(id, 0, 'claude') - 8} z={a1 - 4} s={0.6} dy={0} style={{ left: 634, top: 462 }}><Ikon n="anak" s={64} /></Muncul>
    <Muncul a={K(id, 0, 'claude')} z={a1 - 4} style={{ ...kad, left: 696, top: 330, width: 530, height: 330, boxSizing: 'border-box', padding: '44px 44px', borderColor: C.gold }}>
      <Ikon n="ulang" s={76} /><div style={{ fontFamily: DISPLAY, fontSize: 82, lineHeight: 1, marginTop: 24 }}><Emas>GUNA BERULANG</Emas></div><div style={{ fontFamily: BODY, fontSize: 31, color: C.mute, marginTop: 8 }}>Claude ikut setiap kali perlu</div>
    </Muncul>
    {/* bahan latihan mingguan */}
    <Muncul a={K(id, 1, 'setiap')} z={K(id, 2, 'simpan') - 8} dx={-30} dy={0} style={{ left: 96, top: 312, fontFamily: BODY, fontWeight: 700, fontSize: 38, color: C.cream, display: 'flex', alignItems: 'center', gap: 18 }}><Ikon n="kalendar" s={52} />Setiap minggu: bahan latihan</Muncul>
    {BAHAN.map(([t, ik, k], i) => <Muncul key={t} a={K(id, 1, k)} z={K(id, 2, 'simpan') - 8} dy={40} style={{ ...kad, left: 96 + i * 384, top: 404, width: 362, height: 320, boxSizing: 'border-box', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 28 }}><Ikon n={ik} s={118} /><div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 40, color: C.cream }}>{t}</div></Muncul>)}
    {/* fail skill */}
    <Muncul a={K(id, 2, 'simpan')} z={a4 - 4} style={{ ...kad, left: 96, top: 300, width: 1130, height: 540, overflow: 'hidden' }}>
      <div style={{ height: 88, display: 'flex', alignItems: 'center', gap: 18, padding: '0 34px', background: 'rgba(3,8,18,.5)', borderBottom: '1.5px solid rgba(227,176,75,.25)', fontFamily: BODY, fontWeight: 700, fontSize: 33, color: C.cream }}><Ikon n="folder" s={44} />bahan-latihan<Ikon n="anak" s={30} w={C.mute} /><span style={{ color: C.gold }}>SKILL.md</span></div>
      {ISI.map(([t, d, k], i) => <Muncul key={t} a={K(id, 3, k)} dx={-30} dy={0} style={{ left: 40, top: 118 + i * 136, width: 1050, height: 116, borderRadius: 18, background: 'rgba(169,182,207,.10)', display: 'flex', alignItems: 'center', gap: 28, padding: '0 32px', boxSizing: 'border-box', fontFamily: BODY }}><Ikon n="semak" s={50} w={C.hijau} /><div><div style={{ fontWeight: 700, fontSize: 36, color: C.cream }}>{t}</div><div style={{ fontSize: 28, color: C.mute, marginTop: 2 }}>Contoh: {d}</div></div></Muncul>)}
    </Muncul>
    {/* panggil skill */}
    <Muncul a={a4} z={a5 - 4} style={{ ...kad, left: 96, top: 316, width: 1130, height: 150, boxSizing: 'border-box', display: 'flex', alignItems: 'center', gap: 24, padding: '0 40px', borderColor: C.gold }}>
      <Ikon n="tambah" s={46} w={C.mute} /><div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 54, color: C.goldL }}><Taip a={taip + 8} t="/bahan-latihan" laju={11} /></div>
    </Muncul>
    {BAHAN.map(([t, ik], i) => <Muncul key={t} a={jadi + i * 9} z={a5 - 4} dy={-30} style={{ ...kad, left: 96 + i * 384, top: 512, width: 362, height: 226, boxSizing: 'border-box', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 18 }}><Ikon n={ik} s={82} /><div style={{ display: 'flex', alignItems: 'center', gap: 12, fontFamily: BODY, fontWeight: 700, fontSize: 34, color: C.cream }}>{t}<Ikon n="semak" s={34} w={C.hijau} /></div></Muncul>)}
    {/* jadual */}
    <Muncul a={a5} z={a6 - 4} style={{ ...kad, left: 96, top: 300, width: 1130, height: 500, overflow: 'hidden', fontFamily: BODY }}>
      <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: 330, background: 'rgba(3,8,18,.5)', borderRight: '1.5px solid rgba(227,176,75,.22)', padding: 26, boxSizing: 'border-box' }}>
        <div style={{ fontSize: 26, fontWeight: 700, color: C.mute, padding: '8px 20px 20px' }}>Tab Code</div>
        <div style={{ height: 18, width: 170, borderRadius: 9, background: 'rgba(169,182,207,.2)', margin: '14px 20px 30px' }} />
        <div style={{ display: 'flex', alignItems: 'center', gap: 16, padding: '18px 20px', borderRadius: 16, fontSize: 32, fontWeight: 700, color: hs > 0.5 ? C.navy1 : C.cream, background: `rgba(227,176,75,${hs})` }}><Ikon n="jam" s={38} w={hs > 0.5 ? C.navy1 : C.gold} />Scheduled</div>
        <div style={{ height: 18, width: 210, borderRadius: 9, background: 'rgba(169,182,207,.2)', margin: '34px 20px 0' }} /><div style={{ height: 18, width: 140, borderRadius: 9, background: 'rgba(169,182,207,.2)', margin: '30px 20px 0' }} />
      </div>
      <Muncul a={sch + 6} dy={0} style={{ right: 36, top: 32, padding: '16px 30px 18px', borderRadius: 16, fontSize: 32, fontWeight: 700, color: baru > 0.5 ? C.navy1 : C.goldL, background: `rgba(227,176,75,${0.14 + 0.86 * baru})`, border: `1.5px solid ${C.gold}`, display: 'flex', alignItems: 'center', gap: 12 }}><Ikon n="tambah" s={34} w={baru > 0.5 ? C.navy1 : C.gold} />New task</Muncul>
      <Muncul a={tekan + 12} style={{ left: 372, top: 142, width: 718 }}>
        {[['Tugasan', '/bahan-latihan'], ['Bila', 'Setiap minggu']].map(([k, v]) => <div key={k} style={{ height: 138, marginBottom: 20, borderRadius: 18, background: 'rgba(169,182,207,.10)', padding: '24px 32px', boxSizing: 'border-box' }}><div style={{ fontSize: 27, color: C.mute }}>{k}</div><div style={{ fontSize: 42, fontWeight: 700, color: C.cream, marginTop: 4 }}>{v}</div></div>)}
      </Muncul>
    </Muncul>
    <Nota a={a5 + 10} z={a6 - 4} t="Ilustrasi ringkas. Rupa sebenar boleh berbeza mengikut versi aplikasi." />
    {/* peringatan */}
    <Muncul a={K(id, 6, 'ingat') - 6} z={z} dx={-30} dy={0} style={{ left: 96, top: 306, fontFamily: BODY, fontWeight: 700, fontSize: 38, color: C.goldL }}>Kalau tugasan berjalan di komputer anda:</Muncul>
    {([['KOMPUTER HIDUP', 'komputer', K(id, 6, 'hidup') - 14], ['APLIKASI TERBUKA', 'slaid', K(id, 6, 'aplikasi')]] as [string, NamaIkon, number][]).map(([t, ik, a], i) => <Muncul key={t} a={a} z={z} dy={40} style={{ ...kad, left: 96 + i * 580, top: 396, width: 550, height: 330, boxSizing: 'border-box', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 26, borderColor: C.gold }}><Ikon n={ik} s={130} /><div style={{ display: 'flex', alignItems: 'center', gap: 16, fontFamily: DISPLAY, fontSize: 68, lineHeight: 1, color: C.cream }}>{t}<Ikon n="semak" s={50} w={C.hijau} /></div></Muncul>)}
  </>;
};
