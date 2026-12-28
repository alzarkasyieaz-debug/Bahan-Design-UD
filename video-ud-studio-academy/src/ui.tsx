import React from 'react';
import { Img, staticFile } from 'remotion';
import { C, FONT } from './theme';

const P: Record<string, React.ReactNode> = {
  calendar: <><rect x="3.5" y="5" width="17" height="15.5" rx="2.5" /><path d="M3.5 10h17M8 2.8v4M16 2.8v4M8 14h.01M12 14h.01M16 14h.01M8 17h.01M12 17h.01" /></>,
  bolt: <path d="M13.2 2.5 4.5 13.6h6.2l-.9 7.9 8.7-11.1h-6.2z" />,
  layers: <path d="m12 3 9 4.7-9 4.7-9-4.7zM3 12.2l9 4.7 9-4.7M3 16.4l9 4.7 9-4.7" />,
  chart: <path d="M4 20.5v-6h4v6zM10 20.5v-10.500h4v10.500zM16 20.5v-16h4v16z" />,
  cap: <path d="M12 4 1.800 9 12 14l10.200-5zM6 11.500v4.700c1.600 1.600 3.700 2.300 6 2.300s4.400-.7 6-2.300v-4.700M22.200 9v5.500" />,
  check: <path d="m5 12.500 4.600 4.700L19 7.500" />,
  play: <path d="M8 5.500v13l10.500-6.500z" fill="currentColor" />,
  home: <path d="M4 11 12 4l8 7v9h-5.500v-5.500h-5V20H4z" />,
  copy: <><rect x="8.500" y="8.500" width="11.500" height="11.500" rx="2.500" /><path d="M5.500 15.500H4.800A1.300 1.300 0 0 1 3.500 14.200V4.800A1.300 1.300 0 0 1 4.800 3.500h9.400a1.300 1.300 0 0 1 1.300 1.300v.7" /></>,
  down: <path d="m6 9.500 6 6 6-6" />,
  arrow: <path d="M4 12h15M13 6l6 6-6 6" />,
};
export const Icon: React.FC<{ n: string; s?: number; w?: number; c?: string }> = ({ n, s = 24, w = 1.7, c = 'currentColor' }) => (
  <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" style={{ display: 'block', color: c, flex: 'none' }}>
    {P[n]}
  </svg>
);

/** Bintang empat bucu jenama (✦). */
export const Spark: React.FC<{ s?: number; c?: string; style?: React.CSSProperties }> = ({ s = 20, c = C.goldLit, style }) => (
  <svg width={s} height={s} viewBox="0 0 24 24" style={{ display: 'block', flex: 'none', ...style }}>
    <path d="M12 0c1 7.200 4.800 11 12 12-7.200 1-11 4.800-12 12-1-7.200-4.800-11-12-12 7.200-1 11-4.800 12-12z" fill={c} />
  </svg>
);

export const Pattern: React.FC<{ size?: number; opacity?: number }> = ({ size = 160, opacity = 0.09 }) => (
  <div style={{ position: 'absolute', inset: 0, opacity, backgroundImage: `url(${staticFile('img/arabesque.png')})`, backgroundSize: `${size}px ${size}px` }} />
);

export const Motif: React.FC<{ size: number; style?: React.CSSProperties }> = ({ size, style }) => (
  <Img src={staticFile('img/motif.png')} style={{ width: size, height: size, display: 'block', WebkitMaskImage: 'radial-gradient(circle,#000 34%,transparent 69%)', maskImage: 'radial-gradient(circle,#000 34%,transparent 69%)', ...style }} />
);

