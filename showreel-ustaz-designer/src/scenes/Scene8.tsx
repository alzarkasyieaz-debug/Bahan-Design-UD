import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Backdrop, Letters, Line, Rule, StarRing } from '../components/core';
import { BODY, C, GOLD, mix, ramp } from '../components/theme';
import { useLayout } from '../components/layout';
import { COPY, PHOTOS } from '../data/reel';

/** 80–90 s: penutup */
export const Scene8: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const { W, H, P, v } = useLayout();
  const p = ramp(f, 0, 30);
  const h = ramp(f, 62, 82);
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={v([74, 52], [50, 84])} seed="s8" pattern={0.2} />
      <StarRing x={v(1400, 540)} y={v(590, 1690)} r={mix(p, 150, 560)} rot={f * 0.25} w={3} fill="rgba(227,176,75,.10)" />
      <StarRing x={v(1400, 540)} y={v(590, 1690)} r={mix(p, 100, 455)} rot={22.5 - f * 0.3} w={2} o={0.55} />
      <StarRing x={v(1400, 540)} y={v(590, 1690)} r={mix(p, 60, 660)} rot={f * 0.15} w={1.5} o={0.3} />
      <Img src={staticFile(PHOTOS.biru)} style={{ position: 'absolute', left: v(935, 70), bottom: v(-6, -300), height: v(960, 990), transform: `translateY(${(1 - p) * 200}px) scale(${1 + f * 0.0002})`, transformOrigin: '50% 100%', opacity: Math.min(1, p * 2), filter: 'drop-shadow(0 30px 60px rgba(0,0,0,.5))' }} />
      <AbsoluteFill style={{ background: 'linear-gradient(0deg, rgba(3,8,18,.9) 0%, rgba(3,8,18,0) 20%)' }} />
      <div style={{ position: 'absolute', left: v(110, 80), top: v(96, 210) }}>
        <Letters text="USTAZ" f={f} at={8} size={v(280, 284)} stagger={1.4} />
        <Letters text="DESIGNER" f={f} at={14} size={v(280, 284)} gold stagger={1.2} style={{ marginTop: -18 }} />
        <Rule f={f} at={30} w={v(760, 900)} style={{ margin: '10px 0 24px' }} />
        <Line f={f} at={34} size={v(42, 48)}>{COPY.fullName}</Line>
        <Line f={f} at={42} size={v(38, 42)} color={C.goldL} style={{ marginTop: 10 }}>Latihan, reka grafik, video dan AI</Line>
        <div style={{ marginTop: v(44, 30), display: 'inline-block', background: GOLD, borderRadius: 18, padding: '18px 44px 16px', opacity: h, transform: `scale(${mix(h, 0.7, 1) + (f > 90 ? Math.sin((f - 90) / 9.55) * 0.008 : 0)})`, transformOrigin: '0 50%', boxShadow: '0 20px 80px rgba(227,176,75,.35)' }}>
          <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: v(72, 80), lineHeight: 1.1, color: C.navy0, letterSpacing: -1.5 }}>{COPY.handle}</div>
        </div>
        <Line f={f} at={84} size={v(27, 30)} weight={400} color={C.mute} style={{ marginTop: v(36, 24), width: v(660, 760) }}><b style={{ fontWeight: 700, color: C.cream }}>UD Creative Empire</b><br />{COPY.slogan}</Line>
      </div>
    </AbsoluteFill>
  );
};
