import React from 'react';
import { useCurrentFrame } from 'remotion';
import { BODY, C, DISPLAY, Emas, Ikon, K, L, Muncul, NamaIkon, kad, ramp, tamat } from '../inti';

const TIGA: [string, string, NamaIkon][] = [['Arahan yang jelas', 'arahan', 'sasaran'], ['Skill yang boleh diulang', 'skill', 'ulang'], ['Sambungan ke alat kerja', 'sambungan', 'palam']];
export const TigaTabiat: React.FC<{ masaKad: number[]; z: number; aktif?: boolean }> = ({ masaKad, z }) => {
  const f = useCurrentFrame();
  return <>{TIGA.map(([t, , ik], i) => {
    const a = masaKad[i], k = ramp(f, a, a + 20) * (1 - ramp(f, a + 40, a + 70));
    return <Muncul key={t} a={a} z={z} dx={-60} dy={0} style={{ ...kad, left: 96, top: 372 + i * 168, width: 1120, height: 146, display: 'flex', alignItems: 'center', gap: 34, padding: '0 40px', boxSizing: 'border-box', borderColor: `rgba(227,176,75,${0.3 + 0.7 * k})` }}>
      <div style={{ fontFamily: DISPLAY, fontSize: 108, lineHeight: 1, width: 62 }}><Emas>{i + 1}</Emas></div>
      <div style={{ width: 2, height: 78, background: 'rgba(227,176,75,.35)' }} />
      <Ikon n={ik} s={58} />
      <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 48, color: C.cream }}>{t}</div>
    </Muncul>;
  })}</>;
};

export const Pengenalan: React.FC = () => {
  const f = useCurrentFrame(); const id = 'pengenalan' as const; const z = tamat(id) - 2;
  if (f > z + 12) return null;
  const a1 = K(id, 1, 'bukan'), a2 = K(id, 1, 'cara'), z1 = L(id, 2) - 6, n = K(id, 2, 'saya'), nz = K(id, 2, 'tiga') - 10, coret = ramp(f, a1 + 14, a1 + 28);
  return <>
    <Muncul a={K(id, 0, 'ramai')} z={L(id, 1) - 6} dx={-40} dy={0} style={{ ...kad, left: 84, top: 300, width: 440, padding: '30px 34px', boxSizing: 'border-box' }}>
      <div style={{ fontFamily: BODY, fontSize: 28, color: C.mute }}>Ramai orang</div>
      <div style={{ fontFamily: DISPLAY, fontSize: 76, lineHeight: 1, color: C.cream, marginTop: 6 }}>DAH GUNA CLAUDE</div>
    </Muncul>
    <Muncul a={K(id, 0, 'jawapan')} z={L(id, 1) - 6} dx={40} dy={0} style={{ ...kad, left: 1396, top: 300, width: 440, padding: '30px 34px', boxSizing: 'border-box' }}>
      <div style={{ fontFamily: BODY, fontSize: 28, color: C.mute }}>Jawapan yang diterima</div>
      {[92, 100, 84, 58].map((w, i) => <div key={i} style={{ height: 15, width: `${w * ramp(f, K(id, 0, 'jawapan') + 6 + i * 5, K(id, 0, 'jawapan') + 22 + i * 5)}%`, borderRadius: 8, background: 'rgba(169,182,207,.38)', marginTop: 17 }} />)}
      <Muncul a={K(id, 0, 'biasa-biasa')} style={{ position: 'relative', fontFamily: DISPLAY, fontSize: 64, lineHeight: 1, color: C.goldL, marginTop: 24 }}>BIASA-BIASA SAHAJA</Muncul>
    </Muncul>
    <Muncul a={a1} z={z1} dx={-40} dy={0} style={{ ...kad, left: 84, top: 330, width: 440, padding: '30px 34px', boxSizing: 'border-box' }}>
      <div style={{ fontFamily: BODY, fontSize: 28, color: C.mute }}>Selalunya bukan pada</div>
      <div style={{ position: 'relative', display: 'inline-block', fontFamily: DISPLAY, fontSize: 112, lineHeight: 1, color: coret > 0.5 ? C.mute : C.cream, marginTop: 4 }}>CLAUDE<div style={{ position: 'absolute', left: -8, top: '48%', height: 9, borderRadius: 5, width: `calc(${coret * 100}% + ${16 * coret}px)`, background: C.merah }} /></div>
    </Muncul>
    <Muncul a={a2} z={z1} dx={40} dy={0} style={{ ...kad, left: 1396, top: 330, width: 440, padding: '30px 34px', boxSizing: 'border-box', borderColor: C.gold }}>
      <div style={{ fontFamily: BODY, fontSize: 28, color: C.mute }}>Tetapi pada</div>
      <div style={{ fontFamily: DISPLAY, fontSize: 92, lineHeight: 0.98, marginTop: 6 }}><Emas>CARA KITA MEMINTA</Emas></div>
    </Muncul>
    <Muncul a={n} z={nz} dx={-70} dy={0} style={{ left: 84, top: 676, background: 'linear-gradient(90deg, rgba(3,8,18,.94), rgba(8,18,38,.9))', borderLeft: `10px solid ${C.gold}`, borderRadius: 10, padding: '22px 40px 24px 32px', boxShadow: '0 20px 50px rgba(0,0,0,.45)' }}>
      <div style={{ fontFamily: DISPLAY, fontSize: 72, lineHeight: 1, color: C.cream, whiteSpace: 'nowrap' }}>ZULHAFEEZ AHMAD ZAHIDI</div>
      <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 36, color: C.gold, marginTop: 6 }}>Ustaz Designer</div>
    </Muncul>
    <Muncul a={K(id, 2, 'tiga') + 6} z={z} dx={-40} dy={0} style={{ left: 96, top: 142 }}>
      <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 30, letterSpacing: 5, color: C.gold }}>KITA BINA</div>
      <div style={{ fontFamily: DISPLAY, fontSize: 150, lineHeight: 1, color: C.cream, marginTop: 2 }}>TIGA <Emas>TABIAT</Emas></div>
    </Muncul>
    <TigaTabiat masaKad={[K(id, 3, 'arahan'), K(id, 3, 'skill'), K(id, 3, 'sambungan')]} z={z} />
  </>;
};
