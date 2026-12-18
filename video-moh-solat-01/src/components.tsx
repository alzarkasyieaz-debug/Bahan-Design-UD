import React from 'react';
import { AbsoluteFill, Easing, Img, interpolate, random, spring, staticFile, useCurrentFrame } from 'remotion';
import { FPS } from './timeline';

// Palet diambil daripada poster asal Kempen Moh Solat
export const C = {
  green: '#0b5a2c',
  greenDark: '#063d1d',
  greenLight: '#2f8a4c',
  gold: '#e7bf4d',
  goldLight: '#f8e3a0',
  goldDeep: '#b8862a',
  cream: '#fdf8e8',
  ink: '#0a3a1e',
};

export const FONT = {
  serif: '"Playfair Display", Georgia, serif',
  sans: 'Inter, Arial, sans-serif',
  arab: '"Amiri Quran", serif',
};

export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
export const easeOut = Easing.out(Easing.cubic);
export const easeIn = Easing.in(Easing.cubic);

/** 0→1 ketika masuk, 1→0 ketika keluar */
export const fadeIO = (f: number, dur: number, inN = 12, outN = 12) =>
  Math.min(
    interpolate(f, [0, inN], [0, 1], { ...clamp, easing: easeOut }),
    interpolate(f, [dur - outN, dur], [1, 0], { ...clamp, easing: easeIn }),
  );

export const rise = (f: number, delay: number, dist = 60, len = 16) => {
  const p = interpolate(f - delay, [0, len], [0, 1], { ...clamp, easing: easeOut });
  return { opacity: p, transform: `translateY(${(1 - p) * dist}px)`, filter: `blur(${(1 - p) * 8}px)` };
};

export const pop = (f: number, delay: number, damping = 12) =>
  spring({ frame: f - delay, fps: FPS, config: { damping, stiffness: 140, mass: 0.8 } });

/* ---------------- Latar ---------------- */

const StarTile: React.FC<{ id: string; size: number; color: string }> = ({ id, size, color }) => {
  const h = size / 2;
  const r1 = size * 0.36;
  const r2 = size * 0.16;
  const pts: string[] = [];
  for (let i = 0; i < 16; i++) {
    const r = i % 2 === 0 ? r1 : r2;
    const a = (Math.PI * 2 * i) / 16 - Math.PI / 2;
    pts.push(`${h + r * Math.cos(a)},${h + r * Math.sin(a)}`);
  }
  return (
    <pattern id={id} width={size} height={size} patternUnits="userSpaceOnUse">
      <polygon points={pts.join(' ')} fill="none" stroke={color} strokeWidth={2} />
      <rect x={h - r2} y={h - r2} width={r2 * 2} height={r2 * 2} fill="none" stroke={color} strokeWidth={1.5} transform={`rotate(45 ${h} ${h})`} />
      <circle cx={0} cy={0} r={size * 0.1} fill="none" stroke={color} strokeWidth={1.5} />
      <circle cx={size} cy={0} r={size * 0.1} fill="none" stroke={color} strokeWidth={1.5} />
      <circle cx={0} cy={size} r={size * 0.1} fill="none" stroke={color} strokeWidth={1.5} />
      <circle cx={size} cy={size} r={size * 0.1} fill="none" stroke={color} strokeWidth={1.5} />
    </pattern>
  );
};

