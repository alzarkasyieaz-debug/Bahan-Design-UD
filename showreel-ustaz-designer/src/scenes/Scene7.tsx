import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Backdrop, Card, Letters, StarRing } from '../components/core';
import { BODY, C, inExpo, mix, ramp } from '../components/theme';
import { COPY, H, PHOTOS, W, WORKS, WorkId } from '../data/reel';

const EB: WorkId[] = ['hari30', 'cikgu', 'scroll', 'claude'];

/** 72–80 s: buku dan ebook */
export const Scene7: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const e = f - 125;
  const p = ramp(f, 0, 22);
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={f < 125 ? [28, 55] : [50, 60]} seed="s7" />
      {e < 6 ? (
        <AbsoluteFill style={{ transform: `translateX(${-ramp(e, -9, 5, inExpo) * W}px)` }}>
          <StarRing x={500} y={560} r={mix(p, 200, 480)} rot={f * 0.4} w={3} fill="rgba(227,176,75,.10)" />
          <StarRing x={500} y={560} r={mix(p, 200, 580)} rot={22.5 - f * 0.3} w={1.5} o={0.4} />
          <Img src={staticFile(PHOTOS.walid)} style={{ position: 'absolute', left: 90, top: 215, width: 830, filter: 'drop-shadow(0 40px 60px rgba(0,0,0,.6))', transform: `translateY(${(1 - p) * 300 + Math.sin(f / 20) * 8}px) rotate(${mix(p, 10, 0)}deg) scale(${mix(p, 0.8, 1)})`, opacity: Math.min(1, p * 2) }} />
          <div style={{ position: 'absolute', left: 1010, top: 104, width: 830 }}>
            <Letters text="PENULIS BUKU" f={f} at={2} size={178} gold stagger={0.8} />
            <div style={{ height: 14 }} />
            {COPY.books.map(([t, s], i) => {
              const q = ramp(f, 14 + i * 6, 30 + i * 6);
              return (
                <div key={t} style={{ padding: '14px 0', borderTop: `2px solid rgba(227,176,75,${0.35 * q})`, opacity: q, transform: `translateX(${(1 - q) * 120}px)` }}>
                  <div style={{ fontFamily: 'Bebas Neue', fontSize: 60, lineHeight: 0.98, color: C.cream }}>{t.toUpperCase()}</div>
                  <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 29, color: C.goldL, marginTop: 2 }}>{s}</div>
                </div>
              );
            })}
          </div>
        </AbsoluteFill>
      ) : null}
      {e > -10 ? (
        <AbsoluteFill style={{ transform: `translateX(${(1 - ramp(e, -9, 6)) * W}px)` }}>
          <div style={{ position: 'absolute', left: 0, right: 0, top: 70 }}>
            <Letters text="EBOOK PRAKTIKAL" f={e} at={2} size={200} stagger={0.7} align="center" />
          </div>
          <AbsoluteFill style={{ perspective: 1700 }}>
            {EB.map((id, i) => {
              const q = ramp(e, 6 + i * 4, 30 + i * 4);
              const o = i - 1.5;
              const w = 418;
              const h = (w * WORKS[id].h) / WORKS[id].w;
              return (
                <div key={id} style={{ position: 'absolute', left: W / 2 - w / 2, top: 625 - h / 2, transform: `translate3d(${o * 440 * q}px, ${(1 - q) * 500 + Math.abs(o) * 16 + e * -0.12}px, 0) rotateZ(${o * 3 * q}deg) rotateY(${o * -8 * q}deg)` }}>
                  <Card src={WORKS[id].src} w={w} h={h} r={10} />
                </div>
              );
            })}
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
