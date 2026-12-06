import React from 'react';
import { AbsoluteFill, Sequence, interpolate, random } from 'remotion';
import { C, EmeraldBG, FONT, KineticIn, Text3D, tw, useT, easeOut, easeInOut, glass, Vignette } from '../components/core';
import { Clip } from '../components/Devices';
import { IconFolder, IconPlay } from '../components/Icons';

/** 00:00–00:09.6  Hook: rakaman ceramah sebenar (video baharu pemilik) -> timbunan rakaman belum disunting */
const FILES = ['KULIAH_DHUHA_01.MP4', 'KULIAH_MAGHRIB_02.MP4', 'TAZKIRAH_JUMAAT.MP4', 'PENGAJIAN_KITAB_03.MP4', 'FORUM_PERDANA.MP4', 'KULIAH_SUBUH_04.MP4'];
const DUR = ['1:24:10', '2:05:42', '0:48:19', '1:37:55', '2:21:03', '1:12:36'];

const Footage: React.FC = () => {
  const t = useT();
  const zoom = interpolate(t, [0, 3.4], [1.1, 1.18]);
  const o = tw(t, [3.0, 3.6], [1, 0]);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      {/* Rakaman pembukaan: video baharu pemilik (Google Drive 7499c446-….MP4), tanpa audio */}
      <Sequence durationInFrames={52}>
        <AbsoluteFill style={{ transform: `translateY(-250px) scale(${zoom})`, transformOrigin: '50% 50%' }}>
          <Clip src="hook_new_a.mp4" style={{ filter: 'brightness(0.66) saturate(0.8) contrast(1.08)' }} />
        </AbsoluteFill>
      </Sequence>
      <Sequence from={52}>
        <AbsoluteFill style={{ transform: `translateY(-230px) scale(${zoom * 1.02})`, transformOrigin: '50% 50%' }}>
          <Clip src="hook_new_b.mp4" style={{ filter: 'brightness(0.62) saturate(0.78) contrast(1.08)' }} />
        </AbsoluteFill>
      </Sequence>
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(2,12,9,0.98) 0%, rgba(2,12,9,0.95) 5%, rgba(2,12,9,0.05) 15%, rgba(2,12,9,0.12) 38%, rgba(2,12,9,0.8) 48%, rgba(2,12,9,0.97) 58%)',
        }}
      />
      {/* penunjuk rakaman panjang */}
      <div style={{ position: 'absolute', top: 200, left: 80, right: 0, display: 'flex', justifyContent: 'flex-start' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16, fontFamily: FONT, fontWeight: 700, fontSize: 36, color: C.white, padding: '10px 22px', borderRadius: 12, background: 'rgba(2,12,9,0.55)' }}>
          <div style={{ width: 22, height: 22, borderRadius: 22, background: '#e5484d', opacity: 0.5 + 0.5 * Math.round(Math.sin(t * 6) * 0.5 + 0.5) }} />
          REC&nbsp;
          <span style={{ fontVariantNumeric: 'tabular-nums', color: C.goldLight }}>
            {(() => {
              const s = Math.floor(3600 + 1500 + t * 1240);
              const h = Math.floor(s / 3600);
              const m = Math.floor((s % 3600) / 60);
              const ss = s % 60;
              return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(ss).padStart(2, '0')}`;
            })()}
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const FileStack: React.FC = () => {
  const t = useT();
  const fade = tw(t, [6.0, 6.8], [1, 0.28]);
  return (
    <AbsoluteFill style={{ opacity: tw(t, [3.2, 3.6], [0, 1]) * fade }}>
      <div style={{ position: 'absolute', top: 640, left: 70, right: 70, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 26 }}>
        {FILES.map((f, i) => {
          const at = 3.35 + i * 0.22;
          const p = tw(t, [at, at + 0.5], [0, 1], easeOut);
          return (
            <div
              key={f}
              style={{
                ...glass(22),
                height: 150,
                padding: '22px 24px',
                display: 'flex',
                gap: 18,
                alignItems: 'center',
                opacity: p,
                transform: `translateY(${(1 - p) * -120}px) rotate(${(1 - p) * (random(f) * 16 - 8)}deg)`,
              }}
            >
              <IconFolder size={64} />
              <div style={{ fontFamily: FONT, color: C.cream, minWidth: 0 }}>
                <div style={{ fontWeight: 700, fontSize: 23, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{f}</div>
                <div style={{ fontWeight: 600, fontSize: 22, color: C.gold, marginTop: 6 }}>{DUR[i]} • belum disunting</div>
              </div>
            </div>
          );
        })}
      </div>
      {/* garis masa panjang yang bergerak */}
      <div style={{ position: 'absolute', top: 1180, left: 70, right: 70, height: 150, ...glass(20), overflow: 'hidden', padding: '20px 0' }}>
        <div style={{ display: 'flex', gap: 6, transform: `translateX(${-t * 260}px)` }}>
          {Array.from({ length: 40 }, (_, i) => (
            <div
              key={i}
              style={{
                flex: 'none',
                width: 70 + random(`w${i}`) * 140,
                height: 52,
                borderRadius: 8,
                background: i % 3 === 0 ? 'rgba(217,178,95,0.55)' : 'rgba(23,112,79,0.7)',
                border: '1px solid rgba(255,255,255,0.15)',
              }}
            />
          ))}
        </div>
        <div style={{ display: 'flex', gap: 3, marginTop: 14, transform: `translateX(${-t * 260}px)` }}>
          {Array.from({ length: 220 }, (_, i) => (
            <div key={i} style={{ flex: 'none', width: 5, height: 8 + Math.abs(Math.sin(i * 1.7) * 30) * random(`a${i}`), background: 'rgba(246,220,150,0.6)', alignSelf: 'center' }} />
          ))}
        </div>
        <div style={{ position: 'absolute', left: '50%', top: 0, bottom: 0, width: 3, background: '#e5484d', boxShadow: '0 0 12px #e5484d' }} />
      </div>
    </AbsoluteFill>
  );
};

export const S1Hook: React.FC = () => {
  const t = useT();
  return (
    <AbsoluteFill style={{ background: C.emerald900 }}>
      <EmeraldBG particles={20} pattern={0.05} glowY={0.3} />
      <Footage />
      <FileStack />
      <AbsoluteFill style={{ alignItems: 'center' }}>
        <div style={{ position: 'absolute', top: interpolate(t, [3.0, 3.6], [960, 250], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeInOut }), width: 960 }}>
          <KineticIn at={0.25} out={5.85} from="tilt">
            <Text3D size={104} depth={12}>{'BERJAM-JAM\nILMU'}</Text3D>
            <Text3D size={84} gold depth={10} style={{ marginTop: 6 }}>
              {'DISAMPAIKAN...'}
            </Text3D>
          </KineticIn>
        </div>
        <div style={{ position: 'absolute', top: 760, width: 980 }}>
          <KineticIn at={6.1} from="zoom">
            <Text3D size={70} depth={9}>{'TETAPI BERAPA\nRAMAI YANG'}</Text3D>
            <Text3D size={86} gold depth={11} style={{ marginTop: 8 }}>
              {'SEMPAT\nMENDENGARNYA?'}
            </Text3D>
          </KineticIn>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: '#000', opacity: tw(t, [0, 0.35], [1, 0], easeInOut), pointerEvents: 'none' }} />
      <Vignette strength={0.5} />
    </AbsoluteFill>
  );
};
