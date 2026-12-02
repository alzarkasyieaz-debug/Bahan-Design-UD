// ====== SMART SLIDE MAPPING / GARIS MASA VISUAL ======
// Data sebenar dalam timeline.json (disunting manusia / dijana). Semua masa = SAAT RAKAMAN SUMBER;
// enjin menukar ke masa output selepas jump cut, jadi grafik sentiasa mengikut ucapan sebenar.
import { Cat } from '../components/UI';
import tl from './timeline.json';
export type Layout = 'A' | 'B' | 'C' | 'D' | 'E' | 'F';
export type Scene =
  | { kind: 'none' }
  | { kind: 'board'; active?: number; filter?: Cat | null; legend?: number; title?: string; hud?: string }
  | { kind: 'item'; idx: number; speed?: number }
  | { kind: 'compare'; rukunAt: number; wajibAt: number }
  | { kind: 'niat' }
  | { kind: 'miqat'; pins: number[]; makaniAt: number; zamaniAt: number }
  | { kind: 'dalil'; recite: [number, number]; words: number[] }
  | { kind: 'broll'; img: string; caption: string };
export type Seg = { s: number; e: number; layout: Layout; scene: Scene; note?: string };

export const SEGS = tl.segs as Seg[];
export const REVEAL: number[] = tl.reveal;
export const LOWER_THIRD = tl.lower_third as [number, number];
export const MARKERS: string[] = tl.markers;
export const markerAt = (t: number) => { let k = 0; (tl.marker_t as number[]).forEach((m, i) => { if (t >= m) k = i; }); return k; };
export const NIAT_WORDS: number[] = tl.niat_words;
export const NIAT_WORDS2: number[] = tl.niat_words2;
export const SFX = tl.sfx as { t: number; k: 'whoosh' | 'chime' }[];
