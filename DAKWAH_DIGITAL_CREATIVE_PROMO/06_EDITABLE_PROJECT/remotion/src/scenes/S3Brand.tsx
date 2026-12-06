import React from 'react';
import { AbsoluteFill, interpolate } from 'remotion';
import { C, EmeraldBG, FONT, KineticIn, LightSweep, Text3D, tw, useT, easeOut, easeInOut } from '../components/core';
import { GoldLine, Logo } from '../components/Devices';

/** 00:20.8–00:32.6  Brand reveal: bintang geometri -> logo rasmi -> tajuk 3D -> tagline */
const Star: React.FC<{ p: number; r: number; rot: number }> = ({ p, r, rot }) => {
  const pts = Array.from({ length: 16 }, (_, i) => {
    const a = (i * Math.PI) / 8 + rot;
    const rr = i % 2 === 0 ? r : r * 0.72;
    return `${540 + rr * Math.cos(a)},${560 + rr * Math.sin(a)}`;
  }).join(' ');
  const len = r * 16;
  return (
    <polygon points={pts} fill="none" stroke={C.goldLight} strokeWidth={3} strokeDasharray={len} strokeDashoffset={len * (1 - p)} style={{ filter: `drop-shadow(0 0 12px ${C.gold})` }} />
  );
};

export const S3Brand: React.FC = () => {
  const t = useT();
  const starP = tw(t, [0.1, 1.6], [0, 1], easeInOut);
  const starFade = tw(t, [1.7, 2.6], [1, 0.22]);
  const logoWipe = tw(t, [1.6, 2.5], [0, 100], easeOut);
  const logoScale = interpolate(t, [1.6, 11.8], [1.06, 1]);
  const burst = tw(t, [1.6, 1.9], [0, 1]) * tw(t, [1.9, 2.8], [1, 0]);
  return (
    <AbsoluteFill>
      <EmeraldBG glowY={0.32} pattern={0.07} particles={44} seed="s3" />
      {/* cahaya ledakan emas ketika logo muncul */}
      <AbsoluteFill style={{ background: `radial-gradient(40% 18% at 50% 29%, rgba(255,226,160,${0.55 * burst}) 0%, rgba(255,226,160,0) 100%)` }} />
      <svg width={1080} height={1920} style={{ position: 'absolute', opacity: starFade, transform: `rotate(${t * 4}deg)`, transformOrigin: '540px 560px' }}>
        <Star p={starP} r={300} rot={0} />
        <Star p={tw(t, [0.4, 1.9], [0, 1], easeInOut)} r={230} rot={Math.PI / 8} />
        <circle cx={540} cy={560} r={340} fill="none" stroke="rgba(217,178,95,0.35)" strokeWidth={1.5} strokeDasharray={2140} strokeDashoffset={2140 * (1 - starP)} />
      </svg>
      {/* logo rasmi (diekstrak daripada poster rasmi) */}
      <div style={{ position: 'absolute', top: 500, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <div
          style={{
            clipPath: `inset(0 ${100 - logoWipe}% 0 0)`,
            transform: `scale(${logoScale})`,
            filter: `drop-shadow(0 0 ${30 * burst + 8}px rgba(246,220,150,0.55))`,
          }}
        >
          <Logo width={820} />
        </div>
      </div>
      <div style={{ position: 'absolute', top: 400, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <KineticIn at={0.9} from="down">
          <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 30, letterSpacing: 14, color: C.cream }}>Memperkenalkan</div>
        </KineticIn>
      </div>
      <div style={{ position: 'absolute', top: 690, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <KineticIn at={3.2} from="tilt" dur={0.7}>
          <Text3D size={100} gold depth={14}>
            {'Dakwah\nDigital'}
          </Text3D>
        </KineticIn>
        <KineticIn at={3.6} from="zoom" dur={0.7}>
          <Text3D size={124} depth={14} letterSpacing={2}>
            Creative
          </Text3D>
        </KineticIn>
        <KineticIn at={4.3} from="up">
          <div style={{ marginTop: 22, fontFamily: FONT, fontWeight: 800, fontSize: 38, letterSpacing: 12, color: C.goldLight }}>By UD Creative Empire</div>
        </KineticIn>
      </div>
      <LightSweep at={1.7} dur={1.0} />
      <LightSweep at={3.9} dur={1.1} opacity={0.45} />
      {/* tagline */}
      <div style={{ position: 'absolute', top: 1170, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18 }}>
        <GoldLine width={560} progress={tw(t, [6.9, 7.7], [0, 1])} />
        <KineticIn at={7.1} from="up">
          <div style={{ fontFamily: FONT, fontWeight: 800, fontStyle: 'italic', fontSize: 46, color: C.cream, textAlign: 'center', lineHeight: 1.25 }}>
            Ilmu Disampaikan,
            <br />
            <span style={{ color: C.goldLight }}>Dakwah Diperluaskan.</span>
          </div>
        </KineticIn>
        <GoldLine width={560} progress={tw(t, [7.3, 8.1], [0, 1])} />
      </div>
      <AbsoluteFill style={{ background: '#fff', opacity: burst * 0.25, mixBlendMode: 'overlay' }} />
    </AbsoluteFill>
  );
};
