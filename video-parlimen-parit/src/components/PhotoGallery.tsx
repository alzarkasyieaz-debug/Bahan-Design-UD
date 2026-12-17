import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, F, rand } from '../theme';
import { MediaSlot, clamp } from './core';

/**
 * Galeri foto terapung dengan parallax kedalaman. Setiap slot memaparkan foto dokumentasi
 * sebenar (public/img/foto/program-XX.*) atau placeholder berlabel jelas.
 */
export const PhotoGallery: React.FC<{ items: { caption: string; src: string | null; file: string }[]; at?: number; dur: number }> = ({ items, at = 0, dur }) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [0, dur], [0, 1], clamp);
  return (
    <div style={{ position: 'absolute', inset: 0, perspective: 1800, overflow: 'hidden' }}>
      {items.map((it, i) => {
        const row = i % 3;
        const col = Math.floor(i / 3);
        const depth = rand(i * 3.1) * 260 - 130; // lapisan kedalaman
        const speed = 1 + depth / 400;
        const x = 140 + col * 470 + (row % 2) * 110 - t * 700 * speed;
        const y = 250 + row * 250 + Math.sin(frame / 40 + i) * 10;
        const appear = interpolate(frame, [at + i * 5, at + i * 5 + 20], [0, 1], clamp);
        const w = 340, h = 200;
        return (
          <div
            key={i}
            style={{
              position: 'absolute', left: x, top: y, width: w, opacity: appear * (0.6 + 0.4 * ((depth + 130) / 260)),
              transform: `translateZ(${depth}px) rotateY(${-6 + rand(i) * 12}deg) rotateZ(${-2 + rand(i * 7) * 4}deg) scale(${0.9 + 0.1 * appear})`,
            }}
          >
            <MediaSlot src={it.src} label={it.caption} file={it.file} style={{ width: w, height: h, border: `1px solid ${C.glassBorder}` }} />
            <div style={{ marginTop: 8, fontFamily: F.head, fontWeight: 700, fontSize: 18, color: C.ivory, textShadow: '0 2px 10px #000' }}>{it.caption}</div>
          </div>
        );
      })}
    </div>
  );
};
