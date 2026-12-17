import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import assets from '../data/assets.json';
import { MP } from '../data/stats';
import { C, F } from '../theme';
import { AnimatedMap } from './AnimatedMap';
import { Background, GoldParticles, LightTrails, MediaSlot, MediaTag, SourceTag, clamp, ease, useSpring } from './core';
import { ParitLandscape } from './Illustrations';

/** Babak 01: landskap (udara/ilustrasi) → peta Malaysia → Perak → P069 Parit → potret + tajuk. */
export const IntroSequence: React.FC = () => {
  const frame = useCurrentFrame();
  const landO = interpolate(frame, [95, 125], [1, 0], clamp);
  const mapO = interpolate(frame, [90, 120], [0, 1], clamp);
  const mapShift = interpolate(frame, [205, 245], [0, -430], { ...clamp, easing: ease });
  const mapDim = interpolate(frame, [205, 245], [1, 0.55], clamp);
  const portrait = useSpring(212, 20);
  const head1 = useSpring(222, 16);
  const head2 = useSpring(234, 16);
  const shimmer = interpolate(frame, [240, 290], [-30, 130], clamp);
  return (
    <AbsoluteFill>
      <Background />
      {/* Lapisan 1: rakaman udara (jika dibekalkan) atau landskap ilustrasi */}
      <AbsoluteFill style={{ opacity: landO, transform: `scale(${1 + frame * 0.0008})` }}>
        {assets.aerial ? (
          <MediaSlot src={assets.aerial} video label="Rakaman udara Parit" file="video/udara-parit.mp4" style={{ width: 1920, height: 1080, borderRadius: 0 }} />
        ) : (
          <>
            <ParitLandscape dur={120} />
            <MediaTag kind="ilustrasi" style={{ right: 40, top: 40 }} />
          </>
        )}
        <div style={{ position: 'absolute', left: 110, bottom: 160, fontFamily: F.head, fontWeight: 700, fontSize: 26, letterSpacing: 8, color: C.ivory, opacity: interpolate(frame, [10, 30, 85, 100], [0, 1, 1, 0], clamp), textShadow: '0 3px 16px #000' }}>
          SAWAH · SUNGAI PERAK · KAMPUNG · MASYARAKAT
        </div>
      </AbsoluteFill>

      {/* Lapisan 2: peta animasi sempadan rasmi */}
      <AbsoluteFill style={{ opacity: mapO * mapDim, transform: `translateX(${mapShift}px)` }}>
        <AnimatedMap stops={[{ at: 90, target: 'malaysia', pad: 1.1 }, { at: 150, target: 'perak', pad: 1.3 }, { at: 200, target: 'parit', pad: 2.4 }]} showLabels={frame < 215} />
      </AbsoluteFill>
      <LightTrails count={4} opacity={0.5 * mapO} />

      {/* Lapisan 3: potret rasmi + tajuk */}
      <div
        style={{
          position: 'absolute', right: 150, top: 150, width: 520, height: 650, opacity: portrait,
          transform: `translateY(${(1 - portrait) * 60}px) scale(${0.94 + 0.06 * portrait})`,
        }}
      >
        <div style={{ position: 'absolute', inset: -14, borderRadius: 30, border: `2px solid ${C.gold}`, boxShadow: `0 0 60px rgba(212,175,55,0.35)` }} />
        <MediaSlot src={assets.portrait} label="Gambar rasmi YB Ustaz Muhammad Ismi Mat Taib" file="img/foto/yb-rasmi.jpg" style={{ width: 520, height: 650, borderRadius: 22 }} />
      </div>
      <div style={{ position: 'absolute', left: 110, top: 360, width: 1100 }}>
        <div
          style={{
            fontFamily: F.title, fontWeight: 700, fontSize: 112, lineHeight: 1, opacity: head1, transform: `translateY(${(1 - head1) * 40}px)`, letterSpacing: 4, filter: `blur(${(1 - head1) * 10}px)`,
            backgroundImage: `linear-gradient(100deg, ${C.ivory} ${shimmer - 12}%, ${C.goldSoft} ${shimmer}%, ${C.ivory} ${shimmer + 12}%)`,
            WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', whiteSpace: 'nowrap',
          }}
        >
          PARLIMEN PARIT
        </div>
        <div style={{ fontFamily: F.title, fontWeight: 600, fontSize: 52, color: C.gold, marginTop: 18, letterSpacing: 6, opacity: head2, transform: `translateY(${(1 - head2) * 30}px)` }}>
          REKOD KHIDMAT 2022–2026
        </div>
        <div style={{ height: 3, width: 520 * head2, background: `linear-gradient(90deg, ${C.gold}, transparent)`, marginTop: 26 }} />
        <div style={{ fontFamily: F.head, fontWeight: 600, fontSize: 28, color: C.ivory, marginTop: 22, opacity: head2 }}>{MP.name}</div>
        <div style={{ fontFamily: F.body, fontSize: 23, color: 'rgba(248,250,252,0.75)', marginTop: 6, opacity: head2 }}>Ahli Parlimen {MP.seat}, {MP.state}</div>
      </div>
      <GoldParticles count={50} opacity={0.6 + 0.3 * mapO} />
      {frame > 120 && <SourceTag text="Sempadan peta: DOSM / data.gov.my" at={125} y={990} />}
    </AbsoluteFill>
  );
};
