import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, range } from '../theme';
import { UkiranPanel } from './Ornaments';

/** Rumah Melayu tradisional bertiang dengan bumbung panjang & tebar layar */
export const RumahMelayu: React.FC<{ x: number; y: number; s: number; lit?: number; silhouette?: string }> = ({ x, y, s, lit = 0.6, silhouette }) => {
  const wall = silhouette ?? '#6b4426';
  const wallDark = silhouette ?? '#3b2416';
  const roof = silhouette ?? '#2a1a10';
  const trim = silhouette ?? '#c9a227';
  return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      {/* tiang */}
      {range(7).map((i) => <rect key={i} x={-280 + i * 92} y={-10} width={12} height={90} fill={wallDark} />)}
      {/* tangga */}
      {range(5).map((i) => <rect key={i} x={-40} y={10 + i * 16} width={80} height={5} fill={wallDark} />)}
      {/* badan rumah */}
      <rect x={-300} y={-190} width={600} height={180} fill={wall} />
      {range(30).map((i) => <line key={i} x1={-300 + i * 20} x2={-300 + i * 20} y1={-190} y2={-10} stroke={wallDark} strokeWidth={2} opacity={0.6} />)}
      {/* tingkap dengan cahaya */}
      {[-220, -110, 70, 180].map((wx, i) => (
        <g key={i}>
          <rect x={wx} y={-150} width={60} height={90} fill={silhouette ? silhouette : `rgba(255,210,120,${lit})`} />
          <rect x={wx} y={-150} width={60} height={90} fill="none" stroke={trim} strokeWidth={3} />
          <path d={`M${wx},-150 l30,-18 l30,18`} fill="none" stroke={trim} strokeWidth={2} />
        </g>
      ))}
      {/* pintu */}
      <rect x={-30} y={-140} width={60} height={130} fill={silhouette ?? '#2a170c'} stroke={trim} strokeWidth={3} />
      {/* serambi */}
      <rect x={-320} y={-14} width={640} height={10} fill={wallDark} />
      {/* bumbung panjang */}
      <path d="M-360,-180 L0,-420 L360,-180 Z" fill={roof} />
      <path d="M-330,-190 L0,-400 L330,-190" fill="none" stroke={silhouette ?? '#4b2e1b'} strokeWidth={8} />
      {/* tebar layar berukir */}
      <path d="M-150,-250 L0,-350 L150,-250 Z" fill={silhouette ?? '#8a5a32'} />
      {range(5).map((i) => (
        <circle key={i} cx={-80 + i * 40} cy={-268 + Math.abs(i - 2) * 12} r={7} fill="none" stroke={trim} strokeWidth={2} />
      ))}
      {/* sulur bayung (hujung bumbung melengkung) */}
      <path d="M0,-420 q-10,-40 10,-55 q18,10 2,25" fill="none" stroke={roof} strokeWidth={8} strokeLinecap="round" />
      <path d="M-360,-180 q-30,-6 -40,-30" fill="none" stroke={roof} strokeWidth={8} strokeLinecap="round" />
      <path d="M360,-180 q30,-6 40,-30" fill="none" stroke={roof} strokeWidth={8} strokeLinecap="round" />
    </g>
  );
};

