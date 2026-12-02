import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, F } from '../theme';
import { Glass, Hud, SheenTitle, CatBadge, NumOutline, Cat } from '../components/UI';
import { inP, pop, reveal } from '../components/anim';
import { SIMS } from '../components/Simulations';

export type Item = { name: string; cat: Cat; desc: string };

/**
 * Papan "Tujuh perkara utama" — kad slaid asal, dengan progressive reveal mengikut
 * bingkai pendedahan (`shownAt[i]`) dan penyerlahan perkara yang sedang diterangkan.
 * `compact` digunakan dalam LAYOUT B (65% skrin).
 */
export const Board: React.FC<{ items: Item[]; shownAt: number[]; active: number; width: number; filter?: Cat | null; hud?: string; title?: string; legendAt?: number }> = ({ items, shownAt, active, width, filter = null, hud = 'Rukun & Wajib Umrah', title = 'Tujuh perkara utama', legendAt }) => {
  const f = useCurrentFrame();
  const cols = width > 1500 ? 7 : 4;
  const gap = 18;
  const cw = (width - gap * (cols - 1)) / cols;
  return (
    <div style={{ width, display: 'flex', flexDirection: 'column', gap: 22 }}>
      <div style={reveal(inP(f, 0, 16))}><Hud>{hud}</Hud></div>
      <div style={reveal(inP(f, 4, 18))}><SheenTitle size={cols === 7 ? 66 : 58}>{title}</SheenTitle></div>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap }}>
        {items.map((it, i) => {
          const s = pop(f, shownAt[i]);
          const on = f >= shownAt[i];
          const isAct = i === active;
          const dim = filter && it.cat !== filter;
          const col = it.cat === 'rukun' ? C.rukun : C.wajib;
          return (
            <div key={it.name} style={{ width: cw, opacity: on ? (dim ? 0.25 : 1) * Math.min(1, s * 1.4) : 0.12, filter: on ? 'none' : 'blur(3px)', transform: `translateY(${(1 - Math.min(1, s)) * 24}px) scale(${isAct ? 1.04 : 1})`, transition: 'none' }}>
              <Glass active={isAct} glow={col} style={{ minHeight: cols === 7 ? 210 : 150, padding: '18px 18px', gap: 10 }}>
                <NumOutline n={String(i + 1).padStart(2, '0')} size={cols === 7 ? 40 : 34} />
                <div style={{ font: `700 ${cols === 7 ? 27 : 28}px/1.15 ${F.disp}`, color: '#fff', flex: 1 }}>{it.name}</div>
                <CatBadge c={it.cat} size={cols === 7 ? 17 : 17} />
                {isAct && <div style={{ position: 'absolute', left: 12, right: 12, bottom: -2, height: 4, borderRadius: 4, background: col, boxShadow: `0 0 16px ${col}` }} />}
              </Glass>
            </div>
          );
        })}
      </div>
      {active >= 0 && f >= shownAt[active] && cols === 4 && (() => {
        const it = items[active]; const Sim = SIMS[active]; const col = it.cat === 'rukun' ? C.rukun : C.wajib;
        const lf = f - shownAt[active];
        return (
          <div style={{ ...reveal(inP(f, shownAt[active] + 6, 16)), display: 'flex', gap: 20, alignItems: 'stretch' }}>
            <Glass active glow={col} style={{ width: 520, padding: 6 }}><div style={{ height: 290 }}><Sim p={Math.min(1, lf / 200)} t={lf} /></div></Glass>
            <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: 14, justifyContent: 'center' }}>
              <Hud size={16} color={col}>Fokus · Perkara {active + 1}</Hud>
              <div style={{ font: `800 44px/1.1 ${F.disp}`, color: '#fff' }}>{it.name}</div>
              <div style={{ font: `600 25px/1.4 ${F.sans}`, color: C.ink, borderLeft: `4px solid ${C.gold}`, paddingLeft: 16 }}>{it.desc}</div>
            </div>
          </div>
        );
      })()}
      {legendAt !== undefined && (
        <div style={{ ...reveal(inP(f, legendAt, 16)), display: 'flex', gap: 18 }}>
          <Legend c="rukun" text="Rukun: tinggal = umrah tidak sah" />
          <Legend c="wajib" text="Wajib: tinggal = dikenakan dam" />
        </div>
      )}
    </div>
  );
};

const Legend: React.FC<{ c: Cat; text: string }> = ({ c, text }) => (
  <div style={{ display: 'flex', alignItems: 'center', gap: 14, padding: '12px 18px', borderRadius: 14, background: 'rgba(14,26,64,.7)', border: `1.5px solid ${c === 'rukun' ? C.rukun : C.wajib}55` }}>
    <CatBadge c={c} size={16} />
    <span style={{ font: `600 22px/1.2 ${F.sans}`, color: C.ink }}>{text}</span>
  </div>
);