export const MosqueSilhouette: React.FC<{ color: string; opacity: number; scale?: number; y: number; drift: number }> = ({
  color,
  opacity,
  scale = 1,
  y,
  drift,
}) => (
  <svg
    width={1400}
    height={420}
    viewBox="0 0 1400 420"
    style={{ position: 'absolute', left: -160 + drift, top: y, opacity, transform: `scale(${scale})`, transformOrigin: 'bottom center' }}
  >
    <g fill={color}>
      {/* menara kiri */}
      <rect x={170} y={120} width={34} height={300} />
      <polygon points="166,120 208,120 187,60" />
      <rect x={160} y={180} width={54} height={14} />
      {/* kubah utama */}
      <rect x={430} y={250} width={540} height={170} />
      <path d="M520 255 Q520 110 700 80 Q880 110 880 255 Z" />
      <rect x={694} y={30} width={12} height={55} />
      <circle cx={700} cy={26} r={10} />
      {/* kubah sisi */}
      <path d="M440 260 Q440 190 500 175 Q560 190 560 260 Z" />
      <path d="M840 260 Q840 190 900 175 Q960 190 960 260 Z" />
      {/* menara kanan */}
      <rect x={1196} y={120} width={34} height={300} />
      <polygon points="1192,120 1234,120 1213,60" />
      <rect x={1186} y={180} width={54} height={14} />
      {/* bangunan rendah */}
      <rect x={250} y={320} width={180} height={100} />
      <rect x={970} y={320} width={220} height={100} />
      <path d="M270 325 Q270 280 320 270 Q370 280 370 325 Z" />
      <path d="M1020 325 Q1020 280 1070 270 Q1120 280 1120 325 Z" />
      <rect x={0} y={390} width={1400} height={30} />
    </g>
  </svg>
);

export const Lantern: React.FC<{ x: number; len: number; phase: number; scale?: number }> = ({ x, len, phase, scale = 1 }) => {
  const f = useCurrentFrame();
  const angle = Math.sin(f / 38 + phase) * 4;
  const glow = 0.55 + Math.sin(f / 9 + phase * 3) * 0.08 + random(`fl${Math.floor(f / 3)}${phase}`) * 0.06;
  return (
    <div style={{ position: 'absolute', left: x, top: 0, transformOrigin: 'top center', transform: `rotate(${angle}deg) scale(${scale})` }}>
      <div style={{ width: 4, height: len, background: `linear-gradient(${C.goldDeep}, ${C.gold})`, margin: '0 auto' }} />
      <svg width={90} height={170} viewBox="0 0 90 170" style={{ marginLeft: -43, display: 'block', overflow: 'visible' }}>
        <defs>
          <radialGradient id={`lg${phase}`}>
            <stop offset="0" stopColor="#fff6c8" stopOpacity={1} />
            <stop offset="0.5" stopColor="#ffd25a" stopOpacity={0.7} />
            <stop offset="1" stopColor="#ffb300" stopOpacity={0} />
          </radialGradient>
        </defs>
        <circle cx={45} cy={92} r={70} fill={`url(#lg${phase})`} opacity={glow} />
        <path d="M30 18 L60 18 L66 34 L24 34 Z" fill={C.goldDeep} />
        <circle cx={45} cy={12} r={7} fill="none" stroke={C.gold} strokeWidth={4} />
        <path d="M22 34 L68 34 L74 120 L16 120 Z" fill="#ffe28a" stroke={C.goldDeep} strokeWidth={4} />
        <path d="M45 34 L45 120 M30 34 L26 120 M60 34 L64 120" stroke={C.goldDeep} strokeWidth={3} />
        <path d="M45 52 Q55 66 45 80 Q35 66 45 52 Z" fill="#fff8d8" opacity={glow + 0.3} />
        <path d="M12 120 L78 120 L66 138 L24 138 Z" fill={C.goldDeep} />
        <path d="M38 138 L52 138 L45 162 Z" fill={C.gold} />
      </svg>
    </div>
  );
};

