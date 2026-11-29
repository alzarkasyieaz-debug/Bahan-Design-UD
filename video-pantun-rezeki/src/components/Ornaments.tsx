import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, range } from '../theme';

/** Lingkaran pilin (spiral) — unsur asas awan larat */
const spiral = (cx: number, cy: number, r0: number, turns: number, dir: 1 | -1, start = 0) => {
  const pts: string[] = [];
  const steps = Math.round(turns * 36);
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const a = start + dir * t * turns * Math.PI * 2;
    const r = r0 * (1 - 0.85 * t);
    pts.push(`${(cx + Math.cos(a) * r).toFixed(1)},${(cy + Math.sin(a) * r).toFixed(1)}`);
  }
  return 'M' + pts.join(' L');
};

/** Motif awan larat (unit 400 x 200, berpusat pada 0,0) */
export const awanLaratPaths = (): { d: string; w: number }[] => [
  // batang utama berombak
  { d: 'M-190,40 C-140,-40 -80,90 -20,20 C30,-40 70,60 120,10 C150,-20 170,-10 190,-30', w: 4 },
  // pilin besar di hujung
  { d: spiral(-150, -10, 42, 1.4, 1, Math.PI * 0.6), w: 3.2 },
  { d: spiral(150, 35, 38, 1.3, -1, -Math.PI * 0.3), w: 3.2 },
  // pilin kecil
  { d: spiral(-60, 70, 24, 1.2, -1, Math.PI), w: 2.4 },
  { d: spiral(55, -40, 22, 1.2, 1, 0), w: 2.4 },
  // daun / sulur
  { d: 'M-20,20 C-35,-30 -5,-60 15,-70 C10,-40 0,-10 -20,20 Z', w: 2 },
  { d: 'M120,10 C110,50 140,80 165,90 C155,60 145,30 120,10 Z', w: 2 },
  { d: 'M-100,30 C-115,70 -95,95 -75,100 C-85,75 -90,50 -100,30 Z', w: 2 },
  { d: 'M60,25 C80,-5 105,-5 120,-15 C100,10 85,25 60,25 Z', w: 2 },
];

export const AwanLarat: React.FC<{
  progress: number; // 0..1 lukisan
  color?: string;
  glow?: boolean;
  style?: React.CSSProperties;
  width?: number;
  mirror?: boolean;
}> = ({ progress, color = C.gold, glow = true, style, width = 400, mirror }) => {
  const paths = awanLaratPaths();
  return (
    <svg viewBox="-200 -110 400 220" width={width} style={{ overflow: 'visible', ...style }}>
      <defs>
        <linearGradient id="alGold" x1="0" x2="1" y1="0" y2="1">
          <stop offset="0" stopColor="#f6e6a8" />
          <stop offset="0.5" stopColor={color} />
          <stop offset="1" stopColor="#7a5a17" />
        </linearGradient>
      </defs>
      <g transform={mirror ? 'scale(-1,1)' : undefined} style={{ filter: glow ? 'drop-shadow(0 0 6px rgba(243,222,154,0.55))' : undefined }}>
        {paths.map((p, i) => {
          const local = Math.max(0, Math.min(1, progress * 1.4 - i * 0.05));
          return (
            <path
              key={i}
              d={p.d}
              pathLength={1}
              fill={p.d.endsWith('Z') ? `rgba(201,162,39,${0.35 * local})` : 'none'}
              stroke="url(#alGold)"
              strokeWidth={p.w}
              strokeLinecap="round"
              strokeDasharray="1 1"
              strokeDashoffset={1 - local}
            />
          );
        })}
      </g>
    </svg>
  );
};

