import { continueRender, delayRender, Easing, interpolate, staticFile, useVideoConfig } from 'remotion';

/** Frame layout: W x H and P = portrait (9:16 version). */
export const useLayout = () => { const { width, height } = useVideoConfig(); return { W: width, H: height, P: height > width }; };

export const C = {
  emerald: '#0A5A48', emeraldDeep: '#05362B', emeraldGlow: '#1F8A6C',
  gold: '#D9BF83', goldLight: '#F1E2B6', goldDeep: '#A8823F', white: '#FFFFFF', ink: 'rgba(4,20,16,0.62)',
};
export const SANS = 'Montserrat, sans-serif';
export const SERIF = '"Cormorant Garamond", serif';
export const GOLD_TEXT: React.CSSProperties = {
  background: `linear-gradient(180deg, ${C.goldLight} 0%, ${C.gold} 55%, ${C.goldDeep} 100%)`,
  WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
};
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeIn = Easing.bezier(0.7, 0, 0.84, 0);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

/** 0..1 envelope: in over `a` s, hold, out over `b` s (time values in seconds). */
export const env = (t: number, t0: number, t1: number, a = 0.5, b = 0.5) =>
  Math.min(
    interpolate(t, [t0, t0 + a], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeOut }),
    interpolate(t, [t1 - b, t1], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeIn }),
  );
export const prog = (t: number, t0: number, d: number, e = easeOut) =>
  interpolate(t, [t0, t0 + d], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e });

const FONTS: [string, string, string, string][] = [
  ['Montserrat', 'montserrat-latin-400-normal.woff2', '400', 'normal'],
  ['Montserrat', 'montserrat-latin-500-normal.woff2', '500', 'normal'],
  ['Montserrat', 'montserrat-latin-600-normal.woff2', '600', 'normal'],
  ['Montserrat', 'montserrat-latin-700-normal.woff2', '700', 'normal'],
  ['Montserrat', 'montserrat-latin-800-normal.woff2', '800', 'normal'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-500-normal.woff2', '500', 'normal'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-600-normal.woff2', '600', 'normal'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-500-italic.woff2', '500', 'italic'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-600-italic.woff2', '600', 'italic'],
];
let loaded = false;
export const loadFonts = () => {
  if (loaded || typeof document === 'undefined') return;
  loaded = true;
  const h = delayRender('fonts');
  Promise.all(
    FONTS.map(([fam, file, weight, style]) =>
      new FontFace(fam, `url(${staticFile('fonts/' + file)}) format('woff2')`, { weight, style }).load().then((f) => {
        (document.fonts as any).add(f);
      }),
    ),
  ).then(() => continueRender(h)).catch((e) => { console.error(e); continueRender(h); });
};
