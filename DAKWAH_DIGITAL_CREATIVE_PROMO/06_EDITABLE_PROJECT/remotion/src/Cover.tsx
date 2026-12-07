import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { C, FONT, GOLD_GRAD, Text3D, StarPattern, Particles, Vignette } from './components/core';
import { Logo, Phone } from './components/Devices';
import { IconPhone } from './components/Icons';

/**
 * COVER VIDEO (berbeza daripada thumbnail): teks minimum, visual besar.
 * 9:16 — semua elemen utama dalam zon tengah y≈300–1600 supaya selamat apabila
 * grid profil memotong ke 3:4 (1080×1440) atau 1:1 (1080×1080).
 * Harga & no. telefon daripada pemilik.
 */
const shot = (src: string) => <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />;

const Backdrop: React.FC<{ blur?: number }> = ({ blur = 38 }) => (
  <AbsoluteFill style={{ background: C.emerald900, overflow: 'hidden' }}>
    <Img src={staticFile('img/thumb-kuliah27.jpg')} style={{ position: 'absolute', inset: -80, width: 'calc(100% + 160px)', height: 'calc(100% + 160px)', objectFit: 'cover', filter: `blur(${blur}px) saturate(1.1)`, opacity: 0.55 }} />
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(3,26,19,0.92) 0%, rgba(6,48,34,0.72) 45%, rgba(3,26,19,0.95) 100%)' }} />
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse 55% 30% at 50% 60%, rgba(246,220,150,0.32), transparent 70%)' }} />
    <StarPattern opacity={0.07} />
    <Particles n={50} seed="cover" />
  </AbsoluteFill>
);

const PriceRibbon: React.FC<{ scale?: number }> = ({ scale = 1 }) => (
  <div style={{ transform: `scale(${scale})`, display: 'flex', alignItems: 'center', gap: 16, whiteSpace: 'nowrap', padding: '16px 40px', borderRadius: 999, background: GOLD_GRAD, boxShadow: '0 0 60px rgba(246,220,150,0.55), 0 16px 40px rgba(0,0,0,0.55)', fontFamily: FONT, color: '#1d1404' }}>
    <span style={{ fontWeight: 800, fontSize: 30, letterSpacing: 2 }}>PAKEJ DARI</span>
    <span style={{ fontWeight: 900, fontSize: 58, letterSpacing: -1, lineHeight: 1 }}>RM250</span>
    <span style={{ fontWeight: 800, fontSize: 28 }}>/ BULAN</span>
  </div>
);

const Contact: React.FC<{ size?: number }> = ({ size = 44 }) => (
  <div style={{ display: 'flex', alignItems: 'center', gap: 14, whiteSpace: 'nowrap', padding: '10px 30px', borderRadius: 18, border: `2px solid ${C.gold}`, background: 'rgba(2,12,9,0.65)', fontFamily: FONT }}>
    <span style={{ fontWeight: 900, fontSize: size * 0.62, letterSpacing: 3, color: C.goldLight }}>TEMPAH</span>
    <IconPhone size={size} color={C.goldLight} stroke={4} />
    <span style={{ fontWeight: 900, fontSize: size, letterSpacing: 2, color: C.white, lineHeight: 1 }}>019-400 9726</span>
  </div>
);

const Fan: React.FC<{ center: number; side: number; spread: number }> = ({ center, side, spread }) => (
  <div style={{ position: 'relative', width: center + spread * 2 + side, height: center * 2.17 }}>
    <div style={{ position: 'absolute', left: 0, top: center * 0.22, transform: 'rotate(-11deg)' }}>
      <Phone width={side} glow={0.2}>{shot('img/thumb-newhook.jpg')}</Phone>
    </div>
    <div style={{ position: 'absolute', right: 0, top: center * 0.22, transform: 'rotate(11deg)' }}>
      <Phone width={side} glow={0.2}>{shot('img/thumb-ketenangan.jpg')}</Phone>
    </div>
    <div style={{ position: 'absolute', left: '50%', top: 0, transform: 'translateX(-50%)', zIndex: 2 }}>
      <Phone width={center} glow={0.5}>{shot('img/thumb-kuliah27.jpg')}</Phone>
    </div>
  </div>
);

/** Cover 9:16 (TikTok / Reels / Shorts) */
export const Cover: React.FC = () => (
  <AbsoluteFill>
    <Backdrop />
    {/* luar zon potong grid: logo */}
    <div style={{ position: 'absolute', top: 150, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <Logo width={440} />
    </div>
    {/* zon tengah */}
    <div style={{ position: 'absolute', top: 330, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 34, letterSpacing: 10, color: C.goldLight, marginBottom: 10 }}>DAKWAH DIGITAL CREATIVE</div>
      <Text3D size={124} depth={14}>{'KULIAH ANDA'}</Text3D>
      <Text3D size={150} gold depth={18} style={{ marginTop: 2 }}>
        {'JADI KLIP'}
      </Text3D>
      <Text3D size={84} depth={10} style={{ marginTop: 6 }}>
        {'MEDIA SOSIAL'}
      </Text3D>
    </div>
    <div style={{ position: 'absolute', top: 820, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <Fan center={290} side={230} spread={150} />
    </div>
    <div style={{ position: 'absolute', top: 1405, left: 0, right: 0, display: 'flex', justifyContent: 'center', zIndex: 5 }}>
      <PriceRibbon />
    </div>
    <div style={{ position: 'absolute', top: 1540, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
      <Contact />
    </div>
    <Vignette strength={0.35} />
  </AbsoluteFill>
);

/** Cover 16:9 (YouTube / Facebook) 1280×720 */
export const CoverWide: React.FC = () => (
  <AbsoluteFill>
    <Backdrop blur={30} />
    <div style={{ position: 'absolute', left: 56, top: 60, width: 640, display: 'flex', flexDirection: 'column', alignItems: 'flex-start' }}>
      <Logo width={290} />
      <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 22, letterSpacing: 7, color: C.goldLight, margin: '22px 0 6px' }}>DAKWAH DIGITAL CREATIVE</div>
      <Text3D size={76} depth={10} style={{ textAlign: 'left' }}>
        {'KULIAH ANDA'}
      </Text3D>
      <Text3D size={100} gold depth={13}>
        {'JADI KLIP'}
      </Text3D>
      <Text3D size={56} depth={7}>
        {'MEDIA SOSIAL'}
      </Text3D>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 14, marginTop: 26, alignItems: 'flex-start' }}>
        <div style={{ transform: 'scale(0.74)', transformOrigin: 'left center' }}>
          <PriceRibbon />
        </div>
        <div style={{ transform: 'scale(0.8)', transformOrigin: 'left center' }}>
          <Contact size={40} />
        </div>
      </div>
    </div>
    <div style={{ position: 'absolute', right: 34, top: 95 }}>
      <Fan center={205} side={150} spread={92} />
    </div>
    <Vignette strength={0.3} />
  </AbsoluteFill>
);
