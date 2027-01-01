import React from 'react';
import { Easing, interpolate, useCurrentFrame } from 'remotion';
import masa from './data/masa.json';

export const FPS = 30;
export const JUMLAH = masa.bingkai;
export const C = { navy0: '#030812', navy1: '#081226', navy2: '#10224A', navy3: '#1B3566', gold: '#E3B04B', goldL: '#FFE2A1', goldD: '#A8731C', cream: '#F7F1E3', mute: '#A9B6CF', merah: '#E0645C', hijau: '#7FD1A0' };
export const DISPLAY = '"Bebas Neue"';
export const BODY = 'Inter';
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
export const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
export const inOut = Easing.bezier(0.65, 0, 0.35, 1);
export const ramp = (f: number, a: number, b: number, e: (n: number) => number = outExpo) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
export const mix = (p: number, a: number, b: number) => a + (b - a) * p;

export type Id = 'pengenalan' | 'tetapan' | 'arahan' | 'skill' | 'sambungan' | 'penutup';
const cari = (id: Id) => { const b = masa.babak.find((x) => x.id === id); if (!b) throw new Error(`Babak tiada: ${id}`); return b; };
const fr = (s: number) => Math.round(s * FPS);
export const mula = (id: Id) => fr(cari(id).a);
export const tamat = (id: Id) => fr(cari(id).b);
/** Bingkai mula baris ke-i */
export const L = (id: Id, i: number) => fr(cari(id).baris[i].a);
const bersih = (s: string) => s.toLowerCase().replace(/[^a-z0-9-]/g, '');
/** Bingkai apabila perkataan disebut (kemunculan ke-n dalam baris i) */
export const K = (id: Id, i: number, kata: string, n = 0) => {
  const j = (cari(id).baris[i].kata as [string, number][]).filter(([w]) => bersih(w).startsWith(kata));
  if (!j[n]) throw new Error(`Perkataan tiada: ${id}/${i}/${kata}#${n}`);
  return fr(j[n][1]) - 3;
};
export const kapsyen = (() => {
  const kata = masa.babak.flatMap((b) => b.baris.flatMap((x) => x.kata as [string, number][]));
  let p = 0;
  return masa.kapsyen.map((k) => { const n = k.t.split(' ').length; const w = kata.slice(p, p + n); p += n; return { a: fr(k.a), b: fr(k.b), w: w.map(([t, s]) => ({ t, a: fr(s) })) }; });
})();

