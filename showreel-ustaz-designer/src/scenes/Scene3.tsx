import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Backdrop, Card } from '../components/core';
import { C, GOLD, inOut, mix, outExpo, ramp } from '../components/theme';
import { useLayout } from '../components/layout';
import { BEAT, COPY, PHOTOS, WORKS } from '../data/reel';

const IMG = [PHOTOS.mic, WORKS.scroll.src, 'img/video-tenang.jpg', WORKS.cikgu.src, PHOTOS.walid];

/** 9–13 s: karusel 3D, satu bidang setiap hentakan, kemudian lima serentak */
export const Scene3: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const { W, H, P, v } = useLayout();
  let turn = 0;
  for (let i = 1; i < 5; i++) turn += ramp(f, i * BEAT - 5, i * BEAT + 6, inOut);
  const all = ramp(f, 5 * BEAT - 4, 5 * BEAT + 14, outExpo);
  const active = Math.min(4, Math.round(turn));
  const spread = 372;
  const grid = [[-348, -290], [-176, 290], [0, -290], [176, 290], [348, -290]]; // potret: tiga di atas, dua di bawah
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={[50, 45]} seed="s3" />
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
        {COPY.categories.map((c, i) => {
          const on = 1 - Math.min(1, Math.abs(turn - i) * 1.6);
          return <div key={c} style={{ position: 'absolute', fontFamily: 'Bebas Neue', fontSize: v(620, 760), whiteSpace: 'nowrap', lineHeight: 1, color: 'transparent', WebkitTextStroke: `3px rgba(227,176,75,${0.55 * Math.max(0, on) * (1 - all)})`, transform: `translateX(${(i - turn) * v(900, 1100)}px)` }}>{c.toUpperCase()}</div>;
        })}
      </AbsoluteFill>
      <AbsoluteFill style={{ perspective: 1500 }}>
        <div style={{ position: 'absolute', left: W / 2, top: H / 2 - v(20, 40), transformStyle: 'preserve-3d' }}>
          {COPY.categories.map((c, i) => {
            let o = i - turn; // jarak dari kad hadapan, berpusing dalam gelung
            if (o > 2.5) o -= 5;
            if (o < -2.5) o += 5;
            const n = Math.min(1, Math.abs(o));
            const x = mix(all, Math.sign(o) * (n * v(590, 640) + Math.max(0, Math.abs(o) - 1) * 330), P ? grid[Math.max(0, Math.min(4, Math.round(o) + 2))][0] : o * spread);
            const z = mix(all, 120 - n * 330 - Math.max(0, Math.abs(o) - 1) * 260, -40);
            const ry = mix(all, -Math.sign(o) * n * 46, o * v(-7, -4));
            const front = 1 - n;
            const w = v(560, 740);
            const h = v(840, 1110);
            const y = P ? grid[Math.max(0, Math.min(4, Math.round(o) + 2))][1] * all : 0;
            const hop = Math.sin(Math.PI * ramp(f, 5 * BEAT + (o + 2) * 3, 5 * BEAT + (o + 2) * 3 + 16, (n) => n)) * -30;
            return (
              <div key={c} style={{ position: 'absolute', left: -w / 2, top: -h / 2, width: w, height: h, transform: `translate3d(${x}px, ${hop + y}px, ${z}px) rotateY(${ry}deg) scale(${mix(all, 1, v(0.64, 0.455))})`, zIndex: Math.round(z + 2000), opacity: mix(all, Math.min(1, Math.max(0, (2.5 - Math.abs(o)) * 2)), 1) }}>
                <Card src={IMG[i]} w={w} h={h} r={22} dim={mix(all, 0.62 * (1 - front), 0)} style={{ background: i === 4 ? `radial-gradient(circle at 50% 45%, ${C.navy2}, ${C.navy0})` : undefined }} pos={i === 0 ? '40% 50%' : i === 4 ? '78% 50%' : 'center'} />
                <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 230, borderRadius: '0 0 22px 22px', background: 'linear-gradient(0deg, rgba(3,8,18,.96) 25%, rgba(3,8,18,0))' }} />
                <div style={{ position: 'absolute', left: 0, right: 0, bottom: 22, textAlign: 'center', fontFamily: 'Bebas Neue', fontSize: (c.length > 9 ? 126 : 140) * v(1, 1.3), lineHeight: 1, backgroundImage: GOLD, WebkitBackgroundClip: 'text', color: 'transparent', opacity: Math.max(all, i === active ? 1 : 0.35) }}>{c.toUpperCase()}</div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
