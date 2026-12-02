import React from 'react';
import { C, F } from '../theme';
import { clamp } from './anim';

/** Simulasi SVG bagi setiap perkara rukun/wajib — dibina semula daripada simulasi slaid asal
 *  dan dipertingkat untuk video. `p` = kemajuan 0..1, `t` = bingkai (untuk denyut). Semua ilustrasi. */
type P = { p: number; t: number };
const VB = { w: 900, h: 520 };
const Txt: React.FC<React.SVGProps<SVGTextElement> & { children: React.ReactNode }> = ({ children, ...a }) => (
  <text textAnchor="middle" fill={C.ink} fontFamily={F.sans} fontWeight={600} fontSize={24} {...a}>{children}</text>
);
const Glow = () => (
  <defs>
    <filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
    <radialGradient id="kgrad" cx="50%" cy="50%" r="50%"><stop offset="0" stopColor="rgba(46,242,176,.18)" /><stop offset="1" stopColor="rgba(46,242,176,0)" /></radialGradient>
    <linearGradient id="trk" x1="0" x2="1"><stop offset="0" stopColor={C.emer} /><stop offset="1" stopColor={C.gold} /></linearGradient>
  </defs>
);

// 1 · Niat ihram umrah — hati bercahaya, gelombang niat, lafaz (teks Arab daripada slaid asal 26)
export const SimNiat: React.FC<P> = ({ p, t }) => {
  const ar = 'نَوَيْتُ الْعُمْرَةَ وَأَحْرَمْتُ بِهَا لِلَّهِ تَعَالَى';
  const rings = [0, 1, 2].map((i) => ((t / 45 + i / 3) % 1));
  const reveal = clamp((p - 0.15) / 0.5);
  return (
    <svg viewBox={`0 0 ${VB.w} ${VB.h}`} width="100%" height="100%">
      <Glow />
      <circle cx={450} cy={210} r={200} fill="url(#kgrad)" />
      {rings.map((r, i) => <circle key={i} cx={450} cy={210} r={60 + r * 150} fill="none" stroke={C.emer} strokeWidth={3} opacity={(1 - r) * 0.7} />)}
      <path d="M450 270 C 380 220, 360 160, 405 140 C 430 130, 450 150, 450 165 C 450 150, 470 130, 495 140 C 540 160, 520 220, 450 270 Z" fill={C.gold} filter="url(#g)" opacity={0.85 + 0.15 * Math.sin(t / 8)} />
      <Txt x={450} y={330} fill={C.emer} fontSize={26} fontFamily={F.hud} letterSpacing={6}>NIAT DI DALAM HATI</Txt>
      <g style={{ clipPath: `inset(0 0 0 ${(1 - reveal) * 100}%)` }}>
        <text x={450} y={420} textAnchor="middle" direction="rtl" fill={C.gold} fontFamily={F.ar} fontSize={50}>{ar}</text>
      </g>
      <Txt x={450} y={480} fill={C.mut} fontSize={20} opacity={reveal}>Lafaz membantu — niat di hati ketika memasuki ibadah umrah</Txt>
    </svg>
  );
};

// 2 · Di miqat — bas menghampiri sempadan miqat, niat sebelum melepasi
export const SimMiqat: React.FC<P> = ({ p, t }) => {
  const x = 110 + p * 660;
  const lab = x < 560 ? 'Bersiap… berniat ihram sebelum sempadan' : x < 640 ? '✓ Berniat ihram di miqat' : '✓ Sudah berihram — teruskan ke Makkah';
  const col = x < 560 ? C.mut : C.emer;
  return (
    <svg viewBox={`0 0 ${VB.w} ${VB.h}`} width="100%" height="100%">
      <Glow />
      <rect x={600} y={40} width={300} height={420} fill="rgba(242,196,109,.06)" />
      <Txt x={760} y={90} fill={C.gold} fontSize={22} fontFamily={F.hud} letterSpacing={4}>KAWASAN MIQAT ▶ MAKKAH</Txt>
      <line x1={600} y1={40} x2={600} y2={440} stroke={C.gold} strokeWidth={5} strokeDasharray="14 10" filter="url(#g)" />
      <Txt x={600} y={475} fill={C.gold} fontSize={22}>Sempadan miqat</Txt>
      <rect x={40} y={262} width={820} height={56} rx={28} fill="rgba(255,255,255,.07)" />
      <line x1={60} y1={290} x2={840} y2={290} stroke="rgba(255,255,255,.25)" strokeWidth={3} strokeDasharray="22 18" strokeDashoffset={-t * 3} />
      <g transform={`translate(${x} 290)`}>
        <rect x={-62} y={-34} width={124} height={68} rx={14} fill={C.emer2} stroke="#bff7e3" strokeWidth={2} />
        {[-40, -14, 12, 38].map((wx) => <rect key={wx} x={wx - 9} y={-24} width={18} height={18} rx={3} fill="#04121d" opacity={0.6} />)}
        <circle cx={-34} cy={36} r={10} fill="#0b1640" stroke={C.mut} /><circle cx={34} cy={36} r={10} fill="#0b1640" stroke={C.mut} />
        <Txt x={0} y={20} fontSize={18} fill="#04121d" fontWeight={800}>JEMAAH</Txt>
      </g>
      <Txt x={450} y={170} fill={col} fontSize={32} fontFamily={F.disp}>{lab}</Txt>
    </svg>
  );
};

