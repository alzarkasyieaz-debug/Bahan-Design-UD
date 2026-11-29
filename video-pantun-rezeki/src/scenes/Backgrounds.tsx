import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { C, eio, ip, range, rnd } from '../theme';
import { Camera, Layer, Svg } from '../components/Camera';
import { Bird, Palm, PadiStalk, Ridge, River, Sarang, Sawah, Sky, Sun, Tree } from '../components/Nature';
import { CarvedDoor, Figure, RumahMelayu } from '../components/Architecture';
import { FloatingFlowers, GoldParticles, LightRays, Mist } from '../components/Effects';
import { UkiranPanel } from '../components/Ornaments';

export type BgProps = { len: number }; // panjang babak (frame)

const useP = (len: number) => {
  const f = useCurrentFrame();
  return { f, p: Math.max(0, Math.min(1, f / len)) };
};

/* ================= SCENE 01 — pagi di kampung (semua rangkap) ================= */
export const BgOpening: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.12, 1.0]), y: ip(p, [0, 1], [60, -20]), dof: 6, focus: 0.3 }}>
      <Layer depth={0}><Sky id="op" stops={[[0, '#16362e'], [0.3, '#5f8f7c'], [0.5, '#e9d3a0'], [0.6, '#ffe2a3']]} /></Layer>
      <Layer depth={0.05}><Sun id="op" x={720} y={ip(f, [0, len], [1010, 960])} r={46} color="#ffd98a" /></Layer>
      <Layer depth={0.1}><Ridge seed="op1" y={1040} amp={60} color="#6f9a8a" opacity={0.75} /></Layer>
      <Layer depth={0.2}><Ridge seed="op2" y={1110} amp={45} color="#2f6b56" freq={2} /></Layer>
      <Layer depth={0.3}>
        <Svg>
          <RumahMelayu x={330} y={1150} s={0.32} lit={0.7} />
          <Palm x={560} y={1160} h={300} lean={0.12} color="#173d30" seed="a" />
          <Palm x={610} y={1165} h={240} lean={-0.1} color="#173d30" seed="b" />
          <Palm x={120} y={1165} h={340} lean={0.08} color="#173d30" seed="c" />
        </Svg>
      </Layer>
      <Layer depth={0.45}><Sawah top={1150} seed="op" water="#ffe2a3" /></Layer>
      <Mist y={1120} opacity={0.55} seed="op" />
      <LightRays x={720} y={980} opacity={0.35} spread={140} angle={110} />
      <Layer depth={0.9} noBlur><Svg>{range(6).map((i) => <PadiStalk key={i} x={-40 + i * 60} y={1980} h={420 + i * 30} seed={`opp${i}`} />)}</Svg></Layer>
      <Layer depth={0.9} noBlur><Svg>{range(5).map((i) => <PadiStalk key={i} x={860 + i * 55} y={1990} h={380 + i * 40} seed={`opq${i}`} />)}</Svg></Layer>
    </Camera>
  );
};

