import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { AnimatedCounter } from '../components/AnimatedCounter';
import { InfographicCard } from '../components/InfographicCard';
import { MediaTag, Reveal, SceneHeader, SourceTag, StatusBadge, clamp } from '../components/core';
import { HousingRise } from '../components/Illustrations';
import { S08 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const ICONS = ['key', 'shield', 'coins', 'scale'];

export const Scene08: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [10, 200], [0, 1], clamp);
  return (
    <Shell dur={dur}>
      <SceneHeader no={8} title="Perumahan Mampu Milik" />
      <div style={{ position: 'absolute', left: 0, top: 250 }}>
        <HousingRise progress={progress} />
        <MediaTag kind="ilustrasi" style={{ left: 120, top: 10 }} />
      </div>
      <div style={{ position: 'absolute', left: 980, top: 230 }}>
        <AnimatedCounter value={S08.quota} at={20} dur={40} suffix="%" size={190} color={C.gold} font={F.body} />
        <Reveal at={40} dy={20}>
          <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 26, color: C.ivory, width: 820, lineHeight: 1.3 }}>
            Cadangan kuota mandatori rumah mampu milik dalam projek perumahan swasta
          </div>
        </Reveal>
        <Reveal at={60} dy={20}>
          <div style={{ display: 'inline-block', marginTop: 18, padding: '10px 22px', border: `2px solid ${C.gold}`, borderRadius: 10, fontFamily: F.head, fontWeight: 800, fontSize: 36, color: C.goldSoft, letterSpacing: 2 }}>
            HARGA {S08.price}
          </div>
        </Reveal>
        <div style={{ display: 'grid', gridTemplateColumns: '400px 400px', gap: 16, marginTop: 30 }}>
          {S08.cards.map((t, i) => (
            <InfographicCard key={t} icon={ICONS[i]} title={t} at={90 + i * 10} width={400} compact index={i} />
          ))}
        </div>
      </div>
      <StatusBadge status={S08.status} at={150} style={{ position: 'absolute', left: 110, top: 850 }} />
      <SourceTag text={S08.source} at={40} y={918} />
    </Shell>
  );
};
