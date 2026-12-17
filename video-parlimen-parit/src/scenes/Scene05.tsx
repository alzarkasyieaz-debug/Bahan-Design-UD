import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { InfographicCard } from '../components/InfographicCard';
import { Glass, MediaTag, Reveal, SceneHeader, SourceTag, StatusBadge, clamp } from '../components/core';
import { VillageIso } from '../components/Illustrations';
import { S05 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const ICONS = ['road', 'water', 'lamp', 'house', 'land', 'chart'];

export const Scene05: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [20, 260], [0, 1], clamp);
  return (
    <Shell dur={dur}>
      <SceneHeader no={5} title="Pembangunan Masyarakat Orang Asli" />
      <div style={{ position: 'absolute', left: -40, top: 240 }}>
        <VillageIso progress={progress} />
        <MediaTag kind="ilustrasi" style={{ left: 150, top: 20 }} />
      </div>
      <div style={{ position: 'absolute', left: 1000, top: 250 }}>
        <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 18, letterSpacing: 3, color: C.gold, marginBottom: 14 }}>4 KAMPUNG DISEBUT SECARA KHUSUS</div>
        <div style={{ display: 'grid', gridTemplateColumns: '400px 400px', gap: 16 }}>
          {S05.villages.map((v, i) => (
            <Reveal key={v} at={25 + i * 10} scale>
              <Glass style={{ padding: '18px 22px', display: 'flex', alignItems: 'center', gap: 16 }}>
                <span style={{ fontFamily: F.title, fontWeight: 700, fontSize: 42, color: C.gold, width: 40 }}>{i + 1}</span>
                <span style={{ fontFamily: F.head, fontWeight: 700, fontSize: 24, color: C.ivory }}>{v}</span>
              </Glass>
            </Reveal>
          ))}
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '400px 400px', gap: 14, marginTop: 30 }}>
          {S05.needs.map((t, i) => (
            <InfographicCard key={t} icon={ICONS[i]} title={t} at={90 + i * 10} width={400} compact index={i} />
          ))}
        </div>
      </div>
      <StatusBadge status={S05.status} at={200} style={{ position: 'absolute', left: 110, top: 850 }} />
      <SourceTag text={S05.source} at={40} y={918} x={110} />
    </Shell>
  );
};
