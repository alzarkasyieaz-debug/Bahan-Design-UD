import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { ProgressBar } from '../components/ProgressBar';
import { Glass, MediaTag, Reveal, SceneHeader, SourceTag, StatusBadge, clamp } from '../components/core';
import { MosqueBlueprint } from '../components/Illustrations';
import { S09 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

export const Scene09: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [5, 150], [0, 1], clamp);
  const pct = (S09.raised / S09.total) * 100; // ≈29%
  return (
    <Shell dur={dur}>
      <SceneHeader no={9} title="Pembinaan Masjid Al-Ghufraniah" kicker="TITI GANTUNG · SIRI ISU PARLIMEN PARIT" />
      <div style={{ position: 'absolute', left: 40, top: 270, transform: 'scale(0.95)', transformOrigin: 'top left' }}>
        <MosqueBlueprint progress={progress} />
        <MediaTag kind="ilustrasi" style={{ left: 20, top: 0 }} />
        <div style={{ position: 'absolute', left: 20, top: 590, fontFamily: F.body, fontStyle: 'italic', fontSize: 18, color: C.goldSoft }}>{S09.illus}</div>
      </div>
      <div style={{ position: 'absolute', left: 980, top: 260, width: 840 }}>
        <Reveal at={20}>
          <Glass style={{ padding: '26px 30px' }} glow>
            <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 16, letterSpacing: 3, color: C.gold, marginBottom: 16 }}>PERKEMBANGAN DANA (BERBANDING ANGGARAN KEPERLUAN)</div>
            <ProgressBar pct={pct} at={40} width={780} label="Dana terkumpul ≈29%" valueLabel="Baki ≈71%" />
            <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: F.body, fontSize: 17, color: 'rgba(248,250,252,0.6)', marginTop: 8 }}>
              <span>RM0</span>
              <span>Hampir RM7 juta</span>
            </div>
            {[S09.labels.total, S09.labels.raised, S09.labels.balance].map((t, i) => (
              <Reveal key={t} at={70 + i * 12} dy={14}>
                <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 26, color: i === 1 ? C.emeraldBright : C.ivory, marginTop: 14 }}>{t}</div>
              </Reveal>
            ))}
          </Glass>
        </Reveal>
        <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 16, letterSpacing: 3, color: C.gold, margin: '26px 0 12px' }}>REKOD PERBAHASAN</div>
        <div style={{ display: 'flex', gap: 14 }}>
          {S09.debates.map((d, i) => (
            <Reveal key={d} at={120 + i * 10} scale>
              <div style={{ padding: '10px 20px', borderRadius: 30, border: `1px solid ${C.gold}`, background: 'rgba(4,120,87,0.3)', fontFamily: F.head, fontWeight: 700, fontSize: 22, color: C.ivory }}>{d}</div>
            </Reveal>
          ))}
        </div>
        <Reveal at={150} dy={10}>
          <div style={{ marginTop: 22, fontFamily: F.body, fontSize: 19, fontStyle: 'italic', color: C.goldSoft }}>Nota: {S09.note}</div>
        </Reveal>
      </div>
      <StatusBadge status={S09.status} at={170} style={{ position: 'absolute', right: 100, top: 110 }} />
      <SourceTag text={S09.source} at={40} y={918} x={980} />
    </Shell>
  );
};
