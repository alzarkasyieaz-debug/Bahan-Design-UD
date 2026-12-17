import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { BarChart } from '../components/BarChart';
import { Icon } from '../components/Icons';
import { Glass, MediaTag, Reveal, SceneHeader, SourceTag, StatusBadge, clamp, useSpring } from '../components/core';
import { RiverBoat } from '../components/Illustrations';
import { S07 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const Compare: React.FC<{ title: string; from: number; to: number; pct: number; prefix?: string; suffix?: string; at: number; unit: string }> = ({ title, from, to, pct, prefix = '', suffix = '', at, unit }) => (
  <Reveal at={at}>
    <Glass style={{ width: 560, padding: '22px 26px', boxSizing: 'border-box' }} glow>
      <div style={{ fontFamily: F.head, fontWeight: 800, fontSize: 26, color: C.ivory }}>{title}</div>
      <div style={{ fontFamily: F.body, fontSize: 18, color: 'rgba(248,250,252,0.7)', marginBottom: 8 }}>{unit}</div>
      <BarChart
        at={at + 15} width={500} height={240} prefix={prefix} suffix={suffix}
        bars={[
          { label: 'Disebut', value: from, color: '#7C8F89' },
          { label: 'Dicadangkan', value: to, color: C.gold },
        ]}
      />
      <div style={{ marginTop: 16, fontFamily: F.head, fontWeight: 700, fontSize: 24, color: C.goldSoft }}>
        Cadangan peningkatan: <span style={{ fontFamily: F.body, fontWeight: 800 }}>{pct}%</span>
      </div>
    </Glass>
  </Reveal>
);

export const Scene07: React.FC<{ dur: number }> = ({ dur }) => {
  const frame = useCurrentFrame();
  const banner = useSpring(150, 14);
  const bgO = interpolate(frame, [0, 20], [0, 1], clamp);
  return (
    <Shell
      dur={dur}
      bg={
        <AbsoluteFill style={{ opacity: bgO }}>
          <RiverBoat />
          <MediaTag kind="ilustrasi" style={{ right: 40, top: 40 }} />
        </AbsoluteFill>
      }
    >
      <SceneHeader no={7} title="Kebajikan Nelayan Darat" />
      <div style={{ position: 'absolute', left: 110, top: 260, display: 'flex', gap: 40 }}>
        <Compare title="Elaun sara hidup" unit="RM sebulan" from={S07.allowance.from} to={S07.allowance.to} pct={S07.allowance.pct} prefix="RM" at={20} />
        <Compare title="Kuota penerima bantuan" unit="Bilangan penerima (orang)" from={S07.quota.from} to={S07.quota.to} pct={S07.quota.pct} at={60} />
      </div>
      <div style={{ position: 'absolute', left: 1360, top: 300, display: 'flex', flexDirection: 'column', gap: 22 }}>
        {[['fuel', 'Subsidi petrol'], ['fuel', 'Subsidi diesel'], ['boat', 'Kos operasi menangkap ikan'], ['fish', 'Kebajikan komuniti nelayan darat']].map(([ic, t], i) => (
          <Reveal key={t} at={100 + i * 10} dx={40} dy={0}>
            <Glass style={{ padding: '14px 20px', display: 'flex', alignItems: 'center', gap: 14, width: 440, boxSizing: 'border-box' }}>
              <Icon name={ic} size={38} />
              <span style={{ fontFamily: F.head, fontWeight: 700, fontSize: 22, color: C.ivory }}>{t}</span>
            </Glass>
          </Reveal>
        ))}
      </div>
      <div
        style={{
          position: 'absolute', left: 110, top: 800, padding: '14px 28px', borderRadius: 10, background: 'rgba(16,24,32,0.9)', border: `2px solid ${C.danger}`,
          fontFamily: F.head, fontWeight: 800, fontSize: 30, letterSpacing: 2, color: C.ivory, opacity: banner, transform: `scale(${0.9 + 0.1 * banner})`, transformOrigin: 'left center',
        }}
      >
        <span style={{ color: C.danger }}>■ </span>
        {S07.banner}
      </div>
      <StatusBadge status={S07.status} at={170} style={{ position: 'absolute', right: 100, top: 110 }} />
      <SourceTag text={S07.source} at={40} y={918} />
    </Shell>
  );
};