export const Particles: React.FC<{ count?: number; color?: string }> = ({ count = 46, color = C.gold }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {new Array(count).fill(0).map((_, i) => {
        const speed = 0.6 + random(`sp${i}`) * 1.6;
        const x0 = random(`x${i}`) * 1080;
        const y = 1960 - ((random(`y${i}`) * 2000 + f * speed) % 2050);
        const x = x0 + Math.sin(f / 40 + i) * 22;
        const size = 3 + random(`s${i}`) * 9;
        const tw = 0.35 + 0.65 * Math.abs(Math.sin(f / 18 + i * 1.7));
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: x,
              top: y,
              width: size,
              height: size,
              borderRadius: '50%',
              background: color,
              opacity: tw * 0.75,
              boxShadow: `0 0 ${size * 2.5}px ${color}`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

export const Background: React.FC = () => {
  const f = useCurrentFrame();
  const drift = (f * 0.25) % 160;
  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at 50% 38%, #ffffff 0%, ${C.cream} 32%, #e3f0dc 62%, #b9d9b6 100%)`,
        }}
      />
      {/* sinar cahaya berputar */}
      <AbsoluteFill
        style={{
          background: `repeating-conic-gradient(from ${f * 0.12}deg at 50% 36%, rgba(255,236,170,0.22) 0deg 7deg, rgba(255,255,255,0) 7deg 18deg)`,
          maskImage: 'radial-gradient(circle at 50% 36%, black 0%, transparent 62%)',
          WebkitMaskImage: 'radial-gradient(circle at 50% 36%, black 0%, transparent 62%)',
        }}
      />
      <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <StarTile id="tile" size={160} color={C.goldDeep} />
          <linearGradient id="fadeMask" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#fff" stopOpacity={1} />
            <stop offset="0.25" stopColor="#fff" stopOpacity={0} />
            <stop offset="0.75" stopColor="#fff" stopOpacity={0} />
            <stop offset="1" stopColor="#fff" stopOpacity={1} />
          </linearGradient>
          <mask id="sides">
            <rect width={1080} height={1920} fill="url(#fadeMask)" />
          </mask>
        </defs>
        <g mask="url(#sides)" opacity={0.28}>
          <rect x={-160} y={-160} width={1400} height={2240} fill="url(#tile)" transform={`translate(${drift * 0.5} ${drift})`} />
        </g>
      </svg>
      <MosqueSilhouette color={C.greenLight} opacity={0.16} y={1420} drift={-Math.sin(f / 120) * 20} scale={1.05} />
      <MosqueSilhouette color={C.green} opacity={0.22} y={1530} drift={Math.sin(f / 90) * 28} />
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: 130,
          background: `linear-gradient(180deg, ${C.green}00, ${C.green}cc 60%, ${C.greenDark})`,
        }}
      />
      <Lantern x={70} len={140} phase={0} scale={0.9} />
      <Lantern x={1010} len={190} phase={2.1} scale={0.9} />
      <Particles />
    </AbsoluteFill>
  );
};

/* ---------------- Elemen UI ---------------- */

export const Logo: React.FC<{ size: number; style?: React.CSSProperties }> = ({ size, style }) => (
  <Img
    src={staticFile('img/logo-moh-solat.png')}
    style={{ width: size, height: size, filter: 'drop-shadow(0 18px 30px rgba(6,61,29,0.35))', ...style }}
  />
);

export const GreenPill: React.FC<{ children: React.ReactNode; size?: number; style?: React.CSSProperties; italic?: boolean }> = ({
  children,
  size = 40,
  style,
  italic = true,
}) => (
  <div
    style={{
      display: 'inline-block',
      padding: `${size * 0.32}px ${size * 0.9}px`,
      borderRadius: 999,
      background: `linear-gradient(180deg, ${C.greenLight}, ${C.green} 55%, ${C.greenDark})`,
      border: `${Math.max(3, size * 0.09)}px solid ${C.gold}`,
      boxShadow: `0 0 0 3px ${C.goldLight}55, 0 10px 24px rgba(6,61,29,0.35)`,
      color: '#fff7dc',
      fontFamily: FONT.serif,
      fontStyle: italic ? 'italic' : 'normal',
      fontWeight: 700,
      fontSize: size,
      whiteSpace: 'nowrap',
      ...style,
    }}
  >
    {children}
  </div>
);

