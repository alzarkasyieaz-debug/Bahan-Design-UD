import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Backdrop, Card } from '../components/core';
import { C, GOLD, inOut, mix, outExpo, ramp } from '../components/theme';
import { BEAT, COPY, H, PHOTOS, W, WORKS } from '../data/reel';

const IMG = [PHOTOS.mic, WORKS.scroll.src, 'img/video-tenang.jpg', WORKS.cikgu.src, PHOTOS.walid];

/** 9–13 s: karusel 3D, satu bidang setiap hentakan, kemudian lima serentak */
export const Scene3: React.FC<{ f: number; lead: number }> = ({ f }) => {
  let turn = 0;
  for (let i = 1; i < 5; i++) turn += ramp(f, i * BEAT - 5, i * BEAT + 6, inOut);
  const all = ramp(f, 5 * BEAT - 4, 5 * BEAT + 14, outExpo);
  const active = Math.min(4, Math.round(turn));
  const spread = 372;
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={[50, 45]} seed="s3" />
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
        {COPY.categories.map((c, i) => {
          const on = 1 - Math.min(1, Math.abs(turn - i) * 1.6);
          return <div key={c} style={{ position: 'absolute', fontFamily: 'Bebas Neue', fontSize: 620, whiteSpace: 'nowrap', lineHeight: 1, color: 'transparent', WebkitTextStroke: `3px rgba(227,176,75,${0.55 * Math.max(0, on) * (1 - all)})`, transform: `translateX(${(i - turn) * 900}px)` }}>{c.toUpperCase()}</div>;
        })}
      </AbsoluteFill>
      <AbsoluteFill style={{ perspective: 1500 }}>
        <div style={{ position: 'absolute', left: W / 2, top: H / 2 - 20, transformStyle: 'preserve-3d' }}>
          {COPY.categories.map((c, i) => {
            let o = i - turn; // jarak dari kad hadapan, berpusing dalam gelung
            if (o > 2.5) o -= 5;
            if (o < -2.5) o += 5;
            const n = Math.min(1, Math.abs(o));
            const x = mix(all, Math.sign(o) * (n * 590 + Math.max(0, Math.abs(o) - 1) * 330), (i - 2) * spread);
            const z = mix(all, 120 - n * 330 - Math.max(0, Math.abs(o) - 1) * 260, -40);
            const ry = mix(all, -Math.sign(o) * n * 46, (i - 2) * -7);
            const front = 1 - n;
            const w = 560;
            const h = 840;
            const hop = Math.sin(Math.PI * ramp(f, 5 * BEAT + i * 3, 5 * BEAT + i * 3 + 16, (n) => n)) * -30;
            return (
              <div key={c} style={{ position: 'absolute', left: -w / 2, top: -h / 2, width: w, height: h, transform: `translate3d(${x}px, ${hop}px, ${z}px) rotateY(${ry}deg) scale(${mix(all, 1, 0.64)})`, zIndex: Math.round(z + 2000), opacity: mix(all, Math.min(1, Math.max(0, (2.5 - Math.abs(o)) * 2)), 1) }}>
                <Card src={IMG[i]} w={w} h={h} r={22} dim={mix(all, 0.62 * (1 - front), 0)} style={{ background: i === 4 ? `radial-gradient(circle at 50% 45%, ${C.navy2}, ${C.navy0})` : undefined }} pos={i === 0 ? '40% 50%' : i === 4 ? '78% 50%' : 'center'} />
                <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 230, borderRadius: '0 0 22px 22px', background: 'linear-gradient(0deg, rgba(3,8,18,.96) 25%, rgba(3,8,18,0))' }} />
                <div style={{ position: 'absolute', left: 0, right: 0, bottom: 22, textAlign: 'center', fontFamily: 'Bebas Neue', fontSize: c.length > 9 ? 126 : 140, lineHeight: 1, backgroundImage: GOLD, WebkitBackgroundClip: 'text', color: 'transparent', opacity: Math.max(all, i === active ? 1 : 0.35) }}>{c.toUpperCase()}</div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
