import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Backdrop, Card, Chapter, Letters, Line, Lower, Rule } from '../components/core';
import { BODY, C, GOLD, inExpo, mix, ramp } from '../components/theme';
import { useLayout } from '../components/layout';
import { COPY, UMRAH } from '../data/reel';

const STEPS = [
  { t: 'NIAT', src: UMRAH.niat },
  { t: 'TAWAF', src: UMRAH.tawaf },
  { t: 'SAIE', src: UMRAH.saie },
  { t: 'BERCUKUR', src: UMRAH.cukur },
  { t: 'TERTIB', src: UMRAH.tertib },
];
const PRINTS = [
  { src: UMRAH.kalendar, w: 584, h: 692 },
  { src: UMRAH.bunting, w: 556, h: 714 },
  { src: UMRAH.online, w: 610, h: 610 },
];
const COLS = 8;
const ROWS = 6;
const TW = 480;
const TH = 270;

/** Satu slaid daripada helaian 8 x 6 */
const Tile: React.FC<{ n: number }> = ({ n }) => (
  <div style={{ width: TW, height: TH, borderRadius: 10, overflow: 'hidden', position: 'relative', boxShadow: '0 0 0 1.5px rgba(255,226,161,.45)' }}>
    <Img src={staticFile(UMRAH.helaian)} style={{ position: 'absolute', width: TW * COLS, height: TH * ROWS, left: -(n % COLS) * TW, top: -Math.floor(n / COLS) * TH, maxWidth: 'none' }} />
  </div>
);

