import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { FONT, STEP, ease, lerp, usePortrait } from './theme';
import { Coin, Pattern, Phone } from './ui';
import { ScreenAccess, ScreenModules, ScreenProgress, ScreenPrompts } from './screens';
import { Easing, interpolate } from 'remotion';

export const LightBg: React.FC = () => {
  const f = useCurrentFrame();
  const dx = Math.sin(f / 60) * 60;
  return (
    <AbsoluteFill style={{ background: 'linear-gradient(160deg,#fff3dd,#f8dcb4 55%,#edbf96)' }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${88 - dx / 20}% 78%,#a4354a88,transparent 36%),radial-gradient(circle at ${6 + dx / 16}% 92%,#c0566488,transparent 34%),radial-gradient(circle at 14% 12%,#fffaf0,transparent 40%)` }} />
      <Pattern size={210} opacity={0.1} />
    </AbsoluteFill>
  );
};

const CARDS: { icon: string; a: (t: number) => string; b: string }[] = [
  { icon: 'calendar', a: (t) => `${days(t)} hari`, b: 'akses pembelajaran' },
  { icon: 'layers', a: () => 'Modul tersusun', b: 'langkah demi langkah' },
  { icon: 'bolt', a: () => 'Prompt eksklusif', b: 'siap guna untuk marketing' },
  { icon: 'chart', a: () => 'Pantau kemajuan', b: 'lihat perkembangan anda' },
];
const days = (t: number) => Math.round(lerp(t, 3, 27, 1, 30, Easing.out(Easing.quad)));

/** Kad direka pada 470 × 372 px, kemudian diskalakan (k). */
const SQUARE = { k: 1, top: 48, gap: 512, phone: { top: 462, width: 490 } };
const PORTRAIT: typeof SQUARE = { k: 1.36, top: 200, gap: 690, phone: { top: 762, width: 610 } };

export const Scene2: React.FC = () => {
  const f = useCurrentFrame();
  const L = usePortrait() ? PORTRAIT : SQUARE;
  // kedudukan karusel: bergerak 1 kad setiap STEP frame, selesai tepat selepas rentak
  let pos = 0;
  for (let i = 1; i < CARDS.length; i++) pos += interpolate(f, [i * STEP - 5, i * STEP + 11], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
  const screens = [<ScreenAccess key={0} days={days(f)} />, <ScreenModules key={1} t={f - STEP} />, <ScreenPrompts key={2} t={f - 2 * STEP} />, <ScreenProgress key={3} t={f - 3 * STEP} />];
  return (
    <AbsoluteFill style={{ fontFamily: FONT, color: '#4a1221' }}>
      {CARDS.map((c, i) => {
        const d = i - pos, ad = Math.min(1, Math.abs(d));
        if (Math.abs(d) > 1.9) return null;
        const t = f - i * STEP;
        return (
          <div key={i} style={{ position: 'absolute', left: 540 - 235 + d * L.gap, top: L.top + (372 * (L.k - 1)) / 2, width: 470, height: 372, borderRadius: 44, background: 'linear-gradient(180deg,#fffaf0,#ffe3b9)', boxShadow: `0 24px 50px rgba(110,40,30,${0.26 * (1 - ad * 0.7)}), inset 0 0 0 2px #fff`, opacity: 1 - ad * 0.45, transform: `scale(${(1 - ad * 0.09) * L.k})`, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <div style={{ marginTop: 34 }}><Coin icon={c.icon} size={168} spin={i === 0 ? lerp(t, 0, 26, 5.5, 0, Easing.out(Easing.cubic)) : lerp(t, -5, 22, Math.PI * 2, 0, Easing.out(Easing.cubic))} /></div>
            <div style={{ width: 110, height: 13, borderRadius: '50%', background: '#7a35203d', marginTop: 9 }} />
            <div style={{ fontWeight: 800, fontSize: 47, letterSpacing: '-.05em', marginTop: 13, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' }}>{c.a(t)}</div>
            <div style={{ fontWeight: 600, fontSize: 27, letterSpacing: '-.02em', color: '#7a3140', marginTop: 3, whiteSpace: 'nowrap' }}>{c.b}</div>
          </div>
        );
      })}
      <div style={{ position: 'absolute', left: 540 - L.phone.width / 2, top: L.phone.top + Math.sin(f / 20) * 4 }}>
        <Phone width={L.phone.width}>
          {screens.map((s, i) => (Math.abs(i - pos) < 1 ? <div key={i} style={{ position: 'absolute', inset: 0, transform: `translateX(${(i - pos) * 100}%)` }}>{s}</div> : null))}
        </Phone>
      </div>
    </AbsoluteFill>
  );
};