export const GoldPill: React.FC<{ children: React.ReactNode; size?: number; style?: React.CSSProperties }> = ({ children, size = 40, style }) => (
  <div
    style={{
      display: 'inline-block',
      padding: `${size * 0.28}px ${size * 0.8}px`,
      borderRadius: 999,
      background: `linear-gradient(180deg, #fff8dc, ${C.goldLight} 60%, ${C.gold})`,
      border: `4px solid ${C.goldDeep}`,
      color: C.ink,
      fontFamily: FONT.serif,
      fontStyle: 'italic',
      fontWeight: 700,
      fontSize: size,
      whiteSpace: 'nowrap',
      boxShadow: '0 10px 22px rgba(120,80,10,0.25)',
      ...style,
    }}
  >
    {children}
  </div>
);

export const Rosette: React.FC<{ size: number; spin?: number; style?: React.CSSProperties }> = ({ size, spin = 0, style }) => (
  <svg width={size} height={size} viewBox="-50 -50 100 100" style={{ transform: `rotate(${spin}deg)`, ...style }}>
    {new Array(8).fill(0).map((_, i) => (
      <ellipse key={i} cx={0} cy={-24} rx={11} ry={22} fill={C.gold} stroke={C.goldDeep} strokeWidth={3} transform={`rotate(${i * 45})`} />
    ))}
    <circle r={16} fill={C.green} stroke={C.goldDeep} strokeWidth={4} />
    <circle r={6} fill={C.goldLight} />
  </svg>
);

/** Garisan emas yang dilukis dari tengah ke tepi */
export const GoldDivider: React.FC<{ progress: number; width?: number; f: number }> = ({ progress, width = 640, f }) => (
  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18, height: 60 }}>
    <div style={{ width: (width / 2) * progress, height: 4, borderRadius: 2, background: `linear-gradient(90deg, transparent, ${C.gold})` }} />
    <Rosette size={54 * Math.min(1, progress * 1.4)} spin={f * 1.2} />
    <div style={{ width: (width / 2) * progress, height: 4, borderRadius: 2, background: `linear-gradient(270deg, transparent, ${C.gold})` }} />
  </div>
);

/** Banner hijau dengan bingkai emas (seperti tajuk poster) */
export const Banner: React.FC<{ children: React.ReactNode; width: number; style?: React.CSSProperties }> = ({ children, width, style }) => (
  <div
    style={{
      width,
      padding: '34px 70px',
      borderRadius: 60,
      background: `linear-gradient(180deg, ${C.greenLight} 0%, ${C.green} 45%, ${C.greenDark} 100%)`,
      border: `7px solid ${C.gold}`,
      boxShadow: `0 0 0 4px ${C.goldLight}, 0 0 0 9px ${C.goldDeep}66, 0 24px 50px rgba(6,61,29,0.4)`,
      textAlign: 'center',
      ...style,
    }}
  >
    {children}
  </div>
);

/** Kad krim berbingkai emas berbentuk gerbang */
export const ArchCard: React.FC<{ children: React.ReactNode; width: number; height: number; style?: React.CSSProperties }> = ({
  children,
  width,
  height,
  style,
}) => (
  <div
    style={{
      width,
      height,
      borderRadius: '200px 200px 40px 40px',
      background: `linear-gradient(180deg, #fffdf4, ${C.cream} 70%, #f4ecd0)`,
      border: `7px solid ${C.gold}`,
      boxShadow: `inset 0 0 0 10px #fff9e6, inset 0 0 0 13px ${C.goldLight}, 0 30px 60px rgba(6,61,29,0.28)`,
      position: 'relative',
      overflow: 'hidden',
      ...style,
    }}
  >
    {children}
  </div>
);

