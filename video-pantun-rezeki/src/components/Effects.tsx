import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { C, range, rnd } from '../theme';

/** Partikel cahaya keemasan terapung */
export const GoldParticles: React.FC<{ count?: number; seed?: string; opacity?: number; rise?: number; size?: number; color?: string }> = ({
  count = 60, seed = 'gp', opacity = 1, rise = 1, size = 1, color = '#ffe9a8',
}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity, pointerEvents: 'none' }}>
      <svg width={1080} height={1920}>
        <defs>
          <radialGradient id={`pg-${seed}`}>
            <stop offset="0" stopColor="#fffbe8" />
            <stop offset="0.35" stopColor={color} stopOpacity={0.9} />
            <stop offset="1" stopColor={color} stopOpacity={0} />
          </radialGradient>
        </defs>
        {range(count).map((i) => {
          const r = (2 + rnd(`${seed}r${i}`) * 7) * size;
          const sp = (0.4 + rnd(`${seed}s${i}`) * 1.2) * rise;
          const x = rnd(`${seed}x${i}`) * 1080 + Math.sin(f / (40 + i) + i) * 30;
          const y = ((rnd(`${seed}y${i}`) * 2100 - f * sp) % 2100 + 2100) % 2100 - 90;
          const tw = 0.45 + 0.55 * Math.abs(Math.sin(f / (12 + (i % 9)) + i));
          return <circle key={i} cx={x} cy={y} r={r * 3} fill={`url(#pg-${seed})`} opacity={tw} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** Kabus nipis berlapis yang hanyut */
export const Mist: React.FC<{ y?: number; opacity?: number; color?: string; seed?: string }> = ({ y = 1200, opacity = 0.5, color = '#f4ecd8', seed = 'm' }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity, pointerEvents: 'none', filter: 'blur(40px)' }}>
      <svg width={1080} height={1920} style={{ overflow: 'visible' }}>
        {range(7).map((i) => {
          const w = 500 + rnd(`${seed}w${i}`) * 600;
          const x = ((rnd(`${seed}x${i}`) * 1600 + f * (0.6 + rnd(`${seed}v${i}`))) % 1900) - 500;
          const yy = y + (rnd(`${seed}y${i}`) - 0.5) * 420;
          return <ellipse key={i} cx={x} cy={yy} rx={w / 2} ry={50 + rnd(`${seed}h${i}`) * 60} fill={color} opacity={0.5 + rnd(`${seed}o${i}`) * 0.4} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** Sinar cahaya (god rays) */
export const LightRays: React.FC<{ x: number; y: number; opacity?: number; spread?: number; color?: string; count?: number; angle?: number }> = ({
  x, y, opacity = 0.5, spread = 60, color = '255,236,180', count = 9, angle = 90,
}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ mixBlendMode: 'screen', opacity, pointerEvents: 'none', filter: 'blur(14px)' }}>
      <svg width={1080} height={1920} style={{ overflow: 'visible' }}>
        <defs>
          <linearGradient id={`ray-${x}-${y}`} x1="0" x2="1">
            <stop offset="0" stopColor={`rgb(${color})`} stopOpacity={0.9} />
            <stop offset="1" stopColor={`rgb(${color})`} stopOpacity={0} />
          </linearGradient>
        </defs>
        {range(count).map((i) => {
          const a = angle - spread / 2 + (spread * (i + 0.5)) / count + Math.sin(f / 50 + i * 1.7) * 2;
          const w = 3 + rnd(`ray${i}`) * 6;
          const o = 0.35 + 0.45 * Math.abs(Math.sin(f / 40 + i));
          return (
            <path key={i} transform={`translate(${x},${y}) rotate(${a})`} d={`M0,0 L2400,${-w * 20} L2400,${w * 20} Z`} fill={`url(#ray-${x}-${y})`} opacity={o} />
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** Bunga melur (5 kelopak putih) & bunga tanjung (bintang krim, kelopak halus) */
export const Flower: React.FC<{ kind: 'melur' | 'tanjung'; size: number }> = ({ kind, size }) =>
  kind === 'melur' ? (
    <g>
      {range(5).map((i) => (
        <ellipse key={i} cx={0} cy={-size * 0.5} rx={size * 0.26} ry={size * 0.5} transform={`rotate(${i * 72})`} fill="#fffdf4" stroke="#e8dcc0" strokeWidth={0.8} />
      ))}
      <circle r={size * 0.12} fill="#f1d97a" />
    </g>
  ) : (
    <g>
      {range(8).map((i) => (
        <path key={i} d={`M0,0 L${size * 0.09},${-size * 0.55} L0,${-size * 0.72} L${-size * 0.09},${-size * 0.55} Z`} transform={`rotate(${i * 45})`} fill="#f3e6c4" />
      ))}
      <circle r={size * 0.14} fill="#c79a3a" />
    </g>
  );

export const FloatingFlowers: React.FC<{ count?: number; seed?: string; opacity?: number; fall?: boolean; yellow?: boolean }> = ({
  count = 10, seed = 'ff', opacity = 1, fall = true, yellow,
}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity, pointerEvents: 'none' }}>
      <svg width={1080} height={1920} style={{ overflow: 'visible' }}>
        {range(count).map((i) => {
          const sp = 0.8 + rnd(`${seed}s${i}`) * 1.4;
          const x = rnd(`${seed}x${i}`) * 1180 - 50 + Math.sin(f / 30 + i) * 60;
          const y0 = rnd(`${seed}y${i}`) * 2100 - 100;
          const y = fall ? ((y0 + f * sp) % 2100) - 100 : ((y0 - f * sp * 0.5) % 2100 + 2100) % 2100 - 100;
          const size = 18 + rnd(`${seed}z${i}`) * 26;
          const blur = size > 36 ? 3 : 0;
          return (
            <g key={i} transform={`translate(${x},${y}) rotate(${f * (1 + i % 3) + i * 40}) scale(1,${0.6 + 0.4 * Math.abs(Math.sin(f / 20 + i))})`}
              style={{ filter: blur ? `blur(${blur}px)` : undefined }} opacity={0.9}>
              {yellow ? <circle r={size * 0.25} fill="#ffcc33" /> : <Flower kind={i % 2 ? 'melur' : 'tanjung'} size={size} />}
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.08 }) => {
  const f = useCurrentFrame();
  const ox = (rnd(`gx${f}`) * 512) | 0;
  const oy = (rnd(`gy${f}`) * 512) | 0;
  return (
    <AbsoluteFill style={{ backgroundImage: `url(${staticFile('img/grain.png')})`, backgroundPosition: `${ox}px ${oy}px`, mixBlendMode: 'overlay', opacity, pointerEvents: 'none' }} />
  );
};

export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.75 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 45%, rgba(5,5,8,${strength}) 100%)`, pointerEvents: 'none' }} />
);

/** Kilasan cahaya (light sweep) melintasi skrin */
export const LightSweep: React.FC<{ progress: number; opacity?: number; angle?: number }> = ({ progress, opacity = 0.7, angle = 115 }) => (
  <AbsoluteFill style={{ pointerEvents: 'none', mixBlendMode: 'screen', opacity }}>
    <div style={{ position: 'absolute', inset: -400, background: `linear-gradient(${angle}deg, transparent ${progress * 140 - 30}%, rgba(255,240,190,0.55) ${progress * 140 - 20}%, rgba(255,255,240,0.9) ${progress * 140 - 17}%, rgba(255,240,190,0.55) ${progress * 140 - 14}%, transparent ${progress * 140 - 4}%)` }} />
  </AbsoluteFill>
);

/** Gred warna sinematik + kebocoran cahaya */
export const ColorGrade: React.FC<{ warm?: number }> = ({ warm = 0.5 }) => (
  <>
    <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(14,90,67,0.18), rgba(0,0,0,0) 35%, rgba(0,0,0,0) 65%, rgba(59,36,22,0.35))`, mixBlendMode: 'multiply' }} />
    <AbsoluteFill style={{ background: `radial-gradient(circle at 85% 12%, rgba(255,200,110,${0.25 * warm}), rgba(0,0,0,0) 45%)`, mixBlendMode: 'screen' }} />
  </>
);

export const Paper: React.FC<{ style?: React.CSSProperties }> = ({ style }) => (
  <Img src={staticFile('img/manuskrip.png')} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', ...style }} />
);

export { C };
