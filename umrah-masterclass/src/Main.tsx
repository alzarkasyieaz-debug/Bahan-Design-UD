import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, getInputProps, useCurrentFrame, interpolate, OffthreadVideo, Img } from 'remotion';
import { C, F, FPS } from './theme';
import { Hud } from './components/UI';
import { inP, reveal } from './components/anim';
import { SpaceBackground, LightSweep } from './components/Background';
import { ProgressHud, LowerThird, Subtitles, SubCue } from './components/Overlays';
import { Opening, Closing } from './scenes/Bookends';
import { Board } from './scenes/Board';
import { ItemDetail } from './scenes/ItemDetail';
import { NiatArabic, Compare, DalilScene } from './scenes/Special';
import { MiqatInfo } from './scenes/MiqatInfo';
import { EP, ITEMS, PHOTOS } from './data/episode';
import { Thumbnail } from './scenes/Thumbnail';
import { PIECES, COVER_FRAMES, OPEN_FRAMES, SPEECH_END, srcToOut, outToSrc } from './data/edl';
import { SEGS, Seg, Layout, REVEAL, LOWER_THIRD, MARKERS, markerAt, SFX, NIAT_WORDS, NIAT_WORDS2 } from './data/timeline';
import subsJson from './data/subtitles.json';

export const CLOSE_FRAMES = 20 * FPS;
export const TOTAL_FRAMES = SPEECH_END + CLOSE_FRAMES;
const SUBS = subsJson as SubCue[];
const T = 12; // bingkai peralihan susun atur
// proksi penceramah: 1080×1920 untuk render akhir, 540×960 untuk preview (--props='{"proxy":"540"}')
const PORT = (getInputProps() as { proxy?: string }).proxy === '540' ? 'video/speaker_port_540.mp4' : 'video/speaker_port.mp4';

// ---------- geometri susun atur ----------
type Rect = { x: number; y: number; w: number; h: number; r: number; o: number };
const RECT: Record<Layout, Rect> = {
  A: { x: 712, y: 96, w: 496, h: 882, r: 248, o: 1 },        // potret sederhana di tengah (bingkai kubah) + latar kabur — tidak terlalu dekat
  B: { x: 90, y: 110, w: 444, h: 790, r: 222, o: 1 },        // penceramah ~30–35% kiri, nisbah 9:16 (tiada potongan wajah)
  D: { x: 1604, y: 428, w: 240, h: 427, r: 120, o: 1 },      // PiP sudut kanan
  C: { x: 1604, y: 428, w: 240, h: 427, r: 120, o: 0 },      // tersembunyi (voice-over)
  F: { x: 1604, y: 428, w: 240, h: 427, r: 120, o: 0 },
  E: { x: 1604, y: 428, w: 240, h: 427, r: 120, o: 0 },
};
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const ease = (t: number) => 1 - Math.pow(1 - t, 3);
const outSegs = SEGS.map((s) => ({ ...s, o0: srcToOut(s.s), o1: srcToOut(s.e) }));
const segAt = (f: number) => outSegs.find((s) => f >= s.o0 && f < s.o1) ?? outSegs[outSegs.length - 1];
const prevOf = (s: (typeof outSegs)[number]) => outSegs[outSegs.indexOf(s) - 1];

const rectAt = (f: number): { r: Rect; land: number } => {
  const s = segAt(f); const pv = prevOf(s);
  const k = pv ? ease(Math.min(1, (f - s.o0) / T)) : 1;
  const a = RECT[pv ? pv.layout : s.layout], b = RECT[s.layout];
  const r = { x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), w: lerp(a.w, b.w, k), h: lerp(a.h, b.h, k), r: lerp(a.r, b.r, k), o: lerp(a.o, b.o, k) };
  const la = pv && pv.layout === 'A' ? 1 : 0, lb = s.layout === 'A' ? 1 : 0;
  return { r, land: lerp(la, lb, k) };
};

