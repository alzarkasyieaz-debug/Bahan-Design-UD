// Ilustrasi grafik asli (SVG, isometrik / parallax). SEMUA visual di sini ialah ILUSTRASI,
// bukan rakaman sebenar — setiap babak memaparkan tag "ILUSTRASI GRAFIK".
import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { C, rand } from '../theme';
import { clamp, ease } from './core';

// ---------------------------------------------------------------- Isometrik asas
const COS = Math.cos(Math.PI / 6);
const SIN = Math.sin(Math.PI / 6);
export const iso = (x: number, y: number, z = 0): [number, number] => [(x - y) * COS, (x + y) * SIN - z];
const pts = (a: [number, number][]) => a.map((p) => p.join(',')).join(' ');

const shade = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16);
  const f = (c: number) => Math.max(0, Math.min(255, Math.round(c * k)));
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
};

/** Kotak isometrik (3 muka). */
export const IsoBox: React.FC<{ x: number; y: number; z?: number; w: number; d: number; h: number; color: string; opacity?: number; stroke?: string; wire?: boolean }> = ({
  x, y, z = 0, w, d, h, color, opacity = 1, stroke, wire,
}) => {
  const top = [iso(x, y, z + h), iso(x + w, y, z + h), iso(x + w, y + d, z + h), iso(x, y + d, z + h)];
  const left = [iso(x, y + d, z), iso(x + w, y + d, z), iso(x + w, y + d, z + h), iso(x, y + d, z + h)];
  const right = [iso(x + w, y, z), iso(x + w, y + d, z), iso(x + w, y + d, z + h), iso(x + w, y, z + h)];
  const sw = stroke ?? 'rgba(0,0,0,0.25)';
  const f = (c: string) => (wire ? 'none' : c);
  return (
    <g opacity={opacity}>
      <polygon points={pts(left)} fill={f(shade(color, 0.72))} stroke={wire ? color : sw} strokeWidth={wire ? 1.6 : 0.8} />
      <polygon points={pts(right)} fill={f(shade(color, 0.9))} stroke={wire ? color : sw} strokeWidth={wire ? 1.6 : 0.8} />
      <polygon points={pts(top)} fill={f(shade(color, 1.12))} stroke={wire ? color : sw} strokeWidth={wire ? 1.6 : 0.8} />
    </g>
  );
};

/** Rumah isometrik ringkas dengan bumbung pelana (gaya kampung). */
export const IsoHouse: React.FC<{ x: number; y: number; z?: number; s?: number; wall?: string; roof?: string; opacity?: number; wire?: boolean; stilts?: boolean }> = ({
  x, y, z = 0, s = 1, wall = '#E9DFC7', roof = '#8A3B2A', opacity = 1, wire, stilts,
}) => {
  const w = 40 * s, d = 34 * s, h = 26 * s, base = z + (stilts ? 10 * s : 0);
  const ridgeH = 18 * s;
  const roofL = [iso(x - 3 * s, y + d + 3 * s, base + h), iso(x + w + 3 * s, y + d + 3 * s, base + h), iso(x + w + 3 * s, y + d / 2, base + h + ridgeH), iso(x - 3 * s, y + d / 2, base + h + ridgeH)];
  const roofR = [iso(x - 3 * s, y - 3 * s, base + h), iso(x + w + 3 * s, y - 3 * s, base + h), iso(x + w + 3 * s, y + d / 2, base + h + ridgeH), iso(x - 3 * s, y + d / 2, base + h + ridgeH)];
  const gable = [iso(x + w, y, base + h), iso(x + w, y + d, base + h), iso(x + w, y + d / 2, base + h + ridgeH)];
  const st = wire ? C.gold : 'rgba(0,0,0,0.25)';
  return (
    <g opacity={opacity}>
      {stilts &&
        [[0, 0], [w, 0], [0, d], [w, d]].map(([dx, dy], i) => {
          const a = iso(x + dx, y + dy, z), b = iso(x + dx, y + dy, base);
          return <line key={i} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={wire ? C.gold : '#5B4632'} strokeWidth={2 * s} />;
        })}
      <IsoBox x={x} y={y} z={base} w={w} d={d} h={h} color={wall} wire={wire} />
      <polygon points={pts(gable)} fill={wire ? 'none' : shade(wall, 0.85)} stroke={st} strokeWidth={wire ? 1.6 : 0.8} />
      <polygon points={pts(roofR)} fill={wire ? 'none' : shade(roof, 0.95)} stroke={st} strokeWidth={wire ? 1.6 : 0.8} />
      <polygon points={pts(roofL)} fill={wire ? 'none' : shade(roof, 1.15)} stroke={st} strokeWidth={wire ? 1.6 : 0.8} />
      {!wire && (() => {
        const a = iso(x + w * 0.35, y + d, base + 4 * s), b = iso(x + w * 0.6, y + d, base + h * 0.75);
        return <rect x={a[0] - 4 * s} y={b[1]} width={8 * s} height={a[1] - b[1]} fill="#4B3621" opacity={0.8} />;
      })()}
    </g>
  );
};

