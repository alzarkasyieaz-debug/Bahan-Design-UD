// Pemain pratonton untuk dibenamkan dalam aplikasi web React (cth. Next.js / Vite).
// Remotion Studio (`npm run studio`) ialah cara utama pratonton; komponen ini untuk perkongsian dalaman.
import React from 'react';
import { Player } from '@remotion/player';
import { ParitRekodKhidmat, TOTAL_FRAMES } from '../Video';
import { FPS, H, W } from '../theme';

export const PreviewPlayer: React.FC = () => (
  <Player
    component={ParitRekodKhidmat}
    durationInFrames={TOTAL_FRAMES}
    fps={FPS}
    compositionWidth={W}
    compositionHeight={H}
    controls
    style={{ width: '100%', aspectRatio: '16 / 9' }}
  />
);
