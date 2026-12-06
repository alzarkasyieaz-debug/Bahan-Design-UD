import React from 'react';
import { AbsoluteFill } from 'remotion';
import subs from '../data/subtitles.json';
import { tw, useT, easeOut } from './core';

/** Subtitle sahaja guna fon Cinzel (arahan pemilik); teks lain kekal Montserrat. */
const SUB_FONT = "'Cinzel', serif";
// Huruf pertama setiap perkataan huruf besar
const cap = (w: string) => w.replace(/^([^\p{L}]*)(\p{L})/u, (_, p: string, c: string) => p + c.toUpperCase());
// Emas berkilat: gradien logam + jalur kilauan putih yang bergerak merentasi teks
const GOLD_SHINE =
  'linear-gradient(100deg, #b8862f 0%, #f6dc96 18%, #fff4d2 24%, #d9b25f 32%, #a8792a 44%, #f1d58e 56%, #fffbe9 62%, #e6c172 70%, #b8862f 85%, #f6dc96 100%)';
const GOLD_SHINE_KEY =
  'linear-gradient(100deg, #e0a93a 0%, #ffe9a8 18%, #ffffff 24%, #ffd56b 32%, #d19a2e 44%, #ffe29a 56%, #ffffff 62%, #ffd46a 70%, #e0a93a 85%, #ffe9a8 100%)';

type Word = { w: string; s: number; k: boolean };
type Sub = { start: number; end: number; hide: boolean; lines: Word[][] };

/**
 * Subtitle VO: fon Cinzel, emas berkilat (kata kunci lebih terang + bercahaya), sorotan perkataan mengikut sebutan.
 * Kedudukan: y≈1430–1560 (di atas kawasan butang/kapsyen platform, bawah ~360px dielakkan).
 */
export const Subtitles: React.FC<{ top?: number }> = ({ top = 1440 }) => {
  const t = useT();
  const cur = (subs as Sub[]).find((s) => t >= s.start && t < s.end && !s.hide);
  if (!cur) return null;
  const pin = tw(t, [cur.start, cur.start + 0.18], [0, 1], easeOut);
  const pout = tw(t, [cur.end - 0.12, cur.end], [1, 0]);
  const shine = ((t * 38) % 100 + 100) % 100; // kilauan bergerak berterusan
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
          <div key={i} style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0 18px' }}>
            {ln.map((w, j) => {
              const spoken = t >= w.s;
              const pop = tw(t, [w.s, w.s + 0.16], [0, 1]);
              return (
                <span
                  key={j}
                  style={{
                    position: 'relative',
                    display: 'inline-block',
                    fontFamily: SUB_FONT,
                    fontWeight: 800,
                    fontSize: 50,
                    lineHeight: 1.25,
                    letterSpacing: 0.5,
                    opacity: spoken ? 1 : 0.55,
                    transform: `scale(${w.k ? 1 + 0.07 * pop : 1})`,
                  }}
                >
                  {/* lapisan belakang: garis luar gelap + bayang */}
                  <span
                    style={{
                      color: '#1a1205',
                      WebkitTextStroke: '8px rgba(10,7,2,0.92)',
                      textShadow: w.k
                        ? `0 4px 14px rgba(0,0,0,0.8), 0 0 ${18 + 16 * pop}px rgba(246,214,130,${0.35 + 0.35 * pop})`
                        : '0 4px 14px rgba(0,0,0,0.8)',
                    }}
                  >
                    {cap(w.w)}
                  </span>
                  {/* lapisan depan: emas berkilat dengan kilauan bergerak */}
                  <span
                    style={{
                      position: 'absolute',
                      left: 0,
                      top: 0,
                      backgroundImage: w.k ? GOLD_SHINE_KEY : GOLD_SHINE,
                      backgroundSize: '260% 100%',
                      backgroundPosition: `${shine}% 0%`,
                      WebkitBackgroundClip: 'text',
                      backgroundClip: 'text',
                      color: 'transparent',
                      WebkitTextFillColor: 'transparent',
                    }}
                  >
                    {cap(w.w)}
                  </span>
                </span>
              );
            })}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