/** Pokok kelapa / pokok tropika ringkas. */
export const Palm: React.FC<{ x: number; y: number; s?: number; sway?: number }> = ({ x, y, s = 1, sway = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={`M0 0 Q ${4 + sway} -40 ${2 + sway * 2} -80`} stroke="#5C4A2E" strokeWidth={5} fill="none" />
    {[-70, -30, 10, 50, 100, 150].map((a, i) => (
      <path key={i} d={`M ${2 + sway * 2} -80 q ${Math.cos((a * Math.PI) / 180) * 30} ${Math.sin((a * Math.PI) / 180) * 18 - 10} ${Math.cos((a * Math.PI) / 180) * 52} ${Math.sin((a * Math.PI) / 180) * 30 + 6}`} stroke="#2F7A4D" strokeWidth={7} fill="none" strokeLinecap="round" />
    ))}
  </g>
);

// ---------------------------------------------------------------- Landskap Parit (pembukaan & penutup)
/** Landskap sinematik berlapis: langit subuh, bukit, Sungai Perak, sawah, kampung. Parallax mengikut frame. */
export const ParitLandscape: React.FC<{ dur?: number; dawn?: number }> = ({ dur = 300, dawn = 0.5 }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, dur], [0, 1], clamp);
  const layer = (k: number) => `translateX(${-p * 120 * k}px) scale(${1 + p * 0.08 * k})`;
  return (
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0 }}>
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#0A2F2A" />
          <stop offset="0.55" stopColor={shade('#C98F3A', 0.6 + dawn * 0.4)} />
          <stop offset="1" stopColor="#F3D58A" />
        </linearGradient>
        <radialGradient id="sun" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF5D6" />
          <stop offset="0.4" stopColor="#F6D27A" stopOpacity="0.9" />
          <stop offset="1" stopColor="#F6D27A" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="river" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#E9C774" />
          <stop offset="1" stopColor="#2E6F6A" />
        </linearGradient>
      </defs>
      <rect width="1920" height="1080" fill="url(#sky)" />
      <circle cx={1180} cy={470 - p * 40} r={260} fill="url(#sun)" />
      <g style={{ transform: layer(0.2), transformOrigin: '960px 540px' }}>
        <path d="M0 560 Q 220 430 470 520 T 980 500 T 1480 470 T 1920 520 V 700 H0Z" fill="#2F5E50" opacity={0.7} />
        <path d="M0 610 Q 300 520 640 600 T 1300 580 T 1920 600 V 760 H0Z" fill="#244B3F" />
      </g>
      <g style={{ transform: layer(0.5), transformOrigin: '960px 540px' }}>
        <path d="M0 650 H1920 V1080 H0Z" fill="#3E7A3A" />
        {/* Sungai Perak berliku */}
        <path d={`M 1100 650 C 1000 720 1250 780 1080 860 S 700 980 820 1080 L 1120 1080 C 1050 980 1400 900 1260 840 S 1180 700 1180 650 Z`} fill="url(#river)" opacity={0.95} />
        {Array.from({ length: 14 }, (_, i) => {
          const y = 680 + i * 28;
          const x = 1120 + Math.sin(i * 0.9) * 80 + ((frame * 1.2 + i * 37) % 90) - 45;
          return <line key={i} x1={x} y1={y} x2={x + 40} y2={y} stroke="#FFF2C4" strokeOpacity={0.35} strokeWidth={2} />;
        })}
        {/* petak sawah */}
        {Array.from({ length: 7 }, (_, r) =>
          Array.from({ length: 9 }, (_, c) => {
            const x0 = -60 + c * 120 + r * 18;
            const y0 = 690 + r * 56;
            if (x0 > 900 && x0 < 1300) return null;
            const g = 0.85 + rand(r * 9 + c) * 0.3;
            return (
              <polygon
                key={`${r}-${c}`} points={`${x0},${y0} ${x0 + 112},${y0} ${x0 + 124},${y0 + 52} ${x0 + 10},${y0 + 52}`}
                fill={shade(r % 3 === 0 ? '#7FB24A' : '#5E9A3C', g)} stroke="#B5D47A" strokeOpacity={0.35} strokeWidth={2}
              />
            );
          }),
        )}
      </g>
      <g style={{ transform: layer(0.9), transformOrigin: '960px 900px' }}>
        <g transform="translate(1420 700)">
          <IsoHouse x={0} y={0} s={1.6} stilts />
          <IsoHouse x={80} y={60} s={1.4} roof="#6E2F22" stilts />
          <IsoHouse x={-70} y={90} s={1.3} wall="#F3EAD3" roof="#9A4A2C" stilts />
        </g>
        <Palm x={1360} y={780} s={1.6} sway={Math.sin(frame / 25) * 3} />
        <Palm x={1760} y={830} s={1.9} sway={Math.sin(frame / 22 + 1) * 3} />
        <Palm x={140} y={760} s={1.5} sway={Math.sin(frame / 27 + 2) * 3} />
        <g transform="translate(470 720) scale(1.2)">
          <path d="M-30 0 h120 l-12 30 h-96z" fill="#E7D6A9" />
          <rect x={0} y={-60} width={60} height={60} fill="#F5EEDC" />
          <path d="M-6 -60 Q 30 -120 66 -60 Z" fill="#C9A64A" />
          <rect x={80} y={-110} width={12} height={110} fill="#F5EEDC" />
          <path d="M78 -110 l8 -22 l8 22z" fill="#C9A64A" />
        </g>
      </g>
      {/* burung */}
      {Array.from({ length: 6 }, (_, i) => {
        const bx = ((frame * (2 + i * 0.3) + i * 260) % 2200) - 140;
        const by = 300 + i * 22 + Math.sin(frame / 10 + i) * 8;
        const wv = Math.sin(frame / 4 + i) * 6;
        return <path key={i} d={`M ${bx - 12} ${by - wv} Q ${bx - 6} ${by - 6} ${bx} ${by} Q ${bx + 6} ${by - 6} ${bx + 12} ${by - wv}`} stroke="#1D2B26" strokeWidth={2.4} fill="none" />;
      })}
      <rect width="1920" height="1080" fill={C.forest} opacity={0.18} />
    </svg>
  );
};

