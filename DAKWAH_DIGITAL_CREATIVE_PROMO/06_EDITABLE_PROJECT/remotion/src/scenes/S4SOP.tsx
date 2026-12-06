import React from 'react';
import { AbsoluteFill, interpolate } from 'remotion';
import { C, Chip, EmeraldBG, FONT, KineticIn, Text3D, tw, useT, easeOut, back, easeInOut, glass, LightSweep } from '../components/core';
import { Phone } from '../components/Devices';
import { IconBook, IconCheck, IconCut, IconMic, IconPlay, IconSearch, IconShield, IconDoc, IconImage, IconWave } from '../components/Icons';

/** 00:32.6–00:50.0  SOP mudah: telefon hantar 2 bahan -> saluran produksi -> mesej utama */

const Bubble: React.FC<{ at: number; icon: React.ReactNode; title: string; chips: string[] }> = ({ at, icon, title, chips }) => {
  const t = useT();
  const p = tw(t, [at, at + 0.5], [0, 1], back);
  const o = tw(t, [at, at + 0.25], [0, 1]);
  return (
    <div
      style={{
        alignSelf: 'flex-end',
        width: '88%',
        borderRadius: '26px 26px 6px 26px',
        padding: '20px 22px',
        background: 'linear-gradient(160deg, #1f8a61 0%, #0f5139 100%)',
        border: '1px solid rgba(246,220,150,0.5)',
        opacity: o,
        transform: `scale(${p})`,
        transformOrigin: '100% 100%',
        boxShadow: '0 12px 30px rgba(0,0,0,0.35)',
      }}
    >
      <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
        {icon}
        <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 22, color: C.white, lineHeight: 1.2 }}>{title}</div>
      </div>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginTop: 14 }}>
        {chips.map((c) => (
          <div key={c} style={{ fontFamily: FONT, fontWeight: 700, fontSize: 16, padding: '6px 12px', borderRadius: 999, background: 'rgba(2,12,9,0.45)', color: C.goldLight }}>
            {c}
          </div>
        ))}
      </div>
      <div style={{ fontFamily: FONT, fontSize: 14, color: 'rgba(255,255,255,0.7)', textAlign: 'right', marginTop: 8 }}>Dihantar ✓✓</div>
    </div>
  );
};

