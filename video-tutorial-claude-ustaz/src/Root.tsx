import React from 'react';
import { AbsoluteFill, Audio, Composition, staticFile } from 'remotion';
import { loadFont } from '@remotion/fonts';
import { Avatar, Kapsyen, Latar, Navigasi, Pudar } from './Rangka';
import { FPS, JUMLAH } from './inti';
import { Pengenalan } from './babak/Pengenalan';
import { Tetapan } from './babak/Tetapan';
import { Arahan } from './babak/Arahan';
import { Skill } from './babak/Skill';
import { Sambungan } from './babak/Sambungan';
import { Penutup } from './babak/Penutup';

loadFont({ family: 'Bebas Neue', url: staticFile('fonts/BebasNeue.woff2') });
for (const w of ['400', '600', '700']) loadFont({ family: 'Inter', weight: w, url: staticFile(`fonts/inter-latin-${w}-normal.woff2`) });

const Tutorial: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: '#030812' }}>
    <Latar /><Avatar /><Navigasi />
    <Pengenalan /><Tetapan /><Arahan /><Skill /><Sambungan /><Penutup />
    <Kapsyen /><Pudar />
    <Audio src={staticFile('audio/campuran.wav')} />
  </AbsoluteFill>
);
export const Root: React.FC = () => <Composition id="Tutorial" component={Tutorial} durationInFrames={JUMLAH} fps={FPS} width={1920} height={1080} />;
