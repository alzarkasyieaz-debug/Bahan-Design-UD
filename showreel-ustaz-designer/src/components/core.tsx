import React from 'react';
import { AbsoluteFill, Img, OffthreadVideo, Sequence, random, staticFile } from 'remotion';
import { BODY, C, DISPLAY, GOLD, mix, outExpo, inExpo, ramp, starPts } from './theme';
import { useLayout } from './layout';

/** Latar navy dengan jubin bintang-dan-salib, cahaya dan debu emas */
export const Backdrop: React.FC<{ f: number; glow?: [number, number]; seed?: string; pattern?: number }> = ({ f, glow = [70, 40], seed = 'a', pattern = 0.17 }) => {
  const { W, H } = useLayout();
  return (
  <AbsoluteFill style={{ background: `radial-gradient(1200px 900px at ${glow[0]}% ${glow[1]}%, ${C.navy2} 0%, ${C.navy1} 48%, ${C.navy0} 100%)` }}>
    <svg width={W} height={H} style={{ position: 'absolute', opacity: pattern }}>
      <defs>
        <pattern id={`kh-${seed}`} width={180} height={180} patternUnits="userSpaceOnUse" patternTransform={`translate(${-f * 0.35} ${-f * 0.2})`}>
          <polygon points={starPts(90, 90, 90)} fill="none" stroke={C.gold} strokeWidth={1.6} />
          <polygon points={starPts(90, 90, 46, 22.5)} fill="none" stroke={C.gold} strokeWidth={1} />
        </pattern>
        <radialGradient id={`km-${seed}`} cx={`${glow[0]}%`} cy={`${glow[1]}%`} r="75%">
          <stop offset="0" stopColor="#fff" stopOpacity="0.15" />
          <stop offset="1" stopColor="#fff" />
        </radialGradient>
        <mask id={`mk-${seed}`}><rect width={W} height={H} fill={`url(#km-${seed})`} /></mask>
      </defs>
      <rect width={W} height={H} fill={`url(#kh-${seed})`} mask={`url(#mk-${seed})`} />
    </svg>
    <Dust f={f} seed={seed} />
  </AbsoluteFill>
  );
};

const Dust: React.FC<{ f: number; seed: string }> = ({ f, seed }) => {
  const { W, H } = useLayout();
  return (
  <svg width={W} height={H} style={{ position: 'absolute' }}>
    {Array.from({ length: 26 }, (_, i) => {
      const r = (k: string) => random(`${seed}${i}${k}`);
      const y = (((r('y') * H - f * (0.5 + r('v') * 1.4)) % H) + H) % H;
      return <circle key={i} cx={r('x') * W + Math.sin(f / 40 + i) * 14} cy={y} r={0.8 + r('s') * 2.2} fill={C.goldL} opacity={0.12 + 0.35 * r('o') * (0.6 + 0.4 * Math.sin(f / 9 + i))} />;
    })}
  </svg>
  );
};

/** Bintang khatam bergaris, berputar */
export const StarRing: React.FC<{ x: number; y: number; r: number; rot: number; w?: number; o?: number; fill?: string; color?: string }> = ({ x, y, r, rot, w = 2, o = 1, fill = 'none', color = C.gold }) => {
  const { W, H } = useLayout();
  return (
  <svg width={W} height={H} style={{ position: 'absolute', left: 0, top: 0, opacity: o, overflow: 'visible' }}>
    <polygon points={starPts(x, y, r, rot)} fill={fill} stroke={color} strokeWidth={w} strokeLinejoin="round" />
  </svg>
  );
};

