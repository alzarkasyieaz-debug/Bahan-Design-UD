import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { EMERALD_DEEP, GOLD, GOLD_LIGHT, GoldParticles, Ornament, StudioBackground, goldText } from './ui';

export const Cover: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: EMERALD_DEEP }}>
    <StudioBackground warmth={0.9} />
    {/* Foto asal — wajah tidak diubah */}
    <div style={{ position: 'absolute', left: 0, top: 300, width: 1080, height: 1170, overflow: 'hidden' }}>
      <Img src={staticFile('media/rujukan-watak.jpg')} style={{ width: 1080, height: 1170, objectFit: 'cover', objectPosition: '50% 20%', filter: 'contrast(1.06) saturate(0.95) sepia(0.08)' }} />
      <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(3,19,13,0.95) 0%, rgba(3,19,13,0) 22%, rgba(3,19,13,0) 52%, rgba(3,19,13,0.96) 100%)' }} />
      <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(80% 70% at 50% 40%, rgba(0,0,0,0) 55%, rgba(3,19,13,0.85) 100%)' }} />
    </div>
    <GoldParticles count={36} />
    <div style={{ position: 'absolute', top: 120, width: '100%', textAlign: 'center' }}>
      <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 64, letterSpacing: 16, ...goldText }}>PERINGATAN DIRI</div>
      <Ornament width={520} />
      <div style={{ marginTop: 10, display: 'inline-block', padding: '8px 26px', border: `2px solid ${GOLD}`, borderRadius: 999, fontFamily: 'Cinzel', fontWeight: 700, fontSize: 30, letterSpacing: 8, color: GOLD_LIGHT, background: 'rgba(3,19,13,0.6)' }}>EPISOD 02</div>
    </div>
    <div style={{ position: 'absolute', top: 1180, width: '100%', textAlign: 'center' }}>
      <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 118, letterSpacing: 8, lineHeight: 1, ...goldText }}>HAKIKAT</div>
      <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 168, letterSpacing: 8, lineHeight: 1.05, ...goldText }}>REZEKI</div>
      <Ornament width={600} />
      <div style={{ marginTop: 18, fontFamily: 'Inter', fontWeight: 700, fontSize: 44, color: '#FFFFFF', letterSpacing: 2, textShadow: '0 3px 10px rgba(0,0,0,0.8)' }}>Rezeki bukan sekadar harta</div>
      <div style={{ marginTop: 34, fontFamily: 'Inter', fontWeight: 500, fontSize: 32, color: GOLD_LIGHT }}>Datuk Wira Dr. Khairuddin at-Takiri</div>
    </div>
  </AbsoluteFill>
);
