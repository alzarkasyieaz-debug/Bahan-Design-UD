import React from 'react';
import { Composition } from 'remotion';
import { PantunVideo } from './Video';
import data from './data/pantun.json';
import './fonts';

const { fps, durationSec } = data.timeline;

export const Root: React.FC = () => (
  <>
    {data.pantun.map((p) => (
      <Composition
        key={p.id}
        id={`Pantun${p.id}`}
        component={PantunVideo}
        durationInFrames={fps * durationSec}
        fps={fps}
        width={1080}
        height={1920}
        defaultProps={{ pid: p.id }}
      />
    ))}
  </>
);
