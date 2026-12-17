// Sistem reka bentuk — Futuristic Islamic Corporate
export const C = {
  forest: '#052E24',
  emerald: '#047857',
  emeraldBright: '#10B981',
  gold: '#D4AF37',
  goldSoft: '#F1D98A',
  ivory: '#F8FAFC',
  charcoal: '#101820',
  ink: '#06140F',
  danger: '#E0785A',
  water: '#2E8FB8',
  glass: 'rgba(248,250,252,0.06)',
  glassBorder: 'rgba(212,175,55,0.38)',
} as const;

export const F = {
  title: "'Cinzel', serif",
  head: "'Montserrat', sans-serif",
  body: "'Inter', sans-serif",
} as const;

export const FPS = 30;
export const W = 1920;
export const H = 1080;

/** Format nombor gaya Malaysia (1,234.5). */
export const fmt = (n: number, dp = 0) =>
  n.toLocaleString('en-US', { minimumFractionDigits: dp, maximumFractionDigits: dp });

/** Pseudo-rawak deterministik (tiada Math.random — semua animasi ikut frame). */
export const rand = (seed: number) => {
  const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};
