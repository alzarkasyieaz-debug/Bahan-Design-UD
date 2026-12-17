import React from 'react';
import { AbsoluteFill, Easing, Img, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { C, F, rand } from '../theme';

export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
export const ease = Easing.bezier(0.22, 1, 0.36, 1);

/** Nilai 0→1 menggunakan spring bermula pada frame `at`. */
export const useSpring = (at: number, damping = 18, mass = 0.9) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - at, fps, config: { damping, mass, stiffness: 110 } });
};

/** Interpolasi ringkas frame → 0..1 dengan easing. */
export const useProgress = (from: number, to: number) => {
  const frame = useCurrentFrame();
  return interpolate(frame, [from, to], [0, 1], { ...clamp, easing: ease });
};

/** Elemen yang muncul (naik + pudar + nyahkabur) pada frame `at`. */
export const Reveal: React.FC<{ at: number; children: React.ReactNode; dy?: number; dx?: number; style?: React.CSSProperties; scale?: boolean }> = ({
  at, children, dy = 40, dx = 0, style, scale,
}) => {
  const s = useSpring(at);
  return (
    <div
      style={{
        opacity: interpolate(s, [0, 1], [0, 1]),
        transform: `translate(${(1 - s) * dx}px, ${(1 - s) * dy}px) scale(${scale ? 0.85 + 0.15 * s : 1})`,
        filter: `blur(${(1 - s) * 8}px)`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/** Latar sinematik: kecerunan hutan gelap + corak geometri Islamik + cahaya. */
export const Background: React.FC<{ hue?: 'forest' | 'charcoal'; pattern?: number }> = ({ hue = 'forest', pattern = 0.07 }) => {
  const frame = useCurrentFrame();
  const glowX = 50 + Math.sin(frame / 90) * 12;
  return (
    <AbsoluteFill>
      <AbsoluteFill
        style={{
          background:
            hue === 'forest'
              ? `radial-gradient(ellipse at ${glowX}% 35%, #0B4A39 0%, ${C.forest} 45%, ${C.ink} 100%)`
              : `radial-gradient(ellipse at ${glowX}% 40%, #1B2A33 0%, ${C.charcoal} 55%, #05090C 100%)`,
        }}
      />
      <IslamicPattern opacity={pattern} drift={frame * 0.15} />
    </AbsoluteFill>
  );
};

/** Corak bintang 8 penjuru (girih ringkas) — SVG berulang. */
export const IslamicPattern: React.FC<{ opacity?: number; drift?: number; size?: number; color?: string }> = ({ opacity = 0.08, drift = 0, size = 120, color = C.gold }) => {
  const id = `ip-${size}`;
  const h = size / 2;
  const r1 = size * 0.42;
  const r2 = size * 0.2;
  const star = Array.from({ length: 16 }, (_, i) => {
    const a = (Math.PI * 2 * i) / 16 - Math.PI / 2;
    const r = i % 2 === 0 ? r1 : r2 * 1.45;
    return `${h + Math.cos(a) * r},${h + Math.sin(a) * r}`;
  }).join(' ');
  return (
    <AbsoluteFill style={{ opacity }}>
      <svg width="100%" height="100%">
        <defs>
          <pattern id={id} width={size} height={size} patternUnits="userSpaceOnUse" patternTransform={`translate(${drift % size} ${(drift * 0.5) % size})`}>
            <polygon points={star} fill="none" stroke={color} strokeWidth={1.2} />
            <rect x={h - r2} y={h - r2} width={r2 * 2} height={r2 * 2} fill="none" stroke={color} strokeWidth={0.8} transform={`rotate(45 ${h} ${h})`} />
            <circle cx={0} cy={0} r={size * 0.08} fill="none" stroke={color} strokeWidth={0.8} />
            <circle cx={size} cy={size} r={size * 0.08} fill="none" stroke={color} strokeWidth={0.8} />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill={`url(#${id})`} />
      </svg>
    </AbsoluteFill>
  );
};

/** Partikel emas terapung (deterministik). */
export const GoldParticles: React.FC<{ count?: number; seed?: number; opacity?: number; rise?: number }> = ({ count = 60, seed = 1, opacity = 0.8, rise = 0.6 }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', opacity }}>
      {Array.from({ length: count }, (_, i) => {
        const r = rand(i * 7 + seed);
        const r2 = rand(i * 13 + seed * 3);
        const r3 = rand(i * 29 + seed * 5);
        const size = 2 + r3 * 5;
        const y = ((r2 * 1200 - frame * rise * (0.4 + r)) % 1200 + 1200) % 1200 - 60;
        const x = r * 1920 + Math.sin(frame / (40 + r * 40) + i) * 30;
        const tw = 0.4 + 0.6 * Math.abs(Math.sin(frame / (12 + r3 * 20) + i));
        return (
          <div
            key={i}
            style={{
              position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: '50%',
              background: i % 5 === 0 ? C.ivory : C.gold, opacity: tw * (0.35 + r3 * 0.6),
              boxShadow: `0 0 ${size * 4}px ${C.gold}`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

/** Jejak cahaya emas melengkung (gold light trails). */
export const LightTrails: React.FC<{ count?: number; seed?: number; opacity?: number; speed?: number }> = ({ count = 5, seed = 3, opacity = 0.7, speed = 1 }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity, mixBlendMode: 'screen' }}>
      <svg width="1920" height="1080" viewBox="0 0 1920 1080">
        <defs>
          <linearGradient id={`lt-${seed}`} x1="0" x2="1">
            <stop offset="0" stopColor={C.gold} stopOpacity="0" />
            <stop offset="0.7" stopColor={C.goldSoft} stopOpacity="0.9" />
            <stop offset="1" stopColor="#fff" stopOpacity="1" />
          </linearGradient>
          <filter id={`lt-glow-${seed}`}><feGaussianBlur stdDeviation="4" /></filter>
        </defs>
        {Array.from({ length: count }, (_, i) => {
          const r = rand(i + seed * 11);
          const y0 = 200 + r * 700;
          const amp = 120 + rand(i * 3 + seed) * 220;
          const d = `M -200 ${y0} C 500 ${y0 - amp} 1100 ${y0 + amp} 2120 ${y0 - amp * 0.4}`;
          const len = 2600;
          const head = ((frame * speed * (9 + r * 6) + r * len) % (len + 900)) - 300;
          return (
            <g key={i}>
              <path d={d} fill="none" stroke={`url(#lt-${seed})`} strokeWidth={6} strokeDasharray={`400 ${len}`} strokeDashoffset={-head} filter={`url(#lt-glow-${seed})`} />
              <path d={d} fill="none" stroke={C.goldSoft} strokeWidth={1.6} strokeDasharray={`400 ${len}`} strokeDashoffset={-head} />
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** Kad glassmorphism. */
export const Glass: React.FC<{ style?: React.CSSProperties; children?: React.ReactNode; glow?: boolean }> = ({ style, children, glow }) => (
  <div
    style={{
      background: 'linear-gradient(145deg, rgba(248,250,252,0.10), rgba(248,250,252,0.03))',
      border: `1px solid ${C.glassBorder}`,
      borderRadius: 22,
      backdropFilter: 'blur(14px)',
      boxShadow: `0 20px 60px rgba(0,0,0,0.45)${glow ? `, 0 0 40px rgba(212,175,55,0.25)` : ''}, inset 0 1px 0 rgba(255,255,255,0.12)`,
      ...style,
    }}
  >
    {children}
  </div>
);

/** Tajuk babak: kicker bernombor + headline Montserrat. */
export const SceneHeader: React.FC<{ no: number; title: string; at?: number; kicker?: string; x?: number; y?: number; width?: number }> = ({ no, title, at = 4, kicker, x = 110, y = 80, width = 1750 }) => {
  const s = useSpring(at);
  const line = useSpring(at + 6);
  return (
    <div style={{ position: 'absolute', left: x, top: y, width }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 18, opacity: s, transform: `translateX(${(1 - s) * -40}px)` }}>
        <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 26, color: C.forest, background: C.gold, padding: '4px 14px', borderRadius: 6 }}>{String(no).padStart(2, '0')}</div>
        <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 20, letterSpacing: 6, color: C.gold }}>{kicker ?? 'SIRI ISU PARLIMEN PARIT'}</div>
      </div>
      <div
        style={{
          fontFamily: F.head, fontWeight: 800, fontSize: title.length > 30 ? 54 : 66, lineHeight: 1.08, color: C.ivory, marginTop: 16,
          opacity: s, transform: `translateY(${(1 - s) * 30}px)`, filter: `blur(${(1 - s) * 6}px)`, textShadow: '0 6px 30px rgba(0,0,0,0.5)',
        }}
      >
        {title}
      </div>
      <div style={{ height: 3, width: 220 * line, marginTop: 18, background: `linear-gradient(90deg, ${C.gold}, transparent)` }} />
    </div>
  );
};

/** Label sumber kecil (wajib untuk setiap statistik). */
export const SourceTag: React.FC<{ text: string; at?: number; x?: number; y?: number; align?: 'left' | 'right' }> = ({ text, at = 20, x = 110, y = 925, align = 'left' }) => {
  const s = useSpring(at);
  return (
    <div
      style={{
        position: 'absolute', [align]: x, top: y, opacity: s * 0.95, display: 'flex', alignItems: 'center', gap: 10,
        fontFamily: F.body, fontSize: 19, color: 'rgba(248,250,252,0.82)',
      }}
    >
      <span style={{ fontFamily: F.head, fontWeight: 700, fontSize: 15, letterSpacing: 2, color: C.forest, background: C.gold, padding: '3px 9px', borderRadius: 4 }}>SUMBER</span>
      {text}
    </div>
  );
};

const STATUS_COLOR: Record<string, string> = {
  'Isu dibangkitkan': '#E5B84B',
  'Cadangan dikemukakan': '#F0A35E',
  'Dijawab kementerian': '#5FB3D9',
  'Dalam tindakan': '#9C8CF0',
  Diluluskan: '#34D399',
  'Selesai dan disahkan': '#10B981',
};

/** Lencana status pelaksanaan. */
export const StatusBadge: React.FC<{ status: string; at?: number; style?: React.CSSProperties }> = ({ status, at = 30, style }) => {
  const s = useSpring(at);
  const col = STATUS_COLOR[status] ?? C.gold;
  return (
    <div
      style={{
        display: 'inline-flex', alignItems: 'center', gap: 12, padding: '10px 20px', borderRadius: 40,
        border: `1.5px solid ${col}`, background: 'rgba(5,46,36,0.75)', opacity: s, transform: `scale(${0.8 + 0.2 * s})`,
        fontFamily: F.head, fontWeight: 700, fontSize: 20, letterSpacing: 1.5, color: C.ivory, ...style,
      }}
    >
      <span style={{ width: 12, height: 12, borderRadius: 6, background: col, boxShadow: `0 0 12px ${col}` }} />
      STATUS: {status.toUpperCase()}
    </div>
  );
};

/** Tag yang membezakan ilustrasi grafik dengan rakaman dokumentasi. */
export const MediaTag: React.FC<{ kind: 'ilustrasi' | 'dokumentasi' | 'placeholder'; style?: React.CSSProperties }> = ({ kind, style }) => {
  const txt = kind === 'ilustrasi' ? 'ILUSTRASI GRAFIK' : kind === 'dokumentasi' ? 'RAKAMAN DOKUMENTASI' : 'PLACEHOLDER';
  const col = kind === 'dokumentasi' ? C.emeraldBright : kind === 'ilustrasi' ? C.goldSoft : C.danger;
  return (
    <div
      style={{
        position: 'absolute', padding: '5px 12px', borderRadius: 4, border: `1px solid ${col}`, color: col, background: 'rgba(6,20,15,0.7)',
        fontFamily: F.head, fontWeight: 700, fontSize: 14, letterSpacing: 2.5, ...style,
      }}
    >
      {txt}
    </div>
  );
};

/** Slot aset: papar media sebenar jika ada, jika tidak placeholder berlabel jelas. */
export const MediaSlot: React.FC<{
  src: string | null; label: string; file: string; style?: React.CSSProperties; video?: boolean; kenBurns?: boolean; startFrom?: number; fit?: 'cover' | 'contain';
}> = ({ src, label, file, style, video, kenBurns = true, startFrom = 0, fit = 'cover' }) => {
  const frame = useCurrentFrame();
  const z = kenBurns ? 1.04 + frame * 0.0006 : 1;
  return (
    <div style={{ position: 'relative', overflow: 'hidden', borderRadius: 18, ...style }}>
      {src ? (
        <>
          {video ? (
            <OffthreadVideo src={staticFile(src)} muted startFrom={startFrom} style={{ width: '100%', height: '100%', objectFit: fit, transform: `scale(${z})` }} />
          ) : (
            <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: fit, transform: `scale(${z})` }} />
          )}
          <MediaTag kind="dokumentasi" style={{ left: 14, top: 14 }} />
        </>
      ) : (
        <div
          style={{
            width: '100%', height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 10,
            background: 'repeating-linear-gradient(135deg, rgba(212,175,55,0.07) 0 18px, rgba(212,175,55,0.02) 18px 36px), rgba(6,20,15,0.85)',
            border: `2px dashed ${C.gold}`, borderRadius: 18, boxSizing: 'border-box', padding: 20, textAlign: 'center',
          }}
        >
          <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke={C.gold} strokeWidth="1.4">
            <rect x="3" y="5" width="18" height="14" rx="2" />
            <circle cx="9" cy="10" r="2" />
            <path d="M21 16l-5-5-8 8" />
          </svg>
          <div style={{ fontFamily: F.head, fontWeight: 800, fontSize: 18, letterSpacing: 3, color: C.danger }}>PLACEHOLDER</div>
          <div style={{ fontFamily: F.head, fontWeight: 700, fontSize: 22, color: C.ivory, maxWidth: '90%' }}>{label}</div>
          <div style={{ fontFamily: F.body, fontSize: 15, color: 'rgba(248,250,252,0.6)' }}>Gantikan: public/{file}</div>
        </div>
      )}
    </div>
  );
};

/** Pembalut kamera: dolly/zoom perlahan + parallax untuk keseluruhan babak. */
export const Camera: React.FC<{ children: React.ReactNode; zoom?: [number, number]; pan?: [number, number]; dur: number; rotate?: number }> = ({ children, zoom = [1, 1.06], pan = [0, 0], dur, rotate = 0 }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, dur], [0, 1], clamp);
  const z = interpolate(p, [0, 1], zoom);
  const x = interpolate(p, [0, 1], pan);
  return (
    <AbsoluteFill style={{ transform: `translateX(${x}px) scale(${z}) rotate(${rotate * (p - 0.5)}deg)`, transformOrigin: '50% 50%' }}>{children}</AbsoluteFill>
  );
};

/** Vinyet + gred filem halus. */
export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.55 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,${strength}) 100%)`, pointerEvents: 'none' }} />
);

export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.05 }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
      <svg width="100%" height="100%">
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={frame % 20} />
        </filter>
        <rect width="100%" height="100%" filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  );
};
