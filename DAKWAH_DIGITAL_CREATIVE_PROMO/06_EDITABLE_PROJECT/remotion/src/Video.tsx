import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import TL from './data/timeline.json';
import VOT from './data/vo-timing.json';
import { C, Grain, tw, useT } from './components/core';
import { Subtitles } from './components/Subtitles';
import { S1Hook } from './scenes/S1Hook';
import { S2Problem } from './scenes/S2Problem';
import { S3Brand } from './scenes/S3Brand';
import { S4SOP } from './scenes/S4SOP';
import { S5Showcase } from './scenes/S5Showcase';
import { S6Value } from './scenes/S6Value';
import { S7Pricing } from './scenes/S7Pricing';
import { S8Closing } from './scenes/S8Closing';
import { Cover } from './Cover';

const SCENES = [S1Hook, S2Problem, S3Brand, S4SOP, S5Showcase, S6Value, S7Pricing, S8Closing];
const XFADE = 0.3; // peralihan silang (saat)

/** Kenyaringan muzik: rendah di bawah VO, naik dalam showcase (tiada suara), fade akhir */
const musicVolume = (t: number, withVO: boolean) => {
  let v = 0.9;
  if (withVO) {
    for (const cue of TL.vo) {
      const d = (VOT as Record<string, { speech_end: number }>)[cue.id].speech_end;
      const a = cue.at;
      const b = a + d + 0.15;
      if (t > a - 0.4 && t < b + 0.6) {
        const k = Math.min(tw(t, [a - 0.4, a], [0, 1]), tw(t, [b, b + 0.6], [1, 0]));
        v = Math.min(v, 0.9 - 0.62 * k);
      }
    }
  }
  return v * tw(t, [118.2, 120], [1, 0]);
};

const SceneWrap: React.FC<{ idx: number }> = ({ idx }) => {
  const t = useT();
  const s = TL.scenes[idx];
  const o = idx === 0 ? 1 : tw(t, [0, XFADE], [0, 1]);
  const Comp = SCENES[idx];
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <Comp />
    </AbsoluteFill>
  );
};

const CoverIntro: React.FC = () => {
  const t = useT();
  return (
    <AbsoluteFill style={{ opacity: tw(t, [0.8, 1.15], [1, 0]), transform: `scale(${1 + 0.04 * tw(t, [0.8, 1.15], [0, 1])})` }}>
      <Cover />
    </AbsoluteFill>
  );
};

export const DakwahPromo: React.FC<{ withVO: boolean }> = ({ withVO }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: C.emerald900 }}>
      {TL.scenes.map((s, i) => {
        const from = Math.round(s.start * fps);
        const end = i === TL.scenes.length - 1 ? s.end : s.end + XFADE;
        return (
          <Sequence key={s.id} from={from} durationInFrames={Math.round(end * fps) - from} name={`S${s.id} ${s.name}`}>
            <SceneWrap idx={i} />
          </Sequence>
        );
      })}
      {withVO && <Subtitles />}
      <Grain opacity={0.05} />
      {/* Cover video sebagai bingkai pembukaan (arahan pemilik): pegun 0.8 s, pudar ke hook 0.8–1.15 s */}
      <Sequence from={0} durationInFrames={Math.round(1.15 * fps)} name="Cover">
        <CoverIntro />
      </Sequence>

      {/* AUDIO */}
      <Audio src={staticFile('audio/music.wav')} volume={(f) => musicVolume(f / fps, withVO)} />
      <Audio src={staticFile('audio/sfx.wav')} volume={withVO ? 0.8 : 0.9} />
      {withVO &&
        TL.vo.map((cue) => (
          <Sequence key={cue.id} from={Math.round(cue.at * fps)} name={`VO ${cue.id}`}>
            <Audio src={staticFile(`audio/vo/${cue.id}.wav`)} volume={1} />
          </Sequence>
        ))}
    </AbsoluteFill>
  );
};