/** 42–54 s: Kursus Umrah, Darul Mubarak */
export const SceneUmrah: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const { W, H, P, v } = useLayout();
  const a = f - 45; // dinding slaid
  const b = f - 135; // lima rukun
  const c = f - 285; // bahan cetak
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={[66, 45]} seed="su" />

      {a > -14 && b < 6 ? (
        <AbsoluteFill style={{ opacity: ramp(a, -9, -1) * (1 - ramp(b, -5, 4)) }}>
          <AbsoluteFill style={{ perspective: 1500 }}>
            <div style={{ position: 'absolute', left: W / 2 + v(420, 0), top: v(H / 2, 1270), transformStyle: 'preserve-3d', transform: `translateZ(${mix(ramp(a, -14, 40), 900, v(-160, 60)) + ramp(b, -12, 5, inExpo) * 1100}px) rotateY(${mix(ramp(a, -14, 95, (n) => n), v(4, 9), v(-20, -9))}deg) rotateZ(-4deg)` }}>
              {Array.from({ length: COLS }, (_, i) => {
                const ang = (i - 3.5) * 17;
                const R = 1720;
                const drift = (i % 2 ? 1 : -1) * (a * 1.7) + (i % 2 ? -110 : 60);
                return (
                  <div key={i} style={{ position: 'absolute', left: -TW / 2, top: -(ROWS * (TH + 22)) / 2, display: 'flex', flexDirection: 'column', gap: 22, transform: `translateZ(${R}px) rotateY(${-ang}deg) translateZ(${-R}px) translateY(${drift}px)` }}>
                    {Array.from({ length: ROWS }, (_, r) => <Tile key={r} n={((r + i * 2) % ROWS) * COLS + i} />)}
                  </div>
                );
              })}
            </div>
          </AbsoluteFill>
          <AbsoluteFill style={{ background: v('linear-gradient(90deg, rgba(3,8,18,.97) 18%, rgba(3,8,18,.82) 38%, rgba(3,8,18,0) 66%)', 'linear-gradient(180deg, rgba(3,8,18,.98) 36%, rgba(3,8,18,.82) 46%, rgba(3,8,18,0) 62%)'), opacity: ramp(a, -4, 12) }} />
          <div style={{ position: 'absolute', left: v(110, 80), top: v(0, 215), height: v<number | string>(H, 'auto'), display: 'flex', flexDirection: 'column', justifyContent: v('center', 'flex-start') }}>
            <div style={{ fontFamily: 'Bebas Neue', fontSize: v(470, 480), lineHeight: 0.84, backgroundImage: GOLD, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', opacity: ramp(a, -2, 6), transform: `translateY(${(1 - ramp(a, -2, 14)) * 80}px)` }}>{Math.round(COPY.umrahSlides * ramp(a, -2, 34))}</div>
            <Letters text="SLAID KURSUS UMRAH" f={a} at={8} size={v(104, 140)} stagger={0.5} />
            <Rule f={a} at={16} w={v(700, 860)} style={{ margin: '14px 0 22px' }} />
            <Line f={a} at={18} size={v(40, 46)} color={C.goldL}>{COPY.umrahOrg}</Line>
          </div>
        </AbsoluteFill>
      ) : null}

      {b > -6 && c < 6 ? (
        <AbsoluteFill style={{ opacity: ramp(b, -5, 4) * (1 - ramp(c, -5, 4)) }}>
          <div style={{ position: 'absolute', left: v(690, 62), top: v(0, 430), width: v(1160, 956), height: v(H, 1080), perspective: 2000 }}>
            {STEPS.map((s, i) => {
              const g = b - i * 30;
              if (g < -8 || g > 36) return null;
              const p = i ? ramp(g, -6, 9) : ramp(g, -4, 12);
              const q = i < STEPS.length - 1 ? ramp(g, 23, 36) : 0;
              return (
                <div key={s.t} style={{ position: 'absolute', left: 0, top: v((H - 652) / 2, 270), zIndex: 10 - i, transform: `translate3d(${(1 - p) * 900}px, ${-q * 60}px, ${-q * 520}px) rotateY(${mix(p, -58, v(-13, -8)) + g * 0.12}deg) rotateZ(${(1 - p) * 5}deg)`, opacity: Math.min(1, p * 2) * (1 - ramp(g, 28, 35)), transformOrigin: '30% 50%' }}>
                  <Card src={s.src} w={v(1160, 956)} h={v(652, 538)} r={20} dim={q * 0.6} />
                </div>
              );
            })}
          </div>
          <div style={{ position: 'absolute', left: v(110, 80), top: v(262, 225) }}>
            <Letters text="RUKUN UMRAH" f={b} at={-2} size={v(84, 104)} stagger={0.5} />
            <Rule f={b} at={4} w={v(430, 520)} style={{ marginTop: 10 }} />
          </div>
          {STEPS.map((s, i) => {
            const g = b - i * 30;
            if (g < -4 || g > 30) return null;
            return (
              <div key={s.t} style={{ position: 'absolute', left: v(110, 80), top: v(400, 370) }}>
                <Letters text={s.t} f={g} at={-3} size={s.t.length > 6 ? v(164, 290) : v(250, 330)} gold stagger={0.6} out={i < 4 ? 22 : undefined} style={{ height: v(250, 300), display: 'flex', alignItems: 'center' }} />
              </div>
            );
          })}
          <div style={{ position: 'absolute', left: v(110, 80), top: v(690, 1300), display: 'flex', gap: v(14, 20) }}>
            {STEPS.map((s, i) => (
              <div key={s.t} style={{ width: v(88, 168), opacity: ramp(b, i * 2, i * 2 + 8) }}>
                <div style={{ height: 8, borderRadius: 4, background: 'rgba(169,182,207,.28)', overflow: 'hidden' }}>
                  <div style={{ height: 8, borderRadius: 4, background: GOLD, width: `${100 * ramp(b, i * 30, i * 30 + 28, (n) => n)}%` }} />
                </div>
                <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: v(30, 38), marginTop: 12, color: b >= i * 30 ? C.goldL : C.mute }}>{i + 1}</div>
              </div>
            ))}
          </div>
        </AbsoluteFill>
      ) : null}

      {c > -6 ? (
        <AbsoluteFill style={{ opacity: ramp(c, -5, 4), perspective: 1900 }}>
          <div style={{ position: 'absolute', left: W / 2, top: v(450, 745), transformStyle: 'preserve-3d', transform: `scale3d(.92, .92, .92) rotateY(${mix(ramp(c, -5, 80, (n) => n), v(6, 4), v(-6, -4))}deg)` }}>
            {PRINTS.map((it, i) => {
              const o = i - 1;
              const p = ramp(c, -4 + i * 5, 16 + i * 5);
              return (
                <div key={it.src} style={{ position: 'absolute', left: -it.w / 2, top: -it.h / 2, transform: `translate3d(${v(o * 632, [-262, 262, 0][i])}px, ${(1 - p) * v(900, 1500) + v(0, [-300, -300, 330][i])}px, ${Math.abs(o) * -60 + 60}px) scale(${v(1, [0.83, 0.83, 0.94][i])}) rotateY(${v(o * -15, [8, -8, 0][i])}deg) rotateZ(${(1 - p) * (i % 2 ? 9 : -9)}deg)` }}>
                  <Card src={it.src} w={it.w} h={it.h} r={16} />
                </div>
              );
            })}
          </div>
          <AbsoluteFill style={{ background: v('linear-gradient(0deg, rgba(3,8,18,.96) 10%, rgba(3,8,18,0) 38%)', 'linear-gradient(0deg, rgba(3,8,18,.98) 26%, rgba(3,8,18,0) 38%)') }} />
          {c > 0 ? <Lower f={c} at={8} title="BUNTING, KALENDAR & POSTER" sub={COPY.umrahOrg} /> : null}
        </AbsoluteFill>
      ) : null}
      <Chapter f={f} lines={['KURSUS', 'UMRAH']} size={v(560, 400)} imgs={[UMRAH.tawaf, UMRAH.bunting, UMRAH.tertib, UMRAH.kalendar, UMRAH.niat]} />
    </AbsoluteFill>
  );
};
