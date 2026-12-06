import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { C, Chip, EmeraldBG, FONT, GOLD_GRAD, Text3D } from './components/core';
import { Logo, Phone } from './components/Devices';

/** Thumbnail promosi 1080x1920 (bingkai pegun) */
export const Thumbnail: React.FC = () => (
  <AbsoluteFill style={{ textTransform: 'capitalize' }}>
    <EmeraldBG glowY={0.55} pattern={0.08} seed="thumb" particles={40} />
    <div style={{ position: 'absolute', top: 200, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <Logo width={560} />
    </div>
    <div style={{ position: 'absolute', top: 330, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4 }}>
      <Text3D size={100} depth={13}>{'Kuliah & Ceramah\nAnda,'}</Text3D>
      <Text3D size={100} gold depth={13} style={{ marginTop: 8 }}>
        {'Kami Jadikan\nKlip Video'}
      </Text3D>
      <Text3D size={58} depth={8} style={{ marginTop: 8 }}>
        {'Untuk Media Sosial'}
      </Text3D>
    </div>
    <div style={{ position: 'absolute', top: 1020, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <div style={{ transform: 'rotate(-6deg) translateX(-120px)' }}>
        <Phone width={250}>
          <Img src={staticFile('img/thumb-newhook.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        </Phone>
      </div>
      <div style={{ position: 'absolute', transform: 'rotate(6deg) translateX(120px) translateY(30px)' }}>
        <Phone width={250}>
          <Img src={staticFile('img/thumb-kuliah27.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        </Phone>
      </div>
    </div>
    <div style={{ position: 'absolute', top: 1610, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18 }}>
      <div style={{ padding: '22px 46px', borderRadius: 999, background: GOLD_GRAD, fontFamily: FONT, fontWeight: 900, fontSize: 46, color: '#1d1404', boxShadow: '0 0 60px rgba(246,220,150,0.5)' }}>
        Dakwah Digital Creative
      </div>
      <Chip gold={false} size={28}>
        Pakej Dari RM250 / Bulan
      </Chip>
    </div>
  </AbsoluteFill>
);
