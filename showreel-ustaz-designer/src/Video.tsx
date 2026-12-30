import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { SCENES, TOTAL_FRAMES } from './data/reel';
import { StarRing, Whip } from './components/core';
import { useLayout } from './components/layout';
import { C, inOut, inExpo, ramp, starClip } from './components/theme';
import { Scene1 } from './scenes/Scene1';
import { Scene2 } from './scenes/Scene2';
import { Scene3 } from './scenes/Scene3';
import { Scene4 } from './scenes/Scene4';
import { Scene5 } from './scenes/Scene5';
import { Scene6 } from './scenes/Scene6';
import { Scene7 } from './scenes/Scene7';
import { Scene8 } from './scenes/Scene8';
import { SceneUmrah } from './scenes/SceneUmrah';

const LIST = [Scene1, Scene2, Scene3, Scene4, Scene5, SceneUmrah, Scene6, Scene7, Scene8];
/** Peralihan masuk setiap babak: bintang khatam atau sapuan pantas, berpusat pada hentakan */
const ENTER = ['none', 'star', 'whip', 'star', 'whip', 'star', 'whip', 'whip', 'star'] as const;
const PRE = 7; // bingkai sebelum sempadan
const POST = 7; // bingkai selepas sempadan

/** f = 0 tepat pada sempadan babak; babak dirender PRE bingkai lebih awal dan POST lebih lama */
const Shell: React.FC<{ i: number }> = ({ i }) => {
  const f = useCurrentFrame() - (i ? PRE : 0);
  const { W, H, P } = useLayout();
  const span = P ? H : W; // potret: sapuan ke atas seperti skrol telefon
  const Scene = LIST[i];
  const dur = SCENES[i].dur;
  const enter = ENTER[i];
  const exit = ENTER[i + 1];
  const p = i ? ramp(f, -PRE, POST, inOut) : 1;
  const q = exit === 'whip' ? ramp(f, dur - PRE, dur + POST, inOut) : 0;
  const speed = (v: number) => Math.sin(Math.PI * v) * 46;
  let body = <Scene f={f} lead={i ? PRE : 0} />;
  if (enter === 'whip' && p < 1) body = <Whip id={`i${i}`} y={P} d={(1 - p) * span} blur={speed(p)}>{body}</Whip>;
  if (q > 0) body = <Whip id={`o${i}`} y={P} d={-q * span} blur={speed(q)}>{body}</Whip>;
  if (enter === 'star' && p < 1) {
    const r = Math.max(1, ramp(f, -PRE, POST + 1, inExpo) * 1500);
    const rot = f * 3;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{ clipPath: starClip(W / 2, H / 2, r, rot) }}>{body}</AbsoluteFill>
        <StarRing x={W / 2} y={H / 2} r={r + 6} rot={rot} w={12} color={C.goldL} />
        <StarRing x={W / 2} y={H / 2} r={r * 1.16 + 20} rot={-rot} w={4} />
      </AbsoluteFill>
    );
  }
  return <AbsoluteFill>{body}</AbsoluteFill>;
};

export const Showreel: React.FC = () => (
  <AbsoluteFill style={{ background: C.navy0 }}>
    {SCENES.map((s, i) => {
      const from = i ? s.from - PRE : 0;
      const end = Math.min(TOTAL_FRAMES, s.from + s.dur + (i < SCENES.length - 1 ? POST : 0));
      return <Sequence key={s.id} name={s.id} from={from} durationInFrames={end - from}><Shell i={i} /></Sequence>;
    })}
    <Audio src={staticFile('audio/music.mp3')} />
  </AbsoluteFill>
);
