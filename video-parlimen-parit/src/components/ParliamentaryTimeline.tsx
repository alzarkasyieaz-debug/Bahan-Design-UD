import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, F } from '../theme';
import { clamp, ease } from './core';

/** Garis masa beranimasi 2022 → 2026 dengan nod bercahaya. */
export const ParliamentaryTimeline: React.FC<{ years: string[]; notes?: string[]; at?: number; step?: number; width?: number }> = ({ years, notes = [], at = 0, step = 14, width = 1500 }) => {
  const frame = useCurrentFrame();
  const total = (years.length - 1) * step + 20;
  const p = interpolate(frame, [at, at + total], [0, 1], { ...clamp, easing: ease });
  const gap = width / (years.length - 1);
  return (
    <div style={{ position: 'relative', width, height: 150 }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 48, height: 2, background: 'rgba(248,250,252,0.15)' }} />
      <div style={{ position: 'absolute', left: 0, top: 46, height: 6, width: width * p, borderRadius: 3, background: `linear-gradient(90deg, ${C.emerald}, ${C.gold})`, boxShadow: `0 0 18px ${C.gold}` }} />
      {years.map((y, i) => {
        const on = interpolate(frame, [at + i * step, at + i * step + 10], [0, 1], clamp);
        return (
          <div key={y} style={{ position: 'absolute', left: i * gap, top: 0, transform: 'translateX(-50%)', textAlign: 'center', width: 260 }}>
            <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 30, color: on > 0.5 ? C.goldSoft : 'rgba(248,250,252,0.35)', marginBottom: 8 }}>{y}</div>
            <div
              style={{
                margin: '0 auto', width: 22, height: 22, borderRadius: 11, background: on > 0.5 ? C.gold : C.forest, border: `2px solid ${C.gold}`,
                boxShadow: `0 0 ${24 * on}px ${C.gold}`, transform: `scale(${0.7 + 0.5 * on})`,
              }}
            />
            {notes[i] && <div style={{ fontFamily: F.body, fontSize: 18, color: 'rgba(248,250,252,0.75)', marginTop: 14, opacity: on }}>{notes[i]}</div>}
          </div>
        );
      })}
    </div>
  );
};
