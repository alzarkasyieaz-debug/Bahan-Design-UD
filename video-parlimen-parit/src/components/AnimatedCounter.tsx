import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, F, fmt } from '../theme';
import { clamp, ease } from './core';

/** Pembilang nombor beranimasi (deterministik, ikut frame). */
export const AnimatedCounter: React.FC<{
  value: number; at?: number; dur?: number; dp?: number; prefix?: string; suffix?: string; size?: number; color?: string; style?: React.CSSProperties; font?: string;
}> = ({ value, at = 0, dur = 45, dp = 0, prefix = '', suffix = '', size = 96, color = C.ivory, style, font = F.body }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [at, at + dur], [0, 1], { ...clamp, easing: ease });
  const v = value * p;
  const pop = interpolate(frame, [at + dur - 4, at + dur + 4, at + dur + 12], [1, 1.06, 1], clamp);
  return (
    <span
      style={{
        fontFamily: font, fontWeight: 800, fontSize: size, color, letterSpacing: -1, fontVariantNumeric: 'tabular-nums',
        display: 'inline-block', transform: `scale(${pop})`, opacity: interpolate(frame, [at - 6, at + 4], [0, 1], clamp),
        textShadow: `0 0 30px rgba(212,175,55,${0.35 * p})`, ...style,
      }}
    >
      {prefix}
      {fmt(v, dp)}
      {suffix}
    </span>
  );
};
