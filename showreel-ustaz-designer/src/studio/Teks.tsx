import React from 'react';
import { AbsoluteFill } from 'remotion';
import { BODY, C, GOLD, inExpo, outExpo, ramp } from '../components/theme';

const SERIF = '"Libre Caslon Text"';
const emas: React.CSSProperties = { backgroundImage: GOLD, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' };

const Baris: React.FC<{ f: number; a: number; b: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ f, a, b, children, style }) => {
  if (f < a - 2 || f > b + 2) return null;
  const p = ramp(f, a, a + 26, outExpo); const q = ramp(f, b - 14, b, inExpo); const kabur = (1 - p) * 12 + q * 10;
  return <div style={{ opacity: Math.min(1, p * 1.3) * (1 - q), transform: `translateY(${(1 - p) * 26 - q * 12}px)`, filter: kabur > 0.2 ? `blur(${kabur.toFixed(1)}px)` : undefined, ...style }}>{children}</div>;
};
/** Ayat dengan kata kunci condong emas */
const Ayat: React.FC<{ f: number; a: number; b: number; s: number; biasa: string; kunci: string; pecah?: boolean }> = ({ f, a, b, s, biasa, kunci, pecah }) => (
  <Baris f={f} a={a} b={b} style={{ position: 'absolute', left: 0, right: 0, top: 0, textAlign: 'center' }}>
    <span style={{ fontFamily: SERIF, fontSize: s, lineHeight: 1.28, color: C.cream, textShadow: '0 3px 26px rgba(0,3,12,.95)' }}>
      {biasa}{pecah ? <br /> : ' '}<span style={{ fontStyle: 'italic', ...emas, textShadow: 'none', filter: 'drop-shadow(0 3px 14px rgba(0,3,12,.9))', paddingRight: '.12em' }}>{kunci}</span>
    </span>
  </Baris>
);

export const Teks: React.FC<{ f: number; P: boolean }> = ({ f, P }) => {
  const s = P ? 74 : 62; const y = P ? 1330 : 872;
  const g = ramp(f, 16, 52); const akhir = 752;
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: P ? '46%' : '40%', background: 'linear-gradient(0deg, rgba(1,4,12,.86) 0%, rgba(1,4,12,.55) 45%, transparent 100%)' }} />
      {/* pembukaan */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: P ? 1190 : 742, textAlign: 'center' }}>
        <Baris f={f} a={14} b={140}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: P ? 34 : 44 }}>
            <i style={{ width: (P ? 170 : 260) * g, height: 2, background: `linear-gradient(90deg, transparent, ${C.gold})` }} />
            <span style={{ fontFamily: SERIF, fontSize: P ? 170 : 150, lineHeight: 1.05, letterSpacing: 10, paddingLeft: 10, ...emas }}>2026</span>
            <i style={{ width: (P ? 170 : 260) * g, height: 2, background: `linear-gradient(90deg, ${C.gold}, transparent)` }} />
          </div>
        </Baris>
        <Baris f={f} a={30} b={140} style={{ marginTop: P ? 22 : 12 }}>
          <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: P ? 34 : 30, letterSpacing: P ? 4 : 7, color: C.cream, textShadow: '0 2px 18px #00030c' }}>ZULHAFEEZ AHMAD ZAHIDI AL-HAFIZ</div>
          <div style={{ fontFamily: BODY, fontWeight: 400, fontSize: P ? 30 : 26, marginTop: 14, color: C.goldL, textShadow: '0 2px 18px #00030c' }}>Pengasas UD Creative Empire{P ? <br /> : '  ·  '}HRD Corp Accredited Trainer</div>
        </Baris>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: y }}>
        <Ayat f={f} a={150} b={290} s={s} biasa="Semuanya bermula dengan" kunci="niat." pecah={P} />
        <Ayat f={f} a={300} b={440} s={s} biasa="Setiap ilmu menjadi" kunci="karya." pecah={P} />
        <Ayat f={f} a={456} b={592} s={s} biasa="Apa yang dulu hanya dalam" kunci="fikiran…" pecah={P} />
        <Ayat f={f} a={602} b={742} s={s} biasa="Kini hidup di" kunci="sekeliling saya." pecah={P} />
      </div>
      {/* penutup */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: P ? 1224 : 820, textAlign: 'center' }}>
        <Baris f={f} a={akhir} b={9999}>
          <div style={{ display: 'flex', flexDirection: P ? 'column' : 'row', alignItems: P ? 'center' : 'baseline', justifyContent: 'center', gap: P ? 0 : 30 }}>
            <span style={{ fontFamily: BODY, fontWeight: 600, fontSize: P ? 46 : 44, letterSpacing: P ? 12 : 13, color: C.cream, textShadow: '0 2px 20px #00030c' }}>SELAMAT DATANG</span>
            <span style={{ fontFamily: SERIF, fontSize: P ? 170 : 118, lineHeight: 1.1, letterSpacing: 4, ...emas }}>2027</span>
          </div>
        </Baris>
        <Baris f={f} a={akhir + 16} b={9999} style={{ marginTop: P ? 4 : -4 }}>
          <span style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: P ? 46 : 38, color: C.cream, textShadow: '0 2px 20px #00030c' }}>Bab seterusnya bermula.</span>
        </Baris>
        <Baris f={f} a={akhir + 32} b={9999} style={{ marginTop: P ? 30 : 10 }}>
          <span style={{ fontFamily: BODY, fontWeight: 700, fontSize: P ? 36 : 28, letterSpacing: 1, color: C.goldL, textShadow: '0 2px 20px #00030c' }}>@UstazDesigner</span>
        </Baris>
      </div>
    </AbsoluteFill>
  );
};
