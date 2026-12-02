import { interpolate, Easing, spring } from 'remotion';
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const eo = Easing.bezier(0.2, 0.8, 0.2, 1);
/** 0→1 masuk selama `d` bingkai bermula di `at`, dengan ease-out */
export const inP = (f: number, at: number, d = 12) =>
  interpolate(f, [at, at + d], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: eo });
/** 1→0 keluar */
export const outP = (f: number, at: number, d = 10) =>
  interpolate(f, [at, at + d], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.quad) });
export const pop = (f: number, at: number, fps = 30) => spring({ frame: f - at, fps, config: { damping: 14, stiffness: 140 } });
/** gaya reveal slaid asal: naik + kabur → jelas */
export const reveal = (p: number): React.CSSProperties => ({
  opacity: p, transform: `translateY(${(1 - p) * 28}px)`, filter: `blur(${(1 - p) * 8}px)`,
});
