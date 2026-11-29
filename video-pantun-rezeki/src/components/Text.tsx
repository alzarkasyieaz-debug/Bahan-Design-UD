import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, F, clamp01, eo, goldTextStyle, ip } from '../theme';

const norm = (s: string) => s.toLowerCase().replace(/[^a-z]/g, '');

/** Pemasaan setiap perkataan (frame): muncul satu demi satu mengikut rentak bacaan pantun */
export const wordFrames = (line: string, startSec: number, perWord = 0.36, fps = 30) =>
  line.split(' ').map((w, i) => {
    const t = startSec + i * perWord;
    return { text: w, f: Math.round(t * fps), end: Math.round((t + perWord + 0.15) * fps) };
  });

type Mode = 'ink' | 'mask' | '3d' | 'dramatic';

export const KineticLine: React.FC<{
  line: string;
  timing: { text: string; f: number; end: number }[];
  emphasis: string[];
  mode: Mode;
  fontSize: number;
  width: number;
  color?: string;
  exitAt?: number; // frame mula larut keluar
}> = ({ line, timing, emphasis, mode, fontSize, width, color = C.brown, exitAt = 99999 }) => {
  const f = useCurrentFrame();
  const emph = new Set(emphasis.map(norm));
  const family = mode === '3d' ? F.display : mode === 'dramatic' ? F.display : F.serif;
  const exit = clamp01((f - exitAt) / 14);
  return (
    <div style={{ width, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'baseline', columnGap: fontSize * 0.28, rowGap: fontSize * 0.05,
      perspective: 900, fontFamily: family, fontSize, lineHeight: 1.18, textAlign: 'center' }}>
      {timing.map((w, i) => {
        const p = clamp01((f - w.f) / (mode === 'dramatic' ? 16 : 12));
        const e = eo(p);
        const isE = emph.has(norm(w.text));
        const speaking = f >= w.f && f <= w.end + 6;
        const glow = isE ? ip(f, [w.f, w.f + 10, w.end + 25], [0, 1, 0.55]) : 0;
        const shimmer = ((f - w.f) * 2.2) % 300;
        const exitBlur = exit * 10;
        let transform = '';
        let filter = `blur(${((1 - e) * (mode === 'ink' ? 9 : 6) + exitBlur).toFixed(2)}px)`;
        let style: React.CSSProperties = { color, fontWeight: 600 };
        if (mode === 'ink') {
          transform = `translateY(${(1 - e) * 10}px)`;
          style = isE ? { color: C.emeraldDeep, fontWeight: 700, fontStyle: 'italic' } : { color: '#2a1a10', fontWeight: 600 };
        } else if (mode === 'mask') {
          transform = `translateY(${(1 - e) * 40}px)`;
          style = isE ? { color: C.emeraldDeep, fontWeight: 700, fontStyle: 'italic' } : { color: '#2a1a10', fontWeight: 600 };
        } else if (mode === '3d') {
          transform = `rotateX(${(1 - e) * -85}deg) translateZ(${(1 - e) * -200}px) translateY(${(1 - e) * 30}px)`;
          style = isE
            ? { ...goldTextStyle(shimmer), fontWeight: 700, fontStyle: 'italic' }
            : { color: C.ivory, fontWeight: 400 };
          if (isE) filter += ` drop-shadow(0 2px 0 #6b4c12) drop-shadow(0 2px 0 #4a3209) drop-shadow(0 3px 0 #2a1a08) drop-shadow(0 0 ${10 + glow * 18}px rgba(243,222,154,${0.35 + glow * 0.5}))`;
          else filter += ' drop-shadow(0 3px 8px rgba(0,0,0,0.7))';
        } else {
          const sc = 1 + (1 - e) * 0.35;
          transform = `scale(${sc}) translateY(${(1 - e) * 20}px)`;
          style = { ...goldTextStyle(shimmer), fontWeight: 700, letterSpacing: (1 - e) * 12 };
          filter += ` drop-shadow(0 0 2px rgba(30,15,0,0.95)) drop-shadow(0 2px 0 #6b4c12) drop-shadow(0 3px 0 #3b2709) drop-shadow(0 0 ${14 + glow * 24}px rgba(243,222,154,${0.45 + glow * 0.45}))`;
        }
        return (
          <span key={i} style={{ display: 'inline-block', position: 'relative', opacity: e * (1 - exit), transform, filter, transformOrigin: '50% 100%',
            textShadow: mode === 'ink' || mode === 'mask' ? (speaking ? '0 0 1px rgba(0,0,0,0.25)' : undefined) : undefined, ...style }}>
            {w.text}
            {isE && (mode === 'ink' || mode === 'mask') && (
              <span style={{ position: 'absolute', left: '8%', right: '8%', bottom: -4, height: 3, borderRadius: 2,
                background: `linear-gradient(90deg, transparent, ${C.gold}, transparent)`, transform: `scaleX(${ip(f, [w.f + 4, w.f + 18], [0, 1])})`, opacity: 1 - exit }} />
            )}
          </span>
        );
      })}
      <span style={{ display: 'none' }}>{line}</span>
    </div>
  );
};

/** Label kecil berhuruf Cinzel, cth. "PEMBAYANG · BARIS 1" */
export const Label: React.FC<{ text: string; progress: number; color?: string; size?: number }> = ({ text, progress, color = C.gold, size = 26 }) => (
  <div style={{ fontFamily: F.caps, fontWeight: 700, fontSize: size, letterSpacing: 10 * (0.6 + 0.4 * progress), color, opacity: progress,
    textAlign: 'center', filter: 'drop-shadow(0 0 8px rgba(243,222,154,0.5))', transform: `translateY(${(1 - progress) * 14}px)` }}>
    {text}
  </div>
);

/** Tompok dakwat yang merebak (ink spread) — tepi organik melalui feTurbulence */
export const InkBlot: React.FC<{ progress: number; size: number; seed: number; color?: string; opacity?: number }> = ({
  progress, size, seed, color = '#1c120b', opacity = 1,
}) => {
  const id = `ink-${seed}`;
  const r = size * 0.5 * eo(clamp01(progress));
  return (
    <svg width={size} height={size} style={{ overflow: 'visible', opacity }}>
      <defs>
        <filter id={id} x="-30%" y="-30%" width="160%" height="160%">
          <feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves={4} seed={seed} />
          <feDisplacementMap in="SourceGraphic" scale={size * 0.22} xChannelSelector="R" yChannelSelector="G" />
          <feGaussianBlur stdDeviation={1.2} />
        </filter>
      </defs>
      <g filter={`url(#${id})`}>
        <ellipse cx={size / 2} cy={size / 2} rx={r * 1.25} ry={r * 0.62} fill={color} />
        <circle cx={size * 0.5 + r * 0.9} cy={size * 0.5 - r * 0.35} r={r * 0.12} fill={color} />
        <circle cx={size * 0.5 - r * 1.1} cy={size * 0.5 + r * 0.3} r={r * 0.09} fill={color} />
      </g>
    </svg>
  );
};