/** Muncul pada bingkai a, hilang pada z */
export const Muncul: React.FC<{ a: number; z?: number; dx?: number; dy?: number; s?: number; style?: React.CSSProperties; children?: React.ReactNode }> = ({ a, z = 1e9, dx = 0, dy = 26, s = 1, style, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > z + 10) return null;
  const p = ramp(f, a, a + 16), q = ramp(f, z, z + 9, inOut);
  return <div style={{ position: 'absolute', ...style, opacity: Math.min(1, p * 1.4) * (1 - q), transform: `translate(${dx * (1 - p)}px,${dy * (1 - p) - 14 * q}px) scale(${mix(p, s, 1)})` }}>{children}</div>;
};
export const kad: React.CSSProperties = { background: 'linear-gradient(160deg, rgba(27,53,102,.82), rgba(10,22,48,.9))', border: '1.5px solid rgba(227,176,75,.30)', borderRadius: 24, boxShadow: '0 24px 60px rgba(0,0,0,.38)' };
export const Emas: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <span style={{ background: `linear-gradient(180deg, ${C.goldL} 8%, ${C.gold} 55%, ${C.goldD} 105%)`, WebkitBackgroundClip: 'text', color: 'transparent', ...style }}>{children}</span>
);
export const Tajuk: React.FC<{ a: number; z?: number; kecil: string; besar: string }> = ({ a, z, kecil, besar }) => (
  <Muncul a={a} z={z} dx={-40} dy={0} style={{ left: 96, top: 128 }}>
    <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 27, letterSpacing: 5, color: C.gold }}>{kecil}</div>
    <div style={{ fontFamily: DISPLAY, fontSize: 104, lineHeight: 1, color: C.cream, marginTop: 6, whiteSpace: 'nowrap' }}>{besar}</div>
  </Muncul>
);
/** Teks ditaip dari bingkai a dengan n huruf sesaat */
export const Taip: React.FC<{ a: number; laju?: number; t: string; kursor?: boolean }> = ({ a, laju = 24, t, kursor = true }) => {
  const f = useCurrentFrame(); const n = Math.max(0, Math.min(t.length, Math.floor(((f - a) / FPS) * laju)));
  return <span>{t.slice(0, n)}{kursor && (n < t.length || Math.floor(f / 15) % 2 === 0) ? <span style={{ color: C.gold }}>▍</span> : <span style={{ opacity: 0 }}>▍</span>}<span style={{ opacity: 0 }}>{t.slice(n)}</span></span>;
};
const garis = { fill: 'none', stroke: 'currentColor', strokeWidth: 2, strokeLinecap: 'round', strokeLinejoin: 'round' } as const;
const IKON = {
  semak: <path d="M5 12.5l4.5 4.5L19 7.5" />, silang: <path d="M6 6l12 12M18 6L6 18" />, tambah: <path d="M12 5v14M5 12h14" />,
  folder: <path d="M3 7a2 2 0 012-2h4l2 2.5h8a2 2 0 012 2V17a2 2 0 01-2 2H5a2 2 0 01-2-2z" />, fail: <><path d="M6 3h8l4 4v14H6z" /><path d="M14 3v4h4M9 12h6M9 16h6" /></>,
  slaid: <><rect x="3" y="4" width="18" height="12" rx="1.5" /><path d="M12 16v4M8 20h8" /></>, kuiz: <><circle cx="12" cy="12" r="9" /><path d="M9.6 9.4a2.5 2.5 0 114 2c-.9.6-1.6 1.1-1.6 2.1M12 16.6v.1" /></>,
  emel: <><rect x="3" y="5" width="18" height="14" rx="2" /><path d="M3.5 7l8.5 6 8.5-6" /></>, kalendar: <><rect x="3.5" y="5" width="17" height="15" rx="2" /><path d="M3.5 10h17M8 3v4M16 3v4" /></>,
  jam: <><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3.5 2" /></>, kunci: <><rect x="5" y="11" width="14" height="9" rx="2" /><path d="M8 11V8a4 4 0 018 0v3" /></>, mata: <><path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z" /><circle cx="12" cy="12" r="2.8" /></>,
  komputer: <><rect x="3" y="4" width="18" height="12" rx="1.5" /><path d="M2 20h20" /></>, palam: <path d="M9 3v5M15 3v5M6 8h12v3a6 6 0 01-12 0zM12 17v4" />, sasaran: <><circle cx="12" cy="12" r="8.5" /><circle cx="12" cy="12" r="4" /><circle cx="12" cy="12" r=".6" /></>,
  laras: <><path d="M4 7h8M18 7h2M4 12h2M12 12h8M4 17h9M19 17h1" /><circle cx="15" cy="7" r="2.4" /><circle cx="9" cy="12" r="2.4" /><circle cx="16" cy="17" r="2.4" /></>,
  ulang: <><path d="M4 11a8 8 0 0114-4.5L20 9M20 4v5h-5" /><path d="M20 13a8 8 0 01-14 4.5L4 15M4 20v-5h5" /></>, simpan: <path d="M7 3h10v18l-5-4-5 4z" />, anak: <path d="M9 5l7 7-7 7" />,
} as const;
export type NamaIkon = keyof typeof IKON;
export const Ikon: React.FC<{ n: NamaIkon; s?: number; w?: string }> = ({ n, s = 40, w = C.gold }) => <svg width={s} height={s} viewBox="0 0 24 24" style={{ color: w, flexShrink: 0, display: 'block' }} {...garis}>{IKON[n]}</svg>;
export const Nota: React.FC<{ a: number; z?: number; t: string }> = ({ a, z, t }) => <Muncul a={a} z={z} dy={0} style={{ left: 96, top: 886, fontFamily: BODY, fontSize: 22, color: C.mute }}>{t}</Muncul>;
/** Kad pembuka setiap bahagian: nombor atau ikon besar, kemudian satu hingga tiga baris teks */
export const Pembuka: React.FC<{ a: number; z: number; no?: string; ikon: NamaIkon; baris: string[] }> = ({ a, z, no, ikon, baris }) => (
  <Muncul a={a} z={z} dy={40} style={{ ...kad, left: 96, top: 316, width: 1130, height: 470, boxSizing: 'border-box', borderColor: C.gold, display: 'flex', alignItems: 'center' }}>
    <div style={{ width: 380, height: 330, display: 'flex', alignItems: 'center', justifyContent: 'center', borderRight: '2px solid rgba(227,176,75,.35)' }}>
      {no ? <div style={{ fontFamily: DISPLAY, fontSize: 400, lineHeight: 0.84, paddingTop: 34 }}><Emas>{no}</Emas></div> : <Ikon n={ikon} s={230} />}
    </div>
    <div style={{ position: 'relative', flex: 1, height: 330, paddingLeft: 64, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: no ? 30 : 26 }}>
      {no ? <Ikon n={ikon} s={104} /> : null}
      {no ? <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 50, lineHeight: 1.28, color: C.cream }}>{baris.map((t) => <div key={t}>{t}</div>)}</div>
        : baris.map((t, i) => <div key={t} style={{ height: 76, position: 'relative' }}><Muncul a={a + 10 + i * 12} dx={-30} dy={0} style={{ left: 0, top: 0, display: 'flex', alignItems: 'center', gap: 28, fontFamily: BODY, fontWeight: 700, fontSize: 50, color: C.cream, whiteSpace: 'nowrap' }}><span style={{ width: 18, height: 18, borderRadius: 9, background: C.gold }} />{t}</Muncul></div>)}
    </div>
  </Muncul>
);
