import React from 'react';
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame, useVideoConfig } from 'remotion';

/* ------------------------------------------------------------------ WARNA & FON */
export const C = {
  emerald900: '#04140f',
  emerald800: '#07261c',
  emerald700: '#0b3a2a',
  emerald600: '#0f5139',
  emerald500: '#17704f',
  gold: '#d9b25f',
  goldLight: '#f6dc96',
  goldDeep: '#a77a2c',
  cream: '#f7efdc',
  white: '#ffffff',
  black: '#020806',
};
export const GOLD_GRAD = 'linear-gradient(180deg, #fff1c2 0%, #f1cf7c 38%, #c99a43 62%, #f3d98f 100%)';
export const FONT = "'Montserrat', sans-serif";
export const FONT_AR = "'Amiri', serif";

/* ------------------------------------------------------------------ MASA */
/** Masa (saat) dalam Sequence semasa */
export const useT = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f / fps;
};
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeIn = Easing.bezier(0.7, 0, 0.84, 0);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);
export const back = Easing.bezier(0.34, 1.56, 0.64, 1);

/** interpolate berkunci (clamp) dengan easing */
export const tw = (t: number, inR: [number, number], outR: [number, number], easing = easeOut) =>
  interpolate(t, inR, outR, { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing });

/** masuk -> tahan -> keluar (0..1) */
export const life = (t: number, a: number, b: number, fin = 0.35, fout = 0.3) =>
  Math.min(tw(t, [a, a + fin], [0, 1]), tw(t, [b - fout, b], [1, 0], easeIn));

/* ------------------------------------------------------------------ LATAR */
/** Corak geometri Islamik (bintang 8 penjuru) — minimal */
export const StarPattern: React.FC<{ opacity?: number; size?: number; drift?: number; color?: string }> = ({
  opacity = 0.07,
  size = 180,
  drift = 0,
  color = C.gold,
}) => {
  const s = size;
  const h = s / 2;
  const r1 = s * 0.42;
  const r2 = s * 0.3;
  const pts = (r: number, rot: number) =>
    Array.from({ length: 4 }, (_, i) => {
      const a = rot + (i * Math.PI) / 2;
      return `${h + r * Math.cos(a)},${h + r * Math.sin(a)}`;
    }).join(' ');
  return (
    <svg width="100%" height="100%" style={{ position: 'absolute', inset: 0, opacity }}>
      <defs>
        <pattern id={`star${size}`} width={s} height={s} patternUnits="userSpaceOnUse" patternTransform={`translate(${drift},${drift * 0.6})`}>
          <polygon points={pts(r1, Math.PI / 4)} fill="none" stroke={color} strokeWidth={1.4} />
          <polygon points={pts(r1, 0)} fill="none" stroke={color} strokeWidth={1.4} />
          <circle cx={h} cy={h} r={r2 * 0.55} fill="none" stroke={color} strokeWidth={1} />
          <line x1={0} y1={0} x2={s * 0.16} y2={s * 0.16} stroke={color} strokeWidth={1} />
          <line x1={s} y1={0} x2={s * 0.84} y2={s * 0.16} stroke={color} strokeWidth={1} />
          <line x1={0} y1={s} x2={s * 0.16} y2={s * 0.84} stroke={color} strokeWidth={1} />
          <line x1={s} y1={s} x2={s * 0.84} y2={s * 0.84} stroke={color} strokeWidth={1} />
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill={`url(#star${size})`} />
    </svg>
  );
};

/** Latar zamrud premium: gradien, corak, cahaya emas, partikel */
export const EmeraldBG: React.FC<{ glowY?: number; pattern?: number; particles?: number; seed?: string; children?: React.ReactNode }> = ({
  glowY = 0.42,
  pattern = 0.06,
  particles = 34,
  seed = 'bg',
  children,
}) => {
  const t = useT();
  return (
    <AbsoluteFill style={{ background: `radial-gradient(120% 80% at 50% ${glowY * 100}%, ${C.emerald600} 0%, ${C.emerald800} 45%, ${C.emerald900} 100%)` }}>
      <StarPattern opacity={pattern} drift={t * 6} />
      <AbsoluteFill
        style={{
          background: `radial-gradient(60% 35% at 50% ${glowY * 100}%, rgba(246,220,150,0.16) 0%, rgba(246,220,150,0) 70%)`,
        }}
      />
      <Particles n={particles} seed={seed} />
      {children}
      <Vignette />
    </AbsoluteFill>
  );
};

