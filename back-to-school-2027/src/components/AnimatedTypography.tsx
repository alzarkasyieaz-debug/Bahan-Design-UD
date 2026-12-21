import React from 'react';
import { AbsoluteFill } from 'remotion';
import { C, env, GOLD_TEXT, prog, SANS, SERIF, easeOut, useLayout } from '../theme';

/** Editorial line (NOT a quotation): elegant serif italic, centred, mask reveal + soft blur-in,
 *  with a small gold ornament so it reads as the film's own voice, distinct from YB's subtitles. */
export const EditorialText: React.FC<{ t: number; t0: number; t1: number; text: string; y?: number }> = ({ t, t0, t1, text, y = 0 }) => {
  const { P } = useLayout();
  if (t < t0 - 0.1 || t > t1 + 0.1) return null;
  const o = env(t, t0, t1, 0.9, 0.7);
  const reveal = prog(t, t0, 1.4);
  const lines = text.split('\n');
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', transform: `translateY(${y}px)` }}>
      <div style={{ position: 'absolute', inset: 0, background: `radial-gradient(ellipse 60% 38% at 50% 50%, rgba(3,22,17,${0.55 * o}) 0%, rgba(0,0,0,0) 100%)` }} />
      <div style={{ opacity: o, textAlign: 'center', maxWidth: P ? 940 : undefined, filter: `blur(${(1 - reveal) * 6}px)` }}>
        <Ornament w={160 * prog(t, t0 + 0.2, 1.2)} />
        {lines.map((l, i) => (
          <div key={i} style={{ fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: P ? 66 : 70, lineHeight: 1.18, color: C.white,
            textShadow: '0 2px 24px rgba(0,0,0,0.65)', letterSpacing: 0.5 + (1 - reveal) * 4,
            clipPath: `inset(0 ${100 - Math.min(100, prog(t, t0 + i * 0.35, 1.3) * 100)}% 0 0)` }}>{l}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
export const Ornament: React.FC<{ w: number }> = ({ w }) => (
  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 14, marginBottom: 18, height: 16 }}>
    <div style={{ width: w, height: 1.5, background: `linear-gradient(90deg, rgba(0,0,0,0), ${C.gold})` }} />
    <div style={{ width: 11, height: 11, border: `1.5px solid ${C.gold}`, transform: 'rotate(45deg)' }} />
    <div style={{ width: w, height: 1.5, background: `linear-gradient(90deg, ${C.gold}, rgba(0,0,0,0))` }} />
  </div>
);

/** Kinetic keyword taken from YB's own words, timed to the moment he says it. Letter-staggered mask rise. */
export const KineticKeyword: React.FC<{ t: number; at: number; dur: number; text: string; sub?: string | null; pos: string }> = ({ t, at, dur, text, sub, pos }) => {
  const { W, P } = useLayout();
  const t0 = at - 0.12, t1 = at + dur;
  if (t < t0 || t > t1 + 0.05) return null;
  const o = env(t, t0, t1, 0.25, 0.45);
  if (P) pos = 'center';
  const fs = P ? Math.min(76, Math.floor(900 / text.length)) : 84, lh = Math.round(fs * 1.15);
  const x = pos === 'left' ? 140 : pos === 'right' ? W - 140 : W / 2;
  const align = pos === 'left' ? 'flex-start' : pos === 'right' ? 'flex-end' : 'center';
  const ln = prog(t, t0 + 0.1, 0.8);
  return (
    <div style={{ position: 'absolute', top: P ? 1200 : 150, left: pos === 'left' ? x : undefined, right: pos === 'right' ? W - x : undefined,
      width: pos === 'center' ? W : undefined, display: 'flex', flexDirection: 'column', alignItems: align, opacity: o,
      ...(P ? { padding: '22px 0 26px', background: 'linear-gradient(90deg, rgba(3,26,20,0) 0%, rgba(3,26,20,0.62) 22%, rgba(3,26,20,0.62) 78%, rgba(3,26,20,0) 100%)' } : {}) }}>
      <div style={{ display: 'flex', filter: 'drop-shadow(0 6px 24px rgba(0,0,0,0.55))' }}>
        {text.split('').map((ch, i) => {
          const p = prog(t, t0 + i * 0.03, 0.5, easeOut);
          return (
            <span key={i} style={{ display: 'inline-block', overflow: 'hidden', height: lh }}>
              <span style={{ display: 'inline-block', fontFamily: SANS, fontWeight: 800, fontSize: fs, letterSpacing: P ? 3 : 6, lineHeight: `${lh}px`,
                transform: `translateY(${(1 - p) * lh}px)`, whiteSpace: 'pre', ...GOLD_TEXT }}>{ch}</span>
            </span>
          );
        })}
      </div>
      <div style={{ height: 2, width: (P ? 360 : 420) * ln, marginTop: 8, background: `linear-gradient(90deg, ${C.gold}, rgba(217,191,131,0))`,
        transform: pos === 'right' ? 'scaleX(-1)' : undefined }} />
      {sub ? <div style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 34, textAlign: 'center', maxWidth: P ? 900 : undefined, color: C.goldLight, marginTop: 10,
        textShadow: '0 2px 12px rgba(0,0,0,0.7)', opacity: prog(t, t0 + 0.4, 0.6) }}>{sub}</div> : null}
    </div>
  );
};

