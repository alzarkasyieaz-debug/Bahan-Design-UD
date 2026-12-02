import React from 'react';
import { AbsoluteFill, useCurrentFrame, random } from 'remotion';
import { C } from '../theme';

/** Corak khatam (bintang 8) — sama seperti slaid asal */
export const Khatam: React.FC<{ size: number; color: string; style?: React.CSSProperties; speed?: number; opacity?: number }> = ({ size, color, style, speed = 0.05, opacity = 0.16 }) => {
  const f = useCurrentFrame();
  return (
    <svg viewBox="0 0 200 200" width={size} height={size} style={{ position: 'absolute', opacity, transform: `rotate(${f * speed}deg)`, ...style }}>
      <g fill="none" stroke={color} strokeWidth={0.6}>
        <rect x={50} y={50} width={100} height={100} />
        <rect x={50} y={50} width={100} height={100} transform="rotate(45 100 100)" />
        <circle cx={100} cy={100} r={70} />
        <circle cx={100} cy={100} r={90} strokeDasharray="2 4" />
        <rect x={65} y={65} width={70} height={70} transform="rotate(22.5 100 100)" />
        <rect x={65} y={65} width={70} height={70} transform="rotate(67.5 100 100)" />
      </g>
    </svg>
  );
};

/** Latar "langit malam Makkah" + lantai grid hologram + partikel emas */
export const SpaceBackground: React.FC<{ particles?: number; grid?: boolean }> = ({ particles = 40, grid = true }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{
      background: `radial-gradient(1200px 700px at 75% 20%,#16246a 0,transparent 60%),radial-gradient(900px 600px at 10% 90%,#0b3b4a 0,transparent 60%),linear-gradient(160deg,${C.bg1},${C.bg0} 70%)`,
      overflow: 'hidden',
    }}>
      {grid && (
        <div style={{
          position: 'absolute', left: '-20%', right: '-20%', bottom: '-10%', height: '46%', opacity: 0.3,
          backgroundImage: 'linear-gradient(rgba(46,242,176,.35) 1px,transparent 1px),linear-gradient(90deg,rgba(46,242,176,.35) 1px,transparent 1px)',
          backgroundSize: '80px 80px', backgroundPosition: `0 ${(f * 0.45) % 80}px, 0 0`,
          transform: 'perspective(600px) rotateX(62deg)', transformOrigin: 'top',
          WebkitMaskImage: 'linear-gradient(to bottom,transparent,#000 40%,transparent)',
        }} />
      )}
      <Khatam size={900} color={C.gold} style={{ right: -260, top: -300 }} />
      <Khatam size={520} color={C.emer} style={{ left: -200, bottom: -200 }} speed={-0.07} />
      <Particles n={particles} />
    </AbsoluteFill>
  );
};

export const Particles: React.FC<{ n: number; color?: string }> = ({ n, color = C.gold }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {Array.from({ length: n }).map((_, i) => {
        const x = random(`px${i}`) * 1920;
        const sp = 0.3 + random(`ps${i}`) * 0.8;
        const y = 1080 - ((random(`py${i}`) * 1200 + f * sp) % 1200);
        const s = 2 + random(`pz${i}`) * 4;
        const tw = 0.35 + 0.65 * Math.abs(Math.sin(f / 25 + i));
        return <div key={i} style={{ position: 'absolute', left: x + Math.sin(f / 40 + i) * 12, top: y, width: s, height: s, borderRadius: '50%', background: color, opacity: tw * 0.7, boxShadow: `0 0 ${s * 3}px ${color}` }} />;
      })}
    </AbsoluteFill>
  );
};

/** Sapuan cahaya elegan */
export const LightSweep: React.FC<{ at: number; dur?: number }> = ({ at, dur = 40 }) => {
  const f = useCurrentFrame();
  const p = (f - at) / dur;
  if (p < 0 || p > 1) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', mixBlendMode: 'screen' }}>
      <div style={{ position: 'absolute', top: -200, bottom: -200, width: 380, left: -400 + p * 2800, transform: 'rotate(18deg)', background: 'linear-gradient(90deg,transparent,rgba(255,236,190,.22),transparent)' }} />
    </AbsoluteFill>
  );
};