// 3 · Jaga larangan ihram — perisai heksagon menangkis larangan
export const SimLarangan: React.FC<P> = ({ p, t }) => {
  const items = ['Wangian', 'Gunting kuku', 'Kopiah (lelaki)', 'Purdah (wanita)'];
  return (
    <svg viewBox={`0 0 ${VB.w} ${VB.h}`} width="100%" height="100%">
      <Glow />
      <polygon points="450,110 560,170 560,300 450,360 340,300 340,170" fill="rgba(46,242,176,.14)" stroke={C.emer} strokeWidth={4 + 5 * Math.abs(Math.sin(p * 14))} filter="url(#g)" />
      <polygon points="450,140 535,186 535,284 450,330 365,284 365,186" fill="none" stroke="rgba(242,196,109,.5)" strokeWidth={2} strokeDasharray="6 6" transform={`rotate(${t * 0.6} 450 235)`} />
      <Txt x={450} y={228} fill={C.emer} fontSize={34} fontFamily={F.hud} letterSpacing={6}>IHRAM</Txt>
      <Txt x={450} y={262} fill={C.mut} fontSize={18}>sehingga tahallul</Txt>
      {items.map((s, i) => {
        const q = clamp(p * 4.4 - i * 0.95);
        const side = i % 2 ? 1 : -1;
        const y = 120 + i * 80;
        const xx = q < 0.55 ? 450 + side * (420 - (q / 0.55) * 280) : 450 + side * (140 + ((q - 0.55) / 0.45) * 330);
        const op = q > 0 && q < 1 ? 1 : 0;
        return (
          <g key={s} transform={`translate(${xx} ${y})`} opacity={op}>
            <rect x={-120} y={-22} width={240} height={44} rx={12} fill="#2a1020" stroke={C.bad} strokeWidth={2} />
            <Txt y={8} fontSize={19} fill={C.bad}>✕ {s}</Txt>
          </g>
        );
      })}
      <Txt x={450} y={470} fill={C.gold} fontSize={24}>Elakkan semua larangan selepas berniat ihram</Txt>
    </svg>
  );
};