type LettersProps = {
  text: string; f: number; at: number; size: number; gold?: boolean; color?: string; stagger?: number; out?: number;
  font?: string; weight?: number; spacing?: number; style?: React.CSSProperties; align?: 'left' | 'center' | 'right';
};
/** Huruf naik satu demi satu dengan kabur menegak */
export const Letters: React.FC<LettersProps> = ({ text, f, at, size, gold, color = C.cream, stagger = 1, out, font = DISPLAY, weight = 400, spacing = 0, style, align = 'left' }) => {
  let n = 0;
  return (
    <div style={{ fontFamily: font, fontWeight: weight, fontSize: size, lineHeight: 0.96, letterSpacing: spacing, whiteSpace: 'nowrap', textAlign: align, color, ...style }}>
      {text.split(' ').map((word, wi, all) => (
        <React.Fragment key={wi}>
          <span style={{ display: 'inline-block' }}>
            {word.split('').map((ch, i) => {
              const k = n++;
              const p = ramp(f, at + k * stagger, at + k * stagger + 14);
              const q = out === undefined ? 0 : ramp(f, out + k * 0.4, out + k * 0.4 + 8, inExpo);
              const y = (1 - p) * 0.75 * size - q * 0.6 * size;
              const b = (1 - p) * 14 + q * 14;
              return (
                <span key={i} style={{ display: 'inline-block', transform: `translateY(${y}px) rotate(${(1 - p) * 8}deg)`, opacity: Math.min(1, p * 1.6) * (1 - q), filter: b > 0.3 ? `blur(${b.toFixed(1)}px)` : undefined, ...(gold ? { backgroundImage: GOLD, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' } : {}) }}>
                  {ch}
                </span>
              );
            })}
          </span>
          {wi < all.length - 1 ? ' ' : null}
        </React.Fragment>
      ))}
    </div>
  );
};

/** Baris teks biasa yang disapu masuk dari kiri */
export const Line: React.FC<{ f: number; at: number; size: number; children: React.ReactNode; color?: string; weight?: number; font?: string; style?: React.CSSProperties; dx?: number }> = ({ f, at, size, children, color = C.cream, weight = 600, font = BODY, style, dx = -40 }) => {
  const p = ramp(f, at, at + 16);
  return <div style={{ fontFamily: font, fontWeight: weight, fontSize: size, lineHeight: 1.25, color, opacity: p, transform: `translateX(${(1 - p) * dx}px)`, ...style }}>{children}</div>;
};

export const Rule: React.FC<{ f: number; at: number; w: number; h?: number; style?: React.CSSProperties }> = ({ f, at, w, h = 4, style }) => (
  <div style={{ width: w * ramp(f, at, at + 18), height: h, background: `linear-gradient(90deg, ${C.gold}, ${C.goldL} 60%, rgba(255,226,161,0))`, ...style }} />
);

/** Kad karya */
export const Card: React.FC<{ src: string; w: number; h: number; r?: number; style?: React.CSSProperties; dim?: number; pos?: string }> = ({ src, w, h, r = 14, style, dim = 0, pos = 'center' }) => (
  <div style={{ width: w, height: h, borderRadius: r, overflow: 'hidden', position: 'relative', boxShadow: '0 40px 90px rgba(0,0,0,.55), 0 0 0 1.5px rgba(255,226,161,.4)', background: C.navy1, ...style }}>
    <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, display: 'block' }} />
    {dim > 0 ? <div style={{ position: 'absolute', inset: 0, background: C.navy0, opacity: dim }} /> : null}
  </div>
);

/** Klip video senyap yang bermula pada bingkai `at` (masa Sequence semasa) */
export const Clip: React.FC<{ src: string; at?: number; start?: number; style?: React.CSSProperties }> = ({ src, at = 0, start = 0, style }) => (
  <Sequence from={at} layout="none">
    <OffthreadVideo src={staticFile(src)} muted startFrom={start} style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block', ...style }} />
  </Sequence>
);

export const Phone: React.FC<{ w: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ w, children, style }) => (
  <div style={{ width: w, height: (w * 16) / 9, borderRadius: w * 0.1, padding: w * 0.026, background: 'linear-gradient(145deg,#5b4a26,#1a1f2e 30%,#0c1120 70%,#6d5629)', boxShadow: '0 50px 110px rgba(0,0,0,.6)', ...style }}>
    <div style={{ width: '100%', height: '100%', borderRadius: w * 0.08, overflow: 'hidden', background: C.navy0 }}>{children}</div>
  </div>
);

/** Bingkai gerbang (mihrab) untuk gambar */
export const Arch: React.FC<{ id: string; w: number; h: number; children: React.ReactNode; p?: number; style?: React.CSSProperties }> = ({ id, w, h, children, p = 1, style }) => {
  const s = h * 0.3;
  const d = `M0 ${h} L0 ${s} C0 ${s * 0.62} ${w * 0.1} ${s * 0.5} ${w * 0.2} ${s * 0.42} C${w * 0.36} ${s * 0.28} ${w * 0.46} ${s * 0.16} ${w / 2} 0 C${w * 0.54} ${s * 0.16} ${w * 0.64} ${s * 0.28} ${w * 0.8} ${s * 0.42} C${w * 0.9} ${s * 0.5} ${w} ${s * 0.62} ${w} ${s} L${w} ${h} Z`;
  return (
    <div style={{ position: 'absolute', width: w, height: h, ...style }}>
      <svg width={0} height={0} style={{ position: 'absolute' }}><clipPath id={id}><path d={d} /></clipPath></svg>
      <div style={{ position: 'absolute', inset: 0, clipPath: `url(#${id})`, transform: `translateY(${(1 - p) * 12}%)`, opacity: Math.min(1, p * 1.5) }}>{children}</div>
      <svg width={w} height={h} style={{ position: 'absolute', overflow: 'visible' }}>
        <path d={d} fill="none" stroke={C.gold} strokeWidth={3} strokeDasharray={4600} strokeDashoffset={4600 * (1 - p)} transform={`translate(${-w * 0.03} ${-h * 0.035}) scale(1.06 1.035)`} />
      </svg>
    </div>
  );
};

/** Label sepertiga bawah */
export const Lower: React.FC<{ f: number; at: number; title: string; sub?: string; out?: number; right?: boolean }> = ({ f, at, title, sub, out, right }) => {
  const q = out === undefined ? 0 : ramp(f, out, out + 8, inExpo);
  const { v } = useLayout();
  return (
    <div style={{ position: 'absolute', bottom: v(84, 430), [right ? 'right' : 'left']: v(96, 72), opacity: 1 - q, transform: `translateY(${q * 40}px)`, display: 'flex', alignItems: 'stretch', gap: 26 }}>
      <div style={{ width: 8, background: GOLD, transform: `scaleY(${ramp(f, at, at + 12)})`, transformOrigin: 'bottom' }} />
      <div>
        <Letters text={title} f={f} at={at + 2} size={v(92, 84)} stagger={0.6} style={{ textShadow: '0 6px 30px rgba(0,0,0,.6)' }} />
        {sub ? <Line f={f} at={at + 10} size={34} color={C.goldL} style={{ marginTop: 6, textShadow: '0 3px 16px rgba(0,0,0,.8)' }}>{sub}</Line> : null}
      </div>
    </div>
  );
};

/** Kad tajuk bab: huruf gergasi berisi karya bergerak, kemudian kamera menembusi huruf */
export const Chapter: React.FC<{ f: number; lines: string[]; imgs: string[]; dur?: number; size?: number }> = ({ f, lines, imgs, dur = 45, size = 430 }) => {
  const { W, H, v } = useLayout();
  if (f > dur + 1) return null;
  const inn = ramp(f, -4, 12);
  const z = ramp(f, dur - 13, dur, inExpo);
  const id = lines.join('').replace(/\W/g, '');
  const total = lines.length * size * 0.86;
  const cw = 420;
  const rows = v(2, 4); // jalur imej di belakang huruf
  return (
    <AbsoluteFill style={{ transform: `scale(${mix(inn, 1.25, 1) + f * 0.0015 + z * 9})`, opacity: 1 - ramp(f, dur - 4, dur, (n) => n), transformOrigin: '50% 52%' }}>
      <svg width={W} height={H} style={{ overflow: 'visible' }}>
        <defs>
          <clipPath id={id}>
            {lines.map((l, i) => (
              <text key={i} x={W / 2} y={H / 2 - total / 2 + (i + 1) * size * 0.86 - size * 0.08} textAnchor="middle" fontFamily="Bebas Neue" fontSize={size}>{l}</text>
            ))}
          </clipPath>
        </defs>
        <g clipPath={`url(#${id})`}>
          <rect width={W} height={H} fill={C.gold} />
          {Array.from({ length: v(12, 16) }, (_, i) => {
            const row = i % rows;
            return <image key={i} href={staticFile(imgs[i % imgs.length])} x={Math.floor(i / rows) * cw - 260 + (row % 2 ? f * 5 : -f * 5)} y={row * 540 - 10} width={cw + 2} height={560} preserveAspectRatio="xMidYMid slice" />;
          })}
          <rect width={W} height={H} fill={C.goldL} opacity={mix(ramp(f, 0, 16), 0.95, 0.12)} />
        </g>
        {lines.map((l, i) => (
          <text key={i} x={W / 2} y={H / 2 - total / 2 + (i + 1) * size * 0.86 - size * 0.08} textAnchor="middle" fontFamily="Bebas Neue" fontSize={size} fill="none" stroke={C.goldL} strokeWidth={3}>{l}</text>
        ))}
      </svg>
    </AbsoluteFill>
  );
};

/** Sapuan pantas dengan kabur gerakan: melintang, atau menegak jika y */
export const Whip: React.FC<{ d: number; y?: boolean; blur: number; children: React.ReactNode; id: string }> = ({ d, y, blur, children, id }) => (
  <AbsoluteFill style={{ transform: `translate${y ? 'Y' : 'X'}(${d}px)`, filter: blur > 0.5 ? `url(#wb-${id})` : undefined }}>
    {blur > 0.5 ? <svg width={0} height={0} style={{ position: 'absolute' }}><filter id={`wb-${id}`} x={y ? 0 : '-20%'} width={y ? '100%' : '140%'} y={y ? '-20%' : 0} height={y ? '140%' : '100%'}><feGaussianBlur stdDeviation={y ? `0 ${blur.toFixed(1)}` : `${blur.toFixed(1)} 0`} /></filter></svg> : null}
    {children}
  </AbsoluteFill>
);

export { outExpo };
