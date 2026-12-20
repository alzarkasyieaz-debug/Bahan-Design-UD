import React from 'react';
import { KineticKeyword, RoleRow, StatementBand } from './AnimatedTypography';
import { LowerThird } from './LowerThird';

/** Graphics that ride on YB's speech: lower third on first appearance, kinetic keywords on the spoken word,
 *  the role row, and the two statement bands. (The A-roll / B-roll pictures themselves are in the shot list,
 *  cut with J- and L-cuts around the continuous speech audio.) */
export const SpeechSequence: React.FC<{ t: number; cues: any }> = ({ t, cues }) => (
  <>
    <LowerThird t={t} {...cues.lower_third} />
    {cues.keywords.map((k: any, i: number) => <KineticKeyword key={i} t={t} at={k.t} dur={k.dur} text={k.text} sub={k.sub} pos={k.pos} />)}
    <RoleRow t={t} items={cues.roles.items} t1={cues.roles.t1} />
    <KineticKeyword t={t} at={cues.berjaya.t} dur={cues.berjaya.dur} text={cues.berjaya.text} pos="right" />
    <StatementBand t={t} at={cues.selamat.t} dur={cues.selamat.dur} text={cues.selamat.text} />
  </>
);