/* ================= PANTUN 1 ================= */
export const P1S2: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.0, 1.1]), x: ip(p, [0, 1], [-30, 30]), dof: 5, focus: 0.2 }}>
      <Layer depth={0}><Sky id="p1s2" stops={[[0, '#120f26'], [0.3, '#5a2c4a'], [0.5, '#c4573a'], [0.62, '#f3a64f'], [0.68, '#ffd98a']]} /></Layer>
      <Layer depth={0.05}><Sun id="p1s2" x={560} y={1235} r={80} color="#ffb860" /></Layer>
      <Layer depth={0.12}><Ridge seed="p1a" y={1260} amp={50} color="#3a1d35" opacity={0.9} /></Layer>
      <Layer depth={0.25}>
        <Svg>
          {[[100, 380, 0.1], [180, 300, -0.12], [880, 420, -0.08], [960, 330, 0.1], [700, 220, 0.05]].map(([x, h, l], i) => (
            <Palm key={i} x={x} y={1320} h={h} lean={l} color="#160b14" seed={`p1p${i}`} />
          ))}
          <RumahMelayu x={330} y={1310} s={0.28} silhouette="#160b14" />
        </Svg>
      </Layer>
      <Layer depth={0.4}><Sawah top={1310} seed="p1" tint="#1d1222" tint2="#2a1424" water="#ff9a4a" /></Layer>
      <Layer depth={0.3} noBlur>
        <Svg>
          {range(7).map((i) => {
            const depth = 0.5 + rnd(`d${i}`) * 0.8;
            const x = -250 + (f * (3.2 + depth * 2.5)) + rnd(`bx${i}`) * 500;
            const y = 520 + rnd(`by${i}`) * 420 - f * 0.6 + Math.sin(f / 20 + i) * 12;
            return <Bird key={i} x={x} y={y} s={depth * 1.7} phase={i * 1.3} flapRate={0.9 + rnd(i) * 0.3} color={depth < 0.8 ? '#2a1520' : undefined} />;
          })}
        </Svg>
      </Layer>
      <LightRays x={560} y={1230} opacity={0.4} spread={170} angle={-90} color="255,190,120" count={12} />
      <Mist y={1300} opacity={0.35} color="#ffc49a" seed="p1m" />
    </Camera>
  );
};

export const P1S3: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  const landF = len * 0.55;
  const bx = ip(f, [0, landF], [1250, 735], eio);
  const by = ip(f, [0, landF], [380, 662], eio);
  const perched = f >= landF;
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.05, 1.18]), y: ip(p, [0, 1], [0, -60]), x: ip(p, [0, 1], [0, 60]), dof: 7, focus: 0.5 }}>
      <Layer depth={0}><Sky id="p1s3" stops={[[0, '#2a1a3a'], [0.35, '#a04c45'], [0.6, '#f0a050'], [0.75, '#ffd98a']]} /></Layer>
      <Layer depth={0.06}><Sun id="p1s3" x={250} y={1250} r={60} color="#ffb860" /></Layer>
      <Layer depth={0.12}><Ridge seed="p1b" y={1330} amp={40} color="#3a2235" /></Layer>
      <Layer depth={0.5}>
        <Svg>
          <Tree x={540} y={1560} h={1150} kind="ara" seed="ara1" trunk="#1c0f0a" leaf="#1d4a35" leaf2="#0e2a1f" />
          <path d="M540,960 Q650,700 820,690" stroke="#1c0f0a" strokeWidth={14} fill="none" strokeLinecap="round" />
          <Bird x={bx} y={by} s={1.8} perched={perched} dir={-1} />
        </Svg>
      </Layer>
      <Layer depth={0.55}><Svg><rect x={-400} y={1540} width={1880} height={800} fill="#0d1a14" /></Svg></Layer>
      <LightRays x={250} y={1240} opacity={0.45} spread={80} angle={-60} color="255,200,130" />
      <Mist y={1500} opacity={0.4} color="#ffcfa0" seed="p1n" />
    </Camera>
  );
};

export const P1S4: React.FC<BgProps> = ({ len }) => {
  const { p } = useP(len);
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.0, 1.12]), x: ip(p, [0, 1], [40, -40]), dof: 10, focus: 0.9 }}>
      <Layer depth={0}><Sky id="p1s4" stops={[[0, '#04140f'], [0.45, '#0b3a2c'], [0.75, '#3a4a2a'], [1, '#6e5a2a']]} /></Layer>
      <Layer depth={0.1}>
        <Svg>
          {range(26).map((i) => (
            <circle key={i} cx={rnd(`bk${i}`) * 1080} cy={500 + rnd(`bky${i}`) * 900} r={20 + rnd(`bkr${i}`) * 60} fill="#f3de9a" opacity={0.06 + rnd(`bko${i}`) * 0.12} style={{ filter: 'blur(8px)' }} />
          ))}
        </Svg>
      </Layer>
      <Layer depth={0.4}><Svg>{range(10).map((i) => <PadiStalk key={i} x={-50 + i * 125} y={2000} h={900 + rnd(`h${i}`) * 300} seed={`p14a${i}`} gold />)}</Svg></Layer>
      <Layer depth={0.9}><Svg>{range(5).map((i) => <PadiStalk key={i} x={-120 + i * 300} y={2150} h={1300 + rnd(`hh${i}`) * 200} seed={`p14b${i}`} gold />)}</Svg></Layer>
      <GoldParticles count={45} seed="p14" rise={-1.2} size={0.8} />
    </Camera>
  );
};