// ---------- lapisan penceramah (mengikut EDL, jadi jump cut tepat) ----------
const SpeakerPiece: React.FC<{ out: number; srcFrame: number; idx: number }> = ({ out, srcFrame, idx }) => {
  const lf = useCurrentFrame(); const f = out + lf;
  const { r, land } = rectAt(f);
  if (r.o < 0.01) return null;
  // punch-in berselang pada setiap jump cut supaya potongan kelihatan disengajakan
  const punch = idx % 2 ? 1.04 : 1.0;
  const drift = 1 + 0.015 * Math.sin(lf / 240); // gerakan kamera halus, TIDAK terkumpul
  const vstyle: React.CSSProperties = { position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 40%',
    transform: `scale(${punch * drift})`, transformOrigin: '50% 35%', filter: 'contrast(1.06) saturate(1.06) brightness(1.03) sepia(.06)' };
  const src = staticFile(PORT);
  return (
    <>
      {land > 0.01 && (
        // LAYOUT A: latar kabur daripada rakaman yang sama (diperkecil → murah untuk dirender)
        <div style={{ position: 'absolute', inset: 0, opacity: land, overflow: 'hidden', zIndex: 4 }}>
          <OffthreadVideo muted src={staticFile('video/speaker_blur.mp4')} startFrom={srcFrame} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 45%,rgba(4,8,24,.0) 25%,rgba(4,8,24,.75) 80%)' }} />
          {[].map((x, i) => <div key={i} style={{ position: 'absolute', left: x, top: 140, bottom: 140, width: 2, background: `linear-gradient(transparent,${C.gold},transparent)`, opacity: 0.7, boxShadow: `0 0 12px ${C.gold}` }} />)}
        </div>
      )}
      <div style={{ position: 'absolute', left: r.x, top: r.y, width: r.w, height: r.h, opacity: r.o, overflow: 'hidden', zIndex: 5,
        borderRadius: `${r.r}px ${r.r}px 26px 26px`,
        border: `2px solid rgba(242,196,109,.75)`,
        boxShadow: `0 0 0 8px rgba(242,196,109,.08),0 0 60px rgba(242,196,109,.25),0 30px 80px rgba(0,0,0,.6)`, background: '#000' }}>
        <OffthreadVideo muted src={src} startFrom={srcFrame} style={vstyle} />
        <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', background: 'linear-gradient(to top,rgba(4,8,24,.5),transparent 28%)' }} />
      </div>
    </>
  );
};

