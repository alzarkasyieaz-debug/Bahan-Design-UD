import React from 'react';
import { useCurrentFrame } from 'remotion';
import { BODY, C, DISPLAY, Emas, Ikon, K, L, Muncul, Tajuk, Pembuka, Taip, kad, mula, ramp, tamat } from '../inti';

const Poster: React.FC<{ f: number; a: Record<'asas' | 'tajuk' | 'tarikh' | 'masa' | 'qr' | 'besar' | 'semak', number>; z: number }> = ({ f, a, z }) => {
  const p = (k: keyof typeof a) => ramp(f, a[k], a[k] + 16), besar = p('besar'), semak = p('semak');
  const Baris = ({ k, t }: { k: 'tarikh' | 'masa'; t: string }) => <div style={{ opacity: p(k), transform: `translateX(${-16 * (1 - p(k))}px)`, display: 'flex', alignItems: 'center', gap: 12, fontFamily: BODY, fontWeight: 700, fontSize: 25 + 6 * besar, color: C.navy1, marginTop: 14 }}><Ikon n={k === 'masa' ? 'jam' : 'kalendar'} s={32} w={C.goldD} />{t}{semak > 0.2 && k === 'tarikh' ? <Ikon n="semak" s={32} w="#2E8B57" /> : null}</div>;
  return <Muncul a={a.asas} z={z} dx={40} dy={0} style={{ left: 848, top: 296, width: 378, height: 534, borderRadius: 12, background: C.cream, boxShadow: '0 30px 70px rgba(0,0,0,.5)', overflow: 'hidden' }}>
    <div style={{ height: 26, background: `linear-gradient(90deg, ${C.goldD}, ${C.gold})` }} />
    <div style={{ padding: '30px 30px' }}>
      <div style={{ opacity: 1 - p('tajuk'), position: 'absolute', top: 200, left: 0, right: 0, textAlign: 'center', fontFamily: DISPLAY, fontSize: 190, color: 'rgba(16,34,74,.16)', lineHeight: 1 }}>?</div>
      <div style={{ opacity: p('tajuk'), transform: `scale(${0.9 + 0.1 * p('tajuk')})`, transformOrigin: 'left top', fontFamily: DISPLAY, fontSize: 92 + 14 * besar, lineHeight: 0.92, color: C.navy2 }}>KELAS<br />MENGAJI</div>
      <div style={{ opacity: p('tajuk'), height: 6, width: 120, background: C.gold, marginTop: 16, borderRadius: 3 }} />
      <Baris k="tarikh" t="Tarikh kelas" /><Baris k="masa" t="Masa kelas" />
    </div>
    <div style={{ opacity: p('qr'), position: 'absolute', right: 28, bottom: 28, width: 112, height: 112, border: `4px dashed ${C.navy3}`, borderRadius: 10, display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', fontFamily: BODY, fontWeight: 700, fontSize: 21, color: C.navy3 }}>Ruang<br />kod QR</div>
    <div style={{ opacity: p('asas'), position: 'absolute', left: 30, bottom: 30, fontFamily: BODY, fontSize: 21, fontWeight: 600, color: 'rgba(16,34,74,.55)' }}>A4</div>
  </Muncul>;
};

const Blok: React.FC<{ i: number; a: number; isi: number; z: number; tajuk: string; teks: string; top: number }> = ({ i, a, isi, z, tajuk, teks, top }) => (
  <Muncul a={a} z={z} dx={-40} dy={0} style={{ ...kad, left: 96, top, width: 716, height: 166, boxSizing: 'border-box', padding: '20px 30px', display: 'flex', gap: 26 }}>
    <div style={{ fontFamily: DISPLAY, fontSize: 104, lineHeight: 1.16, width: 48 }}><Emas>{i}</Emas></div>
    <div style={{ flex: 1 }}>
      <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 28, letterSpacing: 3, color: C.gold }}>{tajuk}</div>
      <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 30, lineHeight: 1.32, color: C.cream, marginTop: 6 }}><Taip a={isi} t={teks} laju={26} /></div>
    </div>
  </Muncul>
);