const PhoneUI: React.FC = () => (
  <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, #0b2d21 0%, #061a13 100%)', display: 'flex', flexDirection: 'column' }}>
    <div style={{ height: 120, display: 'flex', alignItems: 'flex-end', padding: '0 24px 16px', gap: 14, borderBottom: '1px solid rgba(217,178,95,0.3)' }}>
      <div style={{ width: 54, height: 54, borderRadius: 54, background: 'linear-gradient(160deg,#f6dc96,#a77a2c)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, fontWeight: 900, color: '#2a1d05', fontSize: 20 }}>UD</div>
      <div style={{ fontFamily: FONT }}>
        <div style={{ fontWeight: 800, fontSize: 20, color: C.white }}>UD Creative Empire</div>
        <div style={{ fontWeight: 600, fontSize: 15, color: C.gold }}>Dakwah Digital Creative</div>
      </div>
    </div>
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', gap: 18, padding: '20px 18px 40px' }}>
      <Bubble at={2.2} icon={<IconMic size={40} />} title="Rakaman kuliah / ceramah" chips={['Kuliah', 'Ceramah', 'Forum', 'Podcast']} />
      <Bubble at={5.0} icon={<IconBook size={40} />} title="Kitab / bahan rujukan" chips={['PDF', 'Gambar halaman', 'Nota isi']} />
    </div>
  </div>
);

const STEPS = [
  { t: 'KULIAH / CERAMAH', I: IconMic },
  { t: 'ANALISIS', I: IconSearch },
  { t: 'SEMAKAN RUJUKAN', I: IconShield },
  { t: 'VIDEO EDITING', I: IconCut },
  { t: 'KLIP VIDEO MEDIA SOSIAL', I: IconPlay },
];

const Pipeline: React.FC = () => {
  const t = useT();
  const base = 7.6;
  const lineP = tw(t, [base - 0.2, base + 3.4], [0, 1], easeInOut);
  return (
    <div style={{ position: 'absolute', top: 470, left: 90, right: 90, height: 860 }}>
      <div style={{ position: 'absolute', left: 62, top: 60, width: 4, height: 740 * lineP, background: `linear-gradient(180deg, ${C.goldLight}, ${C.gold})`, boxShadow: `0 0 16px ${C.gold}` }} />
      {STEPS.map(({ t: label, I }, i) => {
        const at = base + i * 0.8;
        const p = tw(t, [at, at + 0.45], [0, 1], back);
        const lit = t >= at;
        return (
          <div key={label} style={{ position: 'absolute', top: i * 185, left: 0, right: 0, display: 'flex', alignItems: 'center', gap: 28, opacity: tw(t, [at - 0.3, at], [0.25, 1]) }}>
            <div
              style={{
                width: 128,
                height: 128,
                borderRadius: 128,
                flex: 'none',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: lit ? 'linear-gradient(160deg, #f6dc96 0%, #b88a3a 100%)' : 'rgba(4,20,15,0.8)',
                border: `2px solid ${C.gold}`,
                boxShadow: lit ? `0 0 ${40 * p}px rgba(246,220,150,0.6)` : 'none',
                transform: `scale(${0.7 + 0.3 * p})`,
              }}
            >
              <I size={62} color={lit ? '#2a1d05' : C.goldLight} />
            </div>
            <div style={{ ...glass(20), flex: 1, padding: '24px 28px', transform: `translateX(${(1 - p) * 60}px)` }}>
              <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 20, color: C.gold, letterSpacing: 4 }}>LANGKAH 0{i + 1}</div>
              <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 40, color: C.white, marginTop: 4 }}>{label}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const S4SOP: React.FC = () => {
  const t = useT();
  // fasa 1: telefon + 2 bahan (0–8.4) | fasa 2: saluran produksi (8.4–12.8) | fasa 3: mesej utama (12.9–19.8)
  const phoneOut = tw(t, [6.8, 7.6], [0, 1], easeInOut);
  const phase2 = Math.min(tw(t, [7.2, 7.7], [0, 1]), tw(t, [12.5, 12.9], [1, 0]));
  const phase3 = t >= 12.8;
  return (
    <AbsoluteFill>
      <EmeraldBG pattern={0.05} glowY={0.5} seed="s4" />
      {/* tajuk */}
      <div style={{ position: 'absolute', top: 190, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22, opacity: tw(t, [12.5, 12.9], [1, 0]) }}>
        <KineticIn at={0.1} from="down">
          <Chip>{t < 7.2 ? 'PROSES MUDAH • 2 BAHAN SAHAJA' : 'KAMI URUSKAN PROSESNYA'}</Chip>
        </KineticIn>
        <KineticIn at={0.35} out={6.9} from="up">
          <Text3D size={58} depth={8}>{'ANDA HANYA PERLU\nBERIKAN:'}</Text3D>
        </KineticIn>
      </div>
      {/* fasa 1 */}
      {t < 7.8 && (
        <>
          <div
            style={{
              position: 'absolute',
              top: 470,
              left: 70,
              opacity: 1 - phoneOut,
              transform: `translateY(${phoneOut * -80}px) scale(${1 - phoneOut * 0.2}) perspective(1400px) rotateY(${interpolate(t, [0, 7], [14, 6])}deg)`,
            }}
          >
            <KineticIn at={0.6} from="up" dur={0.7}>
              <Phone width={420}>
                <PhoneUI />
              </Phone>
            </KineticIn>
          </div>
          <div style={{ position: 'absolute', top: 560, left: 540, right: 60, display: 'flex', flexDirection: 'column', gap: 60, opacity: 1 - phoneOut }}>
            {[
              { at: 2.2, n: '01', t: 'RAKAMAN KULIAH ATAU CERAMAH', s: 'Kuliah • ceramah • forum • podcast', I: IconMic },
              { at: 5.0, n: '02', t: 'KITAB ATAU BAHAN RUJUKAN', s: 'PDF • gambar halaman • nota', I: IconBook },
            ].map((x) => (
              <KineticIn key={x.n} at={x.at} from="right">
                <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                  <x.I size={54} />
                  <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 64, lineHeight: 1, backgroundImage: 'linear-gradient(180deg,#fff1c2,#c99a43)', WebkitBackgroundClip: 'text', color: 'transparent' }}>{x.n}</div>
                </div>
                <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 44, color: C.white, lineHeight: 1.08, marginTop: 10 }}>{x.t}</div>
                <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 24, color: C.goldLight, marginTop: 10 }}>{x.s}</div>
              </KineticIn>
            ))}
          </div>
          {/* dokumen kecil terbang ke dalam sistem */}
          {[IconDoc, IconImage, IconWave, IconBook].map((I, i) => {
            const p = tw(t, [6.8 + i * 0.08, 7.6 + i * 0.08], [0, 1], easeInOut);
            if (p <= 0 || p >= 1) return null;
            return (
              <div key={i} style={{ position: 'absolute', left: 300 + i * 120 + p * (240 - i * 120), top: 900 - p * 420, opacity: 1 - p * 0.6, transform: `scale(${1 - p * 0.5})` }}>
                <I size={70} />
              </div>
            );
          })}
        </>
      )}
      {/* fasa 2 */}
      {phase2 > 0 && (
        <AbsoluteFill style={{ opacity: phase2 }}>
          <Pipeline />
        </AbsoluteFill>
      )}
      {/* fasa 3: mesej utama */}
      {phase3 && (
        <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ position: 'absolute', top: 430, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30 }}>
            <KineticIn at={12.9} from="tilt" dur={0.6}>
              <Text3D size={92} depth={13}>{'KULIAH &\nCERAMAH ANDA,'}</Text3D>
            </KineticIn>
            <KineticIn at={14.7} from="zoom" dur={0.6}>
              <Text3D size={92} gold depth={13}>{'KAMI JADIKAN\nKLIP VIDEO'}</Text3D>
            </KineticIn>
            <KineticIn at={15.9} from="up">
              <Text3D size={58} depth={8}>{'UNTUK MEDIA SOSIAL.'}</Text3D>
            </KineticIn>
            <KineticIn at={16.6} from="up">
              <div style={{ display: 'flex', gap: 14, alignItems: 'center', fontFamily: FONT, fontWeight: 700, fontSize: 30, color: C.cream }}>
                <IconCheck size={40} /> TikTok • Reels • Shorts • Facebook
              </div>
            </KineticIn>
          </div>
          <LightSweep at={14.9} dur={1.0} />
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
