import React from 'react';
import { AbsoluteFill, interpolate } from 'remotion';
import { C, Chip, EmeraldBG, FONT, KineticIn, tw, useT, easeOut, back, glass } from '../components/core';
import { Clip } from '../components/Devices';
import { IconCalendar, IconClock, IconFolder, IconPen, IconSearch } from '../components/Icons';

/** 00:09.6–00:20.8  Masalah: split screen (rakaman vs cabaran) + ikon animasi */
const ITEMS = [
  { t: 'Tiada Masa Edit Video', I: IconClock },
  { t: 'Sukar Memilih Intipati', I: IconSearch },
  { t: 'Tidak Sempat Menulis Kapsyen', I: IconPen },
  { t: 'Kandungan Tidak Konsisten', I: IconCalendar },
  { t: 'Terlalu Banyak Rakaman Tersimpan', I: IconFolder },
];

export const S2Problem: React.FC = () => {
  const t = useT();
  const panelIn = tw(t, [0, 0.6], [0, 1]);
  return (
    <AbsoluteFill>
      <EmeraldBG pattern={0.05} glowY={0.6} seed="s2" />
      <div style={{ position: 'absolute', top: 190, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <KineticIn at={0.1} from="down">
          <Chip>Cabaran Pendakwah Hari Ini</Chip>
        </KineticIn>
      </div>
      {/* panel atas: rakaman sebenar (separuh skrin) */}
      <div
        style={{
          position: 'absolute',
          top: 280,
          left: 70,
          right: 70,
          height: 430,
          borderRadius: 26,
          overflow: 'hidden',
          opacity: panelIn,
          transform: `translateY(${(1 - panelIn) * -60}px)`,
          boxShadow: '0 0 0 2px rgba(217,178,95,0.5), 0 30px 80px rgba(0,0,0,0.5)',
        }}
      >
        <div style={{ position: 'absolute', inset: 0, transform: `scale(${interpolate(t, [0, 11], [1.05, 1.18])})` }}>
          <Clip src="hook_umrah.mp4" style={{ filter: 'grayscale(0.85) brightness(0.55) contrast(1.1)' }} />
        </div>
        <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(0,0,0,0) 50%, rgba(0,0,0,0.75) 100%)' }} />
        <div style={{ position: 'absolute', left: 28, bottom: 24, fontFamily: FONT, fontWeight: 800, fontSize: 30, color: C.cream, letterSpacing: 2 }}>
          Rakaman Kuliah • Belum Dikongsi
        </div>
      </div>
      {/* senarai cabaran */}
      <div style={{ position: 'absolute', top: 750, left: 70, right: 70, display: 'flex', flexDirection: 'column', gap: 16 }}>
        {ITEMS.map(({ t: label, I }, i) => {
          const at = 1.1 + i * 1.9;
          const p = tw(t, [at, at + 0.45], [0, 1], easeOut);
          const pop = tw(t, [at, at + 0.6], [0, 1], back);
          const active = t >= at && t < at + 1.9;
          const dim = i < 4 && t > at + 1.9 ? 0.55 : 1;
          return (
            <div
              key={label}
              style={{
                ...glass(20),
                height: 110,
                display: 'flex',
                alignItems: 'center',
                gap: 26,
                padding: '0 30px',
                opacity: p * dim,
                transform: `translateX(${(1 - p) * 140}px) scale(${active ? 1.02 : 1})`,
                border: active ? `2px solid ${C.goldLight}` : '1.5px solid rgba(217,178,95,0.35)',
                boxShadow: active ? '0 0 50px rgba(217,178,95,0.35), 0 20px 50px rgba(0,0,0,0.4)' : '0 20px 50px rgba(0,0,0,0.4)',
              }}
            >
              <div style={{ transform: `scale(${pop}) rotate(${(1 - pop) * -30}deg)` }}>
                <I size={62} />
              </div>
              <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 38, color: active ? C.white : C.cream, letterSpacing: 0.5 }}>{label}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
