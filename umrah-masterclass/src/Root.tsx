import React from 'react';
import { Composition, continueRender, delayRender } from 'remotion';
import { Main, TOTAL_FRAMES } from './Main';
import { Thumbnail } from './scenes/Thumbnail';
import { fontsReady } from './fonts';
import { FPS, W, H } from './theme';

const h = delayRender('fonts');
fontsReady.then(() => continueRender(h));

export const Root: React.FC = () => (
  <>
    <Composition id="UmrahMasterclass" component={Main} durationInFrames={TOTAL_FRAMES} fps={FPS} width={W} height={H} />
    <Composition id="Thumbnail" component={Thumbnail} durationInFrames={1} fps={FPS} width={W} height={H} />
  </>
);
