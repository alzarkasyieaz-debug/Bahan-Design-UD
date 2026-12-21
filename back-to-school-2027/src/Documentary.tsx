import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import tl from '../data/timeline.json';
import { loadFonts, useLayout } from './theme';
import { ShotLayer, Shot } from './components/BRollSequence';
import { OpeningHook } from './components/OpeningHook';
import { CinematicTitle } from './components/CinematicTitle';
import { SpeechSequence } from './components/SpeechSequence';
import { AnimatedCounter } from './components/AnimatedCounter';
import { SubtitleSystem } from './components/SubtitleSystem';
import { EmotionalMontage } from './components/EmotionalMontage';
import { ClosingSequence, EndCard } from './components/ClosingSequence';
import { AudioMixer } from './components/AudioMixer';

loadFonts();
export const Documentary: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const cues: any = tl.cues;
  const { P } = useLayout();
  return (
    <AbsoluteFill style={{ backgroundColor: 'black' }}>
      {(tl.shots as unknown as Shot[]).map((s) => <ShotLayer key={s.id} s={s} fps={fps} />)}
      {/* soft cinematic vignette over everything (photos included) */}
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.32) 100%)' }} />
      <OpeningHook t={t} lines={cues.editorial_open} />
      <CinematicTitle t={t} {...cues.title} />
      <SpeechSequence t={t} cues={cues} />
      <AnimatedCounter t={t} {...cues.counter} />
      <EmotionalMontage t={t} lines={cues.editorial_climax} />
      <ClosingSequence t={t} {...cues.closing} />
      <SubtitleSystem t={t} subs={(P ? (tl as any).subtitles_v : tl.subtitles) as any} />
      <EndCard t={t} {...cues.endcard} fade={cues.fade_out} />
      <AudioMixer />
    </AbsoluteFill>
  );
};
