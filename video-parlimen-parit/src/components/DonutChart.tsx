import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, F } from '../theme';
import { clamp, ease } from './core';

type Seg = { value: number; color: string; label: string };

/** Carta donut beranimasi — segmen dilukis mengikut frame. */
export const DonutChart: React.FC<{ segments: Seg[]; at?: number; dur?: number; size?: number; thickness?: number; center?: React.ReactNode }> = ({
  segments, at = 0, dur = 50, size = 420, thickness = 58, center,
}) => {
  const frame = useCurrentFrame();
  const total = segments.reduce((a, s) => a + s.value, 0);
  const r = size / 2 - thickness / 2 - 6;
  const circ = 2 * Math.PI * r;
  let acc = 0;
  const rot = interpolate(frame, [at, at + dur + 40], [-120, -90], { ...clamp, easing: ease });
  return (
    <div style={{ position: 'relative', width: size, height: size }}>
      <svg width={size} height={size} style={{ transform: `rotate(${rot}deg)` }}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(248,250,252,0.08)" strokeWidth={thickness} />
        {segments.map((s, i) => {
          const start = acc / total;
          acc += s.value;
          const segAt = at + (start * dur);
          const p = interpolate(frame, [segAt, segAt + (s.value / total) * dur + 10], [0, 1], { ...clamp, easing: ease });
          const len = (s.value / total) * circ * p;
          return (
            <circle
              key={i} cx={size / 2} cy={size / 2} r={r} fill="none" stroke={s.color} strokeWidth={thickness - (i === 0 ? 0 : 10)}
              strokeDasharray={`${Math.max(0, len - 4)} ${circ}`} strokeDashoffset={-start * circ}
              style={{ filter: i === 0 ? `drop-shadow(0 0 14px ${s.color})` : undefined }}
            />
          );
        })}
      </svg>
      <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: F.body, color: C.ivory }}>
        {center}
      </div>
    </div>
  );
};
