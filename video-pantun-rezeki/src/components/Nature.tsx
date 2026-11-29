import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, range, rnd } from '../theme';
import { Svg } from './Camera';

export const Sky: React.FC<{ stops: [number, string][]; id: string }> = ({ stops, id }) => (
  <Svg>
    <defs>
      <linearGradient id={`sky-${id}`} x1="0" x2="0" y1="0" y2="1">
        {stops.map(([o, c], i) => (
          <stop key={i} offset={o} stopColor={c} />
        ))}
      </linearGradient>
    </defs>
    <rect x={-400} y={-400} width={1880} height={2720} fill={`url(#sky-${id})`} />
  </Svg>
);

export const Sun: React.FC<{ x: number; y: number; r: number; color?: string; glow?: number; id: string }> = ({
  x, y, r, color = '#FFE9A8', glow = 1, id,
}) => (
  <Svg>
    <defs>
      <radialGradient id={`sun-${id}`}>
        <stop offset="0" stopColor="#fffbe8" stopOpacity={1} />
        <stop offset="0.18" stopColor={color} stopOpacity={0.95} />
        <stop offset="0.4" stopColor={color} stopOpacity={0.35 * glow} />
        <stop offset="1" stopColor={color} stopOpacity={0} />
      </radialGradient>
    </defs>
    <circle cx={x} cy={y} r={r * 5} fill={`url(#sun-${id})`} />
    <circle cx={x} cy={y} r={r} fill="#fffbe8" opacity={0.95} />
  </Svg>
);

/** Banjaran gunung / bukit prosedural */
export const Ridge: React.FC<{ y: number; amp: number; color: string; seed: string; freq?: number; fade?: string; opacity?: number }> = ({
  y, amp, color, seed, freq = 3, fade, opacity = 1,
}) => {
  const pts: string[] = [];
  for (let i = 0; i <= 60; i++) {
    const x = -400 + (1880 * i) / 60;
    const t = i / 60;
    let h = 0;
    for (let o = 1; o <= 4; o++) {
      h += Math.sin(t * Math.PI * freq * o + rnd(`${seed}-${o}`) * 6.28) / o;
    }
    pts.push(`${x.toFixed(0)},${(y - h * amp).toFixed(0)}`);
  }
  const id = `ridge-${seed}`;
  return (
    <Svg>
      {fade && (
        <defs>
          <linearGradient id={id} x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor={color} />
            <stop offset="1" stopColor={fade} />
          </linearGradient>
        </defs>
      )}
      <path d={`M-400,2400 L${pts.join(' L')} L1480,2400 Z`} fill={fade ? `url(#${id})` : color} opacity={opacity} />
    </Svg>
  );
};

/** Petak sawah bertingkat dengan pantulan air */
export const Sawah: React.FC<{ top: number; rows?: number; tint?: string; tint2?: string; water?: string; ripe?: boolean; seed?: string }> = ({
  top, rows = 9, tint = C.emerald, tint2 = '#0b4a37', water = '#f6d48a', ripe, seed = 's',
}) => {
  const f = useCurrentFrame();
  const bands: React.ReactNode[] = [];
  let y = top;
  for (let i = 0; i < rows; i++) {
    const h = 18 + i * i * 4.2;
    const tilt = (rnd(`${seed}${i}`) - 0.5) * 30;
    const col = ripe ? (i % 2 ? '#b8912e' : '#a37d22') : i % 2 ? tint : tint2;
    bands.push(
      <g key={i}>
        <path d={`M-400,${y + tilt} L1480,${y - tilt} L1480,${y - tilt + h} L-400,${y + tilt + h} Z`} fill={col} />
        {!ripe && (
          <path d={`M-400,${y + tilt + h * 0.15} L1480,${y - tilt + h * 0.15} L1480,${y - tilt + h * 0.35} L-400,${y + tilt + h * 0.35} Z`}
            fill={water} opacity={0.18 + 0.06 * Math.sin(f / 20 + i)} />
        )}
        <path d={`M-400,${y + tilt} L1480,${y - tilt}`} stroke={ripe ? '#f3de9a' : '#9fd7b0'} strokeOpacity={0.35} strokeWidth={1.5 + i * 0.3} />
        {/* rumpun padi */}
        {range(Math.round(14 + i * 3)).map((k) => {
          const x = -380 + (1840 * (k + rnd(`${seed}${i}-${k}`) * 0.6)) / (14 + i * 3);
          const yy = y + tilt + ((-tilt * 2) * (x + 400)) / 1880 + h * 0.7;
          const s = 0.4 + i * 0.22;
          const sway = Math.sin(f / 18 + x / 90) * 2 * s;
          return (
            <path key={k} d={`M${x},${yy} q${sway},${-14 * s} ${sway * 1.6},${-22 * s} M${x},${yy} q${-4 * s + sway},${-10 * s} ${-9 * s + sway},${-16 * s} M${x},${yy} q${4 * s + sway},${-10 * s} ${9 * s + sway},${-15 * s}`}
              stroke={ripe ? '#e9c860' : '#3fae7c'} strokeOpacity={0.75} strokeWidth={1 + s * 0.6} fill="none" strokeLinecap="round" />
          );
        })}
      </g>,
    );
    y += h;
  }
  return (
    <Svg>
      <rect x={-400} y={y} width={1880} height={1200} fill={ripe ? '#8a6a1f' : tint2} />
      {bands}
    </Svg>
  );
};

