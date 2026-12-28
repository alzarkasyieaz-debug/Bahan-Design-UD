import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { C, FONT, goldText, lerp, pop, soft, usePortrait } from './theme';
import { Icon, Laptop, Motif, Pattern, Phone, Spark } from './ui';
import { DeskHome, DeskRegister, ScreenHome } from './screens';

export const DarkBg: React.FC = () => (
  <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 46%,#7c2137 0%,#551425 34%,#2c0b16 72%,#1c060d 100%)' }}>
    <Pattern size={180} opacity={0.07} />
    <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 50%,transparent 45%,#14040999 100%)' }} />
  </AbsoluteFill>
);

const Tile: React.FC<{ icon: string; x: number; y: number; r: number; at: number; f: number; s?: number }> = ({ icon, x, y, r, at, f, s = 108 }) => {
  const k = pop(f, at, 10);
  return (
    <div style={{ position: 'absolute', left: x, top: y + Math.sin((f + at * 7) / 17) * 7, width: s, height: s, borderRadius: s * 0.27, display: 'grid', placeItems: 'center', background: 'linear-gradient(155deg,#fffdf6,#ffe7c2)', boxShadow: '0 20px 36px #12010799, inset 0 -5px 0 #e5b97a', transform: `scale(${k}) rotate(${r + (1 - k) * 40}deg)` }}>
      <Icon n={icon} s={s * 0.54} w={1.9} c="#a5333f" />
    </div>
  );
};

/** Susun atur: [1:1, 9:16] */
const SQUARE = {
  motif: { left: 200, top: 262, size: 800 },
  podium: { left: 60, top: 912, width: 960, depth: 176, tall: 300, side: 'linear-gradient(180deg,#d9a864,#8d5430)' },
  pill: { top: 50, scale: 1 },
  title: { top: 128, size: 76, line: 1.13 },
  sub: { top: 318, size: 31 },
  laptop: { left: 352, top: 458, width: 684 },
  phone: { left: 92, top: 400, width: 290 },
  tiles: [{ x: 24, y: 312, s: 108 }, { x: 934, y: 392, s: 108 }, { x: 934, y: 826, s: 118 }],
};
const PORTRAIT: typeof SQUARE = {
  motif: { left: 40, top: 560, size: 1120 },
  podium: { left: -60, top: 1392, width: 1200, depth: 262, tall: 700, side: 'linear-gradient(180deg,#d9a864 14%,#9c6038 34%,#4a1a1c 72%,#2a0a13)' },
  pill: { top: 196, scale: 1.2 },
  title: { top: 296, size: 118, line: 1.08 },
  sub: { top: 706, size: 42 },
  laptop: { left: 236, top: 940, width: 776 },
  phone: { left: 44, top: 806, width: 388 },
  tiles: [{ x: 14, y: 736, s: 128 }, { x: 852, y: 806, s: 132 }, { x: 742, y: 1436, s: 150 }],
};

