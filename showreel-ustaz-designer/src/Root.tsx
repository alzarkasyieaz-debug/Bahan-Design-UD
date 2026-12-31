import React from 'react';
import { Composition, continueRender, delayRender, staticFile, cancelRender } from 'remotion';
import { loadFont } from '@remotion/fonts';
import { Showreel } from './Video';
import { Studio2027 } from './studio/Studio';
import { DUR } from './studio/data';
import { FPS, H, PH, PW, TOTAL_FRAMES, W } from './data/reel';

// Fon tempatan (SIL Open Font License). Render gagal jika fon tiada, supaya tidak bertukar ke fon sistem.
const handle = delayRender('Memuatkan fon');
Promise.all([
  loadFont({ family: 'Bebas Neue', url: staticFile('fonts/BebasNeue.woff2'), weight: '400' }),
  loadFont({ family: 'Inter', url: staticFile('fonts/inter-latin-400-normal.woff2'), weight: '400' }),
  loadFont({ family: 'Inter', url: staticFile('fonts/inter-latin-600-normal.woff2'), weight: '600' }),
  loadFont({ family: 'Inter', url: staticFile('fonts/inter-latin-700-normal.woff2'), weight: '700' }),
  loadFont({ family: 'Libre Caslon Text', url: staticFile('fonts/libre-caslon-text-latin-400-normal.woff2'), weight: '400' }),
  loadFont({ family: 'Libre Caslon Text', url: staticFile('fonts/libre-caslon-text-latin-400-italic.woff2'), weight: '400', style: 'italic' }),
])
  .then(() => continueRender(handle))
  .catch((e) => cancelRender(e));

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Showreel" component={Showreel} durationInFrames={TOTAL_FRAMES} fps={FPS} width={W} height={H} />
    <Composition id="ShowreelPotret" component={Showreel} durationInFrames={TOTAL_FRAMES} fps={FPS} width={PW} height={PH} />
    <Composition id="Studio2027" component={Studio2027} durationInFrames={DUR} fps={FPS} width={W} height={H} />
    <Composition id="Studio2027Potret" component={Studio2027} durationInFrames={DUR} fps={FPS} width={PW} height={PH} />
  </>
);
