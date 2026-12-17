import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { AnimatedCounter } from '../components/AnimatedCounter';
import { BarChart } from '../components/BarChart';
import { Icon } from '../components/Icons';
import { Glass, Reveal, SceneHeader, SourceTag, StatusBadge } from '../components/core';
import { S10 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const ORBIT = ['robot', 'drone', 'laptop', 'wrench', 'rocket', 'paddy', 'chart', 'wifi'];
const ISSUE_ICONS = ['wrench', 'people', 'laptop', 'drone', 'rocket', 'land'];

/** Latar futuristik: grid litar + ikon teknologi mengorbit. */
const TechBg: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity: 0.55 }}>
      <svg width="1920" height="1080">
        {Array.from({ length: 14 }, (_, i) => {
          const y = 80 + i * 75;
          const off = (frame * 4 + i * 90) % 1900;
          return (
            <g key={i}>
              <path d={`M0 ${y} H${400 + i * 37} l40 40 H1920`} stroke={C.emerald} strokeOpacity={0.25} fill="none" />
              <circle cx={off} cy={y + (off > 440 + i * 37 ? 40 : 0)} r={3} fill={C.goldSoft} />
            </g>
          );
        })}
      </svg>
      {ORBIT.map((n, i) => {
        const a = frame / 70 + (i / ORBIT.length) * Math.PI * 2;
        const x = 1560 + Math.cos(a) * 300, y = 560 + Math.sin(a) * 120;
        const s = 0.7 + 0.3 * (Math.sin(a) + 1) / 2;
        return (
          <div key={n} style={{ position: 'absolute', left: x - 34, top: y - 34, transform: `scale(${s})`, opacity: 0.3 + 0.5 * s }}>
            <Icon name={n} size={68} color={C.goldSoft} stroke={1.3} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

export const Scene10: React.FC<{ dur: number }> = ({ dur }) => (
  <Shell dur={dur} hue="charcoal" bg={<TechBg />}>
    <SceneHeader no={10} title="Belia, TVET & Ekonomi Digital" kicker="DATA JAWAPAN KEMENTERIAN BELIA DAN SUKAN" />
    <div style={{ position: 'absolute', left: 110, top: 250, display: 'flex', gap: 22 }}>
      {S10.kpis.map((k, i) => (
        <Reveal key={k.label} at={20 + i * 12} scale>
          <Glass style={{ width: 410, height: 200, padding: '20px 24px', boxSizing: 'border-box' }} glow>
            <AnimatedCounter value={k.value} dp={k.dp ?? 0} suffix={k.suffix ?? ''} at={30 + i * 12} dur={50} size={72} color={C.goldSoft} />
            <div style={{ fontFamily: F.body, fontSize: 20, color: 'rgba(248,250,252,0.85)', marginTop: 8, lineHeight: 1.3 }}>{k.label}</div>
          </Glass>
        </Reveal>
      ))}
    </div>
    <Reveal at={110} style={{ position: 'absolute', left: 110, top: 490 }}>
      <Glass style={{ padding: '22px 30px' }}>
        <BarChart bars={S10.bars} at={125} width={720} height={250} title={`${S10.barTitle} (orang)`} />
      </Glass>
    </Reveal>
    <div style={{ position: 'absolute', left: 940, top: 500, display: 'grid', gridTemplateColumns: '300px 300px', gap: 14 }}>
      {S10.issues.map((t, i) => (
        <Reveal key={t} at={200 + i * 9} dx={30} dy={0}>
          <Glass style={{ padding: '14px 18px', display: 'flex', alignItems: 'center', gap: 12 }}>
            <Icon name={ISSUE_ICONS[i]} size={34} />
            <span style={{ fontFamily: F.head, fontWeight: 700, fontSize: 21, color: C.ivory }}>{t}</span>
          </Glass>
        </Reveal>
      ))}
    </div>
    <StatusBadge status={S10.status} at={260} style={{ position: 'absolute', left: 940, top: 790 }} />
    <Reveal at={280} dy={10} style={{ position: 'absolute', left: 110, top: 880, width: 1700 }}>
      <div style={{ fontFamily: F.body, fontSize: 19, fontStyle: 'italic', color: C.goldSoft }}>Nota: {S10.caveat}</div>
    </Reveal>
    <SourceTag text={S10.source} at={40} y={918} />
  </Shell>
);