/** Pokok kelapa siluet */
export const Palm: React.FC<{ x: number; y: number; h: number; lean?: number; color?: string; seed?: string }> = ({
  x, y, h, lean = 0.1, color = '#0b1f18', seed = 'p',
}) => {
  const f = useCurrentFrame();
  const tx = x + lean * h, ty = y - h;
  const fronds = range(9).map((i) => {
    const a = -Math.PI / 2 + (i - 4) * 0.42 + Math.sin(f / 25 + i + rnd(seed) * 6) * 0.04;
    const len = h * (0.42 + rnd(`${seed}${i}`) * 0.12);
    const ex = tx + Math.cos(a) * len, ey = ty + Math.sin(a) * len * 0.6 + len * 0.35;
    const mx = tx + Math.cos(a) * len * 0.55, my = ty + Math.sin(a) * len * 0.55 - len * 0.12;
    return (
      <g key={i}>
        <path d={`M${tx},${ty} Q${mx},${my} ${ex},${ey}`} stroke={color} strokeWidth={h * 0.012} fill="none" />
        <path d={`M${tx},${ty} Q${mx},${my - len * 0.08} ${ex},${ey} Q${mx},${my + len * 0.1} ${tx},${ty}`} fill={color} />
      </g>
    );
  });
  return (
    <g>
      <path d={`M${x - h * 0.02},${y} Q${x + lean * h * 0.3},${y - h * 0.5} ${tx},${ty} L${tx + h * 0.012},${ty} Q${x + lean * h * 0.35 + h * 0.02},${y - h * 0.5} ${x + h * 0.025},${y} Z`} fill={color} />
      {fronds}
    </g>
  );
};

