import React from 'react';
import { AbsoluteFill } from 'remotion';
import { C, Chip, EmeraldBG, FONT, KineticIn, Text3D, tw, useT, back, glass, LightSweep } from '../components/core';
import { IconCalendar, IconCaption, IconCut, IconImage, IconLayers, IconPen, IconSearch, IconShield } from '../components/Icons';

/** 01:18.5–01:30.0  Nilai & kelebihan (skop mengikut pakej) */
const ITEMS = [
  { t: 'Pemilihan intipati ceramah', I: IconSearch },
  { t: 'Semakan kitab & bahan rujukan', I: IconShield },
  { t: 'Suntingan video profesional', I: IconCut },
  { t: 'Subtitle dinamik', I: IconCaption },
  { t: 'Motion graphics', I: IconLayers },
  { t: 'Headline & kapsyen', I: IconPen },
  { t: 'Thumbnail kreatif', I: IconImage },
  { t: 'Kalendar kandungan', I: IconCalendar },
];

export const S6Value: React.FC = () => {
  const t = useT();
  const gridOut = tw(t, [6.9, 7.4], [1, 0]);
  return (
    <AbsoluteFill>
      <EmeraldBG pattern={0.06} glowY={0.45} seed="s6" />
      <AbsoluteFill style={{ opacity: gridOut, transform: `scale(${1 - (1 - gridOut) * 0.08})` }}>
        <div style={{ position: 'absolute', top: 190, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20 }}>
          <KineticIn at={0.1} from="down">
            <Chip>Kelebihan Perkhidmatan</Chip>
          </KineticIn>
          <KineticIn at={0.25} from="up">
            <Text3D size={56} depth={8}>{'Lebih Daripada\nSekadar Suntingan'}</Text3D>
          </KineticIn>
        </div>
        <div style={{ position: 'absolute', top: 470, left: 60, right: 60, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 22 }}>
          {ITEMS.map(({ t: label, I }, i) => {
            const at = 0.8 + i * 0.7;
            const p = tw(t, [at, at + 0.5], [0, 1], back);
            return (
              <div
                key={label}
                style={{
                  ...glass(24),
                  height: 186,
                  padding: '22px 22px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  opacity: tw(t, [at, at + 0.2], [0, 1]),
                  transform: `scale(${0.6 + 0.4 * p}) translateY(${(1 - p) * 40}px)`,
                }}
              >
                <I size={58} />
                <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 30, color: C.white, lineHeight: 1.15 }}>{label}</div>
              </div>
            );
          })}
        </div>
        <div style={{ position: 'absolute', top: 1310, left: 0, right: 0, textAlign: 'center', fontFamily: FONT, fontWeight: 600, fontStyle: 'italic', fontSize: 26, color: C.goldLight, opacity: tw(t, [6.2, 6.6], [0, 1]) }}>
          *Skop perkhidmatan bergantung pada pakej yang dipilih
        </div>
      </AbsoluteFill>
      {t > 6.9 && (
        <AbsoluteFill>
          <div style={{ position: 'absolute', top: 620, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26 }}>
            <KineticIn at={7.1} from="tilt" dur={0.6}>
              <Text3D size={96} depth={13}>{'Kreativiti\nDigital.'}</Text3D>
            </KineticIn>
            <KineticIn at={7.7} from="zoom" dur={0.6}>
              <Text3D size={112} gold depth={15}>{'Amanah\nIlmu.'}</Text3D>
            </KineticIn>
          </div>
          <LightSweep at={7.9} dur={1.1} />
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