// ---------------------------------------------------------------- Sawah isometrik + jentera + pengairan
export const PaddyIso: React.FC = () => {
  const frame = useCurrentFrame();
  const grow = interpolate(frame, [0, 60], [0, 1], { ...clamp, easing: ease });
  const tx = interpolate(frame, [20, 500], [-40, 260], clamp);
  const flow = (frame * 3) % 40;
  return (
    <svg width="980" height="760" viewBox="-490 -260 980 760">
      {Array.from({ length: 4 }, (_, r) =>
        Array.from({ length: 4 }, (_, c) => {
          const x = c * 92, y = r * 92;
          const delay = (r + c) * 4;
          const g = interpolate(frame, [delay, delay + 30], [0, 1], { ...clamp, easing: ease });
          return (
            <g key={`${r}${c}`} opacity={g}>
              <IsoBox x={x} y={y} w={84} d={84} h={8} color={(r + c) % 3 === 0 ? '#C9A64A' : '#4E8F3A'} />
              {Array.from({ length: 5 }, (_, k) =>
                Array.from({ length: 5 }, (_, m) => {
                  const [px, py] = iso(x + 10 + k * 16, y + 10 + m * 16, 8);
                  const hgt = (10 + rand(r * 50 + c * 10 + k * 5 + m) * 6) * grow;
                  const sway = Math.sin(frame / 14 + k + m + r) * 2;
                  return <line key={`${k}${m}`} x1={px} y1={py} x2={px + sway} y2={py - hgt} stroke={(r + c) % 3 === 0 ? '#F1D98A' : '#9BD05A'} strokeWidth={2.2} strokeLinecap="round" />;
                }),
              )}
            </g>
          );
        }),
      )}
      {/* saliran pengairan */}
      {(() => {
        const a = iso(-14, -14, 2), b = iso(380, -14, 2), c2 = iso(-14, 380, 2);
        return (
          <g>
            <polyline points={`${b.join(',')} ${a.join(',')} ${c2.join(',')}`} fill="none" stroke="#2E8FB8" strokeWidth={12} strokeLinejoin="round" opacity={0.85} />
            <polyline points={`${b.join(',')} ${a.join(',')} ${c2.join(',')}`} fill="none" stroke="#BDE7F7" strokeWidth={3} strokeDasharray="10 30" strokeDashoffset={-flow} />
          </g>
        );
      })()}
      {/* jentera penuai */}
      <g transform={`translate(${iso(tx, 190)[0]} ${iso(tx, 190)[1]})`}>
        <IsoBox x={-20} y={-14} z={4} w={44} d={28} h={20} color="#D4AF37" />
        <IsoBox x={4} y={-10} z={24} w={18} d={20} h={16} color="#E8F1F2" />
        <IsoBox x={-34} y={-16} z={4} w={14} d={32} h={8} color="#8C6D1F" />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- Banjir: air naik
export const FloodScene: React.FC<{ level: number }> = ({ level }) => {
  const frame = useCurrentFrame();
  const waterZ = level * 22;
  return (
    <svg width="900" height="640" viewBox="-450 -300 900 640">
      <IsoBox x={-40} y={-40} w={420} d={420} h={6} color="#4E7A3A" />
      {[[30, 40], [180, 30], [60, 200], [230, 210], [140, 120]].map(([x, y], i) => (
        <IsoHouse key={i} x={x} y={y} z={6} s={1.2} stilts={i % 2 === 0} roof={i % 2 ? '#6E2F22' : '#8A3B2A'} />
      ))}
      {/* air banjir lut sinar */}
      {(() => {
        const t = [iso(-40, -40, 6 + waterZ), iso(380, -40, 6 + waterZ), iso(380, 380, 6 + waterZ), iso(-40, 380, 6 + waterZ)];
        const l = [iso(-40, 380, 6), iso(380, 380, 6), iso(380, 380, 6 + waterZ), iso(-40, 380, 6 + waterZ)];
        const r = [iso(380, -40, 6), iso(380, 380, 6), iso(380, 380, 6 + waterZ), iso(380, -40, 6 + waterZ)];
        return (
          <g>
            <polygon points={pts(l)} fill="#1F6E92" opacity={0.75} />
            <polygon points={pts(r)} fill="#2A86AE" opacity={0.75} />
            <polygon points={pts(t)} fill="#3FA6CF" opacity={0.45} />
            {Array.from({ length: 10 }, (_, i) => {
              const off = ((frame * 2 + i * 41) % 400) - 40;
              const [x1, y1] = iso(off, -40 + i * 42, 6 + waterZ);
              const [x2, y2] = iso(off + 40, -40 + i * 42, 6 + waterZ);
              return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke="#D6F1FB" strokeOpacity={0.5} strokeWidth={2} />;
            })}
          </g>
        );
      })()}
    </svg>
  );
};

// ---------------------------------------------------------------- Kampung Orang Asli isometrik
export const VillageIso: React.FC<{ progress: number }> = ({ progress }) => {
  const frame = useCurrentFrame();
  const road = Math.min(1, progress * 1.6);
  const pipe = Math.max(0, Math.min(1, progress * 1.6 - 0.35));
  const lamps = Math.max(0, Math.min(1, progress * 1.6 - 0.7));
  const roadPts = [iso(-60, 150), iso(440, 150)];
  return (
    <svg width="1000" height="700" viewBox="-500 -300 1000 700">
      <IsoBox x={-60} y={-60} w={500} d={420} h={8} color="#3F7A3C" />
      {/* jalan diturap */}
      <line x1={roadPts[0][0]} y1={roadPts[0][1] - 8} x2={roadPts[0][0] + (roadPts[1][0] - roadPts[0][0]) * road} y2={roadPts[0][1] - 8 + (roadPts[1][1] - roadPts[0][1]) * road} stroke="#3B3F44" strokeWidth={34} strokeLinecap="round" />
      <line x1={roadPts[0][0]} y1={roadPts[0][1] - 8} x2={roadPts[0][0] + (roadPts[1][0] - roadPts[0][0]) * road} y2={roadPts[0][1] - 8 + (roadPts[1][1] - roadPts[0][1]) * road} stroke="#F1D98A" strokeWidth={2.5} strokeDasharray="14 14" />
      {/* paip air */}
      {(() => {
        const a = iso(-60, 260, 8), b = iso(440, 260, 8);
        return (
          <g>
            <line x1={a[0]} y1={a[1]} x2={a[0] + (b[0] - a[0]) * pipe} y2={a[1] + (b[1] - a[1]) * pipe} stroke="#2E8FB8" strokeWidth={8} strokeLinecap="round" />
            <line x1={a[0]} y1={a[1]} x2={a[0] + (b[0] - a[0]) * pipe} y2={a[1] + (b[1] - a[1]) * pipe} stroke="#CFF1FF" strokeWidth={2} strokeDasharray="6 18" strokeDashoffset={-frame * 2} />
          </g>
        );
      })()}
      {[[0, 30], [120, 10], [250, 40], [40, 190], [200, 200], [330, 190]].map(([x, y], i) => (
        <IsoHouse key={i} x={x} y={y} z={8} s={1.05} wall="#C9A979" roof="#5E4A2E" stilts />
      ))}
      {/* lampu jalan */}
      {[0, 100, 200, 300, 400].map((x, i) => {
        const on = lamps > i / 5;
        const [bx, by] = iso(x, 120, 8);
        return (
          <g key={i} opacity={on ? 1 : 0.15}>
            <line x1={bx} y1={by} x2={bx} y2={by - 60} stroke="#C9CED6" strokeWidth={3} />
            <circle cx={bx} cy={by - 62} r={on ? 6 : 4} fill={on ? '#FFE9A8' : '#666'} />
            {on && <circle cx={bx} cy={by - 62} r={26} fill="#FFE9A8" opacity={0.25 + 0.1 * Math.sin(frame / 6 + i)} />}
          </g>
        );
      })}
      {[[-40, -40], [420, -30], [-50, 330], [430, 320]].map(([x, y], i) => {
        const [px, py] = iso(x, y, 8);
        return <Palm key={i} x={px} y={py} s={0.9} sway={Math.sin(frame / 20 + i) * 3} />;
      })}
    </svg>
  );
};

// ---------------------------------------------------------------- Hospital 3D
export const HospitalIso: React.FC = () => {
  const frame = useCurrentFrame();
  const rise = interpolate(frame, [0, 45], [0, 1], { ...clamp, easing: ease });
  const amb = interpolate(frame, [30, 300], [-120, 300], clamp);
  return (
    <svg width="820" height="700" viewBox="-410 -380 820 700">
      <IsoBox x={-80} y={-80} w={420} d={340} h={6} color="#5B6B66" />
      <IsoBox x={0} y={0} z={6} w={220} d={140} h={150 * rise} color="#EEF3F1" />
      <IsoBox x={220} y={20} z={6} w={90} d={110} h={80 * rise} color="#DCE7E3" />
      {/* tingkap */}
      {rise > 0.9 &&
        Array.from({ length: 4 }, (_, f) =>
          Array.from({ length: 6 }, (_, k) => {
            const [wx, wy] = iso(14 + k * 34, 140, 6 + 20 + f * 32);
            return <rect key={`${f}${k}`} x={wx - 9} y={wy - 14} width={16} height={14} fill="#7FC8E8" opacity={0.85} transform={`skewY(30) translate(0 ${-wx * 0.577})`} />;
          }),
        )}
      {/* palang merah */}
      {(() => {
        const [cx, cy] = iso(110, 70, 6 + 150 * rise + 2);
        return (
          <g opacity={rise}>
            <rect x={cx - 26} y={cy - 8} width={52} height={16} fill="#D94A3A" />
            <rect x={cx - 8} y={cy - 26} width={16} height={52} fill="#D94A3A" />
          </g>
        );
      })()}
      {/* ambulans */}
      <g transform={`translate(${iso(amb, 220)[0]} ${iso(amb, 220)[1]})`}>
        <IsoBox x={-30} y={-14} z={6} w={60} d={28} h={26} color="#F8FAFC" />
        <IsoBox x={30} y={-14} z={6} w={18} d={28} h={18} color="#E5E7EB" />
        <circle cx={0} cy={-40} r={5} fill={Math.floor(frame / 6) % 2 ? '#3B82F6' : '#EF4444'} />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- Sungai + perahu nelayan
export const RiverBoat: React.FC = () => {
  const frame = useCurrentFrame();
  const bob = Math.sin(frame / 12) * 5;
  const bx = interpolate(frame, [0, 360], [-200, 260], clamp);
  return (
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0 }}>
      <defs>
        <linearGradient id="rv" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#0E3B39" />
          <stop offset="1" stopColor="#052E24" />
        </linearGradient>
      </defs>
      <rect y={560} width={1920} height={520} fill="url(#rv)" />
      <path d="M0 560 Q 400 520 900 560 T 1920 540 V 600 H0Z" fill="#163F33" />
      {Array.from({ length: 22 }, (_, i) => {
        const y = 600 + (i % 11) * 42;
        const x = ((frame * (1 + (i % 3) * 0.4) + i * 173) % 2100) - 100;
        return <line key={i} x1={x} y1={y} x2={x + 70} y2={y} stroke={C.goldSoft} strokeOpacity={0.18} strokeWidth={2} />;
      })}
      <g transform={`translate(${760 + bx} ${770 + bob})`}>
        <path d="M-150 0 Q 0 50 150 0 L 120 -20 H -120 Z" fill="#6B4A2B" stroke="#D4AF37" strokeWidth={1.5} />
        <line x1={20} y1={-20} x2={20} y2={-120} stroke="#3A2A1A" strokeWidth={4} />
        <circle cx={-40} cy={-50} r={14} fill="#E9D5B0" />
        <path d="M-58 -20 Q -40 -48 -22 -20 Z" fill="#2F5E50" />
        <path d="M-30 -45 L 90 -110" stroke="#3A2A1A" strokeWidth={2.5} />
        <path d={`M 90 -110 Q 110 ${-40 + bob} 100 ${20 + bob}`} stroke="#E8E2CF" strokeWidth={1.2} fill="none" />
      </g>
      <rect width={1920} height={1080} fill={C.forest} opacity={0.25} />
    </svg>
  );
};

// ---------------------------------------------------------------- Perumahan: pelan digital → rumah 3D
export const HousingRise: React.FC<{ progress: number }> = ({ progress }) => {
  const frame = useCurrentFrame();
  return (
    <svg width="900" height="640" viewBox="-450 -300 900 640">
      {/* grid pelan digital */}
      {Array.from({ length: 11 }, (_, i) => {
        const a = iso(i * 40 - 40, -40), b = iso(i * 40 - 40, 360);
        const c2 = iso(-40, i * 40 - 40), d = iso(360, i * 40 - 40);
        return (
          <g key={i} stroke={C.gold} strokeOpacity={0.3} strokeWidth={1}>
            <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} />
            <line x1={c2[0]} y1={c2[1]} x2={d[0]} y2={d[1]} />
          </g>
        );
      })}
      {[[0, 0], [100, 0], [200, 0], [0, 110], [100, 110], [200, 110], [0, 220], [100, 220], [200, 220]].map(([x, y], i) => {
        const p = Math.max(0, Math.min(1, progress * 2.2 - i * 0.12));
        return (
          <g key={i}>
            <IsoHouse x={x} y={y} s={1.5} wire opacity={1 - p * 0.9} />
            {p > 0 && <IsoHouse x={x} y={y} z={(1 - p) * 60} s={1.5} wall={i % 3 === 0 ? '#F8FAFC' : '#EDE6D6'} roof={i % 2 ? '#047857' : '#0B5A46'} opacity={p} />}
          </g>
        );
      })}
      <circle cx={iso(150, 150)[0]} cy={iso(150, 150)[1]} r={260 + Math.sin(frame / 20) * 6} fill="none" stroke={C.gold} strokeOpacity={0.12} strokeWidth={2} />
    </svg>
  );
};

// ---------------------------------------------------------------- Masjid: blueprint → ilustrasi konsep
export const MosqueBlueprint: React.FC<{ progress: number }> = ({ progress }) => {
  const frame = useCurrentFrame();
  const draw = Math.min(1, progress * 2);
  const fill = Math.max(0, Math.min(1, progress * 2 - 0.8));
  const L = 2400;
  const line = { fill: 'none', stroke: '#BFE6FF', strokeWidth: 2.2, strokeDasharray: L, strokeDashoffset: L * (1 - draw) } as const;
  return (
    <svg width="900" height="620" viewBox="0 0 900 620">
      {Array.from({ length: 19 }, (_, i) => <line key={`v${i}`} x1={i * 50} y1={0} x2={i * 50} y2={620} stroke="#BFE6FF" strokeOpacity={0.08 * (1 - fill)} />)}
      {Array.from({ length: 13 }, (_, i) => <line key={`h${i}`} x1={0} y1={i * 50} x2={900} y2={i * 50} stroke="#BFE6FF" strokeOpacity={0.08 * (1 - fill)} />)}
      <g opacity={fill}>
        <rect x={210} y={330} width={480} height={220} fill="#F5EFE0" />
        <path d="M300 330 Q 450 120 600 330 Z" fill="#D4AF37" />
        <rect x={120} y={200} width={50} height={350} fill="#F5EFE0" />
        <rect x={730} y={200} width={50} height={350} fill="#F5EFE0" />
        <path d="M115 200 L145 140 L175 200Z M725 200 L755 140 L785 200Z" fill="#D4AF37" />
        {[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M ${250 + i * 85} 550 v -90 q 25 -40 50 0 v 90 z`} fill="#047857" opacity={0.85} />)}
        <path d="M200 550 H700" stroke="#C9A64A" strokeWidth={6} />
      </g>
      <g>
        <rect x={210} y={330} width={480} height={220} {...line} />
        <path d="M300 330 Q 450 120 600 330" {...line} />
        <rect x={120} y={200} width={50} height={350} {...line} />
        <rect x={730} y={200} width={50} height={350} {...line} />
        <path d="M115 200 L145 140 L175 200 M725 200 L755 140 L785 200" {...line} />
        <line x1={450} y1={190} x2={450} y2={150} {...line} />
        <circle cx={450} cy={145} r={6} {...line} />
        <path d="M80 590 H820 M80 580 v20 M820 580 v20" stroke="#BFE6FF" strokeOpacity={0.6 * (1 - fill)} strokeWidth={1.5} />
      </g>
      <circle cx={450} cy={300} r={290 + Math.sin(frame / 18) * 5} fill="none" stroke={C.gold} strokeOpacity={0.1 + fill * 0.15} strokeWidth={2} />
    </svg>
  );
};

// ---------------------------------------------------------------- Bangunan Parlimen (ilustrasi 3D bergaya)
export const ParliamentIso: React.FC = () => {
  const frame = useCurrentFrame();
  const rise = interpolate(frame, [0, 50], [0, 1], { ...clamp, easing: ease });
  const towerH = 320 * rise;
  return (
    <svg width="760" height="820" viewBox="-380 -560 760 820">
      <IsoBox x={-120} y={-120} w={420} d={420} h={10} color="#2C4A40" />
      <IsoBox x={-60} y={40} z={10} w={300} d={170} h={70 * rise} color="#E7E2D3" />
      {/* bumbung bergerigi (gaya segi tiga) */}
      {rise > 0.95 &&
        Array.from({ length: 8 }, (_, i) => {
          const a = iso(-60 + i * 37.5, 40, 80), b = iso(-60 + (i + 0.5) * 37.5, 40, 104), c2 = iso(-60 + (i + 1) * 37.5, 40, 80);
          return <polygon key={i} points={pts([a, b, c2])} fill="#D4AF37" opacity={0.9} />;
        })}
      <IsoBox x={20} y={-70} z={10} w={90} d={90} h={towerH} color="#EDEBE3" />
      {/* corak sarang lebah menara */}
      {rise > 0.6 &&
        Array.from({ length: Math.floor(16 * rise) }, (_, f) =>
          Array.from({ length: 3 }, (_, k) => {
            const [wx, wy] = iso(110, -60 + k * 30, 10 + 12 + f * 18);
            return <rect key={`${f}${k}`} x={wx + 2} y={wy - 10} width={18} height={9} fill="#7A8F88" opacity={0.6} transform={`skewY(-30) translate(0 ${(wx + 2) * 0.577})`} />;
          }),
        )}
      <IsoBox x={20} y={-70} z={10 + towerH} w={90} d={90} h={8} color="#D4AF37" />
      {/* Jalur Gemilang ringkas pada tiang */}
      {(() => {
        const [px, py] = iso(240, 260, 10);
        const wave = Math.sin(frame / 8) * 4;
        return (
          <g>
            <line x1={px} y1={py} x2={px} y2={py - 160} stroke="#CBD5E1" strokeWidth={3} />
            {Array.from({ length: 7 }, (_, i) => (
              <path key={i} d={`M ${px} ${py - 160 + i * 6} q 25 ${wave} 50 0`} stroke={i % 2 ? '#F8FAFC' : '#C8102E'} strokeWidth={6} fill="none" />
            ))}
            <rect x={px} y={py - 160} width={24} height={22} fill="#010066" />
            <circle cx={px + 10} cy={py - 149} r={5} fill="#FFCC00" />
          </g>
        );
      })()}
    </svg>
  );
};
