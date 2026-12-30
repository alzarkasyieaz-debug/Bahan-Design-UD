import { Easing, interpolate } from 'remotion';

export const C = {
  navy0: '#030812',
  navy1: '#081226',
  navy2: '#10224A',
  gold: '#E3B04B',
  goldL: '#FFE2A1',
  goldD: '#A8731C',
  cream: '#F7F1E3',
  mute: '#A9B6CF',
};
export const GOLD = `linear-gradient(180deg, ${C.goldL} 8%, ${C.gold} 52%, ${C.goldD} 100%)`;
export const DISPLAY = '"Bebas Neue"';
export const BODY = 'Inter';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
export const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
export const inExpo = Easing.bezier(0.7, 0, 0.84, 0);
export const inOut = Easing.bezier(0.76, 0, 0.24, 1);

/** 0→1 antara bingkai a dan b */
export const ramp = (f: number, a: number, b: number, easing: (n: number) => number = outExpo) =>
  interpolate(f, [a, b], [0, 1], { ...clamp, easing });
export const mix = (p: number, a: number, b: number) => a + (b - a) * p;

/** Bintang lapan (khatam): 16 bucu, jejari dalam = 0.765 R */
export const star = (cx: number, cy: number, r: number, rot = 0): [number, number][] =>
  Array.from({ length: 16 }, (_, i) => {
    const a = ((i * 22.5 + rot) * Math.PI) / 180;
    const rr = i % 2 ? r * 0.7654 : r;
    return [cx + rr * Math.cos(a), cy + rr * Math.sin(a)];
  });
export const starPts = (cx: number, cy: number, r: number, rot = 0) =>
  star(cx, cy, r, rot).map(([x, y]) => `${x.toFixed(2)},${y.toFixed(2)}`).join(' ');
export const starClip = (cx: number, cy: number, r: number, rot = 0) =>
  `polygon(${star(cx, cy, r, rot).map(([x, y]) => `${x.toFixed(1)}px ${y.toFixed(1)}px`).join(',')})`;
