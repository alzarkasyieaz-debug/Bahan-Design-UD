import React from 'react';
import { C, prog, SANS, useLayout } from '../theme';

export type Sub = { t0: number; t1: number; text: string; who: string };
/** Bottom subtitles: Montserrat, white, soft dark box, gold highlight on *keywords*, max two lines,
 *  quick rise-in. Non-YB lines carry a small speaker label (e.g. "HADIRIN"). */
export const SubtitleSystem: React.FC<{ t: number; subs: Sub[] }> = ({ t, subs }) => {
  const { W, P } = useLayout();
  const s = subs.find((x) => t >= x.t0 && t < x.t1);
  if (!s) return null;
  const pin = prog(t, s.t0, 0.22), pout = 1 - prog(t, s.t1 - 0.12, 0.12);
  const o = Math.min(pin, pout);
  const parts = s.text.split(/(\*[^*]+\*)/g);
  return (
    <div style={{ position: 'absolute', bottom: P ? 330 : 64, width: W, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o,
      transform: `translateY(${(1 - pin) * 14}px)` }}>
      {s.who !== 'YB' && (
        <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 20, letterSpacing: 4, color: C.gold, marginBottom: 6,
          textShadow: '0 1px 6px rgba(0,0,0,0.8)' }}>{s.who.toUpperCase()}</div>
      )}
      <div style={{ background: 'rgba(2,14,11,0.52)', borderRadius: 10, padding: '10px 26px', maxWidth: P ? 960 : 1500, textAlign: 'center',
        fontFamily: SANS, fontWeight: 600, fontSize: P ? 42 : 40, lineHeight: 1.32, color: C.white, whiteSpace: 'pre-line',
        textShadow: '0 2px 6px rgba(0,0,0,0.65)' }}>
        {parts.map((p, i) => p.startsWith('*') ? <span key={i} style={{ color: '#EBD293' }}>{p.slice(1, -1)}</span> : <span key={i}>{p}</span>)}
      </div>
    </div>
  );
};