/** Bingkai keemasan dengan awan larat di sudut — berkembang perlahan */
export const AwanFrame: React.FC<{ progress: number; inset?: number; opacity?: number }> = ({
  progress,
  inset = 60,
  opacity = 1,
}) => {
  const W = 1080, H = 1920;
  const p = Math.max(0, Math.min(1, progress));
  const line = Math.max(0, Math.min(1, (p - 0.15) / 0.85));
  const corner = (x: number, y: number, sx: number, sy: number, k: number) => (
    <div
      key={k}
      style={{
        position: 'absolute',
        left: x - 170,
        top: y - 95,
        transform: `scale(${sx * 0.85},${sy * 0.85}) rotate(${-25}deg)`,
      }}
    >
      <AwanLarat progress={p} width={340} />
    </div>
  );
  return (
    <div style={{ position: 'absolute', inset: 0, opacity }}>
      <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
        {[0, 14].map((d) => (
          <rect
            key={d}
            x={inset + d}
            y={inset + d}
            width={W - 2 * (inset + d)}
            height={H - 2 * (inset + d)}
            rx={d ? 6 : 10}
            fill="none"
            stroke={d ? 'rgba(201,162,39,0.55)' : C.gold}
            strokeWidth={d ? 1.5 : 3}
            pathLength={1}
            strokeDasharray="1 1"
            strokeDashoffset={1 - line}
            style={{ filter: 'drop-shadow(0 0 5px rgba(243,222,154,0.6))' }}
          />
        ))}
      </svg>
      {corner(inset + 130, inset + 85, 1, 1, 0)}
      {corner(W - inset - 130, inset + 85, -1, 1, 1)}
      {corner(inset + 130, H - inset - 85, 1, -1, 2)}
      {corner(W - inset - 130, H - inset - 85, -1, -1, 3)}
    </div>
  );
};

/** Jalur songket keemasan (pucuk rebung + wajik) dengan kilauan foil bergerak */
export const SongketBand: React.FC<{ width: number; height?: number; id: string; reveal?: number }> = ({
  width,
  height = 56,
  id,
  reveal = 1,
}) => {
  const f = useCurrentFrame();
  const unit = height;
  const n = Math.ceil(width / unit) + 1;
  const shine = ((f * 6) % (width * 2)) - width * 0.5;
  return (
    <svg width={width} height={height} style={{ display: 'block', overflow: 'hidden' }}>
      <defs>
        <linearGradient id={`sg-${id}`} x1="0" x2="1">
          <stop offset="0" stopColor="#8a6a1f" />
          <stop offset="0.5" stopColor="#e9cf74" />
          <stop offset="1" stopColor="#8a6a1f" />
        </linearGradient>
        <linearGradient id={`sh-${id}`} gradientUnits="userSpaceOnUse" x1={shine - 120} x2={shine + 120} y1="0" y2="0">
          <stop offset="0" stopColor="#fff" stopOpacity="0" />
          <stop offset="0.5" stopColor="#fff8dc" stopOpacity="0.85" />
          <stop offset="1" stopColor="#fff" stopOpacity="0" />
        </linearGradient>
        <clipPath id={`clip-${id}`}>
          <rect x={width * (0.5 - reveal / 2)} y={0} width={width * reveal} height={height} />
        </clipPath>
      </defs>
      <g clipPath={`url(#clip-${id})`}>
        <rect width={width} height={height} fill={C.emeraldDeep} />
        <rect y={3} width={width} height={2} fill={`url(#sg-${id})`} />
        <rect y={height - 5} width={width} height={2} fill={`url(#sg-${id})`} />
        {range(n).map((i) => {
          const x = i * unit;
          const m = height / 2;
          return (
            <g key={i} fill={`url(#sg-${id})`}>
              {/* pucuk rebung atas & bawah */}
              <path d={`M${x},${8} L${x + unit / 2},${m - 2} L${x + unit},${8} Z`} opacity={0.9} />
              <path d={`M${x},${height - 8} L${x + unit / 2},${m + 2} L${x + unit},${height - 8} Z`} opacity={0.9} />
              {/* wajik tengah */}
              <path d={`M${x},${m} L${x + 7},${m - 7} L${x + 14},${m} L${x + 7},${m + 7} Z`} transform={`translate(${-7},0)`} />
              <circle cx={x + unit / 2} cy={m} r={2.2} fill={C.emeraldDeep} />
            </g>
          );
        })}
        <rect width={width} height={height} fill={`url(#sh-${id})`} style={{ mixBlendMode: 'screen' }} />
      </g>
    </svg>
  );
};

