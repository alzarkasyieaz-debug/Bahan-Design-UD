import React from 'react';
import { C, useLayout } from '../theme';

/** Eight-point-star (khatam) lattice drawn with animated strokes. `draw` 0..1 animates the line drawing,
 *  `drift` shifts the lattice slowly for parallax. Purely geometric — no calligraphy or religious text. */
const star = (cx: number, cy: number, r: number) => {
  const pts: string[] = [];
  for (let i = 0; i < 16; i++) {
    const a = (Math.PI * 2 * i) / 16 - Math.PI / 2;
    const rr = i % 2 === 0 ? r : r * 0.62;
    pts.push(`${(cx + Math.cos(a) * rr).toFixed(1)},${(cy + Math.sin(a) * rr).toFixed(1)}`);
  }
  return pts.join(' ');
};
export const IslamicMotionBackground: React.FC<{ draw: number; opacity?: number; drift?: number; cell?: number; color?: string }> = ({
  draw, opacity = 0.35, drift = 0, cell = 180, color = C.gold,
}) => {
  const { W, H } = useLayout();
  const cols = Math.ceil(W / cell) + 2, rows = Math.ceil(H / cell / 0.866) + 2;
  const items: React.ReactNode[] = [];
  for (let y = -1; y < rows; y++)
    for (let x = -1; x < cols; x++) {
      const cx = x * cell + (y % 2 ? cell / 2 : 0) + (drift % cell), cy = y * cell * 0.866 + 40;
      const d = Math.hypot(cx - W / 2, cy - H / 2) / 1100; // draw from the centre outward
      const local = Math.max(0, Math.min(1, draw * 1.6 - d));
      items.push(
        <g key={`${x}-${y}`} opacity={local}>
          <polygon points={star(cx, cy, cell * 0.42)} fill="none" stroke={color} strokeWidth={1.1}
            strokeDasharray={cell * 4} strokeDashoffset={cell * 4 * (1 - local)} />
          <rect x={cx - cell * 0.16} y={cy - cell * 0.16} width={cell * 0.32} height={cell * 0.32} fill="none" stroke={color}
            strokeWidth={0.8} transform={`rotate(45 ${cx} ${cy})`} opacity={0.7} />
        </g>,
      );
    }
  return (
    <svg width={W} height={H} style={{ position: 'absolute', inset: 0, opacity }}>
      <defs>
        <radialGradient id="fadeMask"><stop offset="0%" stopColor="#fff" stopOpacity={0.15} /><stop offset="70%" stopColor="#fff" stopOpacity={1} /></radialGradient>
        <mask id="m"><rect width={W} height={H} fill="url(#fadeMask)" /></mask>
      </defs>
      <g mask="url(#m)">{items}</g>
    </svg>
  );
};

/** Deterministic floating dust/light particles (soft glow), used sparingly. */
export const Particles: React.FC<{ t: number; count?: number; opacity?: number }> = ({ t, count = 46, opacity = 0.8 }) => {
  const { W, H } = useLayout();
  const rnd = (i: number, k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
  return (
    <svg width={W} height={H} style={{ position: 'absolute', inset: 0, opacity, mixBlendMode: 'screen' }}>
      <defs><radialGradient id="pg"><stop offset="0%" stopColor={C.goldLight} stopOpacity={0.95} /><stop offset="100%" stopColor={C.gold} stopOpacity={0} /></radialGradient></defs>
      {Array.from({ length: count }).map((_, i) => {
        const sp = 8 + rnd(i, 1) * 22, r = 2 + rnd(i, 2) * 7;
        const x = (rnd(i, 3) * W + Math.sin(t * 0.3 + i) * 30) % W;
        const y = H - ((rnd(i, 4) * (H + 100) + t * sp) % (H + 100));
        const tw = 0.4 + 0.6 * Math.abs(Math.sin(t * (0.6 + rnd(i, 5)) + i));
        return <circle key={i} cx={x} cy={y} r={r * 2.2} fill="url(#pg)" opacity={tw} />;
      })}
    </svg>
  );
};
