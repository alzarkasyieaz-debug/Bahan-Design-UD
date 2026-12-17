import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, F, rand } from '../theme';
import { clamp, useSpring } from './core';

/**
 * Dokumen gaya Hansard (Penyata Rasmi). Kandungan teks dipaparkan sebagai baris kabur —
 * TIADA petikan ucapan direka. Hanya tarikh dan topik rujukan dipaparkan.
 */
export const HansardDocument: React.FC<{ date: string; topic: string; at?: number; width?: number; rotate?: number; highlightRow?: number }> = ({
  date, topic, at = 0, width = 460, rotate = 0, highlightRow = 5,
}) => {
  const frame = useCurrentFrame();
  const s = useSpring(at, 15);
  const hl = interpolate(frame, [at + 20, at + 40], [0, 1], clamp);
  return (
    <div
      style={{
        width, background: '#F4F1E8', borderRadius: 6, padding: '26px 30px', boxSizing: 'border-box', color: C.charcoal,
        boxShadow: '0 30px 70px rgba(0,0,0,0.55)', opacity: s,
        transform: `perspective(1400px) rotateX(${(1 - s) * 40}deg) rotate(${rotate}deg) translateY(${(1 - s) * 80}px)`,
      }}
    >
      <div style={{ textAlign: 'center', fontFamily: F.title, fontWeight: 700, fontSize: 17, letterSpacing: 2 }}>PENYATA RASMI PARLIMEN</div>
      <div style={{ textAlign: 'center', fontFamily: F.head, fontWeight: 700, fontSize: 15, letterSpacing: 3, color: C.emerald, marginTop: 4 }}>DEWAN RAKYAT</div>
      <div style={{ textAlign: 'center', fontFamily: F.body, fontSize: 15, marginTop: 6, color: '#555' }}>{date}</div>
      <div style={{ height: 1, background: '#CFC6AE', margin: '14px 0' }} />
      {Array.from({ length: 9 }, (_, i) => (
        <div key={i} style={{ position: 'relative', height: 11, margin: '9px 0', width: `${70 + rand(i + width) * 30}%`, background: '#D9D2BF', borderRadius: 2 }}>
          {i === highlightRow && (
            <div style={{ position: 'absolute', inset: -4, width: `${100 * hl}%`, background: 'rgba(212,175,55,0.55)', borderRadius: 2 }} />
          )}
        </div>
      ))}
      <div style={{ marginTop: 14, padding: '8px 12px', borderLeft: `4px solid ${C.gold}`, background: 'rgba(4,120,87,0.08)', fontFamily: F.head, fontWeight: 700, fontSize: 17, color: C.forest }}>
        Topik: {topic}
      </div>
    </div>
  );
};