/** Pokok prosedural: 'ara' (kanopi lebar, akar udara), 'jati' (tinggi, daun lebar), 'sena' (payung, bunga kuning) */
export const Tree: React.FC<{
  x: number; y: number; h: number; kind: 'ara' | 'jati' | 'sena'; seed?: string;
  trunk?: string; leaf?: string; leaf2?: string; flowers?: boolean;
}> = ({ x, y, h, kind, seed = 't', trunk = '#2a170c', leaf = C.emerald, leaf2 = C.emeraldDeep, flowers }) => {
  const f = useCurrentFrame();
  const spread = kind === 'ara' ? 1.25 : kind === 'sena' ? 1.15 : 0.6;
  const branches: { x1: number; y1: number; x2: number; y2: number; w: number }[] = [];
  const tips: { x: number; y: number; r: number }[] = [];
  const grow = (x1: number, y1: number, ang: number, len: number, w: number, depth: number, id: string) => {
    const x2 = x1 + Math.cos(ang) * len, y2 = y1 + Math.sin(ang) * len;
    branches.push({ x1, y1, x2, y2, w });
    if (depth === 0) {
      tips.push({ x: x2, y: y2, r: len * (kind === 'jati' ? 1.4 : 1.2) });
      return;
    }
    const n = depth > 2 ? 3 : 2;
    for (let i = 0; i < n; i++) {
      const da = (i - (n - 1) / 2) * 0.55 * spread + (rnd(`${id}${i}`) - 0.5) * 0.4;
      grow(x2, y2, ang + da, len * (0.68 + rnd(`${id}l${i}`) * 0.12), w * 0.62, depth - 1, `${id}${i}`);
    }
  };
  const trunkH = h * (kind === 'jati' ? 0.42 : 0.3);
  grow(x, y - trunkH, -Math.PI / 2, h * (kind === 'jati' ? 0.2 : 0.22), h * 0.05, 4, seed);
  const sway = Math.sin(f / 30 + rnd(seed) * 5) * 3;
  return (
    <g>
      <path d={`M${x - h * 0.055},${y} C${x - h * 0.03},${y - trunkH * 0.5} ${x - h * 0.03},${y - trunkH} ${x - h * 0.02},${y - trunkH} L${x + h * 0.02},${y - trunkH} C${x + h * 0.03},${y - trunkH} ${x + h * 0.03},${y - trunkH * 0.5} ${x + h * 0.06},${y} Z`} fill={trunk} />
      {kind === 'ara' && // akar banir & akar udara
        range(9).map((i) => {
          const bx = x + (i - 4) * h * 0.09 + (rnd(`${seed}ar${i}`) - 0.5) * 30;
          const by = y - trunkH - h * (0.05 + rnd(`${seed}ay${i}`) * 0.1);
          return <path key={i} d={`M${bx},${by} q${sway * 0.4},${(y - by) * 0.5} ${(rnd(i) - 0.5) * 10},${y - by}`} stroke={trunk} strokeWidth={2 + rnd(`${seed}w${i}`) * 3} fill="none" opacity={0.85} />;
        })}
      {branches.map((b, i) => (
        <line key={i} x1={b.x1} y1={b.y1} x2={b.x2 + sway * 0.3} y2={b.y2} stroke={trunk} strokeWidth={b.w} strokeLinecap="round" />
      ))}
      {tips.map((t, i) => {
        const ox = sway * (0.6 + rnd(`${seed}s${i}`) * 0.6);
        return (
          <g key={i} transform={`translate(${ox},0)`}>
            {range(7).map((k) => {
              const a = rnd(`${seed}a${i}${k}`) * Math.PI * 2;
              const d = rnd(`${seed}d${i}${k}`) * t.r * 0.75;
              const cx = t.x + Math.cos(a) * d * 1.3, cy = t.y + Math.sin(a) * d * 0.6;
              const rr = t.r * (0.38 + rnd(`${seed}r${i}${k}`) * 0.3);
              return (
                <g key={k}>
                  <circle cx={cx + rr * 0.18} cy={cy + rr * 0.22} r={rr} fill={leaf2} />
                  <circle cx={cx} cy={cy} r={rr * 0.86} fill={leaf} />
                  <circle cx={cx - rr * 0.3} cy={cy - rr * 0.32} r={rr * 0.4} fill="#ffe7a0" opacity={0.1} />
                </g>
              );
            })}
            {kind === 'jati' && // daun jati lebar
              range(3).map((k) => (
                <ellipse key={k} cx={t.x + (k - 1) * t.r * 0.7} cy={t.y - t.r * 0.25 + k * 6} rx={t.r * 0.42} ry={t.r * 0.28}
                  transform={`rotate(${(k - 1) * 30} ${t.x + (k - 1) * t.r * 0.7} ${t.y})`} fill={leaf} stroke={leaf2} strokeWidth={1.5} />
              ))}
            {flowers &&
              range(7).map((k) => (
                <circle key={k} cx={t.x + (rnd(`${seed}fx${i}${k}`) - 0.5) * t.r * 1.8} cy={t.y + (rnd(`${seed}fy${i}${k}`) - 0.5) * t.r}
                  r={3 + rnd(`${seed}fr${i}${k}`) * 4} fill="#ffd23f" opacity={0.9} />
              ))}
          </g>
        );
      })}
    </g>
  );
};

/** Burung (merpati / tempua) dengan kepak sayap */
export const Bird: React.FC<{
  x: number; y: number; s: number; phase?: number; kind?: 'merpati' | 'tempua'; flapRate?: number; perched?: boolean; dir?: 1 | -1; color?: string;
}> = ({ x, y, s, phase = 0, kind = 'merpati', flapRate = 1, perched, dir = 1, color }) => {
  const f = useCurrentFrame();
  const flap = perched ? -0.15 : Math.sin(f * 0.38 * flapRate + phase);
  const body = color ?? (kind === 'merpati' ? '#f6f1e4' : '#c99a2e');
  const wing = color ?? (kind === 'merpati' ? '#e3dccb' : '#7a5a17');
  const tip = -48 * flap;
  return (
    <g transform={`translate(${x},${y}) scale(${dir * s},${s})`}>
      {/* sayap belakang */}
      {!perched && <path d={`M-4,-2 Q-6,${tip * 0.6 - 10} ${-18},${tip - 8} Q2,${tip * 0.4} 8,-1 Z`} fill={wing} opacity={0.75} />}
      {/* ekor */}
      <path d="M-22,2 L-40,-4 L-40,10 Z" fill={wing} />
      {/* badan */}
      <ellipse cx={0} cy={2} rx={24} ry={10} fill={body} />
      {/* kepala */}
      <circle cx={22} cy={-4} r={7.5} fill={body} />
      <path d="M29,-5 L36,-3 L29,-1 Z" fill={kind === 'merpati' ? '#e0a96d' : '#3b2416'} />
      <circle cx={24} cy={-6} r={1.4} fill="#111" />
      {/* sayap hadapan */}
      {perched ? (
        <path d="M-12,-2 Q6,-8 16,0 Q2,8 -14,6 Z" fill={wing} />
      ) : (
        <path d={`M-2,-2 Q0,${tip * 0.55 - 6} ${-6},${tip - 14} Q14,${tip * 0.35} 12,-2 Z`} fill={wing} />
      )}
      {perched && <path d="M-2,11 L-4,20 M6,11 L6,20" stroke="#7a4a2a" strokeWidth={2} />}
    </g>
  );
};

