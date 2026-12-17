import React from 'react';
import { useCurrentFrame } from 'remotion';
import { Icon } from '../components/Icons';
import { Glass, MediaTag, Reveal, SceneHeader, SourceTag } from '../components/core';
import { HospitalIso } from '../components/Illustrations';
import { S06 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const Panel: React.FC<{ title: string; items: string[]; at: number; icon: string }> = ({ title, items, at, icon }) => (
  <Reveal at={at} dx={60} dy={0}>
    <Glass style={{ width: 760, padding: '22px 28px', boxSizing: 'border-box' }} glow>
      <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
        <Icon name={icon} size={40} />
        <div style={{ fontFamily: F.head, fontWeight: 800, fontSize: 30, color: C.ivory, letterSpacing: 1 }}>{title.toUpperCase()}</div>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px 24px', marginTop: 16 }}>
        {items.map((t, i) => (
          <Reveal key={t} at={at + 12 + i * 7} dy={16}>
            <div style={{ display: 'flex', gap: 10, fontFamily: F.body, fontSize: 22, color: 'rgba(248,250,252,0.9)' }}>
              <span style={{ color: C.gold }}>◆</span>
              {t}
            </div>
          </Reveal>
        ))}
      </div>
    </Glass>
  </Reveal>
);

export const Scene06: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  return (
    <Shell dur={dur} hue="charcoal">
      <SceneHeader no={6} title="Kesihatan & Kemudahan Perubatan" />
      <div style={{ position: 'absolute', left: 20, top: 260 }}>
        <HospitalIso />
        <MediaTag kind="ilustrasi" style={{ left: 120, top: 0 }} />
      </div>
      {['ambulance', 'doctor', 'elder', 'wheelchair'].map((n, i) => (
        <Reveal key={n} at={40 + i * 8} style={{ position: 'absolute', left: 120 + i * 140, top: 840 + Math.sin(frame / 15 + i) * 6 }}>
          <div style={{ width: 100, height: 100, borderRadius: 50, background: 'rgba(4,120,87,0.35)', border: `1px solid ${C.glassBorder}`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Icon name={n} size={52} color={C.ivory} />
          </div>
        </Reveal>
      ))}
      <div style={{ position: 'absolute', left: 1020, top: 250, display: 'flex', flexDirection: 'column', gap: 26 }}>
        <Panel title={S06.hospital.title} items={S06.hospital.items} at={30} icon="hospital" />
        <Panel title={S06.clinic.title} items={S06.clinic.items} at={110} icon="heart" />
      </div>
      <Reveal at={200} style={{ position: 'absolute', left: 1020, top: 790 }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: 12, padding: '12px 22px', borderRadius: 40, border: '1.5px solid #E5B84B', background: 'rgba(5,46,36,0.75)', fontFamily: F.head, fontWeight: 700, fontSize: 21, color: C.ivory }}>
          <span style={{ width: 12, height: 12, borderRadius: 6, background: '#E5B84B' }} />
          STATUS: {S06.status}
        </div>
      </Reveal>
      <SourceTag text={S06.source} at={40} y={918} x={1020} />
    </Shell>
  );
};
