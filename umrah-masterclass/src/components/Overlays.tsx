import React from 'react';
import { useCurrentFrame, interpolate } from 'remotion';
import { C, F } from '../theme';
import { inP, outP, reveal } from './anim';

/** Sistem kemajuan pembelajaran: modul · subtopik · slaid · bar kemajuan + penanda topik */
export const ProgressHud: React.FC<{
  module: string; topic: string; slideNo: number; slideTotal: number; markers: string[]; active: number; progress: number; opacity?: number;
}> = ({ module, topic, slideNo, slideTotal, markers, active, progress, opacity = 1 }) => (
  <div style={{ position: 'absolute', left: 60, right: 60, top: 26, height: 54, display: 'flex', alignItems: 'center', gap: 22, opacity, zIndex: 20 }}>
    <div style={{ font: `700 17px/1 ${F.hud}`, letterSpacing: '.2em', color: C.emer, whiteSpace: 'nowrap' }}>{module}</div>
    <div style={{ width: 1, height: 26, background: C.line2 }} />
    <div style={{ font: `700 19px/1 ${F.disp}`, color: C.ink, whiteSpace: 'nowrap' }}>{topic}</div>
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: 7 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        {markers.map((m, i) => (
          <span key={m} style={{ font: `700 13px/1 ${F.hud}`, letterSpacing: '.08em', color: i === active ? C.gold : i < active ? C.emer : 'rgba(182,194,220,.55)', textTransform: 'uppercase' }}>{i < active ? '✓ ' : ''}{m}</span>
        ))}
      </div>
      <div style={{ height: 6, borderRadius: 99, background: 'rgba(255,255,255,.1)', overflow: 'hidden' }}>
        <div style={{ width: `${progress * 100}%`, height: '100%', background: `linear-gradient(90deg,${C.emer},${C.gold})`, boxShadow: `0 0 12px ${C.emer}` }} />
      </div>
    </div>
  </div>
);

/** Lower third animasi — nama & organisasi daripada slaid asal (tiada gelaran direka) */
export const LowerThird: React.FC<{ at: number; dur: number; name: string; role: string; org: string }> = ({ at, dur, name, role, org }) => {
  const f = useCurrentFrame();
  const p = inP(f, at, 18) * outP(f, at + dur - 14, 14);
  if (p <= 0) return null;
  const bar = inP(f, at, 24);
  return (
    <div style={{ position: 'absolute', left: 80, bottom: 210, display: 'flex', alignItems: 'stretch', gap: 0, opacity: p, transform: `translateX(${(1 - p) * -40}px)`, zIndex: 25 }}>
      <div style={{ width: 8, background: `linear-gradient(${C.gold},${C.emer})`, boxShadow: `0 0 20px ${C.gold}`, transform: `scaleY(${bar})`, transformOrigin: 'top' }} />
      <div style={{ background: 'linear-gradient(90deg,rgba(8,17,49,.94),rgba(8,17,49,.72))', backdropFilter: 'blur(10px)', padding: '18px 30px 18px 24px', borderTop: `1px solid ${C.line2}`, borderBottom: `1px solid ${C.line2}`, clipPath: `inset(0 ${(1 - bar) * 100}% 0 0)` }}>
        <div style={{ font: `800 34px/1.1 ${F.disp}`, color: '#fff' }}>{name}</div>
        <div style={{ font: `600 20px/1.3 ${F.sans}`, color: C.gold, marginTop: 6 }}>{role}</div>
        <div style={{ font: `700 15px/1 ${F.hud}`, letterSpacing: '.2em', color: C.emer, marginTop: 8, textTransform: 'uppercase' }}>{org}</div>
      </div>
    </div>
  );
};

/** Sari kata pintar: maks 2 baris, kata kunci emas, kata semasa diserlahkan */
export type SubWord = { w: string; s: number; e: number; k?: boolean };
export type SubCue = { s: number; e: number; words: SubWord[]; lines: number[] };
export const Subtitles: React.FC<{ cues: SubCue[]; t: number; bottom?: number; maxWidth?: number; left?: number }> = ({ cues, t, bottom = 46, maxWidth = 1500, left }) => {
  const cue = cues.find((c) => t >= c.s && t < c.e + 0.15);
  if (!cue) return null;
  const p = Math.min(1, (t - cue.s) / 0.18);
  const rows: SubWord[][] = [];
  cue.words.forEach((w, i) => { const r = cue.lines[i] ?? 0; (rows[r] = rows[r] || []).push(w); });
  return (
    <div style={{ position: 'absolute', left: left ?? 0, right: left !== undefined ? undefined : 0, bottom, display: 'flex', justifyContent: 'center', zIndex: 30, pointerEvents: 'none' }}>
      <div style={{ maxWidth, padding: '12px 26px', borderRadius: 16, background: 'rgba(4,8,24,.72)', border: '1px solid rgba(242,196,109,.25)', backdropFilter: 'blur(8px)', textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 10}px)` }}>
        {rows.map((r, ri) => (
          <div key={ri} style={{ font: `600 38px/1.3 ${F.sans}`, color: '#fff', textShadow: '0 2px 8px rgba(0,0,0,.6)', whiteSpace: 'nowrap' }}>
            {r.map((w, i) => {
              const now = t >= w.s && t < w.e + 0.05;
              return <span key={i} style={{ color: w.k ? C.gold : now ? '#fff' : 'rgba(255,255,255,.92)', fontWeight: w.k ? 800 : 600, textShadow: now ? `0 0 14px ${w.k ? C.gold : C.emer}` : undefined }}>{w.w} </span>;
            })}
          </div>
        ))}
      </div>
    </div>
  );
};

export const Reveal: React.FC<{ at: number; d?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ at, d = 14, children, style }) => {
  const f = useCurrentFrame();
  return <div style={{ ...reveal(inP(f, at, d)), ...style }}>{children}</div>;
};

export const fadeEdges = (f: number, dur: number, d = 10) =>
  interpolate(f, [0, d, dur - d, dur], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
