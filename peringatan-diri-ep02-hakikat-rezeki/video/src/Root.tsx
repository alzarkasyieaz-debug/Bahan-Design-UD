import React from 'react';
import { Composition, Still, continueRender, delayRender, staticFile } from 'remotion';
import { loadFont } from '@remotion/fonts';
import { HakikatRezeki } from './Video';
import { Cover } from './Cover';
import { FPS, TOTAL_FRAMES } from './data';

const h = delayRender('Memuatkan fon');
Promise.all([
  loadFont({ family: 'Cinzel', url: staticFile('fonts/Cinzel-700.woff2'), weight: '700' }),
  loadFont({ family: 'Cinzel', url: staticFile('fonts/Cinzel-600.woff2'), weight: '600' }),
  loadFont({ family: 'Inter', url: staticFile('fonts/Inter-500.woff2'), weight: '500' }),
  loadFont({ family: 'Inter', url: staticFile('fonts/Inter-700.woff2'), weight: '700' }),
  loadFont({ family: 'Playfair Display', url: staticFile('fonts/Playfair-Italic.woff2'), weight: '400', style: 'italic' }),
  loadFont({ family: 'Amiri Quran', url: staticFile('fonts/AmiriQuran.woff2'), weight: '400' }),
]).then(() => continueRender(h));

const HAS_VIDEO = process.env.REMOTION_HAS_AVATAR === '1';

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="HakikatRezeki" component={HakikatRezeki} durationInFrames={TOTAL_FRAMES} fps={FPS} width={1080} height={1920} defaultProps={{ hasVideo: HAS_VIDEO }} />
    <Still id="Cover" component={Cover} width={1080} height={1920} />
  </>
);
