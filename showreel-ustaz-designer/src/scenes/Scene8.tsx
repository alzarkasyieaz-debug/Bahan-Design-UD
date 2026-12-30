import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Backdrop, Letters, Line, Rule, StarRing } from '../components/core';
import { BODY, C, GOLD, mix, ramp } from '../components/theme';
import { COPY, PHOTOS } from '../data/reel';

/** 65–75 s: penutup */
export const Scene8: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const p = ramp(f, 0, 30);
  const h = ramp(f, 62, 82);
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={[74, 52]} seed="s8" pattern={0.2} />
      <StarRing x={1400} y={590} r={mix(p, 150, 560)} rot={f * 0.25} w={3} fill="rgba(227,176,75,.10)" />
      <StarRing x={1400} y={590} r={mix(p, 100, 455)} rot={22.5 - f * 0.3} w={2} o={0.55} />
      <StarRing x={1400} y={590} r={mix(p, 60, 660)} rot={f * 0.15} w={1.5} o={0.3} />
      <Img src={staticFile(PHOTOS.biru)} style={{ position: 'absolute', left: 935, bottom: -6, height: 960, transform: `translateY(${(1 - p) * 200}px) scale(${1 + f * 0.0002})`, transformOrigin: '50% 100%', opacity: Math.min(1, p * 2), filter: 'drop-shadow(0 30px 60px rgba(0,0,0,.5))' }} />
      <AbsoluteFill style={{ background: 'linear-gradient(0deg, rgba(3,8,18,.9) 0%, rgba(3,8,18,0) 20%)' }} />
      <div style={{ position: 'absolute', left: 110, top: 96 }}>
        <Letters text="USTAZ" f={f} at={8} size={280} stagger={1.4} />
        <Letters text="DESIGNER" f={f} at={14} size={280} gold stagger={1.2} style={{ marginTop: -18 }} />
        <Rule f={f} at={30} w={760} style={{ margin: '10px 0 24px' }} />
        <Line f={f} at={34} size={42}>{COPY.fullName}</Line>
        <Line f={f} at={42} size={38} color={C.goldL} style={{ marginTop: 10 }}>Latihan, reka grafik, video dan AI</Line>
        <div style={{ marginTop: 44, display: 'inline-block', background: GOLD, borderRadius: 18, padding: '18px 44px 16px', opacity: h, transform: `scale(${mix(h, 0.7, 1) + (f > 90 ? Math.sin((f - 90) / 9.55) * 0.008 : 0)})`, transformOrigin: '0 50%', boxShadow: '0 20px 80px rgba(227,176,75,.35)' }}>
          <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 72, lineHeight: 1.1, color: C.navy0, letterSpacing: -1.5 }}>{COPY.handle}</div>
        </div>
        <Line f={f} at={84} size={27} weight={400} color={C.mute} style={{ marginTop: 36, width: 660 }}><b style={{ fontWeight: 700, color: C.cream }}>UD Creative Empire</b><br />{COPY.slogan}</Line>
      </div>
    </AbsoluteFill>
  );
};
