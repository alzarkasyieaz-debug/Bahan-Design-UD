import React from 'react';
import { C } from './core';

/** Ikon garis ringkas (dilukis sendiri, bebas hak cipta). Semua 64x64 viewBox. */
type P = { size?: number; color?: string; stroke?: number; progress?: number };
const Svg: React.FC<P & { children: React.ReactNode }> = ({ size = 64, color = C.goldLight, stroke = 3.4, children }) => (
  <svg width={size} height={size} viewBox="0 0 64 64" fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round">
    {children}
  </svg>
);

export const IconLink: React.FC<P> = (p) => (
  <Svg {...p}>
    <path d="M27 37a10 10 0 0 0 14 0l9-9a10 10 0 0 0-14-14l-3 3" />
    <path d="M37 27a10 10 0 0 0-14 0l-9 9a10 10 0 0 0 14 14l3-3" />
  </Svg>
);
export const IconBook: React.FC<P> = (p) => (
  <Svg {...p}>
    <path d="M8 14c8-3 16-3 24 2 8-5 16-5 24-2v36c-8-3-16-3-24 2-8-5-16-5-24-2z" />
    <path d="M32 16v36" />
  </Svg>
);
export const IconClock: React.FC<P> = (p) => (
  <Svg {...p}>
    <circle cx="32" cy="32" r="22" />
    <path d="M32 18v15l9 6" />
  </Svg>
);
export const IconCut: React.FC<P> = (p) => (
  <Svg {...p}>
    <circle cx="18" cy="46" r="7" />
    <circle cx="46" cy="46" r="7" />
    <path d="M22 40 46 10M42 40 18 10" />
  </Svg>
);
export const IconSearch: React.FC<P> = (p) => (
  <Svg {...p}>
    <circle cx="28" cy="28" r="15" />
    <path d="m39 39 13 13" />
  </Svg>
);
export const IconPen: React.FC<P> = (p) => (
  <Svg {...p}>
    <path d="M44 10l10 10-30 30H14V40z" />
    <path d="M38 16l10 10" />
  </Svg>
);
export const IconCalendar: React.FC<P> = (p) => (
  <Svg {...p}>
    <rect x="10" y="14" width="44" height="40" rx="6" />
    <path d="M10 26h44M22 8v10M42 8v10M20 36h6M30 36h6M40 36h6M20 45h6M30 45h6" />
  </Svg>
);
export const IconFolder: React.FC<P> = (p) => (
  <Svg {...p}>
    <path d="M8 18a4 4 0 0 1 4-4h12l6 6h22a4 4 0 0 1 4 4v24a4 4 0 0 1-4 4H12a4 4 0 0 1-4-4z" />
  </Svg>
);
export const IconPlay: React.FC<P> = (p) => (
  <Svg {...p}>
    <rect x="8" y="14" width="48" height="36" rx="8" />
    <path d="M28 24v16l13-8z" />
  </Svg>
);
export const IconCaption: React.FC<P> = (p) => (
  <Svg {...p}>
    <rect x="8" y="14" width="48" height="36" rx="6" />
    <path d="M16 34h14M34 34h14M16 42h22" />
  </Svg>
);
export const IconSpark: React.FC<P> = (p) => (
  <Svg {...p}>
    <path d="M32 8l5 15 15 5-15 5-5 15-5-15-15-5 15-5z" />
    <path d="M50 44l2 6 6 2-6 2-2 6-2-6-6-2 6-2z" />
  </Svg>
);
export const IconImage: React.FC<P> = (p) => (
  <Svg {...p}>
    <rect x="8" y="12" width="48" height="40" rx="6" />
    <circle cx="22" cy="26" r="5" />
    <path d="M8 44l14-12 12 10 8-6 14 12" />
  </Svg>
);
export const IconShield: React.FC<P> = (p) => (
  <Svg {...p}>
    <path d="M32 8l20 8v14c0 13-9 22-20 26-11-4-20-13-20-26V16z" />
    <path d="M23 32l6 6 12-12" />
  </Svg>
);
export const IconLayers: React.FC<P> = (p) => (
  <Svg {...p}>
    <path d="M32 10l24 12-24 12L8 22z" />
    <path d="M8 32l24 12 24-12M8 42l24 12 24-12" />
  </Svg>
);
export const IconDoc: React.FC<P> = (p) => (
  <Svg {...p}>
    <path d="M16 8h22l12 12v36H16z" />
    <path d="M38 8v12h12M23 32h18M23 40h18M23 48h10" />
  </Svg>
);
export const IconMic: React.FC<P> = (p) => (
  <Svg {...p}>
    <rect x="24" y="8" width="16" height="30" rx="8" />
    <path d="M16 30a16 16 0 0 0 32 0M32 46v10M24 56h16" />
  </Svg>
);
export const IconPhone: React.FC<P> = (p) => (
  <Svg {...p}>
    <rect x="18" y="6" width="28" height="52" rx="6" />
    <path d="M28 50h8" />
  </Svg>
);
export const IconCheck: React.FC<P> = (p) => (
  <Svg {...p}>
    <circle cx="32" cy="32" r="22" />
    <path d="M22 32l7 7 13-14" />
  </Svg>
);
export const IconWave: React.FC<P> = (p) => (
  <Svg {...p}>
    <path d="M8 32h6M18 22v20M26 14v36M34 24v16M42 18v28M50 28v8M56 32h2" />
  </Svg>
);
