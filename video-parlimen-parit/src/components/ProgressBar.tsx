import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, F } from '../theme';
import { clamp, ease } from './core';

/** Bar kemajuan (cth. kutipan dana) dengan kilauan bergerak. */
export const ProgressBar: React.FC<{ pct: number; at?: number; dur?: number; width?: number; height?: number; label?: string; valueLabel?: string; color?: string }> = ({
  pct, at = 0, dur = 50, width = 900, height = 34, label, valueLabel, color = C.gold,
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [at, at + dur], [0, 1], { ...clamp, easing: ease });
  const shine = ((frame - at) * 12) % (width + 300) - 150;
  return (
    <div style={{ width, fontFamily: F.body, opacity: interpolate(frame, [at - 10, at], [0, 1], clamp) }}>
      {(label || valueLabel) && (
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10, fontSize: 22, color: C.ivory }}>
          <span style={{ fontFamily: F.head, fontWeight: 700 }}>{label}</span>
          <span style={{ fontWeight: 800, color }}>{valueLabel}</span>
        </div>
      )}
      <div style={{ position: 'relative', width, height, borderRadius: height, background: 'rgba(248,250,252,0.08)', border: '1px solid rgba(212,175,55,0.35)', overflow: 'hidden' }}>
        <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: `${pct * p}%`, borderRadius: height, background: `linear-gradient(90deg, ${C.emerald}, ${color})`, boxShadow: `0 0 24px ${color}88` }}>
          <div style={{ position: 'absolute', top: 0, bottom: 0, left: shine, width: 120, background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.45), transparent)' }} />
        </div>
      </div>
    </div>
  );
};
