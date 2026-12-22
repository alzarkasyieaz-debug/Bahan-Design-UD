import React from 'react';
import { interpolate, random, useCurrentFrame, useVideoConfig, Easing } from 'remotion';

export const GOLD = '#D4AF37';
export const GOLD_LIGHT = '#F3DFA2';
export const EMERALD = '#0B3D2E';
export const EMERALD_DEEP = '#03130D';

export const goldText: React.CSSProperties = {
  background: `linear-gradient(180deg, ${GOLD_LIGHT} 0%, ${GOLD} 55%, #9C7A1F 100%)`,
  WebkitBackgroundClip: 'text',
  backgroundClip: 'text',
  color: 'transparent',
  filter: 'drop-shadow(0 4px 14px rgba(0,0,0,0.55))',
};

/** Pudar masuk/keluar mengikut saat */
export const useFade = (start: number, end: number, fin = 0.5, fout = 0.5) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return interpolate(t, [start, start + fin, end - fout, end], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
};

export const useT = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return frame / fps;
};

export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);

/** Corak bintang 8 bucu Islamik, bergerak perlahan */
export const GeometricField: React.FC<{ opacity?: number; drift?: number; size?: number }> = ({ opacity = 0.07, drift = 0, size = 150 }) => {
  const cols = Math.ceil(1080 / size) + 2;
  const rows = Math.ceil(1920 / size) + 2;
  const h = size * 0.34;
  return (
    <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0 }}>
      <g opacity={opacity} stroke={GOLD} strokeWidth={1.6} fill="none" transform={`translate(${-size + (drift % size)} ${-size + ((drift * 0.6) % size)})`}>
        {new Array(rows).fill(0).map((_, r) =>
          new Array(cols).fill(0).map((__, c) => (
            <g key={`${r}-${c}`} transform={`translate(${c * size} ${r * size})`}>
              <rect x={-h} y={-h} width={h * 2} height={h * 2} />
              <rect x={-h} y={-h} width={h * 2} height={h * 2} transform="rotate(45)" />
              <circle r={h * 0.42} />
              <line x1={h} y1={0} x2={size - h} y2={0} />
              <line x1={0} y1={h} x2={0} y2={size - h} />
            </g>
          )),
        )}
      </g>
    </svg>
  );
};

/** Partikel emas terapung */
export const GoldParticles: React.FC<{ count?: number; intensity?: number }> = ({ count = 46, intensity = 1 }) => {
  const t = useT();
  return (
    <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
      {new Array(count).fill(0).map((_, i) => {
        const x0 = random(`x${i}`) * 1080;
        const speed = 18 + random(`s${i}`) * 40;
        const y = 1920 - ((random(`y${i}`) * 1920 + t * speed) % 2000);
        const x = x0 + Math.sin(t * 0.6 + i) * 18;
        const r = 1.2 + random(`r${i}`) * 3.2;
        const tw = 0.35 + 0.65 * Math.abs(Math.sin(t * (0.8 + random(`w${i}`)) + i));
        return <circle key={i} cx={x} cy={y} r={r} fill={GOLD_LIGHT} opacity={0.55 * tw * intensity} />;
      })}
    </svg>
  );
};

/** Latar studio: gradien zamrud, cahaya hangat, corak, vignette */
export const StudioBackground: React.FC<{ warmth?: number }> = ({ warmth = 0.5 }) => {
  const t = useT();
  return (
    <>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(120% 80% at 50% 30%, #145a43 0%, ${EMERALD} 38%, ${EMERALD_DEEP} 100%)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(60% 40% at ${50 + Math.sin(t * 0.15) * 8}% 18%, rgba(243,190,90,${0.18 + warmth * 0.12}) 0%, rgba(0,0,0,0) 70%)`,
        }}
      />
      <GeometricField drift={t * 6} />
      {/* Sinaran cahaya */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `repeating-linear-gradient(${100 + Math.sin(t * 0.1) * 4}deg, rgba(255,220,150,0.035) 0px, rgba(255,220,150,0.035) 40px, rgba(0,0,0,0) 40px, rgba(0,0,0,0) 120px)`,
          mixBlendMode: 'screen',
        }}
      />
      <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(90% 70% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.65) 100%)' }} />
    </>
  );
};

/** Garis hiasan emas dengan permata di tengah */
export const Ornament: React.FC<{ width?: number; opacity?: number }> = ({ width = 360, opacity = 1 }) => (
  <svg width={width} height={24} style={{ opacity, display: 'block', margin: '0 auto' }}>
    <defs>
      <linearGradient id="og" x1="0" x2="1">
        <stop offset="0" stopColor={GOLD} stopOpacity="0" />
        <stop offset="0.5" stopColor={GOLD_LIGHT} />
        <stop offset="1" stopColor={GOLD} stopOpacity="0" />
      </linearGradient>
    </defs>
    <line x1={0} y1={12} x2={width} y2={12} stroke="url(#og)" strokeWidth={2} />
    <g transform={`translate(${width / 2} 12)`}>
      <rect x={-7} y={-7} width={14} height={14} fill={EMERALD_DEEP} stroke={GOLD_LIGHT} strokeWidth={2} transform="rotate(45)" />
      <circle r={2.5} fill={GOLD_LIGHT} />
    </g>
  </svg>
);

/** Medalion bintang 8 bucu besar (kad penutup) */
export const Medallion: React.FC<{ size: number; rotate?: number; opacity?: number }> = ({ size, rotate = 0, opacity = 1 }) => {
  const h = size * 0.36;
  return (
    <svg width={size} height={size} viewBox={`${-size / 2} ${-size / 2} ${size} ${size}`} style={{ opacity }}>
      <g transform={`rotate(${rotate})`} fill="none" stroke={GOLD} strokeWidth={2.4}>
        <rect x={-h} y={-h} width={h * 2} height={h * 2} />
        <rect x={-h} y={-h} width={h * 2} height={h * 2} transform="rotate(45)" />
        <circle r={h * 1.12} strokeOpacity={0.6} />
        <circle r={h * 0.62} strokeOpacity={0.8} />
        {new Array(16).fill(0).map((_, i) => (
          <line key={i} x1={0} y1={h * 0.62} x2={0} y2={h * 1.12} strokeOpacity={0.45} transform={`rotate(${i * 22.5})`} />
        ))}
      </g>
    </svg>
  );
};
