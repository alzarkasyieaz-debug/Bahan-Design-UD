import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Background, Camera, GoldParticles, Vignette } from '../components/core';

/** Pembalut babak: latar + kamera dolly perlahan + partikel. */
export const Shell: React.FC<{ dur: number; children: React.ReactNode; zoom?: [number, number]; pan?: [number, number]; hue?: 'forest' | 'charcoal'; particles?: number; bg?: React.ReactNode }> = ({
  dur, children, zoom = [1.0, 1.04], pan = [0, -20], hue = 'forest', particles = 30, bg,
}) => (
  <AbsoluteFill>
    <Background hue={hue} />
    {bg}
    <Camera dur={dur} zoom={zoom} pan={pan}>
      {children}
    </Camera>
    <GoldParticles count={particles} opacity={0.5} />
    <Vignette strength={0.5} />
  </AbsoluteFill>
);
