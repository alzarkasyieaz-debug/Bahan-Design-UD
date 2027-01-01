import React from 'react';
import { useCurrentFrame } from 'remotion';
import { BODY, C, Ikon, K, L, Muncul, NamaIkon, Nota, Tajuk, Pembuka, kad, mix, mula, ramp, tamat } from '../inti';

const Cip: React.FC<{ t: string; h: number }> = ({ t, h }) => <div style={{ padding: '10px 24px 12px', borderRadius: 14, fontWeight: 700, fontSize: 28, color: h > 0.5 ? C.navy1 : C.cream, background: h > 0.01 ? `rgba(227,176,75,${h})` : 'rgba(169,182,207,.12)', border: `1.5px solid rgba(227,176,75,${0.2 + 0.8 * h})`, whiteSpace: 'nowrap' }}>{t}</div>;
const FAIL: [string, NamaIkon][] = [['bahan-latihan', 'folder'], ['poster-kelas', 'folder'], ['senarai-tarikh.xlsx', 'fail'], ['nota-peserta.docx', 'fail']];
const TAHAP = ['low', 'medium', 'high', 'xhigh', 'max'];

export const Tetapan: React.FC = () => {
  const f = useCurrentFrame(); const id = 'tetapan' as const; const s = mula(id), z = tamat(id) - 2;
  if (f < s - 4 || f > z + 12) return null;
  const tab = K(id, 0, 'tab'), b1 = L(id, 1), b2 = K(id, 2, 'model'), b3 = K(id, 3, 'tahap'), med = K(id, 3, 'medium'), hi = K(id, 3, 'high'), mx = L(id, 4);
  const h = ramp(f, tab, tab + 12), model = ramp(f, b2, b2 + 14) * (1 - ramp(f, b3 - 4, b3 + 8)), usaha = ramp(f, b3, b3 + 14);
  const kedudukan = f < hi ? mix(ramp(f, med, med + 16), 0, 1) : f < mx + 20 ? mix(ramp(f, hi, hi + 16), 1, 2) : mix(ramp(f, mx + 20, mx + 40), 2, 4);
  const amaran = ramp(f, K(id, 4, 'terlebih'), K(id, 4, 'terlebih') + 14), lebarGaris = 900;
  return <>
    <Tajuk a={s} z={z} kecil="SEBELUM MULA" besar="BETULKAN TETAPAN DULU" />
    <Pembuka a={s + 12} z={K(id, 0, 'buka') - 7} ikon="laras" baris={['Tab', 'Model', 'Tahap usaha']} />
    <Muncul a={K(id, 0, 'buka')} z={z} style={{ ...kad, left: 96, top: 296, width: 1130, height: 560, fontFamily: BODY, overflow: 'hidden' }}>
      <div style={{ height: 84, display: 'flex', alignItems: 'center', gap: 14, padding: '0 28px', background: 'rgba(3,8,18,.5)', borderBottom: '1.5px solid rgba(227,176,75,.2)' }}>
        {['#E0645C', '#E3B04B', '#7FD1A0'].map((c) => <div key={c} style={{ width: 16, height: 16, borderRadius: 8, background: c, opacity: 0.85 }} />)}
        <div style={{ width: 20 }} /><Cip t="Chat" h={0} /><Cip t="Cowork" h={0} /><Cip t="Code" h={h} />
        <div style={{ marginLeft: 'auto', fontSize: 25, color: C.mute }}>Aplikasi Claude di komputer</div>
      </div>
      <Muncul a={b1} z={b2 - 6} dy={14} style={{ left: 40, top: 112, width: 1050 }}>
        <div style={{ fontSize: 29, color: C.mute, marginBottom: 16 }}>Bekerja terus dengan fail dan folder anda</div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 18 }}>
          {FAIL.map(([t, ik], i) => { const p = ramp(f, b1 + 14 + i * 7, b1 + 30 + i * 7), ok = ramp(f, b1 + 62 + i * 14, b1 + 74 + i * 14); return <div key={t} style={{ display: 'flex', alignItems: 'center', gap: 20, height: 96, padding: '0 26px', borderRadius: 18, background: 'rgba(169,182,207,.10)', border: `1.5px solid rgba(227,176,75,${0.12 + 0.6 * ok})`, opacity: p, transform: `translateY(${16 * (1 - p)}px)`, fontSize: 31, fontWeight: 600, color: C.cream }}><Ikon n={ik} s={42} />{t}<div style={{ marginLeft: 'auto', opacity: ok }}><Ikon n="semak" s={36} w={C.hijau} /></div></div>; })}
        </div>
      </Muncul>
      <Muncul a={b2 + 4} z={b3 - 6} dy={14} style={{ left: 40, top: 112, width: 620, ...kad, padding: 14, boxSizing: 'border-box' }}>
        {[['Opus', 'Untuk kerja yang ada banyak langkah'], ['Sonnet', ''], ['Haiku', '']].map(([t, d], i) => <div key={t} style={{ display: 'flex', alignItems: 'center', height: i ? 68 : 104, padding: '0 24px', borderRadius: 14, background: i ? 'transparent' : 'rgba(227,176,75,.18)', color: i ? C.mute : C.cream }}>
          <div><div style={{ fontSize: i ? 32 : 40, fontWeight: 700 }}>{t}</div>{d ? <div style={{ fontSize: 25, color: C.goldL, marginTop: 2 }}>{d}</div> : null}</div>
          {i ? null : <div style={{ marginLeft: 'auto' }}><Ikon n="semak" s={42} /></div>}</div>)}
      </Muncul>
      <Muncul a={b3} z={z} dy={14} style={{ left: 40, top: 112, width: 1050, height: 262 }}>
        <div style={{ fontSize: 30, color: C.mute }}>Tahap usaha <b style={{ color: C.cream }}>(effort)</b></div>
        <div style={{ position: 'absolute', left: 74, top: 104, width: lebarGaris, height: 12, borderRadius: 6, background: 'rgba(169,182,207,.2)' }}><div style={{ width: `${kedudukan * 25}%`, height: 12, borderRadius: 6, background: amaran > 0.5 ? C.merah : C.gold }} /></div>
        {TAHAP.map((t, i) => <React.Fragment key={t}>
          <div style={{ position: 'absolute', left: 74 + (lebarGaris * i) / 4 - 11, top: 99, width: 22, height: 22, borderRadius: 11, background: kedudukan >= i - 0.02 ? (amaran > 0.5 ? C.merah : C.gold) : '#33456b' }} />
          <div style={{ position: 'absolute', left: 74 + (lebarGaris * i) / 4 - 90, width: 180, textAlign: 'center', top: 142, fontSize: Math.abs(kedudukan - i) < 0.4 ? 36 : 29, fontWeight: 700, color: Math.abs(kedudukan - i) < 0.4 ? C.cream : C.mute }}>{t}</div></React.Fragment>)}
        <div style={{ position: 'absolute', left: 74 + (lebarGaris * kedudukan) / 4 - 21, top: 89, width: 42, height: 42, borderRadius: 21, background: C.cream, border: `7px solid ${amaran > 0.5 ? C.merah : C.gold}`, boxSizing: 'border-box', boxShadow: '0 6px 18px rgba(0,0,0,.5)' }} />
        <Muncul a={med + 8} z={hi - 4} dy={10} style={{ left: 190, top: 202, width: 220, textAlign: 'center', fontSize: 28, color: C.goldL, fontWeight: 600 }}>Mula di sini</Muncul>
        <Muncul a={hi + 8} z={mx - 4} dy={10} style={{ left: 364, top: 202, width: 320, textAlign: 'center', fontSize: 28, color: C.goldL, fontWeight: 600 }}>Bila tugasan susah</Muncul>
        <Muncul a={K(id, 4, 'terlebih')} dy={10} style={{ left: 720, top: 202, width: 330, textAlign: 'right', fontSize: 28, color: '#F3A39D', fontWeight: 600 }}>Boleh terlebih fikir</Muncul>
      </Muncul>
      <div style={{ position: 'absolute', left: 40, right: 40, bottom: 32, height: 104, borderRadius: 22, background: 'rgba(3,8,18,.62)', border: '1.5px solid rgba(169,182,207,.3)', display: 'flex', alignItems: 'center', gap: 16, padding: '0 24px' }}>
        <Ikon n="tambah" s={38} w={C.mute} /><div style={{ fontSize: 30, color: C.mute }}>Tulis arahan anda di sini</div>
        <div style={{ marginLeft: 'auto', display: 'flex', gap: 14 }}><Cip t="Opus" h={model} /><Cip t={f < hi ? 'medium' : f < mx + 26 ? 'high' : 'max'} h={usaha} /></div>
      </div>
    </Muncul>
    <Nota a={K(id, 0, 'buka') + 20} z={z} t="Ilustrasi ringkas. Rupa sebenar boleh berbeza mengikut versi aplikasi." />
  </>;
};
