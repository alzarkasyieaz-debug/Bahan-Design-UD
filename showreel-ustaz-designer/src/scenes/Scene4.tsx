import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Arch, Backdrop, Chapter, Letters, Line, Rule, StarRing } from '../components/core';
import { BODY, C, GOLD, inExpo, mix, ramp } from '../components/theme';
import { COPY, H, PHOTOS, W } from '../data/reel';

const Photo: React.FC<{ src: string; f: number; pos?: string; z?: number; top?: boolean }> = ({ src, f, pos = 'center', z = 1.04, top }) => (
  <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, transform: `scale(${z + f * 0.0007})`, transformOrigin: top ? '50% 0%' : '50% 50%' }} />
);

/** 13–28 s: latihan dan ceramah */
export const Scene4: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const a = f - 45; // pengalaman
  const b = f - 150; // sektor
  const c = f - 255; // topik
  const d = f - 360; // akreditasi
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={f < 150 ? [72, 50] : [30, 45]} seed="s4" />

      {a > -13 && b < 6 ? (
        <AbsoluteFill style={{ transform: `translateY(${-ramp(b, -8, 5, inExpo) * H}px)` }}>
          <Arch id="a4" w={710} h={930} p={ramp(a, -9, 13)} style={{ left: 1100, top: 110 }}><Photo src={PHOTOS.mic} f={a} pos="45% 50%" z={1} top /></Arch>
          <div style={{ position: 'absolute', left: 110, top: 150 }}>
            <Line f={a} at={-5} size={54} color={C.goldL} weight={700} style={{ letterSpacing: 10 }}>HAMPIR</Line>
            <div style={{ display: 'flex', alignItems: 'flex-end', gap: 26 }}>
              <div style={{ fontFamily: 'Bebas Neue', fontSize: 640, lineHeight: 0.82, marginTop: 34, backgroundImage: GOLD, WebkitBackgroundClip: 'text', color: 'transparent', transform: `scale(${mix(ramp(a, -8, 10), 1.5, 1)})`, transformOrigin: '0 100%', opacity: ramp(a, -8, 0) }}>{Math.max(1, Math.round(10 * ramp(a, -6, 20, (n) => n)))}</div>
              <Letters text="TAHUN" f={a} at={10} size={176} style={{ marginBottom: 14 }} />
            </div>
            <Rule f={a} at={18} w={820} style={{ margin: '10px 0 26px' }} />
            <Line f={a} at={20} size={52}>dalam bidang latihan</Line>
          </div>
        </AbsoluteFill>
      ) : null}

      {b > -10 && c < 6 ? (
        <AbsoluteFill>
          {[PHOTOS.kelas1, PHOTOS.kelas3, PHOTOS.kelas2].map((s, i) => {
            const p = ramp(b, -8 + i * 3, 12 + i * 3);
            const q = ramp(c, -8 + i * 2, 3 + i, inExpo);
            const x = 640 * i;
            return (
              <div key={s} style={{ position: 'absolute', left: 0, top: 0, width: W, height: H, clipPath: `polygon(${x - 60 + (i ? 66 : -40)}px 0, ${x + 640 + (i < 2 ? 60 : 60)}px 0, ${x + 640 - (i < 2 ? 60 : -60)}px 100%, ${x - 60 - (i ? 54 : 40)}px 100%)`, transform: `translateY(${((1 - p) * (i % 2 ? -1 : 1) + q * (i % 2 ? 1 : -1)) * H}px)` }}>
                <div style={{ position: 'absolute', left: x - 130, top: 0, width: 900, height: H }}><Photo top z={1.0} src={s} f={b + 8} pos={['38% 50%', '40% 50%', '36% 50%'][i]} /></div>
              </div>
            );
          })}
          <AbsoluteFill style={{ background: 'linear-gradient(0deg, rgba(3,8,18,.95) 6%, rgba(3,8,18,.55) 34%, rgba(3,8,18,0) 60%)', opacity: ramp(b, 4, 16) * (1 - ramp(c, -8, 0)) }} />
          <div style={{ position: 'absolute', left: 96, right: 96, bottom: 84, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', opacity: 1 - ramp(c, -8, -1) }}>
            {COPY.sectors.map((s, i) => <Letters key={s} text={s.toUpperCase()} f={b} at={15 + i * 10} size={158} gold={i % 2 === 1} style={{ textShadow: i % 2 ? undefined : '0 6px 30px rgba(0,0,0,.6)' }} />)}
          </div>
        </AbsoluteFill>
      ) : null}

      {c > -4 && d < 6 ? (
        <AbsoluteFill style={{ opacity: 1 - ramp(d, -7, 2), transform: `scale(${1 + ramp(d, -8, 3, inExpo) * 0.25})` }}>
          <Arch id="c4" w={660} h={930} p={ramp(c, 0, 22)} style={{ left: 130, top: 110 }}><Photo src={PHOTOS.tangan} f={c} pos="50% 50%" /></Arch>
          <div style={{ position: 'absolute', left: 900, top: 128, width: 920 }}>
            {COPY.topics.map(([t, s], i) => {
              const p = ramp(c, 6 + i * 6, 22 + i * 6);
              return (
                <div key={t} style={{ borderBottom: `2px solid rgba(227,176,75,${0.35 * p})`, padding: '13px 0 13px', opacity: p, transform: `translateX(${(1 - p) * 160}px)` }}>
                  <div style={{ fontFamily: 'Bebas Neue', fontSize: 78, lineHeight: 0.98, color: C.cream }}>{t.toUpperCase()}</div>
                  <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 31, color: C.goldL }}>{s}</div>
                </div>
              );
            })}
          </div>
        </AbsoluteFill>
      ) : null}

      {d > -6 ? (
        <AbsoluteFill>
          <StarRing x={W / 2} y={H / 2} r={mix(ramp(d, -4, 18), 1500, 500)} rot={d * 0.5} w={4} fill="rgba(227,176,75,.08)" />
          <StarRing x={W / 2} y={H / 2} r={mix(ramp(d, 0, 22), 1700, 620)} rot={22.5 - d * 0.4} w={2} o={0.5} />
          <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
            <Letters text="HRD CORP" f={d} at={0} size={360} gold stagger={1} align="center" />
            <Letters text="ACCREDITED TRAINER" f={d} at={8} size={176} stagger={0.6} align="center" style={{ marginTop: -14 }} />
            <Line f={d} at={24} size={40} dx={0} color={C.mute} style={{ marginTop: 26 }}>{COPY.accreditation}</Line>
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
      <Chapter f={f} lines={['LATIHAN', '& CERAMAH']} imgs={[PHOTOS.kelas1, PHOTOS.mic, PHOTOS.kelas2, PHOTOS.kelas3, PHOTOS.tangan]} />
    </AbsoluteFill>
  );
};
