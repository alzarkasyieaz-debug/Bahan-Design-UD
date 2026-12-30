import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Backdrop, Letters, Line, Rule, StarRing } from '../components/core';
import { C, GOLD, mix, ramp } from '../components/theme';
import { useLayout } from '../components/layout';
import { COPY, PHOTOS } from '../data/reel';

/** 4–9 s: potret dan nama */
export const Scene2: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const { W, H, P, v } = useLayout();
  const p = ramp(f, 0, 24);
  const colour = ramp(f, 28, 44);
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={v([27, 52], [50, 80])} seed="s2" pattern={0.2} />
      <StarRing x={v(520, 540)} y={v(600, 1570)} r={mix(p, 200, 545)} rot={f * 0.35} fill="rgba(227,176,75,.10)" w={3} />
      <StarRing x={v(520, 540)} y={v(600, 1570)} r={mix(p, 120, 440)} rot={22.5 - f * 0.45} w={2} o={0.55} />
      <StarRing x={v(520, 540)} y={v(600, 1570)} r={mix(p, 80, 640)} rot={f * 0.2} w={1.5} o={0.3} />
      <Img src={staticFile(PHOTOS.kot)} style={{ position: 'absolute', left: v(150, 128), bottom: v(-10, -330), height: v(1000, 1180), transform: `translateY(${(1 - p) * 220}px) scale(${1 + f * 0.0005})`, transformOrigin: '50% 100%', opacity: Math.min(1, p * 2), filter: `grayscale(${1 - colour}) contrast(${mix(colour, 1.18, 1.03)}) drop-shadow(0 30px 60px rgba(0,0,0,.55))` }} />
      <AbsoluteFill style={{ background: 'linear-gradient(0deg, rgba(3,8,18,.85) 0%, rgba(3,8,18,0) 22%)' }} />
      <div style={{ position: 'absolute', left: v(960, 80), top: v(196, 215) }}>
        <Letters text="USTAZ" f={f} at={10} size={v(300, 292)} stagger={1.4} />
        <Letters text="DESIGNER" f={f} at={16} size={v(300, 292)} stagger={1.2} gold style={{ marginTop: -18 }} />
        <Rule f={f} at={30} w={v(800, 900)} style={{ margin: '14px 0 30px' }} />
        <Line f={f} at={34} size={v(46, 50)}>{COPY.fullName}</Line>
        <div style={{ marginTop: v(34, 26), display: 'flex', flexDirection: 'column', gap: 18, alignItems: 'flex-start' }}>
          {COPY.roles.map((r, i) => {
            const q = ramp(f, 45 + i * 7, 61 + i * 7);
            return (
              <div key={r} style={{ display: 'flex', alignItems: 'center', gap: 20, opacity: q, transform: `translateX(${(1 - q) * -50}px)` }}>
                <svg width={34} height={34} viewBox="-17 -17 34 34"><g transform={`rotate(${f})`}><rect x={-10} y={-10} width={20} height={20} fill={C.gold} /><rect x={-10} y={-10} width={20} height={20} fill={C.gold} transform="rotate(45)" /></g></svg>
                <span style={{ fontFamily: 'Inter', fontWeight: 700, fontSize: 40, backgroundImage: i ? undefined : GOLD, WebkitBackgroundClip: i ? undefined : 'text', color: i ? C.cream : 'transparent' }}>{r}</span>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
