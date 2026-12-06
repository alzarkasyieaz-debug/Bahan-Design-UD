import React from 'react';
import { AbsoluteFill, OffthreadVideo, Img, staticFile } from 'remotion';
import { C } from './core';

/** Bingkai telefon pintar (generik) — kandungan 9:16 di dalam */
export const Phone: React.FC<{ width?: number; children: React.ReactNode; style?: React.CSSProperties; glow?: number }> = ({
  width = 520,
  children,
  style,
  glow = 0.35,
}) => {
  const h = width * (19.5 / 9);
  const bez = width * 0.035;
  return (
    <div
      style={{
        width,
        height: h,
        borderRadius: width * 0.13,
        padding: bez,
        background: 'linear-gradient(145deg, #3a3a3a 0%, #0d0d0d 40%, #2a2a2a 100%)',
        boxShadow: `0 0 0 2px rgba(217,178,95,0.55), 0 40px 120px rgba(0,0,0,0.65), 0 0 90px rgba(217,178,95,${glow})`,
        position: 'relative',
        ...style,
      }}
    >
      <div style={{ width: '100%', height: '100%', borderRadius: width * 0.1, overflow: 'hidden', position: 'relative', background: '#000' }}>
        {children}
        {/* pantulan kaca */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: 'linear-gradient(125deg, rgba(255,255,255,0.14) 0%, rgba(255,255,255,0) 35%)',
            pointerEvents: 'none',
          }}
        />
        {/* pulau kamera */}
        <div
          style={{
            position: 'absolute',
            top: width * 0.03,
            left: '50%',
            width: width * 0.28,
            height: width * 0.075,
            marginLeft: -width * 0.14,
            borderRadius: 999,
            background: '#000',
          }}
        />
      </div>
    </div>
  );
};

/** Skrin melintang terapung (contoh video 16:9) */
export const Screen: React.FC<{ width?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ width = 980, children, style }) => (
  <div
    style={{
      width,
      height: (width * 9) / 16,
      borderRadius: 22,
      overflow: 'hidden',
      position: 'relative',
      boxShadow: '0 0 0 2px rgba(217,178,95,0.7), 0 40px 120px rgba(0,0,0,0.7), 0 0 80px rgba(217,178,95,0.3)',
      background: '#000',
      ...style,
    }}
  >
    {children}
    <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(120deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0) 30%)' }} />
  </div>
);

/** Video klip tanpa audio (showcase hanya visual) */
export const Clip: React.FC<{ src: string; style?: React.CSSProperties; startFrom?: number; playbackRate?: number }> = ({ src, style, startFrom = 0, playbackRate = 1 }) => (
  <OffthreadVideo
    src={staticFile(`clips/${src}`)}
    muted
    startFrom={startFrom}
    playbackRate={playbackRate}
    style={{ width: '100%', height: '100%', objectFit: 'cover', ...style }}
  />
);

/** Latar kabur daripada klip yang sama (isi ruang 9:16 tanpa black bars) */
export const BlurFill: React.FC<{ src: string; dim?: number }> = ({ src, dim = 0.55 }) => (
  <AbsoluteFill>
    <Clip src={src} style={{ filter: 'blur(40px) saturate(1.2)', transform: 'scale(1.25)' }} />
    <AbsoluteFill style={{ background: `rgba(2,12,9,${dim})` }} />
  </AbsoluteFill>
);

export const Logo: React.FC<{ width?: number; style?: React.CSSProperties }> = ({ width = 640, style }) => (
  <Img src={staticFile('img/ud-logo.png')} style={{ width, ...style }} />
);

export const GoldLine: React.FC<{ width: number; progress?: number; style?: React.CSSProperties }> = ({ width, progress = 1, style }) => (
  <div
    style={{
      width: width * progress,
      height: 3,
      borderRadius: 3,
      background: `linear-gradient(90deg, rgba(217,178,95,0) 0%, ${C.goldLight} 50%, rgba(217,178,95,0) 100%)`,
      boxShadow: `0 0 18px ${C.gold}`,
      ...style,
    }}
  />
);