/** Logo kecil + nama kempen yang kekal di bahagian atas (babak 2–6) */
export const HeaderBug: React.FC<{ opacity: number }> = ({ opacity }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: 'absolute', top: 96, left: 0, right: 0, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22, opacity }}>
      <Logo size={150} style={{ transform: `rotate(${Math.sin(f / 50) * 3}deg)` }} />
      <div>
        <div style={{ fontFamily: FONT.serif, fontWeight: 800, fontSize: 52, color: C.green, letterSpacing: 1, lineHeight: 1 }}>
          KEMPEN <span style={{ color: C.goldDeep }}>MOH SOLAT</span>
        </div>
        <div style={{ fontFamily: FONT.serif, fontStyle: 'italic', fontWeight: 700, fontSize: 27, color: C.ink, marginTop: 10 }}>
          Moh Solat, Parit! Jaga Waktu, Hidupkan Jemaah.
        </div>
      </div>
    </div>
  );
};

/* ---------------- Watak hos ---------------- */

/**
 * Watak hos (potongan daripada imej yang dibekalkan pengguna).
 * Animasi 2.5D: bernafas, bergoyang dari kaki, terapung ringan.
 * Bahagian bawah imej terpotong pada lutut, jadi letakkan rapat ke tepi bawah bingkai.
 */
export const Watak: React.FC<{ height: number; f: number; style?: React.CSSProperties; flip?: boolean }> = ({ height, f, style, flip }) => {
  const w = (height * 475) / 931;
  const breathe = 1 + Math.sin(f / 14) * 0.012;
  const sway = Math.sin(f / 26) * 1.4;
  const bob = Math.sin(f / 13) * 4;
  return (
    <div style={{ position: 'absolute', width: w, height, transformOrigin: '50% 100%', transform: `translateY(${bob}px) rotate(${sway}deg) scaleY(${breathe}) scaleX(${flip ? -1 : 1})`, ...style }}>
      <Img src={staticFile('img/watak-hos.png')} style={{ width: '100%', height: '100%', filter: 'drop-shadow(0 20px 30px rgba(0,0,0,0.35))' }} />
    </div>
  );
};

/** Belon dialog dengan teks taip-keluar */
export const SpeechBubble: React.FC<{ text: string; f: number; delay: number; width: number; tail?: 'left' | 'right' | 'bottom'; size?: number; style?: React.CSSProperties }> = ({
  text,
  f,
  delay,
  width,
  tail = 'bottom',
  size = 50,
  style,
}) => {
  const p = pop(f, delay, 10);
  const chars = Math.floor(interpolate(f - delay - 4, [0, text.length * 0.9], [0, text.length], clamp));
  const tailStyle: React.CSSProperties =
    tail === 'bottom'
      ? { left: '50%', bottom: -34, marginLeft: -24, borderWidth: '36px 24px 0 24px', borderColor: `${C.gold} transparent transparent transparent` }
      : tail === 'right'
        ? { right: -40, bottom: 40, borderWidth: '20px 0 20px 44px', borderColor: `transparent transparent transparent ${C.gold}` }
        : { left: -40, bottom: 40, borderWidth: '20px 44px 20px 0', borderColor: `transparent ${C.gold} transparent transparent` };
  return (
    <div style={{ position: 'absolute', width, transform: `scale(${p})`, transformOrigin: tail === 'bottom' ? '50% 120%' : tail === 'right' ? '110% 80%' : '-10% 80%', ...style }}>
      <div
        style={{
          position: 'relative',
          background: `linear-gradient(180deg, #fffdf2, ${C.cream})`,
          border: `6px solid ${C.gold}`,
          borderRadius: 44,
          padding: '28px 40px',
          boxShadow: '0 18px 40px rgba(6,61,29,0.3)',
          fontFamily: FONT.serif,
          fontWeight: 800,
          fontSize: size,
          lineHeight: 1.25,
          color: C.green,
          textAlign: 'center',
          whiteSpace: 'pre-line',
        }}
      >
        {/* ruang teks penuh dikunci supaya saiz belon tidak berubah semasa menaip */}
        <span style={{ visibility: 'hidden' }}>{text}</span>
        <span style={{ position: 'absolute', inset: '28px 40px' }}>{text.slice(0, chars)}</span>
        <div style={{ position: 'absolute', width: 0, height: 0, borderStyle: 'solid', ...tailStyle }} />
      </div>
    </div>
  );
};
