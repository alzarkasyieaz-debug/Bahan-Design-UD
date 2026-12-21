import React from 'react';
import { AbsoluteFill, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { easeInOut, useLayout } from '../theme';

export type Shot = { id: number; t0: number; t1: number; kind: string; file: string; move: string; xin: number; head: number; note: string };

/** Camera move as a function of normalised progress p (0..1). Gentle: max 7 % scale. */
const camera = (move: string, p: number, photo: boolean) => {
  const k = photo ? 0.085 : 0.05;
  const e = interpolate(p, [0, 1], [0, 1], { easing: easeInOut });
  switch (move) {
    case 'pull': return `scale(${1 + k - k * e})`;
    case 'left': return `scale(${1 + k}) translateX(${(0.5 - e) * k * 900}px)`;
    case 'right': return `scale(${1 + k}) translateX(${(e - 0.5) * k * 900}px)`;
    case 'none': return 'scale(1)';
    default: return `scale(${1 + k * e})`;
  }
};

/** One shot of the cut: video clip (pre-cut, reframed and graded by FFmpeg) or still photo with a Ken-Burns move.
 *  Incoming cross-dissolves start `xin` s before the cut, using the clip's pre-rendered handle. */
export const ShotLayer: React.FC<{ s: Shot; fps: number }> = ({ s, fps }) => {
  const from = Math.round((s.t0 - s.xin) * fps);
  const dur = Math.round((s.t1 - s.t0 + s.xin) * fps);
  return (
    <Sequence from={from} durationInFrames={dur} name={`#${s.id} ${s.note}`}>
      <ShotInner s={s} fps={fps} dur={dur} />
    </Sequence>
  );
};
const ShotInner: React.FC<{ s: Shot; fps: number; dur: number }> = ({ s, fps, dur }) => {
  const f = useCurrentFrame();
  const p = f / dur;
  const op = s.xin > 0 ? interpolate(f, [0, s.xin * fps], [0, 1], { extrapolateRight: 'clamp', easing: easeInOut }) : 1;
  const photo = s.kind === 'photo';
  const { W, H, P } = useLayout();
  const file = P ? s.file.replace('shots/', 'shots_v/').replace('photos/', 'photos_v/') : s.file;
  return (
    <AbsoluteFill style={{ opacity: op, overflow: 'hidden', backgroundColor: 'black' }}>
      <AbsoluteFill style={{ transform: camera(s.move, p, photo), transformOrigin: '50% 45%' }}>
        {photo ? (
          <Img src={staticFile(file)} style={{ width: W, height: H, objectFit: 'cover', filter: 'contrast(1.04) saturate(1.04) sepia(0.06)' }} />
        ) : (
          <OffthreadVideo src={staticFile(file)} muted startFrom={Math.max(0, Math.round((s.head - s.xin) * fps))}
            style={{ width: W, height: H }} />
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
