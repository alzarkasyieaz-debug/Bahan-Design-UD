import React from 'react';
import { interpolate } from 'remotion';
import { C, env, GOLD_TEXT, prog, SANS, SERIF, easeInOut, useLayout } from '../theme';

/** Clean count-up: "SEKITAR 100 PENERIMA". The figure is labelled approximate, as supplied by the organisers. */
export const AnimatedCounter: React.FC<{ t: number; t0: number; t1: number; value: number; prefix: string; label: string; sub: string }> = ({ t, t0, t1, value, prefix, label, sub }) => {
  const { W, H } = useLayout();
  const cx = W / 2, cy = H > W ? H * 0.42 : 500;
  if (t < t0 || t > t1) return null;
  const o = env(t, t0, t1, 0.45, 0.6);
  const n = Math.round(interpolate(t, [t0 + 0.4, t0 + 2.6], [0, value], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeInOut }));
  const ring = prog(t, t0, 2.4);
  const R = 205, L = 2 * Math.PI * R;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o }}>
      <div style={{ position: 'absolute', inset: 0, background: `radial-gradient(circle at 50% ${(cy / H) * 100}%, rgba(4,40,32,0.78) 0%, rgba(4,40,32,0.35) 32%, rgba(0,0,0,0) 60%)` }} />
      <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
        <circle cx={cx} cy={cy} r={R} fill="none" stroke={C.gold} strokeWidth={2} strokeDasharray={L} strokeDashoffset={L * (1 - ring)}
          transform={`rotate(-90 ${cx} ${cy})`} />
        <circle cx={cx} cy={cy} r={R + 16} fill="none" stroke={C.gold} strokeWidth={0.8} opacity={0.5} strokeDasharray="2 10"
          transform={`rotate(${t * 8} ${cx} ${cy})`} />
        {Array.from({ length: 8 }).map((_, i) => {
          const a = (i / 8) * Math.PI * 2 + t * 0.15;
          return <rect key={i} x={cx + Math.cos(a) * (R + 16) - 4} y={cy + Math.sin(a) * (R + 16) - 4} width={8} height={8}
            fill={C.gold} opacity={ring} transform={`rotate(45 ${cx + Math.cos(a) * (R + 16)} ${cy + Math.sin(a) * (R + 16)})`} />;
        })}
      </svg>
      <div style={{ position: 'absolute', top: cy - 155, width: W, textAlign: 'center' }}>
        <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 30, letterSpacing: 12, color: C.goldLight, opacity: prog(t, t0 + 0.2, 0.5) }}>{prefix}</div>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 168, lineHeight: '180px', letterSpacing: 2, ...GOLD_TEXT,
          filter: 'drop-shadow(0 6px 26px rgba(0,0,0,0.5))' }}>{n}</div>
        <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40, letterSpacing: 14, color: C.white, opacity: prog(t, t0 + 1.0, 0.6) }}>{label}</div>
      </div>
      <div style={{ position: 'absolute', top: cy + 260, width: W, padding: '0 40px', boxSizing: 'border-box', textAlign: 'center', opacity: prog(t, t0 + 1.6, 0.8),
        fontFamily: SERIF, fontStyle: 'italic', fontSize: 40, color: C.goldLight, textShadow: '0 2px 12px rgba(0,0,0,0.8)' }}>{sub}</div>
    </div>
  );
};
