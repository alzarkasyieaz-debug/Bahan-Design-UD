import React from 'react';
import { AbsoluteFill, interpolate } from 'remotion';
import { C, Chip, EmeraldBG, FONT, GOLD_GRAD, KineticIn, LightSweep, Text3D, tw, useT, back, easeInOut } from '../components/core';
import { IconPlay } from '../components/Icons';

/**
 * 01:30–01:45  Pakej & harga — SUMBER: Proposal_Dakwah_Digital_Creative.pdf (ms. 6–7, 12) dan poster rasmi.
 * Harga DIKEMAS KINI oleh pemilik (06/12/2026): Lite RM250/5 video, Active RM450/12, Pro RM750/20 (disyorkan), Elite RM1,000/30, Trial RM150/3 video.
 * Bilangan video & skop kekal seperti proposal.
 * Had rakaman DIKEMAS KINI oleh pemilik: maksimum 1–3 rakaman video setiap pakej (Lite 1, Active 2, Pro 3, Elite 3).
 * Ditambah atas arahan pemilik: setiap pakej (termasuk percubaan) merangkumi copywriting & poster bagi setiap video.
 */
const PKG = [
  { n: 'Dakwah Lite', p: 'RM250', v: '5 video pendek', d: 'Maks. 1 rakaman video', at: 1.4 },
  { n: 'Dakwah Active', p: 'RM450', v: '12 video pendek', d: 'Maks. 2 rakaman video', at: 2.2 },
  { n: 'Dakwah Pro', p: 'RM750', v: '20 video pendek', d: 'Maks. 3 rakaman video', at: 3.0, pro: true },
  { n: 'Dakwah Elite', p: 'RM1,000', v: '30 video pendek', d: 'Maks. 3 rakaman video', at: 4.6 },
];

const Card: React.FC<{ k: (typeof PKG)[number] }> = ({ k }) => {
  const t = useT();
  const p = tw(t, [k.at, k.at + 0.55], [0, 1], back);
  const glow = k.pro ? 0.5 + 0.5 * Math.sin((t - 3.8) * 3) : 0;
  return (
    <div
      style={{
        position: 'relative',
        height: 440,
        borderRadius: 28,
        padding: 4,
        background: k.pro ? GOLD_GRAD : 'linear-gradient(160deg, rgba(217,178,95,0.8), rgba(217,178,95,0.2))',
        opacity: tw(t, [k.at, k.at + 0.2], [0, 1]),
        transform: `perspective(1200px) rotateX(${(1 - p) * 50}deg) scale(${(k.pro ? 1.05 : 1) * (0.7 + 0.3 * p)})`,
        boxShadow: k.pro ? `0 0 ${50 + 40 * glow}px rgba(246,220,150,${0.45 + 0.25 * glow}), 0 30px 70px rgba(0,0,0,0.5)` : '0 30px 70px rgba(0,0,0,0.45)',
        zIndex: k.pro ? 2 : 1,
      }}
    >
      {k.pro && (
        <div style={{ position: 'absolute', top: -24, left: 0, right: 0, display: 'flex', justifyContent: 'center', zIndex: 3 }}>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 21, letterSpacing: 2, padding: '9px 20px', borderRadius: 999, background: C.emerald800, color: C.goldLight, border: `2px solid ${C.goldLight}` }}>
            ★ Pakej Disyorkan
          </div>
        </div>
      )}
      <div
        style={{
          height: '100%',
          borderRadius: 24,
          background: k.pro ? 'linear-gradient(170deg, #fff6dc 0%, #f1d58e 100%)' : 'linear-gradient(170deg, #0f5139 0%, #062019 100%)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 6,
          fontFamily: FONT,
        }}
      >
        <div style={{ fontWeight: 900, fontSize: 30, letterSpacing: 2, color: k.pro ? C.emerald700 : C.goldLight }}>{k.n}</div>
        <div style={{ fontWeight: 900, fontSize: k.p.length > 6 ? 74 : 84, lineHeight: 1.05, color: k.pro ? '#1d1404' : C.white, letterSpacing: -2 }}>{k.p}</div>
        <div style={{ fontWeight: 700, fontSize: 26, color: k.pro ? C.emerald700 : C.cream }}>/ bulan</div>
        <div style={{ width: '70%', height: 2, background: k.pro ? 'rgba(7,38,28,0.25)' : 'rgba(217,178,95,0.4)', margin: '12px 0' }} />
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, fontWeight: 800, fontSize: 30, color: k.pro ? '#1d1404' : C.white }}>
          <IconPlay size={36} color={k.pro ? C.emerald700 : C.goldLight} stroke={4} /> {k.v}
        </div>
        <div style={{ fontWeight: 600, fontSize: 21, color: k.pro ? C.emerald700 : C.gold, marginTop: 4 }}>{k.d}</div>
        <div style={{ marginTop: 10, padding: '7px 16px', borderRadius: 999, fontWeight: 800, fontSize: 19, letterSpacing: 0.5, background: k.pro ? C.emerald700 : 'rgba(217,178,95,0.18)', color: k.pro ? C.goldLight : C.goldLight, border: k.pro ? 'none' : `1.5px solid ${C.gold}` }}>
          + Copywriting & Poster setiap video
        </div>
      </div>
    </div>
  );
};