export const Arahan: React.FC = () => {
  const f = useCurrentFrame(); const id = 'arahan' as const; const s = mula(id), z = tamat(id) - 2;
  if (f < s - 4 || f > z + 12) return null;
  const a1 = L(id, 1), a2 = L(id, 2), teka = K(id, 1, 'meneka'), z2 = L(id, 8) - 6, r = L(id, 8), jimat = K(id, 8, 'jimat');
  const SOAL: [string, number, number][] = [['Saiz apa?', 112, 560], ['Untuk siapa?', 420, 600], ['Tarikh dan masa?', 140, 690], ['Gaya macam mana?', 480, 726]];
  return <>
    <Tajuk a={s} z={z} kecil="TABIAT 1" besar="ARAHAN YANG JELAS" />
    <Pembuka a={s + 12} z={K(id, 0, 'poster') - 8} no="1" ikon="sasaran" baris={['Beritahu Claude', 'apa yang anda mahu']} />
    <Muncul a={a1} z={a2 - 4} style={{ ...kad, left: 96, top: 300, width: 716, boxSizing: 'border-box', padding: '28px 34px', borderColor: 'rgba(224,100,92,.55)' }}>
      <div style={{ fontFamily: BODY, fontSize: 27, color: C.mute }}>Ramai orang tulis begini</div>
      <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 42, color: C.cream, marginTop: 14 }}><Taip a={K(id, 1, 'buatkan')} t="buatkan poster kelas mengaji" laju={20} /></div>
    </Muncul>
    {SOAL.map(([t, x, y], i) => <Muncul key={t} a={teka - 8 + i * 8} z={a2 - 4} s={0.7} dy={10} style={{ left: x, top: y, padding: '14px 28px 16px', borderRadius: 999, background: 'rgba(224,100,92,.18)', border: '1.5px solid rgba(224,100,92,.7)', fontFamily: BODY, fontWeight: 700, fontSize: 31, color: '#F6C3BF' }}>{t}</Muncul>)}
    <Poster f={f} z={z2} a={{ asas: K(id, 0, 'poster'), tajuk: K(id, 3, 'tajuk'), tarikh: K(id, 3, 'tarikh'), masa: K(id, 3, 'masa'), qr: K(id, 3, 'ruang'), besar: K(id, 5, 'mudah'), semak: K(id, 7, 'tarikh') }} />
    <Blok i={1} top={300} z={z2} a={K(id, 2, 'hasil')} isi={L(id, 3) - 4} tajuk="HASIL" teks="Poster A4, tajuk besar, tarikh, masa, dan ruang untuk kod QR." />
    <Blok i={2} top={484} z={z2} a={K(id, 4, 'sebab')} isi={K(id, 5, 'ibu')} tajuk="SEBAB" teks="Ibu bapa tengok di telefon, jadi tulisan mesti mudah dibaca." />
    <Blok i={3} top={668} z={z2} a={K(id, 6, 'cara')} isi={K(id, 7, 'semak')} tajuk="CARA SEMAK" teks="Semak ejaan. Pastikan tarikh sama dengan senarai saya." />
    <Muncul a={r} z={z} dx={-40} dy={0} style={{ ...kad, left: 96, top: 330, width: 1130, height: 190, boxSizing: 'border-box', padding: '0 44px', display: 'flex', alignItems: 'center', gap: 36, borderColor: 'rgba(224,100,92,.5)' }}>
      <Ikon n="silang" s={70} w={C.merah} /><div style={{ fontFamily: BODY }}><div style={{ fontWeight: 700, fontSize: 42, color: C.cream }}>Arahan pendek, Claude meneka</div><div style={{ fontSize: 32, color: C.mute, marginTop: 8 }}>Anda betulkan berkali-kali</div></div>
    </Muncul>
    <Muncul a={jimat - 8} z={z} dx={-40} dy={0} style={{ ...kad, left: 96, top: 552, width: 1130, height: 190, boxSizing: 'border-box', padding: '0 44px', display: 'flex', alignItems: 'center', gap: 36, borderColor: C.gold }}>
      <Ikon n="semak" s={70} w={C.hijau} /><div style={{ fontFamily: BODY }}><div style={{ fontWeight: 700, fontSize: 42, color: C.cream }}>Hasil, sebab, cara semak</div><div style={{ fontSize: 32, color: C.goldL, marginTop: 8 }}>Panjang sedikit, tetapi jimat masa</div></div>
    </Muncul>
  </>;
};
