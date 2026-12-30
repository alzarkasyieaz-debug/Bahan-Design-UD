import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Backdrop, Card, Letters, StarRing } from '../components/core';
import { BODY, C, inExpo, mix, ramp } from '../components/theme';
import { useLayout } from '../components/layout';
import { COPY, PHOTOS, WORKS, WorkId } from '../data/reel';

const EB: WorkId[] = ['hari30', 'cikgu', 'scroll', 'claude'];

/** 72–80 s: buku dan ebook */
export const Scene7: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const { W, H, P, v } = useLayout();
  const e = f - 125;
  const p = ramp(f, 0, 22);
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={v(f < 125 ? [28, 55] : [50, 60], [50, f < 125 ? 25 : 50])} seed="s7" />
      {e < 6 ? (
        <AbsoluteFill style={{ transform: `translateX(${-ramp(e, -9, 5, inExpo) * W}px)` }}>
          <StarRing x={v(500, 540)} y={v(560, 430)} r={mix(p, 200, v(480, 400))} rot={f * 0.4} w={3} fill="rgba(227,176,75,.10)" />
          <StarRing x={v(500, 540)} y={v(560, 430)} r={mix(p, 200, v(580, 480))} rot={22.5 - f * 0.3} w={1.5} o={0.4} />
          <Img src={staticFile(PHOTOS.walid)} style={{ position: 'absolute', left: v(90, 235), top: v(215, 185), width: v(830, 610), filter: 'drop-shadow(0 40px 60px rgba(0,0,0,.6))', transform: `translateY(${(1 - p) * 300 + Math.sin(f / 20) * 8}px) rotate(${mix(p, 10, 0)}deg) scale(${mix(p, 0.8, 1)})`, opacity: Math.min(1, p * 2) }} />
          <div style={{ position: 'absolute', left: v(1010, 80), top: v(104, 740), width: v(830, 920) }}>
            <Letters text="PENULIS BUKU" f={f} at={2} size={v(178, 214)} gold stagger={0.8} />
            <div style={{ height: 14 }} />
            {COPY.books.map(([t, s], i) => {
              const q = ramp(f, 14 + i * 6, 30 + i * 6);
              return (
                <div key={t} style={{ padding: v('14px 0', '9px 0'), borderTop: `2px solid rgba(227,176,75,${0.35 * q})`, opacity: q, transform: `translateX(${(1 - q) * 120}px)` }}>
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
          <div style={{ position: 'absolute', left: 0, right: 0, top: v(70, 210) }}>
            <Letters text="EBOOK PRAKTIKAL" f={e} at={2} size={v(200, 176)} stagger={0.7} align="center" />
          </div>
          <AbsoluteFill style={{ perspective: 1700 }}>
            {EB.map((id, i) => {
              const q = ramp(e, 6 + i * 4, 30 + i * 4);
              const o = i - 1.5;
              const w = v(418, 398);
              const h = (w * WORKS[id].h) / WORKS[id].w;
              return (
                <div key={id} style={{ position: 'absolute', left: W / 2 - w / 2, top: v(625, 960) - h / 2, transform: `translate3d(${v(o * 440, (i % 2 ? 1 : -1) * 226) * q}px, ${(1 - q) * v(500, 900) + v(Math.abs(o) * 16, (i < 2 ? -1 : 1) * 288) + e * -0.12}px, 0) rotateZ(${v(o * 3, (i % 2 ? 1 : -1) * 1.6) * q}deg) rotateY(${v(o * -8, (i % 2 ? 1 : -1) * -7) * q}deg)` }}>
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
