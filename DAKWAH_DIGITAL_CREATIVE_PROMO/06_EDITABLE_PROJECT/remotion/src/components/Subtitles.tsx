import React from 'react';
import { AbsoluteFill } from 'remotion';
import subs from '../data/subtitles.json';
import { C, FONT, tw, useT, easeOut } from './core';

type Word = { w: string; s: number; k: boolean };
type Sub = { start: number; end: number; hide: boolean; lines: Word[][] };

/**
 * Subtitle VO: putih, kata kunci emas, sorotan perkataan mengikut sebutan.
 * Kedudukan: y≈1430–1560 (di atas kawasan butang/kapsyen platform, bawah ~360px dielakkan).
 */
export const Subtitles: React.FC<{ top?: number }> = ({ top = 1440 }) => {
  const t = useT();
  const cur = (subs as Sub[]).find((s) => t >= s.start && t < s.end && !s.hide);
  if (!cur) return null;
  const pin = tw(t, [cur.start, cur.start + 0.18], [0, 1], easeOut);
  const pout = tw(t, [cur.end - 0.12, cur.end], [1, 0]);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <div
        style={{
          position: 'absolute',
          top,
          left: 70,
          right: 70,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 6,
          opacity: Math.min(pin, pout),
          transform: `translateY(${(1 - pin) * 14}px)`,
        }}
      >
        {cur.lines.map((ln, i) => (
          <div key={i} style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 14px' }}>
            {ln.map((w, j) => {
              const spoken = t >= w.s;
              const pop = tw(t, [w.s, w.s + 0.16], [0, 1]);
              return (
                <span
                  key={j}
                  style={{
                    fontFamily: FONT,
                    fontWeight: 800,
                    fontSize: 50,
                    lineHeight: 1.22,
                    color: w.k ? C.goldLight : C.white,
                    opacity: spoken ? 1 : 0.62,
                    transform: `scale(${w.k ? 1 + 0.06 * pop : 1})`,
                    display: 'inline-block',
                    WebkitTextStroke: '7px rgba(2,12,9,0.9)',
                    paintOrder: 'stroke fill',
                    textShadow: '0 4px 14px rgba(0,0,0,0.75)',
                  }}
                >
                  {w.w}
                </span>
              );
            })}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
