// Edit Decision List: julat masa sumber (saat) yang dikekalkan selepas "intelligent jump cut"
// (jeda senyap panjang dibuang; tiada perkataan dipotong). Dijana oleh scripts/build_data.py
import edlJson from './edl.json';
import { FPS } from '../theme';

export type Piece = { s: number; e: number; out: number; frames: number; srcFrame: number };
const raw = edlJson as { s: number; e: number }[];

export const COVER_FRAMES = 3 * FPS; // cover video (reka bentuk thumbnail) di awal video
export const OPEN_FRAMES = COVER_FRAMES + 12 * FPS;  // bingkai bermula penceramah = cover + pembukaan sinematik
export const CROSS = 0;

let acc = OPEN_FRAMES;
export const PIECES: Piece[] = raw.map((r) => {
  const srcFrame = Math.round(r.s * FPS);
  const frames = Math.round(r.e * FPS) - srcFrame;
  const p = { s: r.s, e: r.e, out: acc, frames, srcFrame };
  acc += frames;
  return p;
});
export const SPEECH_END = acc;            // bingkai output tamat penceramah

/** saat sumber → bingkai output (jika jatuh dalam jurang yang dibuang, ke awal kepingan seterusnya) */
export const srcToOut = (t: number): number => {
  for (const p of PIECES) {
    if (t < p.s) return p.out;
    if (t <= p.e) return p.out + Math.round((t - p.s) * FPS);
  }
  return SPEECH_END;
};
/** bingkai output → saat sumber (untuk sari kata) ; -1 jika bukan dalam ucapan */
export const outToSrc = (f: number): number => {
  for (const p of PIECES) if (f >= p.out && f < p.out + p.frames) return p.s + (f - p.out) / FPS;
  return -1;
};
