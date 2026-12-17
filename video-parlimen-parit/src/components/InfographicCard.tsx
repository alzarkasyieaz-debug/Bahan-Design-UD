import React from 'react';
import { C, F } from '../theme';
import { Glass, useSpring } from './core';
import { Icon } from './Icons';

/** Kad infografik dinamik: ikon + tajuk (+ teks kecil) dengan animasi masuk 3D. */
export const InfographicCard: React.FC<{
  icon: string; title: string; text?: string; at: number; width?: number; accent?: string; compact?: boolean; index?: number;
}> = ({ icon, title, text, at, width = 400, accent = C.gold, compact, index = 0 }) => {
  const s = useSpring(at, 16);
  return (
    <div style={{ perspective: 1200, width }}>
      <Glass
        style={{
          width, padding: compact ? '16px 20px' : '24px 26px', display: 'flex', alignItems: 'center', gap: 18, boxSizing: 'border-box',
          opacity: s, transform: `rotateY(${(1 - s) * (index % 2 ? -50 : 50)}deg) translateZ(${(1 - s) * -200}px)`, transformOrigin: index % 2 ? 'right center' : 'left center',
        }}
      >
        <div
          style={{
            flex: 'none', width: compact ? 58 : 72, height: compact ? 58 : 72, borderRadius: 16, display: 'flex', alignItems: 'center', justifyContent: 'center',
            background: 'rgba(4,120,87,0.35)', border: `1px solid ${accent}66`, boxShadow: `0 0 18px ${accent}33`,
          }}
        >
          <Icon name={icon} size={compact ? 34 : 42} color={accent} />
        </div>
        <div>
          <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: compact ? 23 : 27, color: C.ivory, lineHeight: 1.2 }}>{title}</div>
          {text && <div style={{ fontFamily: F.body, fontSize: 19, color: 'rgba(248,250,252,0.72)', marginTop: 6, lineHeight: 1.35 }}>{text}</div>}
        </div>
      </Glass>
    </div>
  );
};
