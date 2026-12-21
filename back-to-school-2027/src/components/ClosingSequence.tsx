import React from 'react';
import { AbsoluteFill } from 'remotion';
import { C, env, GOLD_TEXT, prog, SANS, SERIF, useLayout } from '../theme';
import { IslamicMotionBackground, Particles } from './IslamicMotionBackground';
import { Ornament } from './AnimatedTypography';

export const ClosingSequence: React.FC<{ t: number; t0: number; t1: number }> = ({ t, t0, t1 }) => {
  const { P } = useLayout();
  if (t < t0 - 0.3 || t > t1 + 0.6) return null;
  const o = env(t, t0 - 0.3, t1 + 0.6, 0.9, 0.7), lt = t - t0;
  const r = (d: number) => prog(lt, d, 0.9);
  const lines = ['Menyemai Harapan.', 'Membuka Peluang.', 'Membina Masa Depan.'];
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 50%, rgba(5,54,43,0.78) 0%, rgba(3,26,20,0.88) 70%)' }} />
      <IslamicMotionBackground draw={prog(lt, 0, 3)} opacity={0.18} drift={-lt * 8} />
      <Particles t={t} count={36} opacity={0.6} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', textAlign: 'center' }}>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: P ? 92 : 78, lineHeight: P ? 1.08 : undefined, letterSpacing: P ? 8 : 12, color: C.white, clipPath: `inset(${(1 - r(0.2)) * 100}% 0 0 0)` }}>
          {P ? <>LANGKAH<br />PERTAMA</> : 'LANGKAH PERTAMA'}</div>
        <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontWeight: 600, fontSize: P ? 96 : 80, ...GOLD_TEXT, marginTop: -4, clipPath: `inset(${(1 - r(0.6)) * 100}% 0 0 0)` }}>
          Menuju Impian</div>
        <div style={{ marginTop: 22 }}><Ornament w={220 * r(1.0)} /></div>
        <div style={{ display: 'flex', flexDirection: P ? 'column' : 'row', gap: P ? 10 : 46, marginTop: 6 }}>
          {lines.map((l, i) => (
            <div key={i} style={{ fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: P ? 54 : 48, color: C.goldLight, opacity: r(1.5 + i * 0.6),
              transform: `translateY(${(1 - r(1.5 + i * 0.6)) * 22}px)` }}>{l}</div>
          ))}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** End card over the reprised "Terima kasih YB!" shot, then fade to black. */
export const EndCard: React.FC<{ t: number; t0: number; t1: number; fade: { t0: number; t1: number } }> = ({ t, t0, t1, fade }) => {
  const { W, P } = useLayout();
  if (t < t0) return null;
  const o = env(t, t0 + 0.2, t1 + 1, 0.8, 0.1), lt = t - t0;
  const black = prog(t, fade.t0, fade.t1 - fade.t0);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: 'linear-gradient(0deg, rgba(3,26,20,0.85) 0%, rgba(3,26,20,0.0) 45%)', opacity: o }} />
      <div style={{ position: 'absolute', top: P ? 250 : 70, width: W, padding: P ? '0 60px' : 0, boxSizing: 'border-box', textAlign: 'center', opacity: o }}>
        <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: P ? 46 : 42, lineHeight: 1.3, letterSpacing: P ? 5 : 10, ...GOLD_TEXT, opacity: prog(lt, 0.3, 0.8),
          filter: 'drop-shadow(0 3px 12px rgba(0,0,0,0.8))' }}>SUMBANGAN KEMBALI KE SEKOLAH 2027</div>
        <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 30, letterSpacing: 14, color: C.white, marginTop: 10, opacity: prog(lt, 0.8, 0.8),
          textShadow: '0 2px 10px rgba(0,0,0,0.8)' }}>PARLIMEN PARIT</div>
      </div>
      <AbsoluteFill style={{ backgroundColor: 'black', opacity: black }} />
    </AbsoluteFill>
  );
};