/** Isi skrin direka pada lebar logik 390 px, kemudian diskalakan mengikut saiz bingkai. */
export const Phone: React.FC<{ width: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ width, children, style }) => {
  const W = 390, H = 844, B = 11;
  const k = width / (W + B * 2);
  return (
    <div style={{ width, height: (H + B * 2) * k, position: 'relative', ...style }}>
      <div style={{ width: W + B * 2, height: H + B * 2, transform: `scale(${k})`, transformOrigin: '0 0', borderRadius: 66, background: 'linear-gradient(145deg,#5b4a45,#0c0507 14%,#0c0507 84%,#6d5548)', padding: B, boxShadow: '0 34px 70px #0a010599, 0 0 0 1.500px #a57f5c66' }}>
        <div style={{ width: W, height: H, borderRadius: 55, overflow: 'hidden', position: 'relative', background: C.ink, fontFamily: FONT, color: C.cream }}>
          <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at top right,#5a1220,transparent 60%),#17090e' }} />
          <Pattern size={130} opacity={0.05} />
          {children}
          <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: 54, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '4px 30px 0', fontWeight: 700, fontSize: 16 }}>
            <span>9:41</span>
            <svg width="62" height="14" viewBox="0 0 62 14" fill={C.cream}>
              <rect x="0" y="9" width="3" height="5" rx="1" /><rect x="5" y="6" width="3" height="8" rx="1" /><rect x="10" y="3" width="3" height="11" rx="1" /><rect x="15" y="0" width="3" height="14" rx="1" />
              <rect x="32.700" y="1.700" width="24" height="11" rx="3.500" fill="none" stroke={C.cream} strokeOpacity=".6" /><rect x="34.500" y="3.500" width="18" height="7.400" rx="2" /><rect x="58.500" y="5" width="2" height="4.500" rx="1" opacity=".6" />
            </svg>
          </div>
          <div style={{ position: 'absolute', top: 12, left: '50%', marginLeft: -58, width: 116, height: 33, borderRadius: 20, background: '#000' }} />
        </div>
      </div>
    </div>
  );
};

/** Komputer riba: skrin logik 1200 × 750. */
export const Laptop: React.FC<{ width: number; children: React.ReactNode }> = ({ width, children }) => {
  const k = width / 1240;
  return (
    <div style={{ width, height: 830 * k, position: 'relative' }}>
      <div style={{ transform: `scale(${k})`, transformOrigin: '0 0', width: 1240, height: 830, position: 'relative' }}>
        <div style={{ position: 'absolute', left: 0, top: 0, width: 1240, height: 790, borderRadius: '30px 30px 8px 8px', background: 'linear-gradient(150deg,#6b5a55,#0b0507 9%,#0b0507 88%,#5c4840)', padding: '20px 20px 20px', boxSizing: 'border-box', boxShadow: '0 40px 90px #0a010599, 0 0 0 2px #b28c6a55' }}>
          <div style={{ width: 1200, height: 750, borderRadius: 14, overflow: 'hidden', position: 'relative', background: C.ink, fontFamily: FONT, color: C.cream }}>
            <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at top right,#5a1220,transparent 57%),#17090e' }} />
            <Pattern size={150} opacity={0.06} />
            {children}
          </div>
        </div>
        <div style={{ position: 'absolute', left: -70, right: -70, top: 786, height: 34, borderRadius: '6px 6px 40px 40px', background: 'linear-gradient(180deg,#e9d5c6,#9c8174 30%,#4c3833 90%)', boxShadow: '0 26px 40px #0a0105aa' }}>
          <div style={{ width: 210, height: 13, margin: '0 auto', borderRadius: '0 0 14px 14px', background: '#7b635a' }} />
        </div>
      </div>
    </div>
  );
};

export const Coin: React.FC<{ icon: string; size: number; spin?: number }> = ({ icon, size, spin = 0 }) => {
  const sx = Math.max(0.05, Math.abs(Math.cos(spin)));
  return (
    <div style={{ width: size, height: size, transform: `scaleX(${sx})`, borderRadius: '50%', display: 'grid', placeItems: 'center', background: 'radial-gradient(circle at 34% 26%,#fff0c4 0%,#f8cf7f 26%,#e2a23f 62%,#b9742a 100%)', boxShadow: `inset 0 0 0 ${size * 0.035}px #ffe3a666, inset 0 -${size * 0.05}px ${size * 0.09}px #8a4c1666, 0 ${size * 0.07}px ${size * 0.14}px #6b2f1a55` }}>
      <Icon n={icon} s={size * 0.52} w={2} c="#5a1626" />
    </div>
  );
};