// ---------- kandungan slaid bagi satu segmen ----------
const SegContent: React.FC<{ seg: Seg; o0: number; o1: number }> = ({ seg, o0, o1 }) => {
  const f = useCurrentFrame(); const dur = o1 - o0;
  const fade = interpolate(f, [0, 10, dur - 8, dur], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  if (seg.layout === 'A') {
    // LAYOUT A: kad kata kunci kinetik di ruang sisi (penceramah di tengah)
    const kw = (seg as Seg & { keywords?: string[] }).keywords ?? [];
    if (!kw.length) return null;
    return (
      <div style={{ position: 'absolute', left: 1310, top: 300, width: 540, display: 'flex', flexDirection: 'column', gap: 16, opacity: fade, zIndex: 6 }}>
        <Hud size={16}>Kata kunci</Hud>
        {kw.map((k, i) => { const p = inP(f, 18 + i * 14, 16); return (
          <div key={k} style={{ ...reveal(p), font: `800 44px/1.1 ${F.disp}`, color: i ? '#fff' : C.gold, textShadow: '0 4px 20px rgba(0,0,0,.6)', borderLeft: `4px solid ${i ? C.emer : C.gold}`, paddingLeft: 18 }}>{k}</div>); })}
        {seg.note && <div style={{ ...reveal(inP(f, 40, 16)), font: `500 21px/1.4 ${F.sans}`, color: C.mut, marginTop: 8 }}>{seg.note}</div>}
      </div>
    );
  }
  const area: React.CSSProperties = seg.layout === 'B' ? { left: 600, top: 120, width: 1240 } : seg.layout === 'D' ? { left: 90, top: 118, width: 1460 } : { left: 110, top: 118, width: 1700 };
  const width = area.width as number;
  const rel = (t: number) => srcToOut(t) - o0;
  const sc = seg.scene;
  let body: React.ReactNode = null;
  if (sc.kind === 'board') body = <Board items={ITEMS} width={width} active={sc.active ?? -1} filter={sc.filter ?? null} shownAt={REVEAL.map((t) => rel(t))} legendAt={sc.legend !== undefined ? rel(sc.legend) : undefined} title={sc.title} hud={sc.hud} />;
  if (sc.kind === 'item') body = <ItemDetail idx={sc.idx} item={ITEMS[sc.idx]} dur={dur} width={width} photo={seg.layout === 'C' || seg.layout === 'D' ? PHOTOS[sc.idx] : undefined} compact={seg.layout === 'B'} simSpeed={sc.speed} />;
  if (sc.kind === 'miqat') body = <MiqatInfo width={width} pinsAt={sc.pins.map((t) => rel(t))} makaniAt={rel(sc.makaniAt)} zamaniAt={rel(sc.zamaniAt)} />;
  if (sc.kind === 'compare') body = <Compare width={width} rukunAt={rel(sc.rukunAt)} wajibAt={rel(sc.wajibAt)} />;
  if (sc.kind === 'niat') return <AbsoluteFill style={{ opacity: fade }}><NiatArabic wordTimes={NIAT_WORDS.map((t) => rel(t))} wordTimes2={NIAT_WORDS2.map((t) => rel(t))} /></AbsoluteFill>;
  if (sc.kind === 'dalil') return <AbsoluteFill style={{ opacity: fade }}><DalilScene recite={[rel(sc.recite[0]), rel(sc.recite[1])]} words={sc.words.map((t) => rel(t))} /></AbsoluteFill>;
  if (sc.kind === 'broll') return (
    <AbsoluteFill style={{ opacity: fade }}>
      <Img src={staticFile(`img/${sc.img}`)} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.05 + f / 2500})`, filter: 'brightness(.8)' }} />
      <AbsoluteFill style={{ background: 'linear-gradient(to top,rgba(4,8,24,.85),transparent 45%)' }} />
      <div style={{ position: 'absolute', left: 110, bottom: 220, font: `800 64px/1.1 ${F.disp}`, color: '#fff' }}>{sc.caption}</div>
    </AbsoluteFill>
  );
  return <div style={{ position: 'absolute', ...area, opacity: fade }}>{body}</div>;
};

// ---------- komposisi utama ----------
export const Main: React.FC = () => {
  const f = useCurrentFrame();
  const inSpeech = f >= OPEN_FRAMES && f < SPEECH_END;
  const seg = segAt(f);
  const src = outToSrc(f);
  const bgOn = inSpeech && seg.layout !== 'A';
  const prog = Math.min(1, Math.max(0, (f - OPEN_FRAMES) / (SPEECH_END - OPEN_FRAMES)));
  const mk = markerAt(src < 0 ? 0 : src);
  return (
    <AbsoluteFill style={{ background: C.bg0, fontFamily: F.sans }}>
      {/* latar & kandungan slaid */}
      <Sequence from={OPEN_FRAMES - 20} durationInFrames={SPEECH_END - OPEN_FRAMES + 40}><SpaceBackground /></Sequence>
      {outSegs.map((s, i) => (
        <Sequence key={i} from={s.o0} durationInFrames={Math.max(1, s.o1 - s.o0)}><SegContent seg={s} o0={s.o0} o1={s.o1} /></Sequence>
      ))}
      {/* penceramah */}
      {PIECES.map((p, i) => (
        <Sequence key={`sp${i}`} from={p.out} durationInFrames={p.frames}><SpeakerPiece out={p.out} srcFrame={p.srcFrame} idx={i} /></Sequence>
      ))}
      {outSegs.filter((s) => s.layout !== 'A').map((s, i) => <LightSweep key={`ls${i}`} at={s.o0} dur={36} />)}
      {/* sistem kemajuan */}
      {inSpeech && (
        <ProgressHud module={`MODUL ${EP.moduleNo} · ${EP.moduleName.toUpperCase()}`} topic={EP.episodeTitle} slideNo={EP.slideNo} slideTotal={EP.slideTotal}
          markers={MARKERS} active={mk} progress={prog} opacity={seg.layout === 'A' ? 0.75 : 1} />
      )}
      <LowerThird at={srcToOut(LOWER_THIRD[0])} dur={srcToOut(LOWER_THIRD[1]) - srcToOut(LOWER_THIRD[0])} name={EP.speaker.name} role={EP.speaker.role} org={EP.speaker.org} />
      {inSpeech && src >= 0 && seg.scene.kind !== 'niat' && seg.scene.kind !== 'dalil' && <Subtitles cues={SUBS} t={src} />}
      {/* pembukaan & penutup */}
      <Sequence from={COVER_FRAMES} durationInFrames={OPEN_FRAMES - COVER_FRAMES + 10}><Opening dur={OPEN_FRAMES - COVER_FRAMES + 10} /></Sequence>
      {/* COVER VIDEO — reka bentuk thumbnail, 3 s, pudar ke pembukaan */}
      <Sequence from={0} durationInFrames={COVER_FRAMES + 15}>
        <AbsoluteFill style={{ opacity: interpolate(f, [COVER_FRAMES - 5, COVER_FRAMES + 15], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }), transform: `scale(${1 + f / 3000})` }}><Thumbnail /></AbsoluteFill>
      </Sequence>
      <Sequence from={SPEECH_END} durationInFrames={CLOSE_FRAMES}><Closing dur={CLOSE_FRAMES} items={ITEMS} /></Sequence>
      {/* audio */}
      {PIECES.map((p, i) => (
        <Sequence key={`au${i}`} from={p.out} durationInFrames={p.frames}>
          <Audio src={staticFile('video/speaker_voice.wav')} startFrom={p.srcFrame} volume={(lf) => Math.min(1, lf / 2, (p.frames - lf) / 2)} />
        </Sequence>
      ))}
      <Audio src={staticFile('audio/ambien.wav')} loop volume={(fr) => {
        const open = fr < OPEN_FRAMES ? 0.55 : fr > SPEECH_END ? 0.5 : 0.07; // duck di bawah suara
        return open * Math.min(1, fr / 30) * Math.min(1, (TOTAL_FRAMES - fr) / 60);
      }} />
      <Sequence from={COVER_FRAMES + 40}><Audio src={staticFile('audio/impact.wav')} volume={0.5} /></Sequence>
      <Sequence from={COVER_FRAMES - 8}><Audio src={staticFile('audio/whoosh.wav')} volume={0.22} /></Sequence>
      {SFX.map((x, i) => <Sequence key={`sfx${i}`} from={srcToOut(x.t) - 4}><Audio src={staticFile(`audio/${x.k}.wav`)} volume={x.k === 'whoosh' ? 0.16 : 0.12} /></Sequence>)}
      <Sequence from={SPEECH_END}><Audio src={staticFile('audio/whoosh.wav')} volume={0.25} /></Sequence>
    </AbsoluteFill>
  );
};
