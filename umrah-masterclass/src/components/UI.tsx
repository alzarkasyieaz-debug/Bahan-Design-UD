import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, F } from '../theme';

export const Hud: React.FC<{ children: React.ReactNode; size?: number; color?: string; style?: React.CSSProperties }> = ({ children, size = 20, color = C.emer, style }) => (
  <div style={{ font: `700 ${size}px/1 ${F.hud}`, letterSpacing: '.28em', textTransform: 'uppercase', color, display: 'flex', alignItems: 'center', gap: 14, ...style }}>
    <span style={{ width: 46, height: 2, background: `linear-gradient(90deg,${color},transparent)`, boxShadow: `0 0 10px ${color}` }} />
    {children}
  </div>
);

/** Tajuk dengan kilauan emas bergerak (sheen) seperti slaid asal */
export const SheenTitle: React.FC<{ children: React.ReactNode; size?: number; style?: React.CSSProperties }> = ({ children, size = 66, style }) => {
  const f = useCurrentFrame();
  return (
    <div style={{
      font: `800 ${size}px/1.06 ${F.disp}`, letterSpacing: '-.01em',
      background: `linear-gradient(100deg,#fff 0,#fff3d6 40%,${C.gold} 60%,#fff 80%)`, backgroundSize: '250% 100%',
      backgroundPosition: `${-(f * 1.2) % 500}% 0`, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', ...style,
    }}>{children}</div>
  );
};

export const Glass: React.FC<{ children?: React.ReactNode; style?: React.CSSProperties; active?: boolean; glow?: string }> = ({ children, style, active, glow = C.emer }) => (
  <div style={{
    position: 'relative', borderRadius: 24, padding: '24px 28px', display: 'flex', flexDirection: 'column', gap: 12,
    background: `linear-gradient(160deg,${C.glass2},${C.glass})`,
    border: `1.5px solid ${active ? glow : C.line}`,
    boxShadow: active ? `0 0 44px ${glow}55, inset 0 0 30px ${glow}14, 0 20px 60px rgba(0,0,0,.35)` : '0 20px 60px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.06)',
    backdropFilter: 'blur(14px)', ...style,
  }}>
    <div style={{ position: 'absolute', inset: -1, borderRadius: 'inherit', padding: 1, pointerEvents: 'none', opacity: 0.55,
      background: `linear-gradient(130deg,rgba(242,196,109,.7),transparent 35%,transparent 65%,rgba(46,242,176,.6))`,
      WebkitMask: 'linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0)', WebkitMaskComposite: 'xor' }} />
    {children}
  </div>
);

export type Cat = 'rukun' | 'wajib';
export const CatBadge: React.FC<{ c: Cat; size?: number }> = ({ c, size = 20 }) => {
  const col = c === 'rukun' ? C.rukun : C.wajib;
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 10, alignSelf: 'flex-start', font: `700 ${size}px/1 ${F.hud}`, letterSpacing: '.12em', textTransform: 'uppercase', padding: `${size * 0.5}px ${size * 0.8}px`, borderRadius: 8, border: `1.5px solid ${col}`, color: col, background: 'rgba(0,0,0,.25)' }}>
      {c === 'rukun' ? '◆ Rukun' : '● Wajib'}
    </span>
  );
};

export const NumOutline: React.FC<{ n: number | string; size?: number; color?: string }> = ({ n, size = 46, color = C.gold }) => (
  <span style={{ font: `800 ${size}px/1 ${F.disp}`, color: 'transparent', WebkitTextStroke: `1.5px ${color}`, textShadow: `0 0 18px ${color}59` }}>{n}</span>
);
