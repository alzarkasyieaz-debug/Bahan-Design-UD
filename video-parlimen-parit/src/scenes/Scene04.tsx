import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { AnimatedCounter } from '../components/AnimatedCounter';
import { AnimatedMap } from '../components/AnimatedMap';
import { InfographicCard } from '../components/InfographicCard';
import { Glass, MediaTag, Reveal, SceneHeader, SourceTag, StatusBadge, clamp } from '../components/core';
import { FloodScene } from '../components/Illustrations';
import { S04 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const ASK_ICONS = ['pipe', 'water', 'dig', 'link'];

export const Scene04: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const level = interpolate(frame, [40, 220], [0, 1], clamp);
  return (
    <Shell dur={dur} hue="charcoal">
      <SceneHeader no={4} title="Banjir & Infrastruktur" />
      <Glass style={{ position: 'absolute', left: 90, top: 250, width: 820, height: 560, overflow: 'hidden', padding: 0 }}>
        <AnimatedMap width={820} height={560} stops={[{ at: 0, target: 'perak', pad: 1.2 }, { at: 45, target: 'parit', pad: 1.25 }]} pins={S04.places} pinsAt={60} showLabels={false} trails={false} />
        <div style={{ position: 'absolute', left: 24, top: 18, fontFamily: F.title, fontWeight: 700, fontSize: 24, letterSpacing: 4, color: C.goldSoft }}>P069 PARIT</div>
        <div style={{ position: 'absolute', left: 24, bottom: 14, fontFamily: F.body, fontSize: 15, color: 'rgba(248,250,252,0.6)' }}>{S04.mapNote}</div>
      </Glass>
      <div style={{ position: 'absolute', left: 950, top: 255, width: 360 }}>
        <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 16, letterSpacing: 3, color: C.gold, marginBottom: 10 }}>KAWASAN DIBANGKITKAN</div>
        {S04.places.map((p, i) => (
          <Reveal key={p.name} at={60 + i * 8} dx={-30} dy={0}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '9px 0', borderBottom: '1px solid rgba(248,250,252,0.08)', fontFamily: F.body, fontSize: 22, color: C.ivory }}>
              <span style={{ width: 10, height: 10, borderRadius: 5, background: '#5FC8F0', boxShadow: '0 0 10px #5FC8F0' }} />
              {p.name}
            </div>
          </Reveal>
        ))}
      </div>
      <div style={{ position: 'absolute', left: 1300, top: 200 }}>
        <div style={{ transform: 'scale(0.66)', transformOrigin: 'top left' }}>
          <FloodScene level={level} />
        </div>
        <MediaTag kind="ilustrasi" style={{ left: 20, top: 40 }} />
      </div>
      <Reveal at={150} style={{ position: 'absolute', left: 1340, top: 620 }}>
        <Glass style={{ width: 480, padding: '20px 26px', boxSizing: 'border-box' }} glow>
          <AnimatedCounter value={S04.evacuated} at={160} dur={50} size={88} color={C.goldSoft} />
          <div style={{ fontFamily: F.head, fontWeight: 800, fontSize: 24, color: C.ivory, letterSpacing: 2 }}>PENDUDUK DIPINDAHKAN</div>
          <div style={{ fontFamily: F.body, fontSize: 19, color: 'rgba(248,250,252,0.78)', marginTop: 6 }}>{S04.date} · {S04.pps}</div>
        </Glass>
      </Reveal>
      <div style={{ position: 'absolute', left: 90, top: 825, display: 'flex', gap: 18 }}>
        {S04.asks.map((t, i) => (
          <InfographicCard key={t} icon={ASK_ICONS[i]} title={t} at={240 + i * 10} width={i === 3 ? 520 : 300} compact index={i} />
        ))}
      </div>
      <StatusBadge status={S04.status} at={280} style={{ position: 'absolute', right: 100, top: 110 }} />
      <SourceTag text={S04.source} at={40} y={935} />
    </Shell>
  );
};
