import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { C, EmeraldBG, FONT, GOLD_GRAD, Text3D } from './components/core';
import { Logo, Phone } from './components/Devices';
import { IconPhone } from './components/Icons';

/**
 * Thumbnail promosi 1080x1920 (bingkai pegun).
 * Kandungan: mesej utama, 3 contoh hasil kerja sebenar, harga dari RM250 (harga pemilik),
 * CTA "TEMPAH SEGERA (SLOT TERHAD)" dan no. telefon 019-400 9726 (diberikan pemilik).
 */
const shot = (src: string) => <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />;

export const Thumbnail: React.FC = () => (
  <AbsoluteFill>
    <EmeraldBG glowY={0.6} pattern={0.09} seed="thumb" particles={60} />
    {/* sinaran emas di belakang telefon */}
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse 60% 22% at 50% 64%, rgba(246,220,150,0.28), transparent 70%)' }} />
    <div style={{ position: 'absolute', top: 120, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <Logo width={500} />
    </div>
    <div style={{ position: 'absolute', top: 245, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <Text3D size={92} depth={12}>{'KULIAH & CERAMAH\nANDA,'}</Text3D>
      <Text3D size={118} gold depth={16} style={{ marginTop: 6 }}>
        {'KAMI JADIKAN\nKLIP VIDEO'}
      </Text3D>
      <div style={{ marginTop: 14, padding: '10px 34px', borderRadius: 14, background: 'rgba(2,12,9,0.6)', border: `2px solid ${C.gold}`, fontFamily: FONT, fontWeight: 900, fontSize: 48, letterSpacing: 3, color: C.white }}>
        UNTUK MEDIA SOSIAL
      </div>
    </div>
    {/* 3 contoh hasil kerja */}
    <div style={{ position: 'absolute', top: 915, left: 0, right: 0, height: 560 }}>
      <div style={{ position: 'absolute', left: 110, top: 70, transform: 'rotate(-10deg)' }}>
        <Phone width={230} glow={0.2}>{shot('img/thumb-kuliah27.jpg')}</Phone>
      </div>
      <div style={{ position: 'absolute', right: 110, top: 70, transform: 'rotate(10deg)' }}>
        <Phone width={230} glow={0.2}>{shot('img/thumb-ketenangan.jpg')}</Phone>
      </div>
      <div style={{ position: 'absolute', left: 540 - 135, top: 0, zIndex: 2 }}>
        <Phone width={270} glow={0.45}>{shot('img/thumb-newhook.jpg')}</Phone>
      </div>
      {/* lencana harga */}
      <div
        style={{
          position: 'absolute',
          right: 60,
          top: -30,
          zIndex: 3,
          width: 230,
          height: 230,
          borderRadius: 230,
          background: GOLD_GRAD,
          border: '6px solid #fff3cf',
          boxShadow: '0 0 50px rgba(246,220,150,0.6), 0 16px 40px rgba(0,0,0,0.55)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          transform: 'rotate(12deg)',
          fontFamily: FONT,
          color: '#1d1404',
        }}
      >
        <div style={{ fontWeight: 800, fontSize: 26, letterSpacing: 2 }}>DARI</div>
        <div style={{ fontWeight: 900, fontSize: 50, lineHeight: 1, letterSpacing: -1 }}>RM250</div>
        <div style={{ fontWeight: 800, fontSize: 24 }}>/ BULAN</div>
      </div>
    </div>
    {/* CTA + telefon */}
    <div style={{ position: 'absolute', top: 1560, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18 }}>
      <div style={{ padding: '20px 70px 18px', borderRadius: 999, background: GOLD_GRAD, fontFamily: FONT, color: '#1d1404', textAlign: 'center', boxShadow: '0 0 70px rgba(246,220,150,0.55), 0 18px 40px rgba(0,0,0,0.5)' }}>
        <div style={{ fontWeight: 900, fontSize: 60, letterSpacing: 2, lineHeight: 1 }}>TEMPAH SEGERA</div>
        <div style={{ fontWeight: 800, fontSize: 26, letterSpacing: 6, marginTop: 6, color: C.emerald800 }}>( SLOT TERHAD )</div>
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 16, padding: '12px 34px', borderRadius: 20, border: `2px solid ${C.gold}`, background: 'rgba(2,12,9,0.6)' }}>
        <IconPhone size={50} color={C.goldLight} stroke={4} />
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 60, letterSpacing: 2, color: C.white, lineHeight: 1 }}>019-400 9726</div>
      </div>
    </div>
  </AbsoluteFill>
);
