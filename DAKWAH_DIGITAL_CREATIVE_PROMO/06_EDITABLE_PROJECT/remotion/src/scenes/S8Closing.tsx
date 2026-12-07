import React from 'react';
import { AbsoluteFill, interpolate, random } from 'remotion';
import { C, EmeraldBG, FONT, KineticIn, LightSweep, Text3D, tw, useT, easeInOut, easeOut, back, Vignette, GOLD_GRAD } from '../components/core';
import { Clip, GoldLine, Logo, Phone } from '../components/Devices';
import { IconMic, IconPhone } from '../components/Icons';

/** 01:45–02:00  Penutup emosi + CTA. Visual jangkauan ialah ILUSTRASI potensi, bukan statistik. */

const LectureEnd: React.FC = () => {
  const t = useT();
  const o = tw(t, [3.6, 4.4], [1, 0], easeInOut);
  const dark = tw(t, [2.2, 4.0], [0, 0.75], easeInOut);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <AbsoluteFill style={{ transform: `scale(${interpolate(t, [0, 4.4], [1.5, 1.7])})`, transformOrigin: '50% 45%' }}>
        <Clip src="hook_kuliah36.mp4" playbackRate={0.7} style={{ filter: 'brightness(0.7) saturate(0.85) sepia(0.25) contrast(1.05)' }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(2,12,9,0.85) 0%, rgba(2,12,9,0.2) 35%, rgba(2,12,9,0.3) 55%, rgba(2,12,9,0.985) 69%, rgba(2,12,9,1) 100%)' }} />
      <AbsoluteFill style={{ background: `rgba(0,0,0,${dark})` }} />
      {/* ikon mikrofon dimatikan */}
      <div style={{ position: 'absolute', top: 1150, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: tw(t, [1.2, 1.8], [0, 1]) }}>
        <div style={{ position: 'relative', width: 150, height: 150, borderRadius: 150, border: `2px solid ${C.gold}`, display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'rgba(2,12,9,0.6)' }}>
          <IconMic size={86} color={t > 3.4 ? 'rgba(246,220,150,0.35)' : C.goldLight} />
          <div style={{ position: 'absolute', width: 4, height: 150 * tw(t, [3.2, 3.6], [0, 1]), background: C.goldLight, transform: 'rotate(45deg)', boxShadow: `0 0 12px ${C.gold}` }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Reach: React.FC = () => {
  const t = useT();
  const a = 4.0;
  const vis = Math.min(tw(t, [a, a + 0.6], [0, 1]), tw(t, [8.1, 8.6], [1, 0]));
  if (vis <= 0) return null;
  const spread = tw(t, [a + 0.2, a + 2.6], [0, 1], easeOut);
  const N = 8;
  return (
    <AbsoluteFill style={{ opacity: vis }}>
      <EmeraldBG pattern={0.06} glowY={0.4} seed="reach" particles={50} />
      <svg width={1080} height={1920} style={{ position: 'absolute' }}>
        {Array.from({ length: N }, (_, i) => {
          const ang = (i / N) * Math.PI * 2 + 0.4;
          const r = 360 * spread;
          const x = 540 + Math.cos(ang) * r;
          const y = 720 + Math.sin(ang) * r * 0.9;
          return <line key={i} x1={540} y1={720} x2={x} y2={y} stroke="rgba(246,220,150,0.45)" strokeWidth={2} strokeDasharray="6 10" strokeDashoffset={-t * 40} />;
        })}
      </svg>
      {Array.from({ length: N }, (_, i) => {
        const ang = (i / N) * Math.PI * 2 + 0.4;
        const r = 360 * spread;
        const x = 540 + Math.cos(ang) * r;
        const y = 720 + Math.sin(ang) * r * 0.9;
        const s = 0.55 + random(`r${i}`) * 0.2;
        return (
          <div key={i} style={{ position: 'absolute', left: x - 40, top: y - 80, opacity: spread, transform: `scale(${s}) rotate(${(random(`q${i}`) - 0.5) * 20}deg)` }}>
            <div style={{ width: 80, height: 160, borderRadius: 16, border: `3px solid ${C.goldLight}`, background: 'linear-gradient(160deg, rgba(23,112,79,0.9), rgba(4,20,15,0.9))', boxShadow: '0 0 30px rgba(246,220,150,0.35)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div style={{ width: 0, height: 0, borderLeft: '24px solid ' + C.goldLight, borderTop: '15px solid transparent', borderBottom: '15px solid transparent', marginLeft: 6 }} />
            </div>
          </div>
        );
      })}
      <div style={{ position: 'absolute', left: 540 - 160, top: 720 - 346, transform: `scale(${0.8 + 0.2 * tw(t, [a, a + 0.8], [0, 1], back)})` }}>
        <Phone width={320}>
          <Clip src="sc01_subtitle_kuliah36.mp4" />
        </Phone>
      </div>
      <div style={{ position: 'absolute', top: 1150, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10 }}>
        <KineticIn at={5.0} from="up">
          <Text3D size={84} depth={11}>ANDA BERDAKWAH.</Text3D>
        </KineticIn>
        <KineticIn at={6.0} from="zoom">
          <Text3D size={56} gold depth={8}>{'KAMI URUSKAN KANDUNGAN\nDIGITAL ANDA.'}</Text3D>
        </KineticIn>
      </div>
    </AbsoluteFill>
  );
};

const EndCard: React.FC = () => {
  const t = useT();
  const a = 8.4;
  if (t < a) return null;
  const pulse = 1 + 0.03 * Math.sin((t - a) * 4);
  return (
    <AbsoluteFill style={{ opacity: tw(t, [a, a + 0.4], [0, 1]) }}>
      <EmeraldBG pattern={0.08} glowY={0.36} seed="end" particles={40} />
      <div style={{ position: 'absolute', top: 360, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26 }}>
        <KineticIn at={a + 0.1} from="zoom" dur={0.7}>
          <Logo width={700} style={{ filter: 'drop-shadow(0 0 20px rgba(246,220,150,0.4))' }} />
        </KineticIn>
        <GoldLine width={620} progress={tw(t, [a + 0.4, a + 1.2], [0, 1])} />
        <KineticIn at={a + 0.3} from="tilt" dur={0.7}>
          <Text3D size={92} gold depth={13}>{'DAKWAH DIGITAL'}</Text3D>
          <Text3D size={116} depth={14} letterSpacing={2}>
            CREATIVE
          </Text3D>
        </KineticIn>
        <KineticIn at={a + 0.6} from="up">
          <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 36, letterSpacing: 12, color: C.goldLight }}>BY UD CREATIVE EMPIRE</div>
        </KineticIn>
        <KineticIn at={a + 0.9} from="up">
          <div style={{ fontFamily: FONT, fontWeight: 700, fontStyle: 'italic', fontSize: 34, color: C.cream, marginTop: 10 }}>Ilmu disampaikan, dakwah diperluaskan.</div>
        </KineticIn>
        <KineticIn at={a + 1.1} from="zoom" style={{ marginTop: 22 }}>
          <div
            style={{
              transform: `scale(${pulse})`,
              padding: '24px 70px 22px',
              borderRadius: 999,
              background: GOLD_GRAD,
              fontFamily: FONT,
              color: '#1d1404',
              textAlign: 'center',
              boxShadow: '0 0 60px rgba(246,220,150,0.55), 0 20px 50px rgba(0,0,0,0.5)',
            }}
          >
            <div style={{ fontWeight: 900, fontSize: 54, letterSpacing: 2, lineHeight: 1 }}>TEMPAH SEGERA</div>
            <div style={{ fontWeight: 800, fontSize: 26, letterSpacing: 6, marginTop: 8, color: C.emerald800 }}>( SLOT TERHAD )</div>
          </div>
        </KineticIn>
        {/* No. telefon diberikan oleh pemilik (07/12/2026) */}
        <KineticIn at={a + 1.4} from="up" style={{ marginTop: 8 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 18, padding: '14px 36px', borderRadius: 22, border: `2px solid ${C.gold}`, background: 'rgba(2,12,9,0.55)' }}>
            <IconPhone size={54} color={C.goldLight} stroke={4} />
            <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 64, letterSpacing: 2, color: C.white, lineHeight: 1 }}>019-400 9726</div>
          </div>
        </KineticIn>
      </div>
      <LightSweep at={a + 0.5} dur={1.2} />
    </AbsoluteFill>
  );
};

export const S8Closing: React.FC = () => (
  <AbsoluteFill style={{ background: C.emerald900 }}>
    <LectureEnd />
    <Reach />
    <EndCard />
    <Vignette strength={0.35} />
  </AbsoluteFill>
);
