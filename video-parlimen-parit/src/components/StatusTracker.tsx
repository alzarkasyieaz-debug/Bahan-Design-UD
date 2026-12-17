import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, F } from '../theme';
import { clamp, ease } from './core';

/**
 * Penjejak status: Isu dibangkitkan → Jawapan kementerian → Tindakan susulan → Kelulusan → Pelaksanaan.
 * Peringkat yang belum ada dokumen pengesahan dipaparkan sebagai "belum disahkan" (garis putus).
 */
export const StatusTracker: React.FC<{ stages: string[]; reached: number; at?: number; width?: number; compact?: boolean }> = ({ stages, reached, at = 0, width = 1400, compact }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [at, at + 30 + reached * 10], [0, 1], { ...clamp, easing: ease });
  const gap = width / (stages.length - 1);
  const fillW = gap * reached * p;
  const dot = compact ? 16 : 26;
  return (
    <div style={{ position: 'relative', width, height: compact ? 70 : 120 }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: dot / 2 - 1, borderTop: '2px dashed rgba(248,250,252,0.25)' }} />
      <div style={{ position: 'absolute', left: 0, top: dot / 2 - 2, height: 4, width: fillW, background: `linear-gradient(90deg, ${C.emeraldBright}, ${C.gold})`, boxShadow: `0 0 14px ${C.gold}` }} />
      {stages.map((s, i) => {
        const done = i <= reached && p >= (i / Math.max(1, reached)) - 0.01;
        return (
          <div key={s} style={{ position: 'absolute', left: i * gap, top: 0, transform: 'translateX(-50%)', width: compact ? 150 : 240, textAlign: 'center' }}>
            <div
              style={{
                margin: '0 auto', width: dot, height: dot, borderRadius: dot, boxSizing: 'border-box',
                background: done ? C.gold : 'transparent', border: `2px ${done ? 'solid' : 'dashed'} ${done ? C.gold : 'rgba(248,250,252,0.4)'}`,
                boxShadow: done ? `0 0 16px ${C.gold}` : 'none',
              }}
            />
            {!compact && (
              <>
                <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 21, color: done ? C.ivory : 'rgba(248,250,252,0.45)', marginTop: 14 }}>{s}</div>
                <div style={{ fontFamily: F.body, fontSize: 15, color: done ? C.emeraldBright : 'rgba(248,250,252,0.35)', marginTop: 4 }}>{done ? 'Ada rekod' : 'Belum disahkan'}</div>
              </>
            )}
          </div>
        );
      })}
    </div>
  );
};
