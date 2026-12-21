import React from 'react';
import { AbsoluteFill } from 'remotion';
import { C, env, GOLD_TEXT, prog, SANS, SERIF, useLayout } from '../theme';
import { IslamicMotionBackground, Particles } from './IslamicMotionBackground';
import { Ornament } from './AnimatedTypography';

/** Title reveal over real programme footage (registration, bags, full hall). */
export const CinematicTitle: React.FC<{ t: number; t0: number; t1: number }> = ({ t, t0, t1 }) => {
  const { P } = useLayout();
  if (t < t0 - 0.2 || t > t1) return null;
  const o = env(t, t0 - 0.2, t1, 0.8, 0.9);
  const lt = t - t0;
  const rise = (d: number, dur = 0.9) => prog(lt, d, dur);
  const mask = (d: number) => `inset(${(1 - rise(d, 1.0)) * 100}% 0 0 0)`;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(3,26,20,0.55) 0%, rgba(3,26,20,0.72) 50%, rgba(3,26,20,0.6) 100%)' }} />
      <IslamicMotionBackground draw={prog(lt, 0, 3.2)} opacity={0.22} drift={lt * 10} />
      <Particles t={t} count={40} opacity={0.65} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', textAlign: 'center', transform: `scale(${1 + lt * 0.006})` }}>
        <div style={{ clipPath: mask(0.3) }}>
          <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: P ? 118 : 112, lineHeight: P ? 1.05 : undefined, letterSpacing: (P ? 12 : 18) - rise(0.3, 2.5) * 6, color: C.white,
            textShadow: '0 6px 34px rgba(0,0,0,0.5)', transform: `translateY(${(1 - rise(0.3)) * 60}px)` }}>{P ? <>LANGKAH<br />PERTAMA</> : 'LANGKAH PERTAMA'}</div>
        </div>
        <div style={{ clipPath: mask(0.85), marginTop: -6 }}>
          <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontWeight: 600, fontSize: P ? 112 : 104, letterSpacing: 4, ...GOLD_TEXT,
            transform: `translateY(${(1 - rise(0.85)) * 50}px)`, filter: 'drop-shadow(0 4px 20px rgba(0,0,0,0.45))' }}>Menuju Impian</div>
        </div>
        <div style={{ marginTop: 18, opacity: rise(1.6) }}><Ornament w={260 * rise(1.6, 1.4)} /></div>
        <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: P ? 34 : 36, letterSpacing: P ? 4 : 9, maxWidth: P ? 900 : undefined, lineHeight: 1.35, color: C.white, opacity: rise(2.1),
          transform: `translateY(${(1 - rise(2.1)) * 20}px)` }}>SUMBANGAN KEMBALI KE SEKOLAH 2027</div>
        <div style={{ display: 'flex', gap: 28, marginTop: 22, alignItems: 'center', opacity: rise(2.8), fontFamily: SANS, fontWeight: 600,
          fontSize: P ? 28 : 27, letterSpacing: P ? 4 : 6, color: C.goldLight }}>
          <span>DUN BELANJA</span><span style={{ color: C.gold }}>|</span><span>PARLIMEN PARIT</span>
        </div>
        <div style={{ marginTop: 14, opacity: rise(3.4), fontFamily: SANS, fontWeight: 500, fontSize: 25, letterSpacing: 8, color: C.white }}>20 DISEMBER 2026</div>
        <div style={{ marginTop: 10, opacity: rise(4.0) * 0.9, fontFamily: SERIF, fontStyle: 'italic', fontSize: P ? 36 : 30, color: C.goldLight }}>
          Pondok Darul Mubarak, Kampung Selboh</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
