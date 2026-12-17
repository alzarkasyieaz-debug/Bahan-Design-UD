import React from 'react';
import { interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import subs from '../data/subtitles.json';
import { C, F } from '../theme';
import { clamp } from './core';

type Cue = { start: number; end: number; text: string };
const CUES = subs as Cue[];

/** Sari kata Bahasa Malaysia (dijana daripada pemasaan perkataan VO). Diletak di peringkat akar. */
export const Subtitle: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const cue = CUES.find((c) => t >= c.start && t <= c.end);
  if (!cue) return null;
  const o = interpolate(t, [cue.start, cue.start + 0.12, cue.end - 0.1, cue.end], [0, 1, 1, 0], clamp);
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 46, display: 'flex', justifyContent: 'center', opacity: o, pointerEvents: 'none' }}>
      <div
        style={{
          maxWidth: 1400, padding: '10px 28px', borderRadius: 10, background: 'rgba(6,20,15,0.72)', border: '1px solid rgba(212,175,55,0.25)',
          fontFamily: F.body, fontWeight: 600, fontSize: 36, lineHeight: 1.3, color: C.ivory, textAlign: 'center', textShadow: '0 2px 6px rgba(0,0,0,0.8)',
        }}
      >
        {cue.text}
      </div>
    </div>
  );
};
