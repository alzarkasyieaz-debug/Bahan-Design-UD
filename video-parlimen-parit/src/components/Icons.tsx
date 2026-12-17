import React from 'react';
import { C } from '../theme';

// Set ikon garis ringkas (asli, 24×24) — warna emas lalai.
const P: Record<string, React.ReactNode> = {
  paddy: <><path d="M12 21V9" /><path d="M12 13c-3 0-5-2-6-5 3 0 5 2 6 5z" /><path d="M12 11c3 0 5-2 6-5-3 0-5 2-6 5z" /><path d="M12 9c0-3 1-5 0-7-1 2 0 4 0 7z" /><path d="M5 21h14" /></>,
  receipt: <><path d="M6 3h12v18l-2-1.5L14 21l-2-1.5L10 21l-2-1.5L6 21z" /><path d="M9 8h6M9 12h6M9 16h3" /></>,
  map: <><path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2z" /><path d="M9 4v14M15 6v14" /></>,
  water: <><path d="M12 3s6 7 6 11a6 6 0 01-12 0c0-4 6-11 6-11z" /></>,
  tractor: <><circle cx="7" cy="17" r="3" /><circle cx="18" cy="18" r="2" /><path d="M4 14V8h7l2 6h6v4" /><path d="M11 8V5h-3" /></>,
  fuel: <><path d="M4 21V5a2 2 0 012-2h6a2 2 0 012 2v16" /><path d="M4 21h10" /><path d="M14 10h2a2 2 0 012 2v5a1.5 1.5 0 003 0V8l-3-3" /><path d="M7 7h4" /></>,
  card: <><rect x="3" y="6" width="18" height="12" rx="2" /><path d="M3 10h18M7 15h4" /></>,
  land: <><path d="M3 18l5-6 4 4 3-3 6 5z" /><circle cx="17" cy="7" r="2" /></>,
  coins: <><ellipse cx="12" cy="6" rx="7" ry="3" /><path d="M5 6v6c0 1.7 3 3 7 3s7-1.3 7-3V6" /><path d="M5 12v6c0 1.7 3 3 7 3s7-1.3 7-3v-6" /></>,
  road: <><path d="M8 3L4 21M16 3l4 18" /><path d="M12 4v3M12 10v3M12 16v3" /></>,
  lamp: <><path d="M12 21V8" /><path d="M12 8h6l-1.5 3h-3z" /><path d="M8 21h8" /><path d="M15 13l1 2" /></>,
  house: <><path d="M3 11l9-7 9 7" /><path d="M5 10v10h14V10" /><path d="M10 20v-6h4v6" /></>,
  people: <><circle cx="9" cy="8" r="3" /><circle cx="17" cy="9" r="2.4" /><path d="M3 20c0-3.5 2.7-6 6-6s6 2.5 6 6" /><path d="M15 15c3 0 6 2 6 5" /></>,
  chart: <><path d="M4 20V4M4 20h16" /><path d="M8 16v-5M12 16V8M16 16v-8" /></>,
  hospital: <><rect x="4" y="5" width="16" height="16" rx="1" /><path d="M12 9v6M9 12h6" /><path d="M9 21v-3h6v3" /></>,
  ambulance: <><path d="M2 16V8h11v8" /><path d="M13 11h4l4 3v2h-8" /><circle cx="6" cy="17" r="2" /><circle cx="17" cy="17" r="2" /><path d="M7.5 10v4M5.5 12h4" /></>,
  doctor: <><circle cx="12" cy="7" r="3.5" /><path d="M5 21c0-4 3-7 7-7s7 3 7 7" /><path d="M9 15v3a2 2 0 004 0" /></>,
  wheelchair: <><circle cx="10" cy="4" r="1.6" /><path d="M10 7v6h6l2 5" /><path d="M10 10h5" /><circle cx="10" cy="17" r="4" /></>,
  elder: <><circle cx="11" cy="4.5" r="2" /><path d="M11 7l-1 7 3 7" /><path d="M10 14l-3 7" /><path d="M11 9l4 2v10" /></>,
  boat: <><path d="M3 15h18l-3 4H6z" /><path d="M12 15V4l6 9h-6" /><path d="M2 21c2 0 2-1 4-1s2 1 4 1 2-1 4-1 2 1 4 1 2-1 4-1" /></>,
  fish: <><path d="M3 12c3-4 8-5 12-3l4-3v12l-4-3c-4 2-9 1-12-3z" /><circle cx="8" cy="11" r="0.8" /></>,
  key: <><circle cx="8" cy="14" r="4" /><path d="M11 11l8-8M16 6l2 2M14 8l2 2" /></>,
  shield: <><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z" /><path d="M9 12l2 2 4-4" /></>,
  mosque: <><path d="M6 21V12a6 6 0 0112 0v9" /><path d="M12 6V3" /><path d="M3 21V9M21 21V9" /><path d="M2 21h20" /><path d="M10 21v-4a2 2 0 014 0v4" /></>,
  book: <><path d="M4 5a2 2 0 012-2h13v16H6a2 2 0 00-2 2z" /><path d="M4 19V5" /><path d="M9 7h6" /></>,
  robot: <><rect x="5" y="8" width="14" height="11" rx="2" /><path d="M12 8V4" /><circle cx="12" cy="3.5" r="1" /><circle cx="9.5" cy="13" r="1.2" /><circle cx="14.5" cy="13" r="1.2" /><path d="M9 17h6" /></>,
  drone: <><circle cx="5" cy="6" r="2.5" /><circle cx="19" cy="6" r="2.5" /><path d="M7 7l3 3h4l3-3" /><rect x="9.5" y="10" width="5" height="4" rx="1" /><path d="M12 14v3" /></>,
  laptop: <><rect x="4" y="5" width="16" height="11" rx="1" /><path d="M2 19h20" /></>,
  wrench: <><path d="M15 4a5 5 0 00-6 6L3 16l2 3 3 0 6-6a5 5 0 006-6l-3 3-3-3z" /></>,
  rocket: <><path d="M12 15c-3-3-3-8 0-12 3 4 3 9 0 12z" /><path d="M9 12l-3 3 1 3 3-2M15 12l3 3-1 3-3-2" /><circle cx="12" cy="8" r="1.3" /></>,
  wifi: <><path d="M2 9a15 15 0 0120 0" /><path d="M5 12.5a10 10 0 0114 0" /><path d="M8.5 16a5 5 0 017 0" /><circle cx="12" cy="19" r="1" /></>,
  scale: <><path d="M12 3v18M5 21h14" /><path d="M5 7h14" /><path d="M5 7l-3 6a3 3 0 006 0zM19 7l-3 6a3 3 0 006 0z" /></>,
  globe: <><circle cx="12" cy="12" r="9" /><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18" /></>,
  halal: <><circle cx="12" cy="12" r="9" /><path d="M8 9v6M8 12h3M11 9v6M14 9l2 6M15 13h1.6" /></>,
  plane: <><path d="M10 14L3 12l1-2 7 1 5-6h2l-2 7 5 1v2l-6 1-3 5H10l1-5z" /></>,
  heart: <><path d="M12 20s-7-4.5-7-10a4 4 0 017-2.5A4 4 0 0119 10c0 5.5-7 10-7 10z" /></>,
  school: <><path d="M3 9l9-5 9 5-9 5z" /><path d="M7 11v5c2 2 8 2 10 0v-5" /></>,
  bike: <><circle cx="6" cy="16" r="3.5" /><circle cx="18" cy="16" r="3.5" /><path d="M6 16l4-7h5l3 7M10 9l2 7h-6" /></>,
  hands: <><path d="M4 14l4-4 3 3 3-3 6 6" /><path d="M4 14l5 5h6l5-4" /></>,
  shop: <><path d="M3 9l2-5h14l2 5" /><path d="M3 9h18v2a3 3 0 01-6 0 3 3 0 01-6 0 3 3 0 01-6 0z" /><path d="M5 13v8h14v-8" /></>,
  doc: <><path d="M6 3h9l4 4v14H6z" /><path d="M15 3v4h4" /><path d="M9 12h7M9 16h7" /></>,
  mic: <><rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5 11a7 7 0 0014 0M12 18v3" /></>,
  question: <><circle cx="12" cy="12" r="9" /><path d="M9.5 9a2.5 2.5 0 015 0c0 2-2.5 2-2.5 4" /><circle cx="12" cy="17" r="0.8" /></>,
  check: <><circle cx="12" cy="12" r="9" /><path d="M8 12l3 3 5-6" /></>,
  pin: <><path d="M12 21s-7-6.5-7-12a7 7 0 0114 0c0 5.5-7 12-7 12z" /><circle cx="12" cy="9" r="2.5" /></>,
  pipe: <><path d="M3 8h8a3 3 0 013 3v10" /><path d="M3 12h7v9" /><path d="M17 16s2 2.5 2 3.5a2 2 0 01-4 0c0-1 2-3.5 2-3.5z" /></>,
  dig: <><path d="M4 20l8-8" /><path d="M12 12l3-3 5 5-3 3z" /><path d="M2 21h8" /></>,
  link: <><path d="M10 14a4 4 0 006 0l3-3a4 4 0 00-6-6l-1 1" /><path d="M14 10a4 4 0 00-6 0l-3 3a4 4 0 006 6l1-1" /></>,
};

export type IconName = keyof typeof P;

export const Icon: React.FC<{ name: string; size?: number; color?: string; stroke?: number; style?: React.CSSProperties }> = ({ name, size = 48, color = C.gold, stroke = 1.6, style }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round" style={style}>
    {P[name] ?? P.doc}
  </svg>
);