export const P1S5: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.0, 1.16]), y: ip(p, [0, 1], [-40, 40]), dof: 5, focus: 0.1 }}>
      <Layer depth={0}><Sky id="p1s5" stops={[[0, '#fff6dc'], [0.25, '#f3de9a'], [0.55, '#d9a650'], [0.75, '#7a5a2a']]} /></Layer>
      <Layer depth={0.04}><Sun id="p1s5" x={540} y={260} r={90} color="#fff1c0" glow={1.4} /></Layer>
      <Layer depth={0.08}>
        <Svg>
          {range(6).map((i) => (
            <ellipse key={i} cx={(rnd(`c${i}`) * 1400 - 160 + f * 0.6)} cy={420 + i * 70} rx={260 + rnd(`cr${i}`) * 200} ry={50} fill="#fff8e6" opacity={0.55} style={{ filter: 'blur(18px)' }} />
          ))}
        </Svg>
      </Layer>
      <Layer depth={0.2}><Ridge seed="p15" y={1220} amp={50} color="#8a6a3a" /></Layer>
      <Layer depth={0.45}><Sawah top={1240} seed="p15" ripe /></Layer>
      <LightRays x={540} y={180} opacity={0.75} spread={70} angle={90} count={13} />
      <Layer depth={0.3} noBlur><Svg>{range(5).map((i) => <Bird key={i} x={200 + i * 150 + f * 1.2} y={700 + Math.sin(i) * 60} s={0.5} phase={i} color="#5a3d1f" />)}</Svg></Layer>
    </Camera>
  );
};

/* ================= PANTUN 2 ================= */
export const P2S2: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.0, 1.14]), y: ip(p, [0, 1], [30, -50]), dof: 5, focus: 0.3 }}>
      <Layer depth={0}><Sky id="p2s2" stops={[[0, '#1d4b4a'], [0.35, '#8fb7a5'], [0.5, '#f1e1b5'], [0.55, '#ffe6a8']]} /></Layer>
      <Layer depth={0.05}><Sun id="p2s2" x={540} y={960} r={44} /></Layer>
      <Layer depth={0.1}><Ridge seed="p2a" y={1000} amp={90} color="#5e8a7c" freq={2} /></Layer>
      <Layer depth={0.2}><Ridge seed="p2b" y={1080} amp={70} color="#245a46" freq={2.5} /></Layer>
      <Layer depth={0.35}><Svg><rect x={-400} y={1050} width={1880} height={1300} fill="#0d4634" /></Svg></Layer>
      <Layer depth={0.4}><River top={1040} /></Layer>
      <Layer depth={0.5}>
        <Svg>
          <Tree x={60} y={1900} h={1100} kind="jati" seed="r1" leaf="#1d6a4c" leaf2="#0b3a2a" trunk="#24150c" />
          <Tree x={1040} y={1950} h={1200} kind="ara" seed="r2" leaf="#1d6a4c" leaf2="#0b3a2a" trunk="#24150c" />
        </Svg>
      </Layer>
      <Layer depth={0.3} noBlur>
        <Svg>
          {range(9).map((i) => {
            const t = Math.max(0, Math.min(1, (f + i * 9) / (len * 1.1)));
            const x = 540 + (rnd(`tx${i}`) - 0.5) * 700 * (1 - t);
            const y = 1500 - t * 560 + Math.sin(f / 9 + i) * 10;
            return <Bird key={i} kind="tempua" x={x} y={y} s={1.4 * (1 - t * 0.85)} phase={i} flapRate={1.3} dir={rnd(i) > 0.5 ? 1 : -1} />;
          })}
        </Svg>
      </Layer>
      <Mist y={1060} opacity={0.6} seed="p2m" />
      <LightRays x={540} y={950} opacity={0.3} spread={120} angle={90} />
    </Camera>
  );
};