// 4 · Tawaf — pandangan atas Kaabah, lawan jam, 7 pusingan, garis lampu hijau
export const SimTawaf: React.FC<P> = ({ p, t }) => {
  const cx = 360, cy = 260, R = 170;
  const laps = p * 7;
  const a0 = Math.PI / 4; // Hajarul Aswad (penjuru timur)
  const a = a0 + laps * 2 * Math.PI; // lawan jam (y ke atas = tolak)
  const dx = cx + R * Math.cos(a), dy = cy - R * Math.sin(a);
  const n = Math.min(7, Math.floor(laps + 1e-6));
  return (
    <svg viewBox={`0 0 ${VB.w} ${VB.h}`} width="100%" height="100%">
      <Glow />
      <circle cx={cx} cy={cy} r={R + 60} fill="url(#kgrad)" />
      {[R - 30, R, R + 30].map((r, i) => <circle key={i} cx={cx} cy={cy} r={r} fill="none" stroke="rgba(46,242,176,.28)" strokeWidth={2} strokeDasharray="6 10" strokeDashoffset={t * (i + 1)} />)}
      <path d={`M ${cx + 60} ${cy - 45} A 75 75 0 0 1 ${cx + 60} ${cy + 45}`} fill="none" stroke="rgba(242,196,109,.5)" strokeWidth={6} transform={`rotate(-45 ${cx} ${cy})`} />
      <rect x={cx - 46} y={cy - 46} width={92} height={92} fill="#0a0a0a" stroke={C.gold} strokeWidth={3} transform={`rotate(-45 ${cx} ${cy})`} />
      <rect x={cx - 46} y={cy - 22} width={92} height={8} fill={C.gold} opacity={0.8} transform={`rotate(-45 ${cx} ${cy})`} />
      <line x1={cx + 50} y1={cy - 50} x2={cx + 220} y2={cy - 220} stroke="#22c55e" strokeWidth={6} filter="url(#g)" opacity={0.6 + 0.4 * Math.sin(t / 6)} />
      <Txt x={cx + 205} y={cy - 232} fill="#22c55e" fontSize={18} textAnchor="start">Lampu hijau · Hajarul Aswad</Txt>
      {/* jejak */}
      <path d={Array.from({ length: 30 }).map((_, k) => { const aa = a - k * 0.05; return `${k ? 'L' : 'M'}${cx + R * Math.cos(aa)} ${cy - R * Math.sin(aa)}`; }).join(' ')} stroke={C.gold} strokeWidth={8} fill="none" opacity={0.35} strokeLinecap="round" />
      <circle cx={dx} cy={dy} r={15} fill={C.gold} filter="url(#g)" />
      <Txt x={cx} y={cy + R + 70} fill={C.mut} fontSize={19}>Kaabah di sebelah kiri</Txt>
      <Txt x={730} y={230} fill={C.gold} fontSize={96} fontFamily={F.disp} fontWeight={800}>{n}<tspan fontSize={44} fill={C.mut}>/7</tspan></Txt>
      <Txt x={730} y={275} fill={C.mut} fontSize={22} fontFamily={F.hud} letterSpacing={4}>PUSINGAN</Txt>
      {Array.from({ length: 7 }).map((_, i) => (
        <rect key={i} x={612 + i * 34} y={310} width={28} height={28} rx={6} fill={i < n ? C.emer2 : 'rgba(14,26,64,.7)'} stroke={i === n ? C.gold : 'rgba(120,170,255,.3)'} strokeWidth={2} />
      ))}
      <Txt x={730} y={385} fill={C.ink} fontSize={20}>Mula & tamat di Hajarul Aswad</Txt>
    </svg>
  );
};

// 5 · Sa'ie — Safa ↔ Marwah, 7 perjalanan, zon lampu hijau
export const SimSaie: React.FC<P> = ({ p, t }) => {
  const q = p * 7; const nn = Math.min(6, Math.floor(q)); const f = q - nn; const fw = nn % 2 === 0;
  const x = fw ? 190 + 520 * f : 710 - 520 * f;
  const done = Math.min(7, Math.floor(q + 1e-6));
  return (
    <svg viewBox={`0 0 ${VB.w} ${VB.h}`} width="100%" height="100%">
      <Glow />
      <rect x={130} y={240} width={640} height={70} rx={35} fill="rgba(255,255,255,.07)" />
      <rect x={390} y={240} width={120} height={70} fill="rgba(34,197,94,.22)" opacity={0.6 + 0.4 * Math.sin(t / 5)} />
      <Txt x={450} y={345} fill="#22c55e" fontSize={17}>zon lampu hijau (lelaki berlari-lari anak)</Txt>
      {[0, 1, 2].map((i) => <line key={i} x1={130} x2={770} y1={258 + i * 17} y2={258 + i * 17} stroke="rgba(255,255,255,.12)" strokeDasharray="20 14" strokeDashoffset={(fw ? -1 : 1) * t * 3} />)}
      {[[110, 'SAFA', 'Mula'], [790, 'MARWAH', 'Tamat']].map(([cx, n, s]) => (
        <g key={n as string}>
          <circle cx={cx as number} cy={275} r={68} fill="#0f9f75" stroke={C.gold} strokeWidth={4} filter="url(#g)" />
          <Txt x={cx as number} y={282} fill="#fff" fontSize={22} fontFamily={F.hud} letterSpacing={3}>{n}</Txt>
          <Txt x={cx as number} y={375} fill={C.gold} fontSize={18}>{s}</Txt>
        </g>
      ))}
      <circle cx={x} cy={275} r={16} fill={C.gold} filter="url(#g)" />
      <Txt x={450} y={150} fill={C.gold} fontSize={90} fontFamily={F.disp} fontWeight={800}>{done}<tspan fontSize={42} fill={C.mut}>/7</tspan></Txt>
      <Txt x={450} y={190} fill={C.mut} fontSize={22} fontFamily={F.hud} letterSpacing={4}>PERJALANAN</Txt>
      <Txt x={450} y={450} fill={C.ink} fontSize={20}>Safa → Marwah dikira satu, Marwah → Safa dikira satu</Txt>
    </svg>
  );
};

