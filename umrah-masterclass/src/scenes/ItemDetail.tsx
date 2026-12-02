import React from 'react';
import { useCurrentFrame, Img, staticFile, interpolate } from 'remotion';
import { C, F } from '../theme';
import { Glass, Hud, CatBadge, NumOutline } from '../components/UI';
import { inP, reveal } from '../components/anim';
import { SIMS } from '../components/Simulations';
import { Item } from './Board';

/** Babak perincian satu perkara: tajuk + kategori + penerangan slaid + simulasi SVG (+ foto dari slaid) */
export const ItemDetail: React.FC<{ idx: number; item: Item; dur: number; width: number; photo?: string; compact?: boolean; simSpeed?: number }> = ({ idx, item, dur, width, photo, compact, simSpeed = 1 }) => {
  const f = useCurrentFrame();
  const Sim = SIMS[idx];
  const loop = idx === 2; // larangan: ulang kitaran supaya sentiasa hidup
  const p = loop ? ((Math.max(0, f - 12) / 200) % 1) : Math.min(1, interpolate(f, [12, Math.max(40, Math.min(dur - 10, 260 / simSpeed))], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const col = item.cat === 'rukun' ? C.rukun : C.wajib;
  return (
    <div style={{ width, display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 20, ...reveal(inP(f, 0, 14)) }}>
        <Hud>Perkara {idx + 1} / 7</Hud>
        <CatBadge c={item.cat} size={18} />
      </div>
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 22, ...reveal(inP(f, 4, 16)) }}>
        <NumOutline n={String(idx + 1).padStart(2, '0')} size={compact ? 64 : 84} color={col} />
        <div style={{ font: `800 ${compact ? 60 : 76}px/1.04 ${F.disp}`, color: '#fff', textShadow: `0 0 30px ${col}55` }}>{item.name}</div>
      </div>
      <div style={{ display: 'flex', gap: 22, alignItems: 'stretch' }}>
        <Glass style={{ flex: 1, padding: 10, ...reveal(inP(f, 8, 18)) }} glow={col} active>
          <div style={{ height: compact ? 440 : 470 }}><Sim p={p} t={f} /></div>
        </Glass>
        {photo && !compact && (
          <div style={{ width: 360, flex: 'none', position: 'relative', borderRadius: '180px 180px 24px 24px', overflow: 'hidden', border: '2px solid rgba(242,196,109,.7)', boxShadow: '0 0 50px rgba(242,196,109,.2)', ...reveal(inP(f, 14, 18)) }}>
            <Img src={staticFile(`img/${photo}`)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: photo === 'saie-atas.jpg' ? '78% 60%' : photo === 'mq-birali.jpg' ? '40% 60%' : '50% 40%', transform: `scale(${1 + f / 3000})` }} />
            <div style={{ position: 'absolute', left: 12, bottom: 12, font: `700 13px/1 ${F.hud}`, letterSpacing: '.12em', color: '#04121d', background: `linear-gradient(120deg,${C.emer},${C.gold})`, padding: '7px 11px', borderRadius: 99 }}>FOTO RUJUKAN</div>
          </div>
        )}
      </div>
      <div style={{ ...reveal(inP(f, 20, 16)), font: `600 ${compact ? 26 : 30}px/1.35 ${F.sans}`, color: C.ink, borderLeft: `5px solid ${C.gold}`, paddingLeft: 22 }}>{item.desc}</div>
    </div>
  );
};