export const P2S3: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.08, 1.0]), x: ip(p, [0, 1], [80, -40]), dof: 7, focus: 0.55 }}>
      <Layer depth={0}><Sky id="p2s3" stops={[[0, '#2d5a3e'], [0.4, '#a8c48a'], [0.7, '#f3dc9a']]} /></Layer>
      <Layer depth={0.1}><Ridge seed="p2c" y={1300} amp={40} color="#4f7a52" /></Layer>
      <Layer depth={0.2}><Svg><Tree x={900} y={1500} h={800} kind="jati" seed="bgj" leaf="#557d4a" leaf2="#3d5f36" trunk="#4a3524" /></Svg></Layer>
      <Layer depth={0.55}>
        <Svg>
          <Tree x={420} y={1750} h={1600} kind="jati" seed="jati1" leaf="#2f7a4a" leaf2="#145236" trunk="#3b2416" />
          <path d="M420,700 Q620,640 900,650" stroke="#3b2416" strokeWidth={16} fill="none" />
          <Sarang x={640} y={672} s={1.1} />
          <Sarang x={790} y={662} s={0.9} />
          <Sarang x={520} y={690} s={0.8} />
          <Bird kind="tempua" x={720} y={644} s={1.4} perched dir={-1} />
          <Bird kind="tempua" x={ip(f, [0, len], [1200, 860], eio)} y={ip(f, [0, len], [420, 630], eio)} s={1.4} dir={-1} perched={f > len * 0.95} />
          <Bird kind="tempua" x={300 + Math.sin(f / 30) * 60} y={520 + Math.cos(f / 25) * 40} s={1.1} phase={2} flapRate={1.4} />
        </Svg>
      </Layer>
      <Layer depth={0.6}><Svg><rect x={-400} y={1720} width={1880} height={800} fill="#1b2e1a" /></Svg></Layer>
      <LightRays x={1000} y={200} opacity={0.4} spread={50} angle={125} />
      <GoldParticles count={20} seed="p23" opacity={0.6} />
    </Camera>
  );
};

export const P2S4: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  const open = ip(f, [0, len * 0.75], [0.85, 0.0], eio);
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 35%, #2a1a10 0%, #0a0b10 70%)' }}>
      <Camera cam={{ zoom: ip(p, [0, 1], [1.0, 1.08]), dof: 0 }}>
        <Layer depth={0.3}>
          <div style={{ position: 'absolute', left: 540 - 300, top: 220, transform: 'scale(0.75)', transformOrigin: '50% 0%' }}>
            <CarvedDoor open={open} width={720} height={1150} glow={0.25 + open * 0.75} />
          </div>
        </Layer>
        <Layer depth={0.1}>
          <div style={{ position: 'absolute', left: 0, right: 0, top: 1150, height: 770, background: 'linear-gradient(#1a0f08, #050506)' }} />
          {/* pancaran cahaya dari celah pintu yang mengecil */}
          <div style={{ position: 'absolute', left: 540 - 30 - open * 220, width: 60 + open * 440, top: 1080, height: 840,
            background: 'linear-gradient(rgba(243,222,154,0.35), rgba(243,222,154,0))', clipPath: 'polygon(30% 0, 70% 0, 100% 100%, 0 100%)', filter: 'blur(12px)', opacity: 0.3 + open * 0.7 }} />
        </Layer>
      </Camera>
      <GoldParticles count={18} seed="p24" opacity={0.35} rise={0.4} />
    </AbsoluteFill>
  );
};

