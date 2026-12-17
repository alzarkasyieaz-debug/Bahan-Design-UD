import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import geo from '../data/geo.json';
import { C, F } from '../theme';
import { clamp, ease } from './core';

type Target = 'malaysia' | 'peninsular' | 'perak' | 'parit';
type BBox = [number, number, number, number];
type Geo = { states: Record<string, { d: string; bbox: BBox }>; parit: { d: string; bbox: BBox } };
const G = geo as unknown as Geo;

const PENINSULAR = ['Johor', 'Kedah', 'Kelantan', 'Melaka', 'Negeri Sembilan', 'Pahang', 'Perak', 'Perlis', 'Pulau Pinang', 'Selangor', 'Terengganu', 'W.P. Kuala Lumpur', 'W.P. Putrajaya'];
const union = (names: string[]): BBox => {
  const b = names.map((n) => G.states[n].bbox);
  return [Math.min(...b.map((x) => x[0])), Math.min(...b.map((x) => x[1])), Math.max(...b.map((x) => x[2])), Math.max(...b.map((x) => x[3]))];
};
const BOXES: Record<Target, BBox> = {
  malaysia: union(Object.keys(G.states)),
  peninsular: union(PENINSULAR),
  perak: G.states.Perak.bbox,
  parit: G.parit.bbox,
};
export const PARIT_CENTER: [number, number] = [(G.parit.bbox[0] + G.parit.bbox[2]) / 2, (G.parit.bbox[1] + G.parit.bbox[3]) / 2];

/** Kotak pandangan 16:9 dengan ruang tepi. */
const view = (b: BBox, pad: number, aspect: number) => {
  const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2;
  let w = (b[2] - b[0]) * pad, h = (b[3] - b[1]) * pad;
  if (w / h > aspect) h = w / aspect;
  else w = h * aspect;
  return { cx, cy, w };
};

/**
 * Peta animasi menggunakan sempadan geografi rasmi (DOSM / data.gov.my).
 * `stops` menentukan sasaran kamera mengikut frame: Malaysia → Perak → P069 Parit.
 */