// 6 · Tahallul — gunting & sekurang-kurangnya 3 helai rambut
export const SimTahallul: React.FC<P> = ({ p, t }) => {
  const k = Math.min(3, Math.floor(p * 3.4));
  const pos = Math.min(2, Math.floor(p * 3));
  return (
    <svg viewBox={`0 0 ${VB.w} ${VB.h}`} width="100%" height="100%">
      <Glow />
      <path d="M200 330 Q 340 140 480 330" fill="rgba(46,242,176,.08)" stroke="rgba(46,242,176,.35)" strokeWidth={3} />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <line key={i} x1={250 + i * 38} y1={i < k ? 215 : 160} x2={250 + i * 38} y2={300} stroke="#f4ecd8" strokeWidth={6} strokeLinecap="round" />
      ))}
      {Array.from({ length: k }).map((_, i) => (
        <line key={`c${i}`} x1={250 + i * 38} y1={160 + (t % 30) * 0} x2={250 + i * 38 + 8} y2={200} stroke="#f4ecd8" strokeWidth={5} strokeLinecap="round" opacity={0.5} transform={`translate(${i * 6} ${110 + i * 20})`} />
      ))}
      <g transform={`translate(${250 + pos * 38} ${190 + 8 * Math.sin(t / 2)})`} filter="url(#g)">
        <circle cx={-16} cy={-58} r={14} fill="none" stroke={C.emer} strokeWidth={5} />
        <circle cx={16} cy={-58} r={14} fill="none" stroke={C.emer} strokeWidth={5} />
        <line x1={-6} y1={-46} x2={22 * Math.cos(t / 3)} y2={10} stroke={C.emer} strokeWidth={6} />
        <line x1={6} y1={-46} x2={-22 * Math.cos(t / 3)} y2={10} stroke={C.emer} strokeWidth={6} />
      </g>
      <Txt x={700} y={230} fill={C.gold} fontSize={100} fontFamily={F.disp} fontWeight={800}>{k}</Txt>
      <Txt x={700} y={275} fill={C.mut} fontSize={22} fontFamily={F.hud} letterSpacing={4}>HELAI RAMBUT</Txt>
      <Txt x={700} y={320} fill={C.ink} fontSize={20}>sekurang-kurangnya 3 helai</Txt>
      <Txt x={450} y={440} fill={C.emer} fontSize={24}>Bercukur @ bergunting — selepas sa‘ie</Txt>
    </svg>
  );
};

// 7 · Tertib — Niat → Tawaf → Sa'ie → Bercukur
export const SimTertib: React.FC<P> = ({ p, t }) => {
  const L = ['Niat', 'Tawaf', 'Sa‘ie', 'Bercukur'];
  return (
    <svg viewBox={`0 0 ${VB.w} ${VB.h}`} width="100%" height="100%">
      <Glow />
      <line x1={120} y1={250} x2={120 + clamp(p * 1.15) * 660} y2={250} stroke="url(#trk)" strokeWidth={8} strokeLinecap="round" filter="url(#g)" />
      {L.map((s, i) => {
        const on = p * 4.3 > i + 0.25;
        return (
          <g key={s} transform={`translate(${120 + i * 220} 250)`}>
            <rect x={-92} y={-60} width={184} height={120} rx={20} fill={on ? '#0f9f75' : '#081131'} stroke={on ? C.emer : 'rgba(242,196,109,.4)'} strokeWidth={3} filter={on ? 'url(#g)' : undefined} />
            <Txt y={-14} fontSize={20} fill={on ? '#04121d' : C.mut} fontFamily={F.hud} letterSpacing={3}>{`0${i + 1}`}</Txt>
            <Txt y={24} fontSize={30} fill={on ? '#fff' : C.ink} fontFamily={F.disp} fontWeight={700}>{s}</Txt>
          </g>
        );
      })}
      <Txt x={450} y={400} fill={C.gold} fontSize={26}>Niat → Tawaf → Sa‘ie → Bercukur, mengikut susunan</Txt>
    </svg>
  );
};

export const SIMS = [SimNiat, SimMiqat, SimLarangan, SimTawaf, SimSaie, SimTahallul, SimTertib];
