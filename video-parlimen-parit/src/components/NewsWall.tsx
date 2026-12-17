import React from 'react';
import { Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { C, F } from '../theme';
import { clamp, useSpring } from './core';
import { Icon } from './Icons';

/**
 * Dinding berita digital sinematik. Setiap jubin ialah:
 *  - keratan media SEBENAR jika dibekalkan (public/img/media/keratan-XX.*), atau
 *  - kad topik Hansard (bukan keratan akhbar) — tiada tajuk berita atau keratan direka.
 */
export const NewsWall: React.FC<{ items: { topic: string; icon: string }[]; clippings: (string | null)[]; at?: number; dur: number }> = ({ items, clippings, at = 0, dur }) => {
  const frame = useCurrentFrame();
  const pan = interpolate(frame, [0, dur], [80, -160], clamp);
  const rot = interpolate(frame, [0, dur], [-14, -6], clamp);
  return (
    <div style={{ position: 'absolute', inset: 0, perspective: 1600 }}>
      <div
        style={{
          position: 'absolute', left: 140, top: 270, width: 1800, display: 'grid', gridTemplateColumns: 'repeat(5, 320px)', gap: 26,
          transform: `rotateY(${rot}deg) translateX(${pan}px)`, transformOrigin: '0% 50%',
        }}
      >
        {items.map((it, i) => (
          <Tile key={it.topic} i={i} at={at + i * 6} topic={it.topic} icon={it.icon} clip={clippings[i] ?? null} />
        ))}
      </div>
    </div>
  );
};

const Tile: React.FC<{ i: number; at: number; topic: string; icon: string; clip: string | null }> = ({ i, at, topic, icon, clip }) => {
  const s = useSpring(at, 15);
  const frame = useCurrentFrame();
  const scan = ((frame + i * 13) % 90) / 90;
  return (
    <div
      style={{
        height: 250, borderRadius: 14, overflow: 'hidden', position: 'relative', opacity: s,
        transform: `translateY(${(1 - s) * 60}px) rotateX(${(1 - s) * 30}deg)`,
        background: 'linear-gradient(160deg, rgba(16,24,32,0.95), rgba(5,46,36,0.9))', border: `1px solid ${C.glassBorder}`,
        boxShadow: '0 20px 40px rgba(0,0,0,0.5)',
      }}
    >
      {clip ? (
        <Img src={staticFile(clip)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      ) : (
        <div style={{ padding: 22, height: '100%', boxSizing: 'border-box', display: 'flex', flexDirection: 'column' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontFamily: F.head, fontWeight: 700, fontSize: 13, letterSpacing: 2.5, color: C.gold }}>HANSARD · TOPIK</span>
            <span style={{ fontFamily: F.body, fontSize: 13, color: 'rgba(248,250,252,0.5)' }}>#{String(i + 1).padStart(2, '0')}</span>
          </div>
          <Icon name={icon} size={54} style={{ marginTop: 22 }} />
          <div style={{ fontFamily: F.head, fontWeight: 800, fontSize: 27, color: C.ivory, marginTop: 'auto', lineHeight: 1.15 }}>{topic}</div>
          <div style={{ marginTop: 10, height: 3, width: '40%', background: C.gold }} />
        </div>
      )}
      <div style={{ position: 'absolute', left: 0, right: 0, top: `${scan * 100}%`, height: 40, background: 'linear-gradient(180deg, transparent, rgba(212,175,55,0.12), transparent)' }} />
    </div>
  );
};
