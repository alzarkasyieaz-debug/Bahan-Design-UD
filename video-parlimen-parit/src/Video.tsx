import React from 'react';
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { ClosingSequence } from './components/ClosingSequence';
import { IntroSequence } from './components/IntroSequence';
import { Subtitle } from './components/Subtitle';
import { clamp } from './components/core';
import narration from './data/narration.json';
import voTiming from './data/vo-timing.json';
import { Scene02 } from './scenes/Scene02';
import { Scene03 } from './scenes/Scene03';
import { Scene04 } from './scenes/Scene04';
import { Scene05 } from './scenes/Scene05';
import { Scene06 } from './scenes/Scene06';
import { Scene07 } from './scenes/Scene07';
import { Scene08 } from './scenes/Scene08';
import { Scene09 } from './scenes/Scene09';
import { Scene10 } from './scenes/Scene10';
import { Scene11 } from './scenes/Scene11';
import { Scene12 } from './scenes/Scene12';
import { Scene13 } from './scenes/Scene13';
import { FPS } from './theme';

type SceneDef = { id: number; start: number; end: number; voDelay: number; title: string };
const SCENES = narration.scenes as SceneDef[];
const VO = voTiming as Record<string, { file: string; duration: number }>;
export const TOTAL_FRAMES = Math.round(narration.durationSec * FPS); // 5250

const COMPONENTS: Record<number, React.FC<{ dur: number }>> = {
  1: () => <IntroSequence />,
  2: Scene02, 3: Scene03, 4: Scene04, 5: Scene05, 6: Scene06, 7: Scene07, 8: Scene08,
  9: Scene09, 10: Scene10, 11: Scene11, 12: Scene12, 13: Scene13,
  14: ({ dur }) => <ClosingSequence dur={dur} />,
};

const XF = 15; // peralihan 0.5 s (silang-pudar + tolakan kamera + nyahkabur)
const f = (sec: number) => Math.round(sec * FPS);

// Tetingkap VO (frame mutlak) untuk ducking muzik
const VO_WINDOWS = SCENES.filter((s) => VO[String(s.id)]).map((s) => {
  const a = f(s.start + s.voDelay);
  return [a, a + f(VO[String(s.id)].duration)] as const;
});

const musicVolume = (frame: number) => {
  let duck = 0;
  for (const [a, b] of VO_WINDOWS) duck = Math.max(duck, interpolate(frame, [a - 12, a, b, b + 18], [0, 1, 1, 0], clamp));
  const intro = interpolate(frame, [0, 20], [0, 1], clamp);
  return intro * (0.62 - duck * 0.42);
};

/** Peralihan masuk: pudar + skala + nyahkabur dalam XF frame pertama. */
const TransitionIn: React.FC<{ enabled: boolean; children: React.ReactNode }> = ({ enabled, children }) => {
  const frame = useCurrentFrame();
  if (!enabled) return <>{children}</>;
  const p = interpolate(frame, [0, XF], [0, 1], clamp);
  return <AbsoluteFill style={{ opacity: p, transform: `scale(${1.06 - 0.06 * p})`, filter: p < 1 ? `blur(${(1 - p) * 12}px)` : undefined }}>{children}</AbsoluteFill>;
};

// Pembilang nombor: [frame mutlak, tempoh frame]
const TICKS: [number, number][] = [[f(10) + 40, 30], [f(10) + 52, 30], [f(25) + 40, 70], [f(25) + 110, 50], [f(43) + 160, 50], [f(92) + 20, 40], [f(112) + 30, 80], [f(138) + 310, 70]];
// Bunyi antara muka digital (kemunculan kad / dashboard)
const UI: number[] = [f(10) + 20, f(10) + 110, f(25) + 25, f(25) + 290, f(43) + 60, f(56) + 25, f(68) + 30, f(80) + 20, f(92) + 90, f(102) + 20, f(112) + 20, f(128) + 10, f(138) + 300, f(158) + 14, f(158) + 80];
// Bunyi persekitaran luar bandar: [mula, tamat] dalam saat
const AMBIENT: [number, number][] = [[0, 4.2], [25, 43], [80, 92], [168, 175]];

export const ParitRekodKhidmat: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: '#05140F' }}>
      {SCENES.map((s, i) => {
        const C = COMPONENTS[s.id];
        const from = f(s.start);
        const dur = f(s.end - s.start);
        const last = i === SCENES.length - 1;
        return (
          <Sequence key={s.id} from={from} durationInFrames={dur + (last ? 0 : XF)} name={`${String(s.id).padStart(2, '0')} · ${s.title}`}>
            <TransitionIn enabled={i > 0}>
              <C dur={dur} />
            </TransitionIn>
          </Sequence>
        );
      })}

      <Subtitle />

      {/* ---------------- AUDIO ---------------- */}
      <Audio src={staticFile('audio/music.wav')} volume={musicVolume} />
      {SCENES.map((s) => {
        const v = VO[String(s.id)];
        if (!v) return null;
        return (
          <Sequence key={`vo${s.id}`} from={f(s.start + s.voDelay)} name={`VO ${s.id}`}>
            <Audio src={staticFile(v.file)} volume={1} />
          </Sequence>
        );
      })}
      {SCENES.slice(1).map((s) => (
        <Sequence key={`wh${s.id}`} from={Math.max(0, f(s.start) - 14)} durationInFrames={40} name="whoosh">
          <Audio src={staticFile('audio/sfx/whoosh.wav')} volume={0.32} />
        </Sequence>
      ))}
      <Sequence from={222} durationInFrames={75} name="impact tajuk">
        <Audio src={staticFile('audio/sfx/impact.wav')} volume={0.55} />
      </Sequence>
      <Sequence from={f(168) + 12} durationInFrames={75} name="impact penutup">
        <Audio src={staticFile('audio/sfx/impact.wav')} volume={0.45} />
      </Sequence>
      {TICKS.map(([a, d], i) => (
        <Sequence key={`tk${i}`} from={a} durationInFrames={d} name="tick pembilang">
          <Audio src={staticFile('audio/sfx/tick.wav')} loop volume={0.1} />
        </Sequence>
      ))}
      {UI.map((a, i) => (
        <Sequence key={`ui${i}`} from={a} durationInFrames={10} name="ui">
          <Audio src={staticFile('audio/sfx/ui.wav')} volume={0.18} />
        </Sequence>
      ))}
      {AMBIENT.map(([a, b], i) => {
        const d = f(b - a);
        return (
          <Sequence key={`amb${i}`} from={f(a)} durationInFrames={d} name="ambien luar bandar">
            <Audio src={staticFile('audio/sfx/ambient-rural.wav')} loop volume={(fr) => interpolate(fr, [0, 20, d - 25, d], [0, 0.35, 0.35, 0], clamp)} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
