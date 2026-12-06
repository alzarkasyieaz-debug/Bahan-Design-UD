import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { C, Chip, EmeraldBG, FONT, GOLD_GRAD, Text3D } from './components/core';
import { Logo, Phone } from './components/Devices';

/** Thumbnail promosi 1080x1920 (bingkai pegun) */
export const Thumbnail: React.FC = () => (
  <AbsoluteFill>
    <EmeraldBG glowY={0.55} pattern={0.08} seed="thumb" particles={40} />
    <div style={{ position: 'absolute', top: 200, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <Logo width={560} />
    </div>
    <div style={{ position: 'absolute', top: 330, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4 }}>
      <Text3D size={118} depth={14}>{'HANYA KONGSI\nLINK KULIAH.'}</Text3D>
      <Text3D size={118} gold depth={14} style={{ marginTop: 8 }}>
        {'KAMI URUSKAN\nSELEBIHNYA.'}
      </Text3D>
    </div>
    <div style={{ position: 'absolute', top: 920, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <div style={{ transform: 'rotate(-6deg) translateX(-150px)' }}>
        <Phone width={330}>
          <Img src={staticFile('img/thumb-kuliah36.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        </Phone>
      </div>
      <div style={{ position: 'absolute', transform: 'rotate(6deg) translateX(150px) translateY(40px)' }}>
        <Phone width={330}>
          <Img src={staticFile('img/thumb-kuliah27.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        </Phone>
      </div>
    </div>
    <div style={{ position: 'absolute', top: 1420, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18 }}>
      <div style={{ padding: '22px 46px', borderRadius: 999, background: GOLD_GRAD, fontFamily: FONT, fontWeight: 900, fontSize: 46, color: '#1d1404', boxShadow: '0 0 60px rgba(246,220,150,0.5)' }}>
        DAKWAH DIGITAL CREATIVE
      </div>
      <Chip gold={false} size={28}>
        PAKEJ DARI RM399 / BULAN
      </Chip>
    </div>
  </AbsoluteFill>
);
