import type React from 'react';
import { Easing, interpolate, random } from 'remotion';

export const C = {
  emerald: '#0E5A43',
  emeraldDeep: '#063427',
  emeraldLight: '#2E8B6A',
  gold: '#C9A227',
  goldLight: '#F3DE9A',
  goldDeep: '#8A6A1F',
  brown: '#3B2416',
  brownMid: '#5E3A22',
  ivory: '#F4ECD8',
  cream: '#E9DCBC',
  midnight: '#0A0B10',
};

export const F = {
  serif: '"Cormorant Garamond", serif',
  display: '"Playfair Display", serif',
  caps: 'Cinzel, serif',
  script: '"Great Vibes", cursive',
};

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const eo = Easing.bezier(0.16, 1, 0.3, 1); // ease-out lembut
export const eio = Easing.bezier(0.65, 0, 0.35, 1);
export const ei = Easing.bezier(0.5, 0, 0.75, 0);

/** interpolasi berkunci (clamped) dengan easing pilihan */
export const ip = (
  f: number,
  input: number[],
  output: number[],
  easing: (t: number) => number = eio,
) => interpolate(f, input, output, { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing });

export const rnd = (seed: string | number) => random(seed);
export const range = (n: number) => Array.from({ length: n }, (_, i) => i);
export const SEC = 30;

export const goldTextStyle = (shift: number): React.CSSProperties => ({
  backgroundImage:
    'linear-gradient(100deg, #7a5a17 0%, #c9a227 22%, #fff3c4 38%, #d9b545 50%, #8a6a1f 66%, #f3de9a 82%, #8a6a1f 100%)',
  backgroundSize: '300% 100%',
  backgroundPosition: `${shift}% 50%`,
  WebkitBackgroundClip: 'text',
  backgroundClip: 'text',
  color: 'transparent',
});
