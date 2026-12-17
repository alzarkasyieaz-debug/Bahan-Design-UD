import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { AnimatedCounter } from '../components/AnimatedCounter';
import { PhotoGallery } from '../components/PhotoGallery';
import { Glass, Reveal, SceneHeader, SourceTag, clamp } from '../components/core';
import assets from '../data/assets.json';
import { S12 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const STATS_AT = 300;

export const Scene12: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const dim = interpolate(frame, [STATS_AT - 20, STATS_AT + 10], [1, 0.35], clamp);
  const blur = interpolate(frame, [STATS_AT - 20, STATS_AT + 10], [0, 6], clamp);
  const items = S12.programs.map((p, i) => ({ caption: p, src: assets.program[i] ?? null, file: `img/foto/program-${String(i + 1).padStart(2, '0')}.jpg` }));
  return (
    <Shell dur={dur} zoom={[1, 1.03]}>
      <AbsoluteFill style={{ opacity: dim, filter: `blur(${blur}px)` }}>
        <PhotoGallery items={items} dur={dur} at={10} />
      </AbsoluteFill>
      <div style={{ position: 'absolute', inset: '0 0 auto 0', height: 260, background: 'linear-gradient(180deg, rgba(5,46,36,0.95), transparent)' }} />
      <SceneHeader no={12} title="Program Kemasyarakatan & Kebajikan" kicker="DI PERINGKAT KAWASAN" />
      {frame > STATS_AT - 10 && (
        <div style={{ position: 'absolute', left: 110, top: 300 }}>
          <div style={{ display: 'flex', gap: 26 }}>
            {S12.stats.map((s, i) => (
              <Reveal key={s.label} at={STATS_AT + i * 14} scale>
                <Glass style={{ width: 540, height: 230, padding: '24px 28px', boxSizing: 'border-box' }} glow>
                  <AnimatedCounter value={s.value} suffix={s.suffix} at={STATS_AT + 10 + i * 14} dur={40} size={70} color={C.goldSoft} />
                  <div style={{ fontFamily: F.body, fontSize: 22, color: 'rgba(248,250,252,0.88)', marginTop: 10, lineHeight: 1.35 }}>{s.label}</div>
                </Glass>
              </Reveal>
            ))}
          </div>
          <Reveal at={STATS_AT + 60} dy={20}>
            <Glass style={{ marginTop: 26, padding: '18px 26px', width: 1672, boxSizing: 'border-box', fontFamily: F.head, fontWeight: 700, fontSize: 26, color: C.ivory }}>
              <span style={{ color: C.gold }}>◆ </span>
              {S12.extra}
            </Glass>
          </Reveal>
          <Reveal at={STATS_AT + 90} dy={10}>
            <div style={{ marginTop: 24, width: 1650, fontFamily: F.body, fontSize: 21, fontStyle: 'italic', color: C.goldSoft, lineHeight: 1.4 }}>Nota: {S12.note}</div>
          </Reveal>
        </div>
      )}
      <SourceTag text={S12.source} at={40} y={918} />
    </Shell>
  );
};
