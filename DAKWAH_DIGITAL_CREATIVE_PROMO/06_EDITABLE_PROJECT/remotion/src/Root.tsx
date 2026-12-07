import React from 'react';
import { Composition, continueRender, delayRender, staticFile } from 'remotion';
import { loadFont } from '@remotion/fonts';
import { DakwahPromo } from './Video';
import { Thumbnail } from './Thumbnail';
import { Cover, CoverWide } from './Cover';
import TL from './data/timeline.json';

// Fon tempatan (SIL Open Font License) — tiada muat turun semasa render
const h = delayRender('Memuatkan fon');
const M = (w: string, style = 'normal') =>
  loadFont({ family: 'Montserrat', url: staticFile(`fonts/montserrat-latin-${w}-${style}.woff2`), weight: w, style });
const CZ = (w: string) => loadFont({ family: 'Cinzel', url: staticFile(`fonts/cinzel-latin-${w}-normal.woff2`), weight: w });
Promise.all([
  CZ('400'), CZ('500'), CZ('600'), CZ('700'), CZ('800'), CZ('900'),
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
    <Composition id="Cover" component={Cover} durationInFrames={1} fps={TL.fps} width={1080} height={1920} />
    <Composition id="CoverWide" component={CoverWide} durationInFrames={1} fps={TL.fps} width={1280} height={720} />
  </>
);
