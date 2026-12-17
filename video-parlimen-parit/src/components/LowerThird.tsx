import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, F } from '../theme';
import { clamp, ease } from './core';

/** Lower third: nama + jawatan dengan bar emas yang meluncur. */
export const LowerThird: React.FC<{ name: string; role: string; at?: number; out?: number; x?: number; y?: number }> = ({ name, role, at = 0, out = 99999, x = 110, y = 820 }) => {
  const frame = useCurrentFrame();
  const inP = interpolate(frame, [at, at + 18], [0, 1], { ...clamp, easing: ease });
  const outP = interpolate(frame, [out, out + 15], [0, 1], { ...clamp, easing: ease });
  const p = inP * (1 - outP);
  return (
    <div style={{ position: 'absolute', left: x, top: y, display: 'flex', alignItems: 'stretch', opacity: p }}>
      <div style={{ width: 8, background: C.gold, transform: `scaleY(${p})`, transformOrigin: 'top' }} />
      <div style={{ overflow: 'hidden' }}>
        <div
          style={{
            transform: `translateX(${(1 - p) * -100}%)`, padding: '14px 26px',
            background: 'linear-gradient(90deg, rgba(5,46,36,0.95), rgba(5,46,36,0.6))',
          }}
        >
          <div style={{ fontFamily: F.head, fontWeight: 800, fontSize: 32, color: C.ivory }}>{name}</div>
          <div style={{ fontFamily: F.body, fontSize: 21, color: C.goldSoft, marginTop: 4 }}>{role}</div>
        </div>
      </div>
    </div>
  );
};
