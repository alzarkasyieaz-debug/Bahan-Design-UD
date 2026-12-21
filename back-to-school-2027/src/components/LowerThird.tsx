import React from 'react';
import { C, env, prog, SANS, useLayout } from '../theme';

/** Emerald + gold lower third with a small eight-point-star emblem. ~4.8 s on screen. */
export const LowerThird: React.FC<{ t: number; t0: number; t1: number; name: string; role: string }> = ({ t, t0, t1, name, role }) => {
  const { P } = useLayout();
  if (t < t0 || t > t1) return null;
  const o = env(t, t0, t1, 0.3, 0.5);
  const bar = prog(t, t0, 0.6), panel = prog(t, t0 + 0.15, 0.8), txt = prog(t, t0 + 0.45, 0.7), txt2 = prog(t, t0 + 0.7, 0.7);
  return (
    <div style={{ position: 'absolute', left: P ? 56 : 110, bottom: P ? 610 : 215, opacity: o, display: 'flex', alignItems: 'stretch' }}>
      <div style={{ width: 8, background: `linear-gradient(180deg, ${C.goldLight}, ${C.goldDeep})`, transform: `scaleY(${bar})`, transformOrigin: 'bottom' }} />
      <div style={{ position: 'relative', overflow: 'hidden', clipPath: `inset(0 ${(1 - panel) * 100}% 0 0)`,
        background: `linear-gradient(100deg, rgba(5,54,43,0.94) 0%, rgba(10,90,72,0.9) 70%, rgba(10,90,72,0.0) 100%)`, padding: P ? '18px 70px 18px 26px' : '20px 120px 20px 30px' }}>
        <svg width={120} height={120} style={{ position: 'absolute', right: 40, top: -6, opacity: 0.22 }} viewBox="-60 -60 120 120">
          <rect x={-36} y={-36} width={72} height={72} fill="none" stroke={C.gold} strokeWidth={2} />
          <rect x={-36} y={-36} width={72} height={72} fill="none" stroke={C.gold} strokeWidth={2} transform="rotate(45)" />
          <circle r={18} fill="none" stroke={C.gold} strokeWidth={1.5} />
        </svg>
        <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: P ? 36 : 40, letterSpacing: P ? 1.5 : 2.5, color: C.white,
          transform: `translateY(${(1 - txt) * 24}px)`, opacity: txt }}>{name}</div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14, marginTop: 6, opacity: txt2, transform: `translateY(${(1 - txt2) * 16}px)` }}>
          <div style={{ width: 34, height: 2, background: C.gold }} />
          <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: P ? 27 : 28, letterSpacing: 3, color: C.goldLight }}>{role}</div>
        </div>
      </div>
    </div>
  );
};
