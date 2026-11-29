import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from 'remotion';
import data from './data/pantun.json';
import { C, F, SEC, clamp01, eo, goldTextStyle, ip } from './theme';
import { BgClosing, BgOpening, SCENES } from './scenes/Backgrounds';
import { AwanFrame, AwanLarat, Divider, SongketBand, UkiranPanel } from './components/Ornaments';
import { ColorGrade, FloatingFlowers, GoldParticles, Grain, LightSweep, Paper, Vignette } from './components/Effects';
import { InkBlot, KineticLine, Label, wordFrames } from './components/Text';

const TL = data.timeline;
const S = TL.scenes.map((s) => s * SEC); // sempadan babak (frame)
const X = 12; // separuh tempoh peralihan (frame)

/** Peralihan topeng (mask reveal) organik: babak baharu muncul dari bulatan yang berkembang */
const MaskReveal: React.FC<{ children: React.ReactNode; origin: [number, number]; dur?: number }> = ({ children, origin, dur = 2 * X }) => {
  const f = useCurrentFrame();
  const p = eo(clamp01(f / dur));
  if (p >= 1) return <AbsoluteFill>{children}</AbsoluteFill>;
  const r = p * 160;
  const mask = `radial-gradient(circle at ${origin[0]}% ${origin[1]}%, #000 ${r}%, transparent ${r + 22}%)`;
  return <AbsoluteFill style={{ WebkitMaskImage: mask, maskImage: mask, filter: `blur(${(1 - p) * 6}px)` }}>{children}</AbsoluteFill>;
};

const LINE_LABEL = ['PEMBAYANG · BARIS I', 'PEMBAYANG · BARIS II', 'MAKSUD · BARIS III', 'MAKSUD · BARIS IV'];
const ROMAN = ['I', 'II', 'III'];

/* ---------- Teks babak 01 ---------- */
const TitleText: React.FC<{ pid: number }> = ({ pid }) => {
  const f = useCurrentFrame();
  const t1 = ip(f, [22, 52], [0, 1], eo);
  const t2 = ip(f, [36, 70], [0, 1], eo);
  const sub = ip(f, [70, 100], [0, 1], eo);
  const out = ip(f, [S[1] - 14, S[1] + 6], [1, 0]);
  const reveal = (p: number) => {
    const m = `linear-gradient(90deg, #000 ${p * 120 - 20}%, transparent ${p * 120}%)`;
    return { WebkitMaskImage: m, maskImage: m } as React.CSSProperties;
  };
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', opacity: out, paddingBottom: 120 }}>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 60% 22% at 50% 46%, rgba(6,52,39,0.78), rgba(6,52,39,0) 100%)' }} />
      <div style={{ transform: `scale(${ip(f, [0, S[1]], [0.96, 1.04])})`, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6 }}>
        <div style={{ opacity: t1, marginBottom: 6 }}><AwanLarat progress={ip(f, [10, 70], [0, 1])} width={260} /></div>
        <div style={{ ...reveal(t1), fontFamily: F.caps, fontWeight: 700, fontSize: 62, letterSpacing: 26, ...goldTextStyle(f * 1.5),
          filter: 'drop-shadow(0 2px 0 #6b4c12) drop-shadow(0 3px 0 #3b2709) drop-shadow(0 0 18px rgba(243,222,154,0.6))', marginRight: -26 }}>BICARA</div>
        <div style={{ ...reveal(t2), fontFamily: F.caps, fontWeight: 700, fontSize: 92, letterSpacing: 6, ...goldTextStyle(f * 1.5 + 40), lineHeight: 1.05,
          filter: 'drop-shadow(0 2px 0 #6b4c12) drop-shadow(0 4px 0 #3b2709) drop-shadow(0 8px 10px rgba(0,0,0,0.6)) drop-shadow(0 0 24px rgba(243,222,154,0.55))' }}>
          PANTUN MELAYU
        </div>
        <div style={{ marginTop: 18 }}><Divider width={560} progress={sub} /></div>
        <div style={{ fontFamily: F.serif, fontStyle: 'italic', fontWeight: 600, fontSize: 56, color: C.ivory, opacity: sub, marginTop: 10,
          transform: `translateY(${(1 - sub) * 16}px)`, filter: `blur(${(1 - sub) * 6}px) drop-shadow(0 2px 8px rgba(0,0,0,0.8))` }}>
          Warisan Bahasa, Cerminan Jiwa
        </div>
        <div style={{ marginTop: 26 }}><Label text={`RANGKAP ${ROMAN[pid - 1]}`} progress={ip(f, [95, 120], [0, 1])} size={24} /></div>
      </div>
      <LightSweep progress={ip(f, [60, 120], [0, 1])} opacity={0.35} />
    </AbsoluteFill>
  );
};

