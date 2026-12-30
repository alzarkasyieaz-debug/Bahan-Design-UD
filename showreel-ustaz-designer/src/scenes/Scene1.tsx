import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Backdrop, Card, Letters, Line } from '../components/core';
import { C, inExpo, mix, ramp } from '../components/theme';
import { useLayout } from '../components/layout';
import { COPY, PHOTOS, WORKS } from '../data/reel';

type Item = { src: string; w: number; h: number; x: number; y: number; z: number; r: number };
const k = (id: keyof typeof WORKS, w: number, x: number, y: number, z: number, r: number): Item => ({ src: WORKS[id].src, w, h: (w * WORKS[id].h) / WORKS[id].w, x, y, z, r });
const g = (src: string, w: number, h: number, x: number, y: number, z: number, r: number): Item => ({ src, w, h, x, y, z, r });
// Karya terapung dalam ruang 3D: z rendah = jauh
const ITEMS: Item[] = [
  k('scroll', 380, -690, -190, -200, -7), g(PHOTOS.mic, 420, 380, 640, -250, -260, 5), k('cikgu', 360, 330, 240, -420, 6),
  k('dakwah', 480, -250, -330, -600, 3), g(PHOTOS.kelas3, 520, 400, -330, 330, -500, -4), k('hari30', 340, 800, 250, -120, 8),
  k('coaching', 460, 210, -340, -760, -5), g(PHOTOS.tangan, 340, 340, -820, 330, -340, 6), k('claude', 330, 1020, -140, -640, -6),
  k('kombo', 520, 60, 380, -900, 2), g(PHOTOS.laptop, 360, 360, -1080, -60, -760, 5), k('iklan', 340, -560, 90, -980, -3),
  k('phd', 340, 540, 60, -1080, 4), g(PHOTOS.buku, 360, 360, 1180, 330, -900, -5),
];

/** 0–4 s: karya terapung dan tajuk */
export const Scene1: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const { W, H, P, v } = useLayout();
  const cam = f * 2.6 + ramp(f, 96, 128, inExpo) * 900;
  const dim = ramp(f, 26, 40) * 0.5;
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={[50, 50]} seed="s1" />
      <AbsoluteFill style={{ perspective: 1100, perspectiveOrigin: '50% 50%' }}>
        <div style={{ position: 'absolute', left: W / 2, top: H / 2, transformStyle: 'preserve-3d', transform: `translateZ(${cam}px) rotateZ(${mix(ramp(f, 0, 120, (n) => n), -2, 1.5)}deg)` }}>
          {ITEMS.map((it, i) => {
            const p = ramp(f, i * 2.4 - 6, i * 2.4 + 12);
            const near = it.z + cam > 620 ? 0 : 1;
            return (
              <div key={i} style={{ position: 'absolute', left: it.x * v(1, 0.5) - it.w / 2, top: it.y * v(1, 2.4) - it.h / 2, opacity: Math.min(1, p * 1.4) * near, transform: `translateZ(${it.z - (1 - p) * 900}px) rotate(${it.r + Math.sin(f / 30 + i) * 1.2}deg) rotateY(${(1 - p) * 60}deg)` }}>
                <Card src={it.src} w={it.w} h={it.h} dim={dim} />
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(${v('900px 480px', '760px 620px')} at 50% 50%, rgba(3,8,18,${0.86 * ramp(f, 24, 42)}), rgba(3,8,18,0))` }} />
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', transform: `scale(${1 + Math.max(0, f - 30) * 0.0009})` }}>
        <Line f={f} at={44} size={v(40, 38)} color={C.goldL} weight={700} dx={0} style={{ letterSpacing: 14, textTransform: 'uppercase', marginRight: -14 }}>{COPY.brand}</Line>
        <Letters text="CREATIVE" f={f} at={27} size={v(350, 278)} align="center" stagger={1.2} style={{ marginTop: 14, textShadow: '0 10px 60px rgba(0,0,0,.5)' }} />
        <Letters text="SHOWREEL" f={f} at={35} size={v(350, 278)} align="center" gold stagger={1.2} style={{ marginTop: v(-34, -24) }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
