import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Backdrop, Card, Chapter, Letters, Line, Lower, Rule } from '../components/core';
import { C, inExpo, inOut, mix, outExpo, ramp } from '../components/theme';
import { H, W, WORKS, WorkId } from '../data/reel';

const LEFT: WorkId[] = ['scroll', 'coaching', 'cikgu', 'empat', 'dakwah', 'claude'];
const RIGHT: WorkId[] = ['dakwah', 'hari30', 'phd', 'kombo', 'iklan', 'scroll'];
const HERO: { id: WorkId; t: string[]; s: string }[] = [
  { id: 'scroll', t: ['POSTER YANG BUAT', 'ORANG BERHENTI', 'SCROLL'], s: 'Muka depan ebook' },
  { id: 'dakwah', t: ['DAKWAH', 'DIGITAL', 'CREATIVE'], s: 'Poster servis' },
  { id: 'coaching', t: ['BELAJAR', 'CLAUDE AI'], s: 'Poster sesi coaching' },
];
const COLS: WorkId[][] = [
  ['claude', 'phd', 'scroll', 'kombo'], ['dakwah', 'cikgu', 'empat', 'coaching'], ['hari30', 'iklan', 'kombo', 'scroll'],
  ['coaching', 'scroll', 'phd', 'cikgu'], ['empat', 'claude', 'dakwah', 'hari30'], ['kombo', 'hari30', 'iklan', 'claude'], ['scroll', 'coaching', 'cikgu', 'phd'],
];

/** 28–42 s: reka grafik */
export const Scene5: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const a = f - 45; // koridor
  const b = f - 165; // tiga karya utama
  const c = f - 300; // dinding karya
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={[50, 50]} seed="s5" />
      <Chapter f={f} lines={['REKA', 'GRAFIK']} size={560} imgs={[WORKS.scroll.src, WORKS.dakwah.src, WORKS.coaching.src, WORKS.cikgu.src, WORKS.kombo.src]} />

      {a > -8 && b < 8 ? (
        <AbsoluteFill style={{ perspective: 900, opacity: ramp(a, -8, 6) * (1 - ramp(b, -4, 6)) }}>
          <div style={{ position: 'absolute', left: W / 2, top: H / 2 - 40, transformStyle: 'preserve-3d', transform: `translateZ(${mix(ramp(a, -8, 122, (n) => n), -500, 2500) + ramp(b, -14, 6, inExpo) * 900}px) rotateZ(${Math.sin(a / 40) * 2}deg)` }}>
            {[LEFT, RIGHT].map((side, s) => side.map((id, i) => {
              const it = WORKS[id];
              const h = 720;
              const w = (h * it.w) / it.h;
              const dir = s ? 1 : -1;
              return (
                <div key={`${s}${i}`} style={{ position: 'absolute', left: -w / 2, top: -h / 2, transform: `translate3d(${dir * 760}px, 0, ${-i * 720 - (s ? 330 : 0)}px) rotateY(${-dir * 58}deg)` }}>
                  <Card src={it.src} w={w} h={h} />
                </div>
              );
            }))}
          </div>
        </AbsoluteFill>
      ) : null}
      {a > 0 && b < 0 ? <Lower f={a} at={6} title="POSTER & MUKA DEPAN" sub="Karya UD Creative Empire" out={108} /> : null}

      {b > -6 && c < 6 ? (
        <AbsoluteFill>
          {HERO.map((it, i) => {
            const g = b - i * 45;
            if (g < -6 || g > 52) return null;
            const p = ramp(g, -4, 16);
            const q = i < 2 ? ramp(g, 38, 50, inExpo) : ramp(g, 38, 48, inExpo);
            const wk = WORKS[it.id];
            const h = Math.min(900, (900 * wk.h) / wk.w);
            const w = (h * wk.w) / wk.h;
            return (
              <AbsoluteFill key={it.id} style={{ opacity: ramp(g, -5, 3) * (1 - ramp(g, 44, 51)) }}>
                <Img src={staticFile(wk.src)} style={{ position: 'absolute', width: W, height: H, objectFit: 'cover', filter: 'blur(46px) brightness(.42) saturate(1.2)', transform: 'scale(1.2)' }} />
                <AbsoluteFill style={{ background: 'linear-gradient(90deg, rgba(3,8,18,.15), rgba(3,8,18,.72))' }} />
                <div style={{ position: 'absolute', left: 130 + (900 - w) / 2, top: (H - h) / 2, perspective: 1400 }}>
                  <Card src={wk.src} w={w} h={h} r={18} style={{ transform: `translateX(${(1 - p) * -500 - q * 700}px) rotateY(${mix(p, 70, 12) - g * 0.12}deg) rotateZ(${mix(p, -8, -1.5)}deg)` }} />
                </div>
                <div style={{ position: 'absolute', left: 1130, top: 0, height: H, display: 'flex', flexDirection: 'column', justifyContent: 'center', transform: `translateX(${q * 500}px)`, opacity: 1 - q }}>
                  {it.t.map((l, n) => <Letters key={l} text={l} f={g} at={2 + n * 3} size={i === 0 ? 116 : i === 1 ? 190 : 176} gold={n === it.t.length - 1} stagger={0.5} />)}
                  <Rule f={g} at={10} w={560} style={{ margin: '18px 0' }} />
                  <Line f={g} at={10} size={42} color={C.goldL}>{it.s}</Line>
                </div>
              </AbsoluteFill>
            );
          })}
        </AbsoluteFill>
      ) : null}

      {c > -8 ? (
        <AbsoluteFill style={{ opacity: ramp(c, -8, 4) }}>
          <AbsoluteFill style={{ perspective: 1600 }}>
            <div style={{ position: 'absolute', left: -520, top: -420, display: 'flex', gap: 34, transform: `rotateX(24deg) rotateZ(-14deg) scale(${mix(ramp(c, -8, 30), 1.35, 1.06)})`, transformOrigin: '50% 50%' }}>
              {COLS.map((col, i) => (
                <div key={i} style={{ display: 'flex', flexDirection: 'column', gap: 34, transform: `translateY(${(i % 2 ? 1 : -1) * (c * 3.2) + (i % 2 ? -420 : 0)}px)` }}>
                  {[...col, ...col].map((id, n) => <Card key={n} src={WORKS[id].src} w={460} h={(460 * WORKS[id].h) / WORKS[id].w} />)}
                </div>
              ))}
            </div>
          </AbsoluteFill>
          <AbsoluteFill style={{ background: 'radial-gradient(1200px 700px at 50% 50%, rgba(3,8,18,.88), rgba(3,8,18,.5))', opacity: ramp(c, 6, 22) }} />
          <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
            {['JELAS.', 'KEMAS.', 'MEYAKINKAN.'].map((w, i) => (
              <div key={w} style={{ transform: `scale(${mix(ramp(c, 15 + i * 15, 24 + i * 15, outExpo), 1.7, 1)})`, opacity: ramp(c, 15 + i * 15, 19 + i * 15, inOut), fontFamily: 'Bebas Neue', fontSize: 290, lineHeight: 0.9, color: i === 2 ? C.gold : C.cream, textShadow: '0 12px 60px rgba(0,0,0,.6)' }}>{w}</div>
            ))}
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
