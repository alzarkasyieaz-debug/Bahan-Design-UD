import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { AnimatedCounter } from '../components/AnimatedCounter';
import { DonutChart } from '../components/DonutChart';
import { InfographicCard } from '../components/InfographicCard';
import { Glass, MediaTag, Reveal, SceneHeader, SourceTag, StatusBadge, clamp } from '../components/core';
import { PaddyIso } from '../components/Illustrations';
import { S03 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const ICONS = ['map', 'receipt', 'water', 'coins', 'fuel', 'land'];
const SWITCH = 285; // frame: kajian kes → senarai isu

export const Scene03: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const a = interpolate(frame, [SWITCH - 15, SWITCH + 5], [1, 0], clamp);
  const b = interpolate(frame, [SWITCH, SWITCH + 20], [0, 1], clamp);
  return (
    <Shell dur={dur} pan={[0, -30]}>
      <SceneHeader no={3} title="Pertanian, Pesawah & Keterjaminan Makanan" />
      <div style={{ position: 'absolute', left: -60, top: 260, transform: `scale(${0.95 + frame * 0.0002})` }}>
        <PaddyIso />
        <MediaTag kind="ilustrasi" style={{ left: 150, top: 10 }} />
      </div>

      {/* A: kajian kes resit pembelian padi + donut */}
      <div style={{ opacity: a }}>
        <Reveal at={25} dx={60} dy={0} style={{ position: 'absolute', left: 880, top: 270 }}>
          <Glass style={{ width: 500, padding: '24px 30px', boxSizing: 'border-box' }} glow>
            <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 15, letterSpacing: 3, color: C.gold }}>RESIT PEMBELIAN PADI · CONTOH KES</div>
            <div style={{ fontFamily: F.head, fontWeight: 800, fontSize: 25, color: C.ivory, margin: '8px 0 14px' }}>{S03.caseTitle}</div>
            {S03.rows.map((r, i) => (
              <div key={r.label} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', padding: '9px 0', borderTop: '1px dashed rgba(212,175,55,0.3)' }}>
                <span style={{ fontFamily: F.body, fontSize: 21, color: 'rgba(248,250,252,0.85)' }}>{r.label}</span>
                <AnimatedCounter
                  value={r.value} at={40 + i * 14} dur={30} size={32}
                  prefix={r.prefix ? 'RM' : ''} suffix={r.unit === 'kg' ? ' kg' : r.unit === '%' ? '%' : ''}
                  color={i === 3 ? C.emeraldBright : i === 4 || i === 1 ? C.danger : C.ivory}
                />
              </div>
            ))}
          </Glass>
        </Reveal>
        <div style={{ position: 'absolute', left: 1420, top: 290 }}>
          <DonutChart
            at={110} size={400}
            segments={[
              { value: S03.donut.received, color: C.emeraldBright, label: 'Diterima' },
              { value: S03.donut.deducted, color: C.danger, label: 'Potongan' },
            ]}
            center={
              <>
                <AnimatedCounter value={72} at={130} suffix="%" size={84} color={C.danger} />
                <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 20, letterSpacing: 2 }}>POTONGAN</div>
              </>
            }
          />
          <div style={{ display: 'flex', gap: 26, justifyContent: 'center', marginTop: 16, fontFamily: F.body, fontSize: 21, color: C.ivory, opacity: interpolate(frame, [150, 170], [0, 1], clamp) }}>
            <span><b style={{ color: C.emeraldBright }}>●</b> 28% diterima</span>
            <span><b style={{ color: C.danger }}>●</b> 72% potongan</span>
          </div>
        </div>
        <div style={{ position: 'absolute', left: 880, top: 800, width: 940, fontFamily: F.body, fontSize: 21, fontStyle: 'italic', color: C.goldSoft, opacity: interpolate(frame, [170, 190], [0, 1], clamp) }}>
          ⚠ {S03.caveat}
        </div>
      </div>

      {/* B: isu & cadangan */}
      <div style={{ opacity: b }}>
        <div style={{ position: 'absolute', left: 900, top: 270, display: 'grid', gridTemplateColumns: '440px 440px', gap: 22 }}>
          {S03.issues.map((t, i) => (
            <InfographicCard key={t} icon={ICONS[i]} title={t} at={SWITCH + 6 + i * 9} width={440} compact index={i} />
          ))}
        </div>
        <div style={{ position: 'absolute', left: 900, top: 700 }}>
          <StatusBadge status={S03.status} at={SWITCH + 70} />
        </div>
      </div>
      <SourceTag text={S03.source} at={30} y={918} />
    </Shell>
  );
};