export const Particles: React.FC<{ n?: number; seed?: string; color?: string }> = ({ n = 30, seed = 'p', color = C.goldLight }) => {
  const t = useT();
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {Array.from({ length: n }, (_, i) => {
        const x = random(`${seed}x${i}`) * 1080;
        const sp = 18 + random(`${seed}s${i}`) * 40;
        const y = (random(`${seed}y${i}`) * 2100 - t * sp) % 2100;
        const yy = y < -100 ? y + 2100 : y;
        const sz = 2 + random(`${seed}z${i}`) * 5;
        const tw2 = 0.35 + 0.65 * Math.abs(Math.sin(t * (0.6 + random(`${seed}f${i}`)) + i));
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: x + Math.sin(t * 0.7 + i) * 14,
              top: yy,
              width: sz,
              height: sz,
              borderRadius: sz,
              background: color,
              opacity: 0.55 * tw2,
              boxShadow: `0 0 ${sz * 4}px ${color}`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.75 }) => (
  <AbsoluteFill
    style={{
      pointerEvents: 'none',
      background: `radial-gradient(ellipse 85% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,${strength}) 100%)`,
    }}
  />
);

/** Butiran filem sangat halus supaya gradien tidak 'banding' */
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.05 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', opacity, mixBlendMode: 'overlay' }}>
      <svg width="100%" height="100%">
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 12} />
        </filter>
        <rect width="100%" height="100%" filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  );
};

