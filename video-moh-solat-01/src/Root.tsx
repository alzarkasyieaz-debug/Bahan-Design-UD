import React from 'react';
import { Composition, continueRender, delayRender, staticFile } from 'remotion';
import { loadFont } from '@remotion/fonts';
import { MohSolat01 } from './Video';
import { FPS, TOTAL } from './timeline';

// Fon tempatan (SIL Open Font License) — tiada muat turun semasa render
const fontHandle = delayRender('Memuatkan fon');
Promise.all([
  loadFont({ family: 'Amiri Quran', url: staticFile('fonts/amiri-quran-arabic-400-normal.woff2'), weight: '400' }),
  loadFont({ family: 'Playfair Display', url: staticFile('fonts/playfair-display-latin-800-normal.woff2'), weight: '800' }),
  loadFont({ family: 'Playfair Display', url: staticFile('fonts/playfair-display-latin-700-italic.woff2'), weight: '700', style: 'italic' }),
  loadFont({ family: 'Inter', url: staticFile('fonts/inter-latin-500-normal.woff2'), weight: '500' }),
  loadFont({ family: 'Inter', url: staticFile('fonts/inter-latin-700-normal.woff2'), weight: '700' }),
]).then(() => continueRender(fontHandle));

export const RemotionRoot: React.FC = () => (
  <Composition id="MohSolat01" component={MohSolat01} durationInFrames={TOTAL} fps={FPS} width={1080} height={1920} />
);