/** Sequential role words (DOKTOR · PAKAR · ENGINEER · LAWYER · CIKGU) popping in on the exact spoken word. */
export const RoleRow: React.FC<{ t: number; items: { t: number; text: string }[]; t1: number }> = ({ t, items, t1 }) => {
  const { W, P } = useLayout();
  const t0 = items[0].t - 0.1;
  if (t < t0 || t > t1 + 0.6) return null;
  const o = env(t, t0, t1 + 0.6, 0.2, 0.6);
  return (
    <div style={{ position: 'absolute', top: P ? 1200 : 170, width: W, padding: P ? '0 60px' : 0, boxSizing: 'border-box', display: 'flex', flexWrap: 'wrap', rowGap: 26, justifyContent: 'center', alignItems: 'center', gap: P ? 20 : 26, opacity: o,
      ...(P ? { paddingTop: 24, paddingBottom: 24, background: 'linear-gradient(90deg, rgba(3,26,20,0) 0%, rgba(3,26,20,0.6) 20%, rgba(3,26,20,0.6) 80%, rgba(3,26,20,0) 100%)' } : {}) }}>
      {items.map((it, i) => {
        const p = prog(t, it.t - 0.08, 0.35);
        return (
          <React.Fragment key={i}>
            {i > 0 && <div style={{ width: 10, height: 10, transform: 'rotate(45deg)', background: C.gold, opacity: p }} />}
            <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: P ? 50 : 58, letterSpacing: P ? 3 : 4, color: C.white, opacity: p,
              transform: `translateY(${(1 - p) * 30}px) scale(${0.9 + 0.1 * p})`, textShadow: '0 4px 20px rgba(0,0,0,0.7)',
              borderBottom: `3px solid ${C.gold}`, paddingBottom: 6 }}>{it.text}</div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

/** Wide statement band (e.g. "SELAMAT KEMBALI KE SEKOLAH") with geometric frame lines. */
export const StatementBand: React.FC<{ t: number; at: number; dur: number; text: string; top?: number }> = ({ t, at, dur, text, top = 120 }) => {
  const { W, P } = useLayout();
  const t0 = at - 0.15, t1 = at + dur;
  if (t < t0 || t > t1) return null;
  const o = env(t, t0, t1, 0.35, 0.5), w = prog(t, t0, 0.9);
  if (P) top = 1180;
  return (
    <div style={{ position: 'absolute', top, width: W, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o }}>
      <div style={{ width: (P ? 860 : 900) * w, height: 1.5, background: `linear-gradient(90deg, rgba(0,0,0,0), ${C.gold}, rgba(0,0,0,0))` }} />
      <div style={{ padding: P ? '18px 40px' : '18px 54px', textAlign: 'center', maxWidth: P ? 1000 : undefined, background: `linear-gradient(90deg, rgba(5,54,43,0), rgba(5,54,43,0.78), rgba(5,54,43,0))`,
        clipPath: `inset(0 ${(1 - w) * 50}% 0 ${(1 - w) * 50}%)` }}>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: P ? 64 : 66, lineHeight: 1.2, letterSpacing: P ? 4 : 7, ...GOLD_TEXT }}>{text}</div>
      </div>
      <div style={{ width: (P ? 860 : 900) * w, height: 1.5, background: `linear-gradient(90deg, rgba(0,0,0,0), ${C.gold}, rgba(0,0,0,0))` }} />
    </div>
  );
};
