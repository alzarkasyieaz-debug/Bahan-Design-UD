import React from 'react';
import { Composition, continueRender, delayRender, staticFile } from 'remotion';
import { loadFont } from '@remotion/fonts';
import { DakwahPromo } from './Video';
import { Thumbnail } from './Thumbnail';
import TL from './data/timeline.json';

// Fon tempatan (SIL Open Font License) — tiada muat turun semasa render
const h = delayRender('Memuatkan fon');
const M = (w: string, style = 'normal') =>
  loadFont({ family: 'Montserrat', url: staticFile(`fonts/montserrat-latin-${w}-${style}.woff2`), weight: w, style });
Promise.all([
  M('500'), M('600'), M('700'), M('800'), M('900'), M('700', 'italic'), M('800', 'italic'), M('900', 'italic'),
  loadFont({ family: 'Amiri', url: staticFile('fonts/amiri-arabic-400-normal.woff2'), weight: '400' }),
  loadFont({ family: 'Amiri', url: staticFile('fonts/amiri-arabic-700-normal.woff2'), weight: '700' }),
]).then(() => continueRender(h));

const FRAMES = TL.duration * TL.fps;

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="DakwahPromo" component={DakwahPromo} defaultProps={{ withVO: true }} durationInFrames={FRAMES} fps={TL.fps} width={1080} height={1920} />
    <Composition id="DakwahPromoNoVO" component={DakwahPromo} defaultProps={{ withVO: false }} durationInFrames={FRAMES} fps={TL.fps} width={1080} height={1920} />
    <Composition id="Thumbnail" component={Thumbnail} durationInFrames={1} fps={TL.fps} width={1080} height={1920} />
  </>
);
