import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, F, fmt } from '../theme';
import { clamp, ease } from './core';

type Bar = { label: string; value: number; color?: string; display?: string };

/** Carta bar menegak beranimasi dengan label nilai yang membilang. */
export const BarChart: React.FC<{
  bars: Bar[]; at?: number; stagger?: number; width?: number; height?: number; max?: number; prefix?: string; suffix?: string; title?: string; barWidth?: number;
}> = ({ bars, at = 0, stagger = 10, width = 640, height = 380, max, prefix = '', suffix = '', title, barWidth }) => {
  const frame = useCurrentFrame();
  const m = max ?? Math.max(...bars.map((b) => b.value)) * 1.12;
  const bw = barWidth ?? Math.min(150, (width / bars.length) * 0.55);
  const gridP = interpolate(frame, [at - 10, at + 20], [0, 1], clamp);
  return (
    <div style={{ width, fontFamily: F.body }}>
      {title && <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 24, color: C.goldSoft, marginBottom: 18, opacity: gridP }}>{title}</div>}
      <div style={{ position: 'relative', height, borderBottom: `2px solid rgba(212,175,55,${0.6 * gridP})` }}>
        {[0.25, 0.5, 0.75, 1].map((g) => (
          <div key={g} style={{ position: 'absolute', left: 0, right: 0, bottom: g * height, height: 1, background: `rgba(248,250,252,${0.07 * gridP})` }} />
        ))}
        <div style={{ position: 'absolute', inset: 0, display: 'flex', justifyContent: 'space-around', alignItems: 'flex-end' }}>
          {bars.map((b, i) => {
            const p = interpolate(frame, [at + i * stagger, at + i * stagger + 40], [0, 1], { ...clamp, easing: ease });
            const h = (b.value / m) * height * p;
            const col = b.color ?? C.emeraldBright;
            return (
              <div key={b.label} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', width: bw }}>
                <div style={{ fontWeight: 800, fontSize: 34, color: C.ivory, marginBottom: 10, opacity: p, fontVariantNumeric: 'tabular-nums' }}>
                  {b.display && p > 0.98 ? b.display : `${prefix}${fmt(b.value * p)}${suffix}`}
                </div>
                <div
                  style={{
                    width: bw, height: h, borderRadius: '10px 10px 0 0',
                    background: `linear-gradient(180deg, ${col}, rgba(4,120,87,0.35))`,
                    boxShadow: `0 0 30px ${col}55, inset 0 1px 0 rgba(255,255,255,0.4)`,
                  }}
                />
              </div>
            );
          })}
        </div>
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-around', marginTop: 12 }}>
        {bars.map((b) => (
          <div key={b.label} style={{ width: bw, textAlign: 'center', fontFamily: F.head, fontWeight: 700, fontSize: 22, color: 'rgba(248,250,252,0.85)', opacity: gridP }}>{b.label}</div>
        ))}
      </div>
    </div>
  );
};