/** Sapuan cahaya emas melintang (light sweep) */
export const LightSweep: React.FC<{ at: number; dur?: number; angle?: number; width?: number; opacity?: number }> = ({
  at,
  dur = 1.1,
  angle = 20,
  width = 260,
  opacity = 0.55,
}) => {
  const t = useT();
  const p = tw(t, [at, at + dur], [-0.4, 1.4], easeInOut);
  if (t < at || t > at + dur) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', overflow: 'hidden', mixBlendMode: 'screen' }}>
      <div
        style={{
          position: 'absolute',
          top: -400,
          left: p * 1600 - 400,
          width,
          height: 2800,
          transform: `rotate(${angle}deg)`,
          background: `linear-gradient(90deg, rgba(255,230,170,0) 0%, rgba(255,230,170,${opacity}) 50%, rgba(255,230,170,0) 100%)`,
          filter: 'blur(18px)',
        }}
      />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ TIPOGRAFI 3D */
/**
 * Teks '3D' disimulasikan dengan lapisan extrusion (bukan render 3D sebenar):
 * muka emas/putih + lapisan kedalaman gelap + bayang lembut.
 */
export const Text3D: React.FC<{
  children: React.ReactNode;
  size: number;
  gold?: boolean;
  depth?: number;
  weight?: number;
  italic?: boolean;
  letterSpacing?: number;
  color?: string;
  lineHeight?: number;
  style?: React.CSSProperties;
}> = ({ children, size, gold = false, depth = 10, weight = 900, italic = false, letterSpacing = -1, color = C.white, lineHeight = 1.02, style }) => {
  const layers: string[] = [];
  for (let i = 1; i <= depth; i++) {
    const c = gold ? `rgb(${110 - i * 4},${78 - i * 3},${26 - i})` : `rgb(${60 - i * 3},${90 - i * 4},${74 - i * 3})`;
    layers.push(`${i * 0.55}px ${i * 0.85}px 0 ${c}`);
  }
  layers.push(`${depth * 0.6}px ${depth * 1.6}px ${depth * 2.2}px rgba(0,0,0,0.55)`);
  const base: React.CSSProperties = {
    fontFamily: FONT,
    fontWeight: weight,
    fontStyle: italic ? 'italic' : 'normal',
    fontSize: size,
    lineHeight,
    letterSpacing,
    textTransform: 'uppercase',
    textAlign: 'center',
    whiteSpace: 'pre-line',
  };
  return (
    <div style={{ position: 'relative', ...style }}>
      <div style={{ ...base, color: gold ? '#7a5418' : '#14382b', textShadow: layers.join(',') }}>{children}</div>
      <div
        style={{
          ...base,
          position: 'absolute',
          inset: 0,
          ...(gold
            ? { backgroundImage: GOLD_GRAD, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' }
            : { color, textShadow: '0 1px 0 rgba(255,255,255,0.6)' }),
        }}
      >
        {children}
      </div>
    </div>
  );
};

/** Animasi masuk kinetik standard untuk blok tajuk */
export const KineticIn: React.FC<{
  at: number;
  out?: number;
  from?: 'up' | 'down' | 'zoom' | 'left' | 'right' | 'tilt';
  children: React.ReactNode;
  style?: React.CSSProperties;
  dur?: number;
}> = ({ at, out = 999, from = 'up', children, style, dur = 0.55 }) => {
  const t = useT();
  const p = tw(t, [at, at + dur], [0, 1], easeOut);
  const pb = tw(t, [at, at + dur * 1.2], [0, 1], back);
  const o = Math.min(tw(t, [at, at + dur * 0.6], [0, 1]), tw(t, [out, out + 0.3], [1, 0], easeIn));
  const exitBlur = tw(t, [out, out + 0.3], [0, 14], easeIn);
  let tr = '';
  if (from === 'up') tr = `translateY(${(1 - p) * 70}px)`;
  if (from === 'down') tr = `translateY(${(p - 1) * 70}px)`;
  if (from === 'left') tr = `translateX(${(p - 1) * 160}px)`;
  if (from === 'right') tr = `translateX(${(1 - p) * 160}px)`;
  if (from === 'zoom') tr = `scale(${0.6 + 0.4 * pb})`;
  if (from === 'tilt') tr = `perspective(900px) rotateX(${(1 - p) * 70}deg) translateY(${(1 - p) * 40}px)`;
  const blur = (1 - p) * 10 + exitBlur;
  if (o <= 0.001) return null;
  return <div style={{ opacity: o, transform: tr, filter: blur > 0.3 ? `blur(${blur}px)` : undefined, ...style }}>{children}</div>;
};

/** Cip label kecil (contoh: SHOWCASE 01) */
export const Chip: React.FC<{ children: React.ReactNode; gold?: boolean; size?: number; style?: React.CSSProperties }> = ({ children, gold = true, size = 26, style }) => (
  <div
    style={{
      display: 'inline-flex',
      alignItems: 'center',
      gap: 12,
      padding: `${size * 0.42}px ${size * 0.9}px`,
      borderRadius: 999,
      fontFamily: FONT,
      fontWeight: 800,
      fontSize: size,
      letterSpacing: size * 0.12,
      color: gold ? '#2a1d05' : C.goldLight,
      background: gold ? GOLD_GRAD : 'rgba(4,20,15,0.72)',
      border: gold ? '1px solid rgba(255,240,200,0.8)' : `1.5px solid ${C.gold}`,
      boxShadow: gold ? '0 8px 30px rgba(217,178,95,0.35)' : '0 8px 30px rgba(0,0,0,0.35)',
      ...style,
    }}
  >
    {children}
  </div>
);

/** Kad kaca gelap */
export const glass = (radius = 28): React.CSSProperties => ({
  borderRadius: radius,
  background: 'linear-gradient(160deg, rgba(23,112,79,0.38) 0%, rgba(4,20,15,0.78) 100%)',
  border: '1.5px solid rgba(217,178,95,0.45)',
  boxShadow: '0 30px 80px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.12)',
  backdropFilter: 'blur(10px)',
});
