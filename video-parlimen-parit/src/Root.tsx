import React from 'react';
import { Composition, continueRender, delayRender, staticFile } from 'remotion';
import { loadFont } from '@remotion/fonts';
import { ParitRekodKhidmat, TOTAL_FRAMES } from './Video';
import { FPS, H, W } from './theme';

// Fon tempatan (SIL Open Font License): Cinzel (tajuk), Montserrat (headline), Inter (teks & angka)
const fontHandle = delayRender('Memuatkan fon');
Promise.all([
  loadFont({ family: 'Cinzel', url: staticFile('fonts/cinzel-latin-600-normal.woff2'), weight: '600' }),
  loadFont({ family: 'Cinzel', url: staticFile('fonts/cinzel-latin-700-normal.woff2'), weight: '700' }),
  loadFont({ family: 'Montserrat', url: staticFile('fonts/montserrat-latin-500-normal.woff2'), weight: '500' }),
  loadFont({ family: 'Montserrat', url: staticFile('fonts/montserrat-latin-700-normal.woff2'), weight: '700' }),
  loadFont({ family: 'Montserrat', url: staticFile('fonts/montserrat-latin-800-normal.woff2'), weight: '800' }),
  loadFont({ family: 'Inter', url: staticFile('fonts/inter-latin-400-normal.woff2'), weight: '400' }),
  loadFont({ family: 'Inter', url: staticFile('fonts/inter-latin-600-normal.woff2'), weight: '600' }),
  loadFont({ family: 'Inter', url: staticFile('fonts/inter-latin-800-normal.woff2'), weight: '800' }),
]).then(() => continueRender(fontHandle));

export const RemotionRoot: React.FC = () => (
  <Composition id="ParitRekodKhidmat" component={ParitRekodKhidmat} durationInFrames={TOTAL_FRAMES} fps={FPS} width={W} height={H} />
);
