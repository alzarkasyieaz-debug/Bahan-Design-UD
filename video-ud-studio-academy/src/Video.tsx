import React from 'react';
import { AbsoluteFill, Audio, Easing, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { CUT1, CUT2, DURATION, ease, lerp } from './theme';
import { DarkBg, Scene1 } from './Scene1';
import { LightBg, Scene2 } from './Scene2';
import { Scene3 } from './Scene3';

/** Peralihan "whip" menegak: isi babak melonjak ke atas dengan kabur gerakan mengikut kelajuan sebenar. */
const Whip: React.FC<{ id: string; len: number; first?: boolean; last?: boolean; children: React.ReactNode }> = ({ id, len, first, last, children }) => {
  const f = useCurrentFrame();
  const { height: H } = useVideoConfig();
  const y = (t: number) =>
    (first ? 0 : interpolate(t, [0, 11], [H, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease })) +
    (last ? 0 : interpolate(t, [len - 7, len], [0, -H], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) }));
  const v = Math.abs(y(f + 0.5) - y(f - 0.5));
  const b = v < 5 ? 0 : Math.min(60, v * 0.2);
  return (
    <AbsoluteFill>
      <svg width="0" height="0" style={{ position: 'absolute' }}>
        <filter id={id} x="-5%" y="-25%" width="110%" height="150%"><feGaussianBlur stdDeviation={`0 ${b}`} /></filter>
      </svg>
      <AbsoluteFill style={{ transform: `translateY(${y(f)}px)`, filter: b ? `url(#${id})` : undefined }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Video: React.FC = () => {
  const f = useCurrentFrame();
  const light = f < 240 ? lerp(f, CUT1 - 2, CUT1 + 2, 0, 1) : lerp(f, CUT2 - 2, CUT2 + 2, 1, 0);
  return (
    <AbsoluteFill style={{ background: '#1c060d' }}>
      <DarkBg />
      {light > 0 ? <AbsoluteFill style={{ opacity: light }}><LightBg /></AbsoluteFill> : null}
      <Sequence durationInFrames={CUT1}><Whip id="w1" len={CUT1} first><Scene1 /></Whip></Sequence>
      <Sequence from={CUT1} durationInFrames={CUT2 - CUT1}><Whip id="w2" len={CUT2 - CUT1}><Scene2 /></Whip></Sequence>
      <Sequence from={CUT2} durationInFrames={DURATION - CUT2}><Whip id="w3" len={DURATION - CUT2} last><Scene3 /></Whip></Sequence>
      <Audio src={staticFile('audio/bunyi.wav')} />
    </AbsoluteFill>
  );
};
