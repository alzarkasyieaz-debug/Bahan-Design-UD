import React from 'react';
import { useCurrentFrame } from 'remotion';
import { BODY, C, DISPLAY, Ikon, K, L, Muncul, NamaIkon, Nota, Tajuk, Taip, kad, mula, ramp, tamat } from '../inti';

const ALAT: [string, NamaIkon, string][] = [['Gmail', 'emel', 'gmail'], ['Google Calendar', 'kalendar', 'google'], ['dan banyak lagi', 'palam', 'banyak']];
export const Sambungan: React.FC = () => {
  const f = useCurrentFrame(); const id = 'sambungan' as const; const s = mula(id), z = tamat(id) - 2;
  if (f < s - 4 || f > z + 12) return null;
  const a1 = L(id, 1), a2 = L(id, 2), a3 = L(id, 3), a4 = L(id, 4), plus = K(id, 1, 'tambah'), con = K(id, 1, 'connectors'), hp = ramp(f, plus, plus + 10), hc = ramp(f, con, con + 12);
  const LANGKAH: [string, string, NamaIkon, number][] = [['Cari e-mel', 'Pertanyaan kelas minggu ini', 'emel', K(id, 2, 'cari')], ['Semak kalendar', 'Cari masa yang lapang', 'kalendar', K(id, 2, 'semak')], ['Cadangkan tarikh', 'Tiga tarikh yang kosong', 'semak', K(id, 2, 'cadangkan')]];
  const pilih = [9, 17, 25];
  return <>
    <Tajuk a={s} z={z} kecil="TABIAT 3" besar="SAMBUNGAN KE ALAT KERJA" />
    {/* rajah sambungan */}
    {ALAT.slice(0, 2).map(([t, ik], i) => <Muncul key={t} a={K(id, 0, 'alat') - 4 + i * 8} z={a1 - 4} dx={i ? 50 : -50} dy={0} style={{ ...kad, left: i ? 876 : 96, top: 400, width: 350, height: 260, boxSizing: 'border-box', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 20 }}><Ikon n={ik} s={92} /><div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 34, color: C.cream }}>{t}</div></Muncul>)}
    <Muncul a={K(id, 0, 'sambungkan')} z={a1 - 4} s={0.7} dy={0} style={{ ...kad, left: 526, top: 430, width: 270, height: 200, boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: DISPLAY, fontSize: 84, color: C.goldL, borderColor: C.gold }}>CLAUDE</Muncul>
    {[446, 796].map((x, i) => <Muncul key={x} a={K(id, 0, 'alat') + 8} z={a1 - 4} dy={0} style={{ left: x, top: 528, width: 80, height: 5, background: `repeating-linear-gradient(90deg, ${C.gold} 0 14px, transparent 14px 24px)`, backgroundPositionX: (i ? 1 : -1) * f * 1.2 }} />)}
    {/* menu + */}
    <Muncul a={a1} z={a2 - 4} style={{ ...kad, left: 96, top: 716, width: 1130, height: 120, boxSizing: 'border-box', display: 'flex', alignItems: 'center', gap: 26, padding: '0 30px', fontFamily: BODY }}>
      <div style={{ width: 70, height: 70, borderRadius: 18, display: 'flex', alignItems: 'center', justifyContent: 'center', background: `rgba(227,176,75,${0.12 + 0.88 * hp})`, border: `2px solid ${C.gold}`, transform: `scale(${1 + 0.16 * Math.sin(Math.PI * ramp(f, plus, plus + 14, (x) => x))})` }}><Ikon n="tambah" s={46} w={hp > 0.5 ? C.navy1 : C.gold} /></div>
      <div style={{ fontSize: 34, color: C.mute }}>Tulis arahan anda di sini</div>
    </Muncul>
    <Muncul a={plus + 12} z={a2 - 4} dy={30} style={{ ...kad, left: 96, top: 320, width: 440, boxSizing: 'border-box', padding: 16, fontFamily: BODY }}>
      {['Files', 'Connectors', 'Skills', 'Plugins'].map((t, i) => { const h = i === 1 ? hc : 0; return <div key={t} style={{ height: 82, borderRadius: 14, display: 'flex', alignItems: 'center', gap: 20, padding: '0 24px', fontSize: 34, fontWeight: 700, color: h > 0.5 ? C.navy1 : i === 1 ? C.cream : C.mute, background: `rgba(227,176,75,${h})` }}><Ikon n={(['fail', 'palam', 'ulang', 'tambah'] as NamaIkon[])[i]} s={38} w={h > 0.5 ? C.navy1 : i === 1 ? C.gold : C.mute} />{t}{i === 1 ? <div style={{ marginLeft: 'auto' }}><Ikon n="anak" s={32} w={h > 0.5 ? C.navy1 : C.mute} /></div> : null}</div>; })}
    </Muncul>
    {ALAT.map(([t, ik, k], i) => <Muncul key={t} a={K(id, 1, k)} z={a2 - 4} dx={-40} dy={0} style={{ ...kad, left: 566, top: 320 + i * 124, width: 660, height: 106, boxSizing: 'border-box', display: 'flex', alignItems: 'center', gap: 26, padding: '0 32px', fontFamily: BODY, fontWeight: 700, fontSize: 38, color: i === 2 ? C.mute : C.cream }}><Ikon n={ik} s={52} />{t}{i < 2 ? <div style={{ marginLeft: 'auto', fontSize: 25, color: C.navy1, background: C.gold, borderRadius: 999, padding: '7px 20px 9px' }}>Sambung</div> : null}</Muncul>)}
    <Nota a={a1 + 10} z={a2 - 4} t="Ilustrasi ringkas. Nama menu boleh berbeza mengikut versi aplikasi." />
    {/* contoh kerja */}
    {LANGKAH.map(([t, d, ik, a], i) => <Muncul key={t} a={a} z={a4 - 4} dx={-40} dy={0} style={{ ...kad, left: 96, top: 316 + i * 168, width: 620, height: 146, boxSizing: 'border-box', display: 'flex', alignItems: 'center', gap: 28, padding: '0 34px', fontFamily: BODY }}><Ikon n={ik} s={64} /><div><div style={{ fontWeight: 700, fontSize: 38, color: C.cream }}>{t}</div><div style={{ fontSize: 29, color: C.mute, marginTop: 4 }}>{d}</div></div></Muncul>)}
    <Muncul a={K(id, 2, 'kalendar') - 6} z={a4 - 4} dx={40} dy={0} style={{ ...kad, left: 750, top: 316, width: 476, height: 482, boxSizing: 'border-box', padding: '28px 30px', fontFamily: BODY }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 14, fontWeight: 700, fontSize: 32, color: C.cream, marginBottom: 20 }}><Ikon n="kalendar" s={42} />Kalendar</div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: 9 }}>{Array.from({ length: 35 }, (_, i) => { const j = pilih.indexOf(i), a = K(id, 2, 'tiga') + j * 8, p = j < 0 ? 0 : ramp(f, a, a + 14), penuh = [1, 3, 8, 11, 12, 15, 19, 22, 24, 29, 32].includes(i); return <div key={i} style={{ height: 62, borderRadius: 12, background: p > 0 ? `rgba(227,176,75,${0.12 + 0.88 * p})` : penuh ? 'rgba(169,182,207,.34)' : 'rgba(169,182,207,.10)', transform: `scale(${1 + 0.14 * Math.sin(Math.PI * p)})`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{p > 0.4 ? <Ikon n="semak" s={34} w={C.navy1} /> : null}</div>; })}</div>
    </Muncul>
    <Muncul a={K(id, 3, 'salin') - 20} z={a4 - 4} s={0.8} dy={10} style={{ left: 750, top: 816, width: 476, textAlign: 'center', padding: '12px 0 14px', borderRadius: 999, background: C.gold, fontFamily: BODY, fontWeight: 700, fontSize: 30, color: C.navy1 }}>Tak perlu salin dan tampal</Muncul>
    {/* keselamatan */}
    {([['BERI AKSES YANG PERLU', 'Sambung alat yang anda guna sahaja', 'kunci', K(id, 4, 'beri')], ['SEMAK SEBELUM HANTAR', 'Baca dulu, kemudian luluskan', 'mata', K(id, 4, 'semak')]] as [string, string, NamaIkon, number][]).map(([t, d, ik, a], i) => <Muncul key={t} a={a} z={z} dx={-50} dy={0} style={{ ...kad, left: 96, top: 330 + i * 232, width: 1130, height: 206, boxSizing: 'border-box', display: 'flex', alignItems: 'center', gap: 44, padding: '0 50px', borderColor: C.gold }}><Ikon n={ik} s={104} /><div><div style={{ fontFamily: DISPLAY, fontSize: 82, lineHeight: 1, color: C.cream }}>{t}</div><div style={{ fontFamily: BODY, fontSize: 34, color: C.mute, marginTop: 6 }}>{d}</div></div></Muncul>)}
  </>;
};