export const Scene1: React.FC = () => {
  const f = useCurrentFrame();
  const tall = usePortrait();
  const L = tall ? PORTRAIT : SQUARE;
  const word = (at: number): React.CSSProperties => ({ display: 'inline-block', transform: `translateY(${lerp(f, at, at + 14, 46, 0)}px)`, opacity: lerp(f, at, at + 9, 0, 1) });
  const lap = soft(f, 2), ph = soft(f, 5);
  const swap = lerp(f, 72, 86, 0, 1);
  const scroll = lerp(f, 98, 124, 0, 268);
  return (
    <AbsoluteFill style={{ fontFamily: FONT, color: C.cream }}>
      {/* motif geometri jenama di belakang peranti */}
      <div style={{ position: 'absolute', left: L.motif.left, top: L.motif.top, opacity: 0.62 * lerp(f, 0, 24, 0.4, 1), transform: `rotate(${f * 0.12}deg) scale(${lerp(f, 0, 40, 0.86, 1)})` }}><Motif size={L.motif.size} /></div>
      {/* podium */}
      <div style={{ position: 'absolute', left: L.podium.left + 36, top: L.podium.top + 18, width: L.podium.width, height: L.podium.depth + 2, borderRadius: '50%', background: '#a86a3c66' }} />
      <div style={{ position: 'absolute', left: L.podium.left, top: L.podium.top, width: L.podium.width, height: L.podium.tall, borderRadius: `${L.podium.width / 2}px ${L.podium.width / 2}px 0 0 / ${L.podium.depth / 2}px ${L.podium.depth / 2}px 0 0`, background: L.podium.side }} />
      <div style={{ position: 'absolute', left: L.podium.left, top: L.podium.top, width: L.podium.width, height: L.podium.depth, borderRadius: '50%', background: 'linear-gradient(180deg,#fff2d8,#f2cf98)', boxShadow: '0 -8px 60px #ffcf8a33' }} />

      <div style={{ position: 'absolute', left: 0, right: 0, top: L.pill.top, display: 'flex', justifyContent: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16, height: 56, borderRadius: 30, padding: '0 6px 0 22px', background: '#2a0914cc', border: `1.500px solid ${C.gold}`, fontWeight: 700, fontSize: 25, letterSpacing: '-.01em', transform: `scale(${pop(f, -30, 15) * L.pill.scale})` }}>
          <Spark s={20} />UD Studio Academy
          <span style={{ height: 43, display: 'flex', alignItems: 'center', padding: '0 20px', borderRadius: 24, background: 'linear-gradient(160deg,#ffeabb,#eab86c)', color: '#4a1221', fontWeight: 800, fontSize: 20, letterSpacing: '.06em' }}>AKAN DATANG</span>
        </div>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: L.title.top, textAlign: 'center', fontWeight: 800, fontSize: L.title.size, lineHeight: L.title.line, letterSpacing: '-.045em' }}>
        <div><span style={word(-30)}>Belajar</span> <span style={word(-30)}>AI.</span></div>
        <div>
          <span style={word(-30)}>Bina</span>{' '}
          {tall ? (
            <><span style={word(-14)}>Kemahiran</span><br /><span style={word(-14)}><span style={{ ...goldText, padding: '0 8px 14px 0' }}>Digital.</span></span></>
          ) : (
            <span style={word(-14)}><span style={{ ...goldText, paddingRight: 6 }}>Kemahiran Digital.</span></span>
          )}
        </div>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: L.sub.top, textAlign: 'center', fontWeight: 500, fontSize: L.sub.size, letterSpacing: '-.015em', color: '#f7e3d3', opacity: lerp(f, 9, 20, 0, 1), transform: `translateY(${lerp(f, 9, 22, 16, 0)}px)` }}>Platform pembelajaran interaktif</div>

      <div style={{ position: 'absolute', left: L.laptop.left, top: L.laptop.top, transform: `translateX(${(1 - lap) * 520}px)` }}>
        <Laptop width={L.laptop.width}>
          <div style={{ position: 'absolute', inset: 0, opacity: 1 - swap }}><DeskRegister /></div>
          <div style={{ position: 'absolute', inset: 0, opacity: swap }}><DeskHome p={lerp(f, 78, 112, 0, 0.7)} /></div>
        </Laptop>
      </div>
      <div style={{ position: 'absolute', left: L.phone.left, top: L.phone.top, transform: `translateY(${(1 - ph) * 380}px)` }}>
        <Phone width={L.phone.width}><ScreenHome p={lerp(f, 12, 46, 0.1, 0.7)} scroll={scroll} /></Phone>
      </div>

      <Tile icon="calendar" {...L.tiles[0]} r={-11} at={18} f={f} />
      <Tile icon="bolt" {...L.tiles[1]} r={10} at={23} f={f} />
      <Tile icon="cap" {...L.tiles[2]} r={-8} at={28} f={f} />
    </AbsoluteFill>
  );
};
