import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { C, FONT, lerp, pop, soft } from './theme';
import { Icon, Phone } from './ui';
import { ScreenAccess, ScreenHome, ScreenRegister } from './screens';

const STEPS = ['Daftar akaun', 'Aktifkan akses', 'Mula belajar'];

export const Scene3: React.FC = () => {
  const f = useCurrentFrame();
  const cta = pop(f, 48, 11);
  const pulse = 1 + 0.022 * Math.max(0, Math.sin((f - 70) / 7.5)) * (f > 70 ? 1 : 0);
  const shine = lerp(f, 72, 98, -30, 130, (x) => x);
  const phones = [<ScreenRegister key="a" />, <ScreenAccess key="b" days={30} ok />, <ScreenHome key="c" p={lerp(f, 34, 62, 0.1, 0.7)} />];
  return (
    <AbsoluteFill style={{ fontFamily: FONT }}>
      <div style={{ position: 'absolute', left: 110, top: 44, width: 860, height: 868, borderRadius: 48, background: 'linear-gradient(180deg,#fffdf8,#fff1da)', boxShadow: '0 40px 90px #0d0106aa', color: '#4a1221' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 26, padding: '32px 46px 0' }}>
          <Img src={staticFile('img/udc-logo.png')} style={{ width: 160, height: 110, objectFit: 'contain', flex: 'none' }} />
          <div>
            <div style={{ fontWeight: 800, fontSize: 52, letterSpacing: '-.05em', lineHeight: 1.1, whiteSpace: 'nowrap' }}>UD Studio Academy</div>
            <div style={{ fontWeight: 600, fontSize: 25.5, letterSpacing: '-.02em', color: '#8a3a49', marginTop: 7, whiteSpace: 'nowrap' }}>Belajar AI. Bina Kemahiran Digital.</div>
          </div>
        </div>
        <div style={{ height: 2, background: '#ecd2ac', margin: '26px 46px 0' }} />
        <div style={{ position: 'relative', display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 14, padding: '22px 44px 0' }}>
          {STEPS.map((s, i) => {
            const k = pop(f, 12 + i * 5, 14), p = soft(f, 17 + i * 5);
            return (
              <div key={s} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 11, fontWeight: 700, fontSize: 24, letterSpacing: '-.035em', whiteSpace: 'nowrap', opacity: Math.min(1, k), transform: `scale(${0.7 + 0.3 * k})` }}>
                  <span style={{ width: 42, height: 42, borderRadius: '50%', display: 'grid', placeItems: 'center', background: 'linear-gradient(160deg,#ffe2a2,#dd9a3c)', fontWeight: 800, fontSize: 23 }}>{i + 1}</span>{s}
                </div>
                <div style={{ marginTop: 20, opacity: Math.min(1, p * 1.2), transform: `translateY(${(1 - p) * 90}px)` }}>
                  <Phone width={246}>{phones[i]}</Phone>
                </div>
              </div>
            );
          })}
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, bottom: 15, textAlign: 'center', fontWeight: 600, fontSize: 19, color: '#9a6a5e', opacity: lerp(f, 30, 42, 0, 1) }}>Paparan contoh. Rupa sebenar mungkin berbeza.</div>
      </div>

      {/* pelekat AKAN DATANG */}
      <div style={{ position: 'absolute', right: 62, top: 18, height: 56, display: 'flex', alignItems: 'center', padding: '0 26px', borderRadius: 30, background: 'linear-gradient(150deg,#a02a41,#6b1428)', border: `2px solid ${C.goldLit}`, color: C.cream, fontWeight: 800, fontSize: 23, letterSpacing: '.07em', boxShadow: '0 14px 30px #1a030a88', transform: `rotate(4deg) scale(${pop(f, 30, 10)})` }}>AKAN DATANG</div>

      <div style={{ position: 'absolute', left: 0, right: 0, top: 934, display: 'flex', justifyContent: 'center' }}>
        <div style={{ position: 'relative', overflow: 'hidden', height: 82, borderRadius: 42, display: 'flex', alignItems: 'center', gap: 15, padding: '0 46px', background: 'linear-gradient(170deg,#ffeebf,#f0c072 55%,#dd9a3f)', color: '#4a1221', fontWeight: 800, fontSize: 38, letterSpacing: '-.035em', boxShadow: '0 16px 44px #ffb75a44', transform: `scale(${cta * pulse})` }}>
          Nantikan pelancaran <Icon n="arrow" s={36} w={2.6} />
          <div style={{ position: 'absolute', top: -20, bottom: -20, left: `${shine}%`, width: 70, background: 'linear-gradient(90deg,transparent,#ffffffb0,transparent)', transform: 'skewX(-18deg)' }} />
        </div>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1031, textAlign: 'center', fontWeight: 600, fontSize: 22, letterSpacing: '.24em', textIndent: '.24em', color: '#f3d9b4', opacity: lerp(f, 60, 72, 0, 1) }}>UD CREATIVE EMPIRE</div>
    </AbsoluteFill>
  );
};