/** Pintu kayu berukir dua daun (3D, boleh ditutup / dibuka) — open: 0 tertutup .. 1 terbuka */
export const CarvedDoor: React.FC<{ open: number; width?: number; height?: number; glow?: number; tone?: 'wood' | 'gold' }> = ({
  open, width = 720, height = 1120, glow = 1, tone = 'wood',
}) => {
  const leafW = width / 2;
  const ang = open * 78;
  return (
    <div style={{ position: 'relative', width: width + 80, height: height + 80, perspective: 1600 }}>
      {/* bingkai */}
      <div style={{ position: 'absolute', inset: 0, borderRadius: '50% 50% 8px 8px / 18% 18% 8px 8px', background: 'linear-gradient(#5e3a22,#2a170c)', boxShadow: '0 30px 80px rgba(0,0,0,0.6)' }} />
      {/* cahaya di sebalik pintu */}
      <div style={{ position: 'absolute', left: 40, top: 40, width, height, borderRadius: '50% 50% 4px 4px / 16% 16% 4px 4px', overflow: 'hidden',
        background: `radial-gradient(ellipse at 50% 40%, rgba(255,250,225,${glow}) 0%, rgba(243,222,154,${0.85 * glow}) 30%, rgba(201,162,39,${0.5 * glow}) 60%, rgba(40,25,10,1) 100%)` }} />
      {[0, 1].map((side) => (
        <div key={side} style={{
          position: 'absolute', top: 40, left: 40 + side * leafW, width: leafW, height,
          transformOrigin: side ? '100% 50%' : '0% 50%', transform: `rotateY(${side ? ang : -ang}deg)`,
          backfaceVisibility: 'hidden', overflow: 'hidden',
          borderRadius: side ? '0 100% 0 0 / 0 18% 0 0' : '100% 0 0 0 / 18% 0 0 0',
          boxShadow: 'inset 0 0 40px rgba(0,0,0,0.6)',
        }}>
          <div style={{ position: 'absolute', inset: 0, background: tone === 'wood' ? 'linear-gradient(90deg,#4a2c18,#6b4426 50%,#3b2416)' : 'linear-gradient(90deg,#8a6a1f,#e0c060 50%,#8a6a1f)' }} />
          <div style={{ position: 'absolute', left: 24, top: height * 0.2, transform: side ? 'scaleX(-1)' : undefined }}>
            <UkiranPanel width={leafW - 48} height={height * 0.32} tone={tone} />
          </div>
          <div style={{ position: 'absolute', left: 24, top: height * 0.58, transform: side ? undefined : 'scaleX(-1)' }}>
            <UkiranPanel width={leafW - 48} height={height * 0.32} tone={tone} />
          </div>
          {/* pemegang */}
          <div style={{ position: 'absolute', top: height * 0.53, [side ? 'left' : 'right']: 18, width: 18, height: 18, borderRadius: 9, background: C.gold, boxShadow: '0 0 10px rgba(243,222,154,0.8)' }} />
          {/* bayang semasa berpusing */}
          <div style={{ position: 'absolute', inset: 0, background: `rgba(0,0,0,${open * 0.45})` }} />
        </div>
      ))}
    </div>
  );
};

/** Siluet lelaki Melayu (songkok, baju Melayu, samping) — berjalan atau berdiri */
export const Figure: React.FC<{ x: number; y: number; s: number; walk?: boolean; color?: string; lookUp?: number }> = ({
  x, y, s, walk, color = '#0d0d10', lookUp = 0,
}) => {
  const f = useCurrentFrame();
  const ph = walk ? Math.sin(f / 7) : 0;
  const bob = walk ? Math.abs(Math.cos(f / 7)) * 2 : 0;
  return (
    <g transform={`translate(${x},${y - bob}) scale(${s})`} fill={color}>
      {/* kaki */}
      <path d={`M-8,-80 L${-10 + ph * 12},0 L${-2 + ph * 12},0 L0,-80 Z`} />
      <path d={`M0,-80 L${8 - ph * 12},0 L${16 - ph * 12},0 L8,-80 Z`} />
      {/* samping */}
      <path d="M-22,-150 L22,-150 L26,-78 L-26,-78 Z" />
      {/* badan baju Melayu */}
      <path d="M-24,-222 Q0,-232 24,-222 L28,-140 L-28,-140 Z" />
      {/* tangan */}
      <path d={`M-24,-218 L${-34 - ph * 6},-150 L${-26 - ph * 6},-148 L-18,-200 Z`} />
      <path d={`M24,-218 L${34 + ph * 6},-150 L${26 + ph * 6},-148 L18,-200 Z`} />
      {/* kepala & songkok */}
      <g transform={`rotate(${-lookUp * 18} 0 -238)`}>
        <ellipse cx={0} cy={-244} rx={13} ry={15} />
        <rect x={-14} y={-268} width={28} height={14} rx={2} />
      </g>
    </g>
  );
};