/* ---------- Teks baris pantun (babak 02–05) ---------- */
const LineScene: React.FC<{ idx: number; pid: number }> = ({ idx, pid }) => {
  const f = useCurrentFrame(); // frame tempatan babak
  const p = data.pantun[pid - 1];
  const start = S[idx + 1];
  const len = S[idx + 2] - start;
  const timing = wordFrames(p.lines[idx], TL.textStart.lines[idx] - TL.scenes[idx + 1], idx === 3 ? 0.42 : 0.36);
  const exitAt = len - 14;
  const lab = ip(f, [6, 24], [0, 1], eo) * ip(f, [exitAt, exitAt + 12], [1, 0]);

  if (idx <= 1) {
    // Manuskrip klasik: dakwat merebak (baris 1) / topeng gulungan (baris 2)
    const cardIn = ip(f, [0, 16], [0, 1], eo);
    const unroll = idx === 1 ? ip(f, [2, 26], [0, 1], eo) : 1;
    const cardOut = ip(f, [exitAt, len], [1, 0]);
    return (
      <AbsoluteFill>
        <div style={{ position: 'absolute', left: 90, top: 1035, width: 900, height: 560, opacity: cardIn * cardOut,
          transform: `rotate(${idx ? 0.8 : -0.8}deg) scale(${0.96 + 0.04 * cardIn}) translateY(${ip(f, [0, len], [10, -10])}px)`,
          clipPath: `inset(${(1 - unroll) * 50}% 0 ${(1 - unroll) * 50}% 0)`, filter: 'drop-shadow(0 30px 40px rgba(0,0,0,0.55))' }}>
          <Paper />
          <div style={{ position: 'absolute', left: 60, top: 26 }}><AwanLarat progress={ip(f, [6, 40], [0, 1])} width={130} glow={false} color={C.goldDeep} /></div>
          <div style={{ position: 'absolute', right: 60, top: 26 }}><AwanLarat progress={ip(f, [6, 40], [0, 1])} width={130} glow={false} color={C.goldDeep} mirror /></div>
          {idx === 0 && (
            <div style={{ position: 'absolute', left: 170, top: 90 }}>
              <InkBlot progress={ip(f, [8, 34], [0, 1])} size={560} seed={11 + pid} color="#5e3a22" opacity={ip(f, [6, 16, 30, 50], [0, 0.4, 0.3, 0.05])} />
            </div>
          )}
          <div style={{ position: 'absolute', top: 120, left: 0, right: 0 }}><Label text={LINE_LABEL[idx]} progress={lab} color={C.goldDeep} size={22} /></div>
          <div style={{ position: 'absolute', top: 180, left: 0, right: 0, bottom: 60, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <KineticLine line={p.lines[idx]} timing={timing} emphasis={p.emphasis[idx]} mode={idx === 0 ? 'ink' : 'mask'} fontSize={84} width={760} exitAt={exitAt} />
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  if (idx === 2) {
    // Tipografi 3D dengan sentuhan cahaya keemasan
    return (
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(5,10,8,0) 30%, rgba(5,10,8,0.6) 45%, rgba(5,10,8,0.6) 62%, rgba(5,10,8,0) 78%)', opacity: lab }} />
        <div style={{ transform: `translateY(${ip(f, [0, len], [30, -20])}px) rotateX(${ip(f, [0, len], [8, -4])}deg)`, perspective: 1200, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26 }}>
          <Label text={LINE_LABEL[idx]} progress={lab} />
          <KineticLine line={p.lines[idx]} timing={timing} emphasis={p.emphasis[idx]} mode="3d" fontSize={96} width={900} exitAt={exitAt} />
          <Divider width={420} progress={lab} />
        </div>
      </AbsoluteFill>
    );
  }
  // idx 3 — kemuncak: Dramatic Text Reveal + Golden Light Sweep + Slow Zoom
  const last = timing[timing.length - 1];
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 85% 22% at 50% 50%, rgba(20,12,4,0.85), rgba(20,12,4,0) 100%)', opacity: lab }} />
      <div style={{ transform: `scale(${ip(f, [0, len], [0.94, 1.08])})`, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30 }}>
        <Label text={LINE_LABEL[idx]} progress={lab} color={C.goldLight} />
        <KineticLine line={p.lines[idx]} timing={timing} emphasis={p.emphasis[idx]} mode="dramatic" fontSize={104} width={940} exitAt={exitAt} />
        <div style={{ opacity: lab }}><AwanLarat progress={ip(f, [last.end - 10, last.end + 30], [0, 1])} width={300} /></div>
      </div>
      <LightSweep progress={ip(f, [last.end - 6, last.end + 34], [0, 1])} opacity={0.8} />
      <GoldParticles count={30} seed={`burst${pid}`} opacity={ip(f, [last.end - 10, last.end + 10, len], [0, 1, 0.4])} rise={2} size={1.2} />
    </AbsoluteFill>
  );
};

/* ---------- Babak 06: komposisi penuh + penutup ---------- */
const ClosingText: React.FC<{ pid: number }> = ({ pid }) => {
  const f = useCurrentFrame();
  const p = data.pantun[pid - 1];
  const len = S[6] - S[5];
  const panel = ip(f, [0, 22], [0, 1], eo);
  const closeF = Math.round((TL.textStart.closing - TL.scenes[5]) * SEC);
  const close = ip(f, [closeF - 8, closeF + 22], [0, 1], eo);
  const fade = ip(f, [len - 40, len], [1, 0]);
  const emph = (i: number) => new Set(p.emphasis[i].map((w) => w.toLowerCase()));
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <div style={{ position: 'absolute', left: 80, top: 380, width: 920, height: 1100, transform: `scale(${0.95 + 0.05 * panel}) translateY(${ip(f, [0, len], [0, -14])}px)`, opacity: panel,
        background: 'linear-gradient(180deg, rgba(6,52,39,0.94), rgba(10,11,16,0.94))', borderRadius: 18, border: `2px solid ${C.gold}`,
        boxShadow: '0 40px 90px rgba(0,0,0,0.65), inset 0 0 60px rgba(201,162,39,0.18)', overflow: 'hidden' }}>
        <SongketBand width={920} height={58} id={`t${pid}`} reveal={panel} />
        <div style={{ display: 'flex', justifyContent: 'center', marginTop: 26, opacity: panel }}><UkiranPanel width={560} height={110} progress={ip(f, [4, 40], [0, 1])} /></div>
        <div style={{ marginTop: 20 }}><Label text="BICARA PANTUN MELAYU" progress={panel} size={24} /></div>
        <div style={{ marginTop: 34, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6 }}>
          {p.lines.map((line, i) => {
            const lp = ip(f, [10 + i * 12, 30 + i * 12], [0, 1], eo);
            const E = emph(i);
            return (
              <React.Fragment key={i}>
                {i === 2 && <div style={{ margin: '14px 0' }}><Divider width={380} progress={ip(f, [34, 56], [0, 1])} /></div>}
                <div style={{ fontFamily: F.serif, fontWeight: 600, fontSize: 66, lineHeight: 1.28, color: C.ivory, textAlign: 'center', opacity: lp,
                  transform: `translateY(${(1 - lp) * 18}px)`, filter: `blur(${(1 - lp) * 6}px)` }}>
                  {line.split(' ').map((w, k) => {
                    const isE = E.has(w.toLowerCase().replace(/[^a-z]/g, ''));
                    return (
                      <span key={k} style={isE ? { ...goldTextStyle(f * 1.2 + k * 20), fontStyle: 'italic', fontWeight: 700 } : undefined}>{w}{k < line.split(' ').length - 1 ? ' ' : ''}</span>
                    );
                  })}
                </div>
              </React.Fragment>
            );
          })}
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 790, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div style={{ fontFamily: F.script, fontSize: 88, whiteSpace: 'nowrap', ...goldTextStyle(f * 1.6), opacity: close, transform: `scale(${0.9 + 0.1 * close})`,
            filter: `blur(${(1 - close) * 8}px) drop-shadow(0 2px 0 #5a3d0f) drop-shadow(0 0 20px rgba(243,222,154,0.6))`, padding: '0 30px' }}>
            Indah Bahasa, Tinggi Budi.
          </div>
          <div style={{ marginTop: 8 }}><Divider width={300} progress={close} /></div>
        </div>
        <div style={{ position: 'absolute', bottom: 0, left: 0 }}><SongketBand width={920} height={58} id={`b${pid}`} reveal={panel} /></div>
        <LightSweep progress={ip(f, [closeF, closeF + 40], [0, 1])} opacity={0.5} />
      </div>
      <AwanFrame progress={ip(f, [0, 50], [0, 1])} inset={44} opacity={0.9} />
    </AbsoluteFill>
  );
};

