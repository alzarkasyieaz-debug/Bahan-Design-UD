import React, { createContext, useContext } from 'react';

/** Kamera 2.5D: setiap lapisan bergerak mengikut kedalaman (parallax), zoom & depth-of-field */
type Cam = { x: number; y: number; zoom: number; focus: number; dof: number; rot: number };
const CamCtx = createContext<Cam>({ x: 0, y: 0, zoom: 1, focus: 0.5, dof: 0, rot: 0 });

export const Camera: React.FC<{ cam: Partial<Cam>; children: React.ReactNode }> = ({ cam, children }) => (
  <CamCtx.Provider value={{ x: 0, y: 0, zoom: 1, focus: 0.5, dof: 0, rot: 0, ...cam }}>
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden' }}>{children}</div>
  </CamCtx.Provider>
);

export const Layer: React.FC<{ depth: number; children: React.ReactNode; style?: React.CSSProperties; noBlur?: boolean }> = ({
  depth,
  children,
  style,
  noBlur,
}) => {
  const c = useContext(CamCtx);
  const k = 0.15 + depth;
  const scale = 1 + (c.zoom - 1) * k;
  const blur = noBlur ? 0 : Math.abs(depth - c.focus) * c.dof;
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        transform: `translate(${-c.x * k}px, ${-c.y * k}px) scale(${scale}) rotate(${c.rot * k}deg)`,
        transformOrigin: '50% 50%',
        filter: blur > 0.3 ? `blur(${blur.toFixed(1)}px)` : undefined,
        willChange: 'transform',
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/** Kanvas SVG penuh 1080x1920 dengan limpahan dibenarkan */
export const Svg: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: 'absolute', inset: 0, overflow: 'visible', ...style }}>
    {children}
  </svg>
);
