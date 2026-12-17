import React from 'react';
import { HansardDocument } from '../components/HansardDocument';
import { NewsWall } from '../components/NewsWall';
import { Reveal, SceneHeader, SourceTag } from '../components/core';
import assets from '../data/assets.json';
import { S11 } from '../data/stats';
import { C, F } from '../theme';
import { Shell } from './Shell';

const ICONS = ['coins', 'chart', 'book', 'halal', 'shield', 'scale', 'wifi', 'people', 'plane', 'globe'];

export const Scene11: React.FC<{ dur: number }> = ({ dur }) => (
  <Shell dur={dur} hue="charcoal" zoom={[1.02, 1.08]}>
    <NewsWall dur={dur} at={10} items={S11.issues.map((t, i) => ({ topic: t, icon: ICONS[i] }))} clippings={assets.keratan} />
    <SceneHeader no={11} title="Isu Nasional & Dasar Negara" kicker="PENGLIBATAN DI DEWAN RAKYAT" />
    <div style={{ position: 'absolute', right: 90, top: 70 }}>
      <HansardDocument date="Penyata Rasmi · pelbagai tarikh" topic="Dasar nasional" at={30} width={360} rotate={4} />
    </div>
    <Reveal at={120} dy={10} style={{ position: 'absolute', left: 110, top: 880, width: 1700 }}>
      <div style={{ fontFamily: F.body, fontSize: 19, fontStyle: 'italic', color: C.goldSoft }}>{S11.note}</div>
    </Reveal>
    <SourceTag text={S11.source} at={40} y={918} />
  </Shell>
);
