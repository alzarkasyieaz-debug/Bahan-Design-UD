import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import assets from '../data/assets.json';
import { C, F } from '../theme';
import { GoldParticles, MediaSlot, MediaTag, clamp, ease, useSpring } from './core';
import { ParitLandscape } from './Illustrations';

/** Babak 14: landskap Parit + potret rasmi, zum perlahan, partikel emas, pendedahan tipografi, fade out. */
export const ClosingSequence: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const zoom = interpolate(frame, [0, dur], [1.0, 1.1], clamp);
  const l1 = useSpring(14, 18);
  const l2 = useSpring(30, 18);
  const l3 = useSpring(50, 18);
  const src = useSpring(80, 20);
  const fade = interpolate(frame, [dur - 40, dur - 4], [1, 0], { ...clamp, easing: ease });
  const tracking = interpolate(frame, [14, 120], [24, 8], clamp);
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <AbsoluteFill style={{ transform: `scale(${zoom})` }}>
        {assets.aerial ? (
          <MediaSlot src={assets.aerial} video startFrom={150} label="Rakaman udara Parit" file="video/udara-parit.mp4" style={{ width: 1920, height: 1080, borderRadius: 0 }} />
        ) : (
          <>
            <ParitLandscape dur={dur} dawn={1} />
            <MediaTag kind="ilustrasi" style={{ right: 40, top: 40 }} />
          </>
        )}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'linear-gradient(90deg, rgba(5,46,36,0.94) 0%, rgba(5,46,36,0.75) 55%, rgba(5,46,36,0.3) 100%)' }} />
      <div style={{ position: 'absolute', right: 170, top: 170, width: 440, height: 560, opacity: l1, transform: `scale(${0.96 + 0.04 * l1 + frame * 0.0003})` }}>
        <div style={{ position: 'absolute', inset: -12, borderRadius: 28, border: `2px solid ${C.gold}`, boxShadow: '0 0 50px rgba(212,175,55,0.35)' }} />
        <MediaSlot src={assets.portrait} label="Gambar rasmi YB Ustaz Muhammad Ismi Mat Taib" file="img/foto/yb-rasmi.jpg" style={{ width: 440, height: 560, borderRadius: 20 }} />
      </div>
      <div style={{ position: 'absolute', left: 120, top: 300, width: 1150 }}>
        <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 64, color: C.ivory, letterSpacing: tracking * 0.3, opacity: l1, filter: `blur(${(1 - l1) * 10}px)` }}>
          YB USTAZ MUHAMMAD ISMI MAT TAIB
        </div>
        <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 34, letterSpacing: 8, color: C.gold, marginTop: 18, opacity: l2, transform: `translateY(${(1 - l2) * 20}px)` }}>
          AHLI PARLIMEN P069 PARIT
        </div>
        <div style={{ height: 3, width: 600 * l2, background: `linear-gradient(90deg, ${C.gold}, transparent)`, margin: '30px 0' }} />
        <div style={{ fontFamily: F.title, fontWeight: 600, fontSize: 54, letterSpacing: 6, color: C.goldSoft, opacity: l3, transform: `translateY(${(1 - l3) * 20}px)` }}>
          REKOD KHIDMAT 2022–2026
        </div>
      </div>
      <div style={{ position: 'absolute', left: 120, bottom: 130, width: 1100, fontFamily: F.body, fontSize: 20, color: 'rgba(248,250,252,0.8)', opacity: src }}>
        <span style={{ fontFamily: F.head, fontWeight: 700, color: C.gold, letterSpacing: 2 }}>SUMBER: </span>
        Hansard Dewan Rakyat, laporan kementerian dan dokumentasi program masyarakat.
      </div>
      <GoldParticles count={80} rise={0.9} opacity={0.9} />
    </AbsoluteFill>
  );
};