export const P2S5: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  const open = ip(f, [8, len * 0.6], [0, 1], eio);
  return (
    <AbsoluteFill style={{ background: '#140c06' }}>
      <Camera cam={{ zoom: ip(p, [0, 1], [0.95, 1.35]), dof: 0 }}>
        <Layer depth={0.1}>
          <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 38%, rgba(255,247,220,${open}) 0%, rgba(243,222,154,${0.6 * open}) 25%, rgba(20,12,6,1) 70%)` }} />
        </Layer>
        <Layer depth={0.3}>
          <div style={{ position: 'absolute', left: 540 - 400, top: 130, transform: 'scale(0.85)', transformOrigin: '50% 0%' }}>
            <CarvedDoor open={open} width={800} height={1300} glow={1} tone="gold" />
          </div>
        </Layer>
      </Camera>
      <LightRays x={540} y={760} opacity={0.2 + open * 0.6} spread={360} angle={0} count={18} />
      <GoldParticles count={50} seed="p25" opacity={open} rise={-0.8} />
    </AbsoluteFill>
  );
};

/* ================= PANTUN 3 ================= */
export const P3S2: React.FC<BgProps> = ({ len }) => {
  const { p } = useP(len);
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.12, 1.0]), y: ip(p, [0, 1], [-40, 20]), dof: 6, focus: 0.5 }}>
      <Layer depth={0}><Sky id="p3s2" stops={[[0, '#3f7a8a'], [0.4, '#b8d8c4'], [0.7, '#fff0c4']]} /></Layer>
      <Layer depth={0.1}><Ridge seed="p3a" y={1250} amp={45} color="#6f9a7a" /></Layer>
      <Layer depth={0.25}><Sawah top={1300} seed="p3" water="#fff3c4" /></Layer>
      <Layer depth={0.5}>
        <Svg>
          <ellipse cx={540} cy={1560} rx={520} ry={70} fill="#06261c" opacity={0.6} />
          <Tree x={540} y={1560} h={1400} kind="sena" seed="sena1" leaf="#2f7a4a" leaf2="#145236" trunk="#3b2416" flowers />
          <Figure x={640} y={1575} s={1.1} color="#14100c" />
        </Svg>
      </Layer>
      <FloatingFlowers count={26} seed="p3f" yellow />
      <LightRays x={1000} y={150} opacity={0.35} spread={50} angle={120} />
    </Camera>
  );
};

export const P3S3: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  const sunY = ip(f, [0, len], [1180, 1000]);
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.0, 1.1]), dof: 4, focus: 0.1 }}>
      <Layer depth={0}><Sky id="p3s3" stops={[[0, '#203a4a'], [0.3, '#c27a5a'], [0.52, '#ffcf7a'], [0.62, '#fff0c4']]} /></Layer>
      <Layer depth={0.04}><Sun id="p3s3" x={540} y={sunY} r={70} color="#ffd27a" glow={1.3} /></Layer>
      <Layer depth={0.12}><Ridge seed="p3b" y={1200} amp={40} color="#5a3d3a" /></Layer>
      <Layer depth={0.25}>
        <Svg>
          <RumahMelayu x={230} y={1300} s={0.35} silhouette="#24140e" />
          <RumahMelayu x={850} y={1290} s={0.28} silhouette="#24140e" />
          {[[480, 360, 0.08], [620, 300, -0.1], [990, 260, 0.06], [60, 330, -0.05]].map(([x, h, l], i) => <Palm key={i} x={x} y={1310} h={h} lean={l} color="#24140e" seed={`p33${i}`} />)}
        </Svg>
      </Layer>
      <Layer depth={0.4}><Sawah top={1300} seed="p33" tint="#3a2a1a" tint2="#2a1e14" water="#ffcf7a" /></Layer>
      <LightRays x={540} y={sunY} opacity={0.65} spread={360} angle={0} count={20} />
      {/* suar lensa */}
      <AbsoluteFill style={{ mixBlendMode: 'screen' }}>
        <Svg>
          {[0.3, 0.55, 0.8, 1.15].map((k, i) => (
            <circle key={i} cx={540 + (540 - 540) * k} cy={sunY + (960 - sunY) * k * 2.2} r={[40, 22, 60, 14][i]} fill={['#ffcf7a', '#9fe0c0', '#ffb070', '#ffffff'][i]} opacity={0.18} />
          ))}
        </Svg>
      </AbsoluteFill>
      <Mist y={1280} opacity={0.5} color="#ffe0b0" seed="p3m" />
    </Camera>
  );
};

export const P3S4: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.0, 1.1]), x: ip(p, [0, 1], [-60, 60]), dof: 6, focus: 0.4 }}>
      <Layer depth={0}><Sky id="p3s4" stops={[[0, '#0a1418'], [0.4, '#2a4a4a'], [0.6, '#6a8a80']]} /></Layer>
      <Layer depth={0.1}><Ridge seed="p3c" y={1150} amp={60} color="#2a4040" /></Layer>
      <Layer depth={0.3}><Sawah top={1200} seed="p34" tint="#16302a" tint2="#0f2420" water="#9fc0b8" /></Layer>
      <Layer depth={0.4}>
        <Svg>
          <path d="M-100,1900 C200,1600 420,1450 560,1240 L600,1240 C520,1450 420,1650 300,1950 Z" fill="#3a3326" opacity={0.85} />
          <Figure x={ip(f, [0, len], [430, 520])} y={ip(f, [0, len], [1470, 1330])} s={ip(f, [0, len], [0.75, 0.55])} walk color="#08090b" />
        </Svg>
      </Layer>
      <Mist y={1250} opacity={0.75} color="#c8d8d4" seed="p3n" />
      <Mist y={1650} opacity={0.5} color="#c8d8d4" seed="p3o" />
    </Camera>
  );
};

export const P3S5: React.FC<BgProps> = ({ len }) => {
  const { f, p } = useP(len);
  return (
    <Camera cam={{ zoom: ip(p, [0, 1], [1.0, 1.15]), y: ip(p, [0, 1], [0, 40]), dof: 5, focus: 0.5 }}>
      <Layer depth={0}><Sky id="p3s5" stops={[[0, '#fff6dc'], [0.3, '#f3de9a'], [0.6, '#d9a650']]} /></Layer>
      <Layer depth={0.04}><Sun id="p3s5" x={540} y={300} r={90} color="#fff1c0" glow={1.4} /></Layer>
      <Layer depth={0.2}><Ridge seed="p35" y={1150} amp={40} color="#9a7a4a" /></Layer>
      <Layer depth={0.4}><Sawah top={1170} seed="p35" ripe /></Layer>
      <Layer depth={0.5}><Svg><Figure x={540} y={1560} s={1.3} color="#2a1a0c" lookUp={ip(f, [0, len * 0.6], [0, 1])} /></Svg></Layer>
      <LightRays x={540} y={220} opacity={0.75} spread={70} angle={90} count={13} />
      <Layer depth={0.3} noBlur><Svg>{range(6).map((i) => <Bird key={i} x={150 + i * 140 + f * 1.4} y={620 + Math.cos(i * 2) * 70} s={0.55} phase={i} color="#5a3d1f" />)}</Svg></Layer>
    </Camera>
  );
};

/* ================= SCENE 06 — komposisi penutup ================= */
export const BgClosing: React.FC<BgProps> = ({ len }) => {
  const { p } = useP(len);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 40%, ${C.emerald} 0%, ${C.emeraldDeep} 45%, ${C.midnight} 100%)` }}>
      <AbsoluteFill style={{ opacity: 0.12, transform: `scale(${1.05 + p * 0.05})` }}>
        {range(7).map((r) => (
          <div key={r} style={{ position: 'absolute', top: r * 290 - 40, left: -60 }}>
            <UkiranPanel width={1200} height={260} tone="gold" />
          </div>
        ))}
      </AbsoluteFill>
      <FloatingFlowers count={12} seed="cl" fall opacity={0.85} />
      <GoldParticles count={40} seed="cl" />
    </AbsoluteFill>
  );
};

export const SCENES: Record<number, React.FC<BgProps>[]> = {
  1: [P1S2, P1S3, P1S4, P1S5],
  2: [P2S2, P2S3, P2S4, P2S5],
  3: [P3S2, P3S3, P3S4, P3S5],
};
