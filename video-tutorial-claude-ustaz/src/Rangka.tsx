import React from 'react';
import { AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame } from 'remotion';
import { BODY, C, Emas, DISPLAY, FPS, Id, JUMLAH, K, L, inOut, kapsyen, mix, mula, ramp } from './inti';

const PENUH = [0, 0, 1920, 1080, 0], KAD = [1304, 112, 520, 764, 34];
/** Peralihan: [bingkai, kad?] */
const TUKAR: [number, 0 | 1][] = [[0, 0], [K('pengenalan', 2, 'tiga') - 6, 1], [L('penutup', 1) - 6, 0]];

const bintang = (r: number) => Array.from({ length: 16 }, (_, i) => { const a = (i * 22.5 * Math.PI) / 180, q = i % 2 ? r * 0.7654 : r; return `${(70 + q * Math.cos(a)).toFixed(1)},${(70 + q * Math.sin(a)).toFixed(1)}`; }).join(' ');
export const Latar: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `radial-gradient(1200px 800px at 26% 30%, ${C.navy3} 0%, ${C.navy2} 34%, ${C.navy1} 68%, ${C.navy0} 100%)` }}>
      <svg width="1920" height="1080" style={{ position: 'absolute', opacity: 0.11 }}>
        <defs><pattern id="k" width="140" height="140" patternUnits="userSpaceOnUse" patternTransform={`translate(${-f * 0.12} ${-f * 0.07})`}><polygon points={bintang(69)} fill="none" stroke={C.goldL} strokeWidth="1.6" /><polygon points={bintang(34)} fill="none" stroke={C.goldL} strokeWidth="1" /></pattern></defs>
        <rect width="1920" height="1080" fill="url(#k)" />
      </svg>
    </AbsoluteFill>
  );
};

export const Avatar: React.FC = () => {
  const f = useCurrentFrame();
  let p = TUKAR[0][1] as number;
  for (const [a, k] of TUKAR.slice(1)) p = mix(ramp(f, a, a + 24, inOut), p, k);
  const [x, y, w, h, r] = PENUH.map((v, i) => mix(p, v, KAD[i]));
  const zum = mix(p, 1 + 0.035 * Math.sin((f / FPS) * 0.22 + 0.2) ** 2, 1.02), tinggi = h * zum, lebar = (tinggi * 16) / 9;
  return (
    <div style={{ position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: r, overflow: 'hidden', boxShadow: p > 0.02 ? `0 30px 80px rgba(0,0,0,${0.5 * p}), 0 0 0 ${3 * p}px ${C.gold}` : undefined }}>
      <OffthreadVideo muted src={staticFile('video/avatar.mp4')} style={{ position: 'absolute', width: lebar, height: tinggi, left: (w - lebar) / 2, top: h - tinggi }} />
      {p > 0.5 ? <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, padding: '46px 0 20px', textAlign: 'center', opacity: (p - 0.5) * 2, background: 'linear-gradient(180deg, transparent, rgba(3,8,18,.88) 62%)' }}>
        <div style={{ fontFamily: DISPLAY, fontSize: 42, lineHeight: 1, letterSpacing: 1 }}><Emas>USTAZ DESIGNER</Emas></div>
      </div> : null}
    </div>
  );
};

export const Kapsyen: React.FC = () => {
  const f = useCurrentFrame(); const k = kapsyen.find((x) => f >= x.a && f < x.b);
  if (!k) return null;
  const aktif = k.w.filter((w) => f >= w.a - 1).length - 1;
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 62, display: 'flex', justifyContent: 'center' }}>
      <div style={{ background: 'rgba(3,8,18,.86)', border: '1.5px solid rgba(255,226,161,.22)', borderRadius: 999, padding: '15px 38px 17px', fontFamily: BODY, fontWeight: 600, fontSize: 38, lineHeight: 1.2, whiteSpace: 'pre', color: C.cream, boxShadow: '0 12px 34px rgba(0,0,0,.45)' }}>
        {k.w.map((w, i) => <span key={i} style={{ color: i === aktif ? C.gold : i < aktif ? C.cream : 'rgba(247,241,227,.66)' }}>{w.t}{i < k.w.length - 1 ? ' ' : ''}</span>)}
      </div>
    </div>
  );
};

const TAB: [Id, string][] = [['tetapan', 'Tetapan'], ['arahan', '1  Arahan'], ['skill', '2  Skill'], ['sambungan', '3  Sambungan']];
export const Navigasi: React.FC = () => {
  const f = useCurrentFrame(); const a = mula('tetapan') - 8, z = mula('penutup') - 4;
  if (f < a || f > z + 10) return null;
  return (
    <div style={{ position: 'absolute', left: 96, top: 50, display: 'flex', gap: 14, opacity: ramp(f, a, a + 14) * (1 - ramp(f, z, z + 10)) }}>
      {TAB.map(([id, t], i) => {
        const s = mula(id) - 8, e = i < 3 ? mula(TAB[i + 1][0]) - 8 : z, h = ramp(f, s, s + 12) * (1 - ramp(f, e, e + 12)), isi = Math.max(0, Math.min(1, (f - s) / (e - s)));
        return <div key={id} style={{ position: 'relative', overflow: 'hidden', borderRadius: 999, padding: '9px 26px 11px', fontFamily: BODY, fontWeight: 700, fontSize: 24, whiteSpace: 'pre', color: h > 0.5 ? C.navy1 : f > e ? C.goldL : C.mute, background: h > 0.01 ? `rgba(227,176,75,${h})` : 'rgba(16,34,74,.7)', border: `1.5px solid rgba(227,176,75,${0.25 + 0.75 * h})` }}>
          {t}<div style={{ position: 'absolute', left: 0, bottom: 0, height: 4, width: `${isi * 100}%`, background: h > 0.5 ? C.navy2 : C.gold, opacity: f < s ? 0 : 0.8 }} />
        </div>;
      })}
    </div>
  );
};
export const Pudar: React.FC = () => { const f = useCurrentFrame(); const o = Math.max(1 - ramp(f, 0, 12, inOut), ramp(f, JUMLAH - 24, JUMLAH - 3, inOut)); return o > 0 ? <AbsoluteFill style={{ background: C.navy0, opacity: o }} /> : null; };
