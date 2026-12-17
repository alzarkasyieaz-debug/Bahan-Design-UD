import React from 'react';
import { useCurrentFrame } from 'remotion';
import { Icon } from '../components/Icons';
import { StatusTracker } from '../components/StatusTracker';
import { Glass, Reveal, useSpring } from '../components/core';
import { S13 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const ICONS = ['mic', 'question', 'paddy', 'road', 'hospital', 'hands', 'rocket', 'people'];

export const Scene13: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const t = useSpring(4, 16);
  return (
    <Shell dur={dur} hue="charcoal" zoom={[1.06, 1.0]}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 70, textAlign: 'center', opacity: t, transform: `translateY(${(1 - t) * -30}px)` }}>
        <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 84, letterSpacing: 18, color: C.gold, textShadow: '0 0 40px rgba(212,175,55,0.5)' }}>{S13.title}</div>
        <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 26, letterSpacing: 8, color: C.ivory }}>{S13.subtitle}</div>
      </div>
      <div style={{ position: 'absolute', left: 110, top: 270, display: 'grid', gridTemplateColumns: 'repeat(4, 410px)', gap: 20 }}>
        {S13.modules.map((m, i) => (
          <Reveal key={m.name} at={14 + i * 6} scale>
            <Glass style={{ height: 180, padding: '18px 22px', boxSizing: 'border-box', position: 'relative', overflow: 'hidden' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                <Icon name={ICONS[i]} size={40} />
                <div style={{ fontFamily: F.head, fontWeight: 800, fontSize: 24, color: C.ivory }}>{m.name}</div>
              </div>
              <div style={{ position: 'absolute', left: 30, bottom: 26 }}>
                <StatusTracker stages={S13.stages} reached={m.stage} at={40 + i * 6} width={340} compact />
              </div>
              <div style={{ position: 'absolute', right: 18, top: 16, fontFamily: F.body, fontSize: 14, color: 'rgba(248,250,252,0.5)' }}>MODUL {String(i + 1).padStart(2, '0')}</div>
              <div style={{ position: 'absolute', left: 0, right: 0, top: `${((frame * 1.5 + i * 30) % 220) - 20}px`, height: 2, background: 'rgba(212,175,55,0.25)' }} />
            </Glass>
          </Reveal>
        ))}
      </div>
      <Reveal at={70} style={{ position: 'absolute', left: 210, top: 690 }}>
        <StatusTracker stages={S13.stages} reached={0} at={80} width={1500} />
      </Reveal>
      <Reveal at={120} dy={10} style={{ position: 'absolute', left: 110, top: 900, width: 1700 }}>
        <div style={{ fontFamily: F.body, fontSize: 20, fontStyle: 'italic', color: C.goldSoft, textAlign: 'center' }}>{S13.note}</div>
      </Reveal>
    </Shell>
  );
};
