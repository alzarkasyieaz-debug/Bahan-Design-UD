import React from 'react';
import { EditorialText } from './AnimatedTypography';
import { useLayout } from '../theme';

/** Opening: the ORIGINAL "Terima kasih YB!" footage plays first (handled by the shot list + audio mix);
 *  after the crowd's line, the two editorial sentences appear. They are the film's words, not YB's. */
export const OpeningHook: React.FC<{ t: number; lines: { t0: number; t1: number; text: string }[] }> = ({ t, lines }) => {
  const { P } = useLayout();
  return <>{lines.map((l, i) => <EditorialText key={i} t={t} {...l} y={P ? 380 : 300} />)}</>;
};
