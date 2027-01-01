import React from 'react';
import { useCurrentFrame } from 'remotion';
import { BODY, C, DISPLAY, Emas, Ikon, K, L, Muncul, Tajuk, kad, mula } from '../inti';
import { TigaTabiat } from './Pengenalan';

export const Penutup: React.FC = () => {
  const f = useCurrentFrame(); const id = 'penutup' as const; const s = mula(id);
  if (f < s - 4) return null;
  const z0 = L(id, 1) - 10, z1 = L(id, 2) - 6, a2 = L(id, 2);
  return <>
    <Tajuk a={s} z={z0} kecil="RUMUSAN" besar="INGAT TIGA PERKARA" />
    <TigaTabiat masaKad={[K(id, 0, 'arahan'), K(id, 0, 'skill'), K(id, 0, 'sambungan')]} z={z0} />
    <Muncul a={K(id, 1, 'satu') - 2} z={z1} dx={-40} dy={0} style={{ ...kad, left: 84, top: 320, width: 450, boxSizing: 'border-box', padding: '34px 38px' }}>
      <div style={{ fontFamily: BODY, fontSize: 30, color: C.mute }}>Mulakan dengan</div>
      <div style={{ fontFamily: DISPLAY, fontSize: 112, lineHeight: 0.95, color: C.cream, marginTop: 6 }}>SATU KERJA</div>
      <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 31, color: C.goldL, marginTop: 10 }}>yang dibuat setiap minggu</div>
    </Muncul>
    <Muncul a={K(id, 1, 'cuba')} z={z1} dx={40} dy={0} style={{ ...kad, left: 1386, top: 320, width: 450, boxSizing: 'border-box', padding: '34px 38px', borderColor: C.gold }}>
      <div style={{ fontFamily: BODY, fontSize: 30, color: C.mute }}>Jangan tunggu</div>
      <div style={{ fontFamily: DISPLAY, fontSize: 112, lineHeight: 0.95, marginTop: 6 }}><Emas style={{ display: 'block' }}>CUBA<br />HARI INI</Emas></div>
    </Muncul>
    <Muncul a={a2} dx={-40} dy={0} style={{ ...kad, left: 84, top: 330, width: 450, height: 250, boxSizing: 'border-box', padding: '36px 40px' }}>
      <Ikon n="simpan" s={74} /><div style={{ fontFamily: DISPLAY, fontSize: 82, lineHeight: 1, color: C.cream, marginTop: 20 }}>SIMPAN VIDEO</div>
    </Muncul>
    <Muncul a={K(id, 2, 'ikuti')} dx={40} dy={0} style={{ ...kad, left: 1386, top: 330, width: 450, height: 250, boxSizing: 'border-box', padding: '36px 40px', borderColor: C.gold }}>
      <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 32, color: C.mute }}>Ikuti saya</div>
      <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 45, lineHeight: 1.2, marginTop: 26, whiteSpace: 'nowrap' }}><Emas>@UstazDesigner</Emas></div>
    </Muncul>
  </>;
};