export const S7Pricing: React.FC = () => {
  const t = useT();
  const gridOut = tw(t, [9.5, 10.1], [0, 1], easeInOut);
  const trialIn = tw(t, [9.9, 10.6], [0, 1], back);
  return (
    <AbsoluteFill>
      <EmeraldBG pattern={0.06} glowY={0.5} seed="s7" />
      <AbsoluteFill style={{ opacity: 1 - gridOut, transform: `translateY(${-gridOut * 120}px) scale(${1 - gridOut * 0.15})` }}>
        <div style={{ position: 'absolute', top: 190, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18 }}>
          <KineticIn at={0.1} from="down">
            <Chip>Pakej Langganan Bulanan</Chip>
          </KineticIn>
          <KineticIn at={0.3} from="up">
            <Text3D size={64} depth={9}>Pilih Pakej Anda</Text3D>
          </KineticIn>
        </div>
        <div style={{ position: 'absolute', top: 385, left: 55, right: 55, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '44px 30px' }}>
          {PKG.map((k) => (
            <Card key={k.n} k={k} />
          ))}
        </div>
        <div style={{ position: 'absolute', top: 1362, left: 0, right: 0, textAlign: 'center', fontFamily: FONT, fontWeight: 800, fontSize: 30, color: C.goldLight, opacity: tw(t, [5.0, 5.4], [0, 1]) }}>
          Setiap Pakej Termasuk Copywriting & Poster
        </div>
        <div style={{ position: 'absolute', top: 1404, left: 0, right: 0, textAlign: 'center', fontFamily: FONT, fontWeight: 600, fontSize: 22, color: C.cream, opacity: tw(t, [5.2, 5.6], [0, 0.85]) }}>
          Harga pengenalan • Tertakluk kepada sebut harga akhir
        </div>
        <LightSweep at={3.8} dur={1.0} opacity={0.4} />
      </AbsoluteFill>
      {t > 9.8 && (
        <AbsoluteFill style={{ alignItems: 'center' }}>
          <div
            style={{
              position: 'absolute',
              top: 430,
              width: 900,
              borderRadius: 40,
              padding: 5,
              background: GOLD_GRAD,
              opacity: tw(t, [9.9, 10.2], [0, 1]),
              transform: `scale(${0.6 + 0.4 * trialIn}) rotate(${(1 - trialIn) * -4}deg)`,
              boxShadow: '0 0 90px rgba(246,220,150,0.45), 0 40px 100px rgba(0,0,0,0.6)',
            }}
          >
            <div style={{ borderRadius: 36, background: 'linear-gradient(170deg, #0f5139 0%, #04140f 100%)', padding: '56px 40px 50px', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16 }}>
              <Chip size={28}>Pakej Percubaan</Chip>
              <Text3D size={92} depth={12}>3 Video</Text3D>
              <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 40, color: C.cream, letterSpacing: 6 }}>Hanya</div>
              <Text3D size={170} gold depth={18} letterSpacing={-4}>
                RM150
              </Text3D>
              <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 28, color: C.goldLight, textAlign: 'center', lineHeight: 1.35, marginTop: 6 }}>
                Bayaran sekali sahaja
                <br />
                <span style={{ color: C.cream, fontWeight: 600, fontSize: 24 }}>3 video 30–90 saat • subtitle & headline
                <br />+ copywriting & poster setiap video</span>
              </div>
            </div>
          </div>
          <LightSweep at={10.4} dur={1.1} />
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