/** Sarang burung tempua tergantung */
export const Sarang: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => {
  const f = useCurrentFrame();
  const r = Math.sin(f / 22) * 4;
  return (
    <g transform={`translate(${x},${y}) rotate(${r}) scale(${s})`}>
      <line x1={0} y1={-40} x2={0} y2={0} stroke="#5e3a22" strokeWidth={2} />
      <path d="M0,0 C-26,10 -30,60 -12,85 L-10,140 L10,140 L12,85 C30,60 26,10 0,0 Z" fill="#a7823d" />
      {range(8).map((i) => (
        <path key={i} d={`M${-22 + i * 2},${12 + i * 10} q22,6 ${44 - i * 4},0`} stroke="#6e5226" strokeWidth={1.5} fill="none" />
      ))}
    </g>
  );
};

/** Tangkai padi melentur (latar dekat) */
export const PadiStalk: React.FC<{ x: number; y: number; h: number; seed: string; color?: string; gold?: boolean }> = ({ x, y, h, seed, color, gold }) => {
  const f = useCurrentFrame();
  const sw = Math.sin(f / 26 + rnd(seed) * 6) * 0.06 + (rnd(`${seed}b`) - 0.5) * 0.2;
  const tipX = x + Math.sin(sw) * h * 0.55 + h * 0.18;
  const tipY = y - h;
  const grains = range(18).map((i) => {
    const t = i / 17;
    const gx = tipX + t * h * 0.22 + Math.sin(f / 20 + i) * 1.2;
    const gy = tipY + t * h * 0.3;
    return <ellipse key={i} cx={gx + (i % 2 ? 7 : -7)} cy={gy} rx={5} ry={9} transform={`rotate(${i % 2 ? 30 : -30} ${gx} ${gy})`} fill={gold ? '#e2b941' : '#c9d86a'} />;
  });
  return (
    <g>
      <path d={`M${x},${y} Q${x + h * 0.05},${y - h * 0.6} ${tipX},${tipY} Q${tipX + h * 0.12},${tipY + h * 0.08} ${tipX + h * 0.22},${tipY + h * 0.3}`} stroke={color ?? (gold ? '#b88a1f' : '#3d8f4a')} strokeWidth={4} fill="none" strokeLinecap="round" />
      <path d={`M${x},${y} Q${x - h * 0.2},${y - h * 0.45} ${x - h * 0.35},${y - h * 0.55}`} stroke={gold ? '#8a6a1f' : '#2c6e3a'} strokeWidth={5} fill="none" strokeLinecap="round" />
      {grains}
    </g>
  );
};

/** Sungai berliku menghala ke hulu */
export const River: React.FC<{ top: number; color?: string }> = ({ top, color = '#cfe8e0' }) => {
  const f = useCurrentFrame();
  const sh = (f * 2) % 80;
  return (
    <Svg>
      <defs>
        <linearGradient id="riv" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0" stopColor="#fff4d0" />
          <stop offset="0.4" stopColor={color} />
          <stop offset="1" stopColor="#2b6f63" />
        </linearGradient>
      </defs>
      <path d={`M520,${top} C500,${top + 120} 600,${top + 200} 540,${top + 330} C470,${top + 480} 300,${top + 560} 260,${top + 760} L860,${top + 760} C800,${top + 560} 690,${top + 470} 640,${top + 330} C600,${top + 210} 560,${top + 120} 560,${top} Z`} fill="url(#riv)" />
      {range(9).map((i) => (
        <path key={i} d={`M${420 + i * 25 - i * i},${top + 330 + i * 50 + sh * 0.3} l${60 + i * 12},0`} stroke="#fff" strokeOpacity={0.35} strokeWidth={2} />
      ))}
    </Svg>
  );
};