/** Panel ukiran kayu (relief timbul) — awan larat diukir pada kayu perang gelap */
export const UkiranPanel: React.FC<{ width: number; height: number; progress?: number; tone?: 'wood' | 'gold' }> = ({
  width,
  height,
  progress = 1,
  tone = 'wood',
}) => {
  const paths = awanLaratPaths();
  const cols = Math.max(1, Math.round(width / 300));
  const s = Math.min(width / cols / 400, height / 220) * 0.92;
  const light = tone === 'wood' ? '#a8784a' : '#f3de9a';
  const dark = tone === 'wood' ? '#1e110a' : '#5a3d0f';
  const base = tone === 'wood' ? '#4a2c18' : '#b8902a';
  return (
    <svg width={width} height={height} style={{ display: 'block' }}>
      <defs>
        <linearGradient id={`wood-${width}-${height}`} x1="0" x2="0" y1="0" y2="1">
          <stop offset="0" stopColor={tone === 'wood' ? '#5e3a22' : '#d4b048'} />
          <stop offset="1" stopColor={tone === 'wood' ? '#2a170c' : '#8a6a1f'} />
        </linearGradient>
      </defs>
      <rect width={width} height={height} rx={8} fill={`url(#wood-${width}-${height})`} />
      <rect x={6} y={6} width={width - 12} height={height - 12} rx={5} fill="none" stroke={dark} strokeWidth={3} />
      <rect x={9} y={9} width={width - 18} height={height - 18} rx={4} fill="none" stroke={light} strokeOpacity={0.5} strokeWidth={1.2} />
      {range(cols).map((c) => (
        <g key={c} transform={`translate(${(c + 0.5) * (width / cols)},${height / 2}) scale(${(c % 2 ? -1 : 1) * s},${s})`}>
          {paths.map((p, i) => (
            <g key={i}>
              <path d={p.d} fill="none" stroke={dark} strokeWidth={p.w * 2.6} strokeLinecap="round" transform="translate(2,3)"
                pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - progress} />
              <path d={p.d} fill={p.d.endsWith('Z') ? base : 'none'} stroke={base} strokeWidth={p.w * 2.2} strokeLinecap="round"
                pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - progress} />
              <path d={p.d} fill="none" stroke={light} strokeOpacity={0.7} strokeWidth={p.w * 0.7} strokeLinecap="round" transform="translate(-1,-1.5)"
                pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - progress} />
            </g>
          ))}
        </g>
      ))}
    </svg>
  );
};

/** Pembahagi kecil berlian + garis */
export const Divider: React.FC<{ width: number; progress: number; color?: string }> = ({ width, progress, color = C.gold }) => {
  const w = (width / 2 - 24) * progress;
  return (
    <svg width={width} height={30} style={{ display: 'block', overflow: 'visible' }}>
      <line x1={width / 2 - 20} x2={width / 2 - 20 - w} y1={15} y2={15} stroke={color} strokeWidth={2} />
      <line x1={width / 2 + 20} x2={width / 2 + 20 + w} y1={15} y2={15} stroke={color} strokeWidth={2} />
      <path d={`M${width / 2},3 L${width / 2 + 12},15 L${width / 2},27 L${width / 2 - 12},15 Z`} fill={color} opacity={progress} />
      <circle cx={width / 2 - 20 - w} cy={15} r={3} fill={color} opacity={progress} />
      <circle cx={width / 2 + 20 + w} cy={15} r={3} fill={color} opacity={progress} />
    </svg>
  );
};
