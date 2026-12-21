import React from 'react';
import { Composition } from 'remotion';
import { Documentary } from './Documentary';
import tl from '../data/timeline.json';

export const FPS = 30;
export const RemotionRoot: React.FC = () => (
  <Composition
    id="BackToSchool2027"
    component={Documentary}
    durationInFrames={Math.round(tl.duration * FPS)}
    fps={FPS}
    width={1920}
    height={1080}
  />
);
export const RemotionRootAll: React.FC = () => (
  <>
    <RemotionRoot />
    <Composition id="BackToSchool2027Portrait" component={Documentary}
      durationInFrames={Math.round(tl.duration * FPS)} fps={FPS} width={1080} height={1920} />
  </>
);
