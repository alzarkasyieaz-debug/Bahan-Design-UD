import React from 'react';
import { EditorialText } from './AnimatedTypography';
import { Particles } from './IslamicMotionBackground';
import { env } from '../theme';

/** Climax editorial message over slow, authentic moments (slow motion handled per shot). */
export const EmotionalMontage: React.FC<{ t: number; lines: { t0: number; t1: number; text: string }[] }> = ({ t, lines }) => {
  const a = lines[0].t0, b = lines[lines.length - 1].t1;
  return (
    <>
      {t > a - 0.5 && t < b + 0.5 ? <div style={{ position: 'absolute', inset: 0, opacity: env(t, a - 0.5, b + 0.5, 1, 1) * 0.6 }}><Particles t={t} count={30} /></div> : null}
      {lines.map((l, i) => <EditorialText key={i} t={t} {...l} />)}
    </>
  );
};