export const AnimatedMap: React.FC<{
  stops: { at: number; target: Target; pad?: number }[];
  width?: number; height?: number; pins?: { name: string; x: number; y: number }[]; pinsAt?: number; showLabels?: boolean; offsetX?: number; trails?: boolean;
}> = ({ stops, width = 1920, height = 1080, pins = [], pinsAt = 0, showLabels = true, offsetX = 0, trails = true }) => {
  const frame = useCurrentFrame();
  const aspect = width / height;
  // Interpolasi kamera (pusat linear, lebar logaritma untuk zum yang licin)
  let idx = 0;
  for (let i = 0; i < stops.length; i++) if (frame >= stops[i].at) idx = i;
  const a = stops[idx];
  const b = stops[Math.min(idx + 1, stops.length - 1)];
  const va = view(BOXES[a.target], a.pad ?? 1.25, aspect);
  const vb = view(BOXES[b.target], b.pad ?? 1.25, aspect);
  const span = Math.max(1, b.at - a.at);
  const t = a === b ? 0 : interpolate(frame, [b.at - Math.min(60, span), b.at], [0, 1], { ...clamp, easing: ease });
  const cx = va.cx + (vb.cx - va.cx) * t;
  const cy = va.cy + (vb.cy - va.cy) * t;
  const w = Math.exp(Math.log(va.w) + (Math.log(vb.w) - Math.log(va.w)) * t);
  const h = w / aspect;
  const k = width / w; // piksel per unit

  const perakP = interpolate(frame, [stops.find((s) => s.target === 'perak')?.at ?? 99999, (stops.find((s) => s.target === 'perak')?.at ?? 99999) + 20], [0, 1], clamp);
  const paritAt = stops.find((s) => s.target === 'parit')?.at ?? 0;
  const paritP = interpolate(frame, [paritAt - 10, paritAt + 15], [0, 1], clamp);
  const pulse = (frame % 45) / 45;
  const [px, py] = PARIT_CENTER;
  const pb = G.parit.bbox;

  return (
    <div style={{ position: 'relative', width, height, transform: `translateX(${offsetX}px)` }}>
      <svg width={width} height={height} viewBox={`${cx - w / 2} ${cy - h / 2} ${w} ${h}`}>
        <defs>
          <filter id="mapglow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation={6 / k} result="b" />
            <feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
          <linearGradient id="trail" x1="0" x2="1"><stop offset="0" stopColor={C.gold} stopOpacity="0" /><stop offset="1" stopColor={C.goldSoft} /></linearGradient>
        </defs>
        {Object.entries(G.states).map(([name, s]) => (
          <path
            key={name} d={s.d}
            fill={name === 'Perak' ? `rgba(212,175,55,${0.1 + 0.22 * perakP})` : 'rgba(4,120,87,0.35)'}
            stroke={name === 'Perak' ? C.gold : 'rgba(212,175,55,0.55)'} strokeWidth={name === 'Perak' ? 2 : 1} vectorEffect="non-scaling-stroke"
          />
        ))}
        <path d={G.parit.d} fill={`rgba(212,175,55,${0.75 * paritP})`} stroke={C.goldSoft} strokeWidth={2.5} vectorEffect="non-scaling-stroke" filter="url(#mapglow)" opacity={0.3 + 0.7 * paritP} />
        {/* Jejak cahaya emas menuju Parit */}
        {trails &&
          [[440, 520], [17, 60], [1000, 300], [300, 0]].map(([sx, sy], i) => {
            const pr = interpolate(frame, [stops[0].at + 10 + i * 8, paritAt], [0, 1], { ...clamp, easing: ease });
            const mx = (sx + px) / 2 + (i % 2 ? 120 : -120), my = (sy + py) / 2 - 80;
            const L = 2000;
            return (
              <path key={i} d={`M ${sx} ${sy} Q ${mx} ${my} ${px} ${py}`} fill="none" stroke="url(#trail)" strokeWidth={3} vectorEffect="non-scaling-stroke"
                strokeDasharray={`${L}`} strokeDashoffset={L * (1 - pr)} pathLength={L} opacity={(1 - paritP * 0.7) * 0.9} />
            );
          })}
        {/* Pin lokasi (cth. lokasi banjir) — kedudukan relatif dalam kotak Parit */}
        {pins.map((p, i) => {
          const s = interpolate(frame, [pinsAt + i * 8, pinsAt + i * 8 + 12], [0, 1], clamp);
          const x = pb[0] + (pb[2] - pb[0]) * p.x;
          const y = pb[1] + (pb[3] - pb[1]) * p.y;
          const pl = ((frame + i * 9) % 40) / 40;
          return (
            <g key={p.name} opacity={s}>
              <circle cx={x} cy={y} r={(10 + 26 * pl) / k} fill="none" stroke="#5FC8F0" strokeWidth={2} vectorEffect="non-scaling-stroke" opacity={1 - pl} />
              <circle cx={x} cy={y} r={7 / k} fill="#9BE3FF" />
            </g>
          );
        })}
        {/* Pin Parit */}
        <g opacity={paritP}>
          <circle cx={px} cy={py} r={(16 + 40 * pulse) / k} fill="none" stroke={C.gold} strokeWidth={2.5} vectorEffect="non-scaling-stroke" opacity={1 - pulse} />
          <path transform={`translate(${px} ${py}) scale(${1 / k}) translate(-18 -50)`} d="M18 50 C 18 50 0 30 0 18 A18 18 0 0 1 36 18 C 36 30 18 50 18 50Z" fill={C.gold} stroke={C.forest} strokeWidth={2} />
          <circle cx={px} cy={py - 32 / k} r={6 / k} fill={C.forest} />
        </g>
      </svg>
      {showLabels && (
        <>
          <MapLabel text="MALAYSIA" opacity={1 - perakP} x={width * 0.5} y={height * 0.1} />
          <MapLabel text="PERAK" opacity={perakP * (1 - paritP)} x={width * 0.5} y={height * 0.1} />
          <MapLabel text="P069 PARIT · PERAK" opacity={paritP} x={width * 0.5} y={height * 0.1} />
        </>
      )}
    </div>
  );
};

const MapLabel: React.FC<{ text: string; opacity: number; x: number; y: number }> = ({ text, opacity, x, y }) => (
  <div
    style={{
      position: 'absolute', left: x, top: y, transform: `translateX(-50%) translateY(${(1 - opacity) * 10}px)`, opacity,
      fontFamily: F.title, fontWeight: 700, fontSize: 40, letterSpacing: 10, color: C.goldSoft, textShadow: '0 4px 20px rgba(0,0,0,0.7)', whiteSpace: 'nowrap',
    }}
  >
    {text}
  </div>
);
