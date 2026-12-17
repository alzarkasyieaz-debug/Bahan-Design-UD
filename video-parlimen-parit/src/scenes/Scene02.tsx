import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { AnimatedCounter } from '../components/AnimatedCounter';
import { Glass, MediaSlot, MediaTag, Reveal, SceneHeader, SourceTag, clamp } from '../components/core';
import { ParliamentIso } from '../components/Illustrations';
import { ParliamentaryTimeline } from '../components/ParliamentaryTimeline';
import assets from '../data/assets.json';
import { S02 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const StatCard: React.FC<{ at: number; children: React.ReactNode; label: string }> = ({ at, children, label }) => (
  <Reveal at={at} dy={50} scale>
    <Glass style={{ width: 500, height: 190, padding: '22px 28px', boxSizing: 'border-box' }} glow>
      <div style={{ height: 100, display: 'flex', alignItems: 'center' }}>{children}</div>
      <div style={{ fontFamily: F.body, fontSize: 21, color: 'rgba(248,250,252,0.8)', lineHeight: 1.3 }}>{label}</div>
    </Glass>
  </Reveal>
);

export const Scene02: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const ill = interpolate(frame, [0, 30], [0, 1], clamp);
  return (
    <Shell dur={dur}>
      <SceneHeader no={2} title="Rekod Dewan Rakyat" kicker="PARLIMEN KE-15 · P069 PARIT" />
      <div style={{ position: 'absolute', left: 20, top: 250, opacity: ill }}>
        {assets.ucapan ? (
          <MediaSlot src={assets.ucapan} video label="Rakaman ucapan" file="video/parlimen-ucapan.mp4" style={{ width: 640, height: 400, marginLeft: 90, marginTop: 40 }} />
        ) : (
          <>
            <div style={{ transform: 'scale(0.74)', transformOrigin: 'top left', marginLeft: 40, marginTop: -40 }}>
              <ParliamentIso />
            </div>
            <MediaTag kind="ilustrasi" style={{ left: 90, top: 560 }} />
          </>
        )}
      </div>
      <div style={{ position: 'absolute', left: 800, top: 250, display: 'grid', gridTemplateColumns: '500px 500px', gap: 26 }}>
        <StatCard at={20} label="Parlimen · kawasan P069 Parit, Perak">
          <span style={{ fontFamily: F.title, fontWeight: 700, fontSize: 64, color: C.gold }}>KE-15</span>
          <span style={{ fontFamily: F.head, fontWeight: 800, fontSize: 40, color: C.ivory, marginLeft: 24 }}>P069</span>
        </StatCard>
        <StatCard at={32} label={S02.counters[1].label}>
          <AnimatedCounter value={21} at={40} size={92} color={C.goldSoft} />
        </StatCard>
        <StatCard at={44} label={S02.counters[2].label}>
          <AnimatedCounter value={11} at={52} size={92} color={C.goldSoft} />
        </StatCard>
        <StatCard at={56} label={S02.budget}>
          <span style={{ fontFamily: F.title, fontWeight: 700, fontSize: 58, color: C.ivory }}>2023 → 2027</span>
        </StatCard>
      </div>
      <div style={{ position: 'absolute', left: 860, top: 700 }}>
        <ParliamentaryTimeline years={S02.timeline} notes={S02.timelineNotes} at={110} step={22} width={920} />
      </div>
      <div style={{ position: 'absolute', left: 800, top: 860, width: 1030, fontFamily: F.body, fontSize: 19, color: 'rgba(248,250,252,0.7)', opacity: interpolate(frame, [150, 170], [0, 1], clamp) }}>
        Nota: {S02.note}
      </div>
      <SourceTag text={S02.source} at={160} y={930} x={800} />
    </Shell>
  );
};