export const PantunVideo: React.FC<{ pid: number }> = ({ pid }) => {
  const f = useCurrentFrame();
  const scenes = SCENES[pid];
  const origins: [number, number][] = [[50, 30], [80, 40], [50, 55], [50, 20], [50, 50]];
  const globalFade = ip(f, [0, 12], [0, 1]) * ip(f, [S[6] - 30, S[6] - 2], [1, 0]);
  return (
    <AbsoluteFill style={{ background: C.midnight }}>
      <AbsoluteFill style={{ opacity: globalFade }}>
        {/* ---- LATAR ---- */}
        <Sequence from={0} durationInFrames={S[1] + X}><BgOpening len={S[1] + X} /></Sequence>
        {scenes.map((Bg, i) => (
          <Sequence key={i} from={S[i + 1] - X} durationInFrames={S[i + 2] - S[i + 1] + 2 * X}>
            <MaskReveal origin={origins[i]}><Bg len={S[i + 2] - S[i + 1] + 2 * X} /></MaskReveal>
          </Sequence>
        ))}
        <Sequence from={S[5] - X} durationInFrames={S[6] - S[5] + X}>
          <MaskReveal origin={origins[4]}><BgClosing len={S[6] - S[5] + X} /></MaskReveal>
        </Sequence>

        {/* ---- KESAN GLOBAL ---- */}
        <ColorGrade warm={0.6} />
        <Sequence from={0} durationInFrames={S[2]}><FloatingFlowers count={9} seed="g1" opacity={0.85} /></Sequence>
        <GoldParticles count={28} seed="glob" opacity={0.7} />

        {/* ---- TEKS ---- */}
        <Sequence from={0} durationInFrames={S[1] + 10}>
          <AwanFrame progress={ip(f, [0, 110], [0, 1])} opacity={ip(f, [S[1] - 10, S[1] + 8], [1, 0])} />
          <TitleText pid={pid} />
        </Sequence>
        {[0, 1, 2, 3].map((i) => (
          <Sequence key={i} from={S[i + 1]} durationInFrames={S[i + 2] - S[i + 1]}><LineScene idx={i} pid={pid} /></Sequence>
        ))}
        <Sequence from={S[5]} durationInFrames={S[6] - S[5]}><ClosingText pid={pid} /></Sequence>

        <Vignette strength={0.7} />
        <Grain opacity={0.07} />
      </AbsoluteFill>
      <Audio src={staticFile(`audio/mix-${pid}.wav`)} />
    </AbsoluteFill>
  );
};
