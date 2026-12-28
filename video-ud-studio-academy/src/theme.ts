import { loadFont } from '@remotion/fonts';
import { Easing, interpolate, spring, staticFile, useVideoConfig } from 'remotion';

export const FPS = 30;
/** Potongan babak jatuh tepat pada rentak muzik 120 BPM (15 frame = 1 rentak). */
export const CUT1 = 150; // 5.0 s
export const CUT2 = 330; // 11.0 s
export const DURATION = 480; // 16.0 s
export const STEP = 45; // tempoh setiap kad ciri (1.5 s)

export const FONT = 'Montserrat';
for (const weight of ['500', '600', '700', '800']) {
  loadFont({ family: FONT, url: staticFile(`fonts/montserrat-latin-${weight}-normal.woff2`), weight });
}

/** Palet diambil daripada antara muka UD Studio 2.0 dan poster "Akan Datang". */
export const C = {
  ink: '#17090e',
  maroonDeep: '#240a12',
  maroon: '#3b1120',
  maroonMid: '#5a1626',
  maroonLit: '#782a38',
  line: '#70404a',
  lineGold: '#b28253',
  gold: '#f2c680',
  goldLit: '#ffdc9b',
  goldDeep: '#c98a35',
  cream: '#fff8ee',
  dim: '#e5cfd0',
};

export const goldText = {
  backgroundImage: 'linear-gradient(180deg,#ffeec6 5%,#f7cf86 48%,#d99a45 100%)',
  WebkitBackgroundClip: 'text',
  backgroundClip: 'text',
  color: 'transparent',
} as const;

/** true untuk 9:16. Kandungan penting potret kekal dalam y 180–1560, jauh daripada butang & kapsyen TikTok/Reels. */
export const usePortrait = () => {
  const { width, height } = useVideoConfig();
  return height > width;
};

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const lerp = (f: number, a: number, b: number, from: number, to: number, easing = ease) =>
  interpolate(f, [a, b], [from, to], { ...clamp, easing });
export const pop = (f: number, at: number, damping = 13) =>
  spring({ frame: f - at, fps: FPS, config: { damping, stiffness: 170, mass: 0.7 } });
export const soft = (f: number, at: number) =>
  spring({ frame: f - at, fps: FPS, config: { damping: 22, stiffness: 120, mass: 0.9 } });
