import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Arch, Backdrop, Chapter, Letters, Line, Rule, StarRing } from '../components/core';
import { BODY, C, GOLD, inExpo, mix, ramp } from '../components/theme';
import { useLayout } from '../components/layout';
import { COPY, PHOTOS } from '../data/reel';

const Photo: React.FC<{ src: string; f: number; pos?: string; z?: number; top?: boolean }> = ({ src, f, pos = 'center', z = 1.04, top }) => (
  <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, transform: `scale(${z + f * 0.0007})`, transformOrigin: top ? '50% 0%' : '50% 50%' }} />
);

/** 13–28 s: latihan dan ceramah */
export const Scene4: React.FC<{ f: number; lead: number }> = ({ f }) => {
  const { W, H, P, v } = useLayout();
  const a = f - 45; // pengalaman
  const b = f - 150; // sektor
  const c = f - 255; // topik
  const d = f - 360; // akreditasi
  const band = ['polygon(0 0, 1080px 0, 1080px 770px, 0 840px)', 'polygon(0 854px, 560px 818px, 510px 1920px, 0 1920px)', 'polygon(574px 817px, 1080px 784px, 1080px 1920px, 524px 1920px)']; // potret: satu gambar besar, dua di bawah
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={v(f < 150 ? [72, 50] : [30, 45], [50, f < 150 ? 70 : 45])} seed="s4" />

      {a > -13 && b < 6 ? (
        <AbsoluteFill style={{ transform: `translateY(${-ramp(b, -8, 5, inExpo) * H}px)` }}>
          <Arch id="a4" w={v(710, 800)} h={v(930, 1010)} p={ramp(a, -9, 13)} style={{ left: v(1100, 140), top: v(110, 950) }}><Photo src={PHOTOS.mic} f={a} pos="45% 50%" z={1} top /></Arch>
          <div style={{ position: 'absolute', left: v(110, 80), top: v(150, 205) }}>
            <Line f={a} at={-5} size={54} color={C.goldL} weight={700} style={{ letterSpacing: 10 }}>HAMPIR</Line>
            <div style={{ display: 'flex', alignItems: 'flex-end', gap: 26 }}>
              <div style={{ fontFamily: 'Bebas Neue', fontSize: v(640, 580), lineHeight: 0.82, marginTop: 34, backgroundImage: GOLD, WebkitBackgroundClip: 'text', color: 'transparent', transform: `scale(${mix(ramp(a, -8, 10), 1.5, 1)})`, transformOrigin: '0 100%', opacity: ramp(a, -8, 0) }}>{Math.max(1, Math.round(10 * ramp(a, -6, 20, (n) => n)))}</div>
              <Letters text="TAHUN" f={a} at={10} size={v(176, 200)} style={{ marginBottom: 14 }} />
            </div>
            <Rule f={a} at={18} w={820} style={{ margin: '10px 0 26px' }} />
            <Line f={a} at={20} size={52}>dalam bidang latihan</Line>
          </div>
        </AbsoluteFill>
      ) : null}

      {b > -10 && c < 6 ? (
        <AbsoluteFill>
          {(P ? [PHOTOS.kelas3, PHOTOS.kelas1, PHOTOS.kelas2] : [PHOTOS.kelas1, PHOTOS.kelas3, PHOTOS.kelas2]).map((s, i) => {
            const p = ramp(b, -8 + i * 3, 12 + i * 3);
            const q = ramp(c, -8 + i * 2, 3 + i, inExpo);
            const x = 640 * i;
            return (
              <div key={s} style={{ position: 'absolute', left: 0, top: 0, width: W, height: H, clipPath: P ? band[i] : `polygon(${x - 60 + (i ? 66 : -40)}px 0, ${x + 640 + (i < 2 ? 60 : 60)}px 0, ${x + 640 - (i < 2 ? 60 : -60)}px 100%, ${x - 60 - (i ? 54 : 40)}px 100%)`, transform: P ? `translate(${((1 - p) * [0, -1, 1][i] + q * [0, -1, 1][i]) * W}px, ${i ? 0 : -(1 - p + q) * 900}px)` : `translateY(${((1 - p) * (i % 2 ? -1 : 1) + q * (i % 2 ? 1 : -1)) * H}px)` }}>
                <div style={{ position: 'absolute', ...(P ? [{ left: -60, top: 0, width: 1200, height: 860 }, { left: -170, top: 680, width: 840, height: 1240 }, { left: 420, top: 770, width: 800, height: 1150 }][i] : { left: x - 130, top: 0, width: 900, height: H }) }}><Photo top z={1.0} src={s} f={b + 8} pos={v(['38% 50%', '40% 50%', '36% 50%'], ['40% 50%', '38% 50%', '36% 50%'])[i]} /></div>
              </div>
            );
          })}
          <AbsoluteFill style={{ background: v('linear-gradient(0deg, rgba(3,8,18,.95) 6%, rgba(3,8,18,.55) 34%, rgba(3,8,18,0) 60%)', 'linear-gradient(0deg, rgb(3,8,18) 14%, rgba(3,8,18,.8) 30%, rgba(3,8,18,0) 43%)'), opacity: ramp(b, 4, 16) * (1 - ramp(c, -8, 0)) }} />
          <div style={{ position: 'absolute', left: v(96, 72), right: v(96, 72), bottom: v(84, 380), display: P ? 'grid' : 'flex', gridTemplateColumns: 'max-content max-content', columnGap: 56, rowGap: 6, justifyContent: 'space-between', alignItems: 'baseline', opacity: 1 - ramp(c, -8, -1) }}>
            {COPY.sectors.map((s, i) => <Letters key={s} text={s.toUpperCase()} f={b} at={15 + i * 10} size={v(158, 152)} gold={i % 2 === 1} style={{ textShadow: i % 2 ? undefined : '0 6px 30px rgba(0,0,0,.6)' }} />)}
          </div>
        </AbsoluteFill>
      ) : null}

      {c > -4 && d < 6 ? (
        <AbsoluteFill style={{ opacity: 1 - ramp(d, -7, 2), transform: `scale(${1 + ramp(d, -8, 3, inExpo) * 0.25})` }}>
          <Arch id="c4" w={v(660, 520)} h={v(930, 560)} p={ramp(c, 0, 22)} style={{ left: v(130, 280), top: v(110, 180) }}><Photo src={PHOTOS.tangan} f={c} pos="50% 50%" /></Arch>
          <div style={{ position: 'absolute', left: v(900, 80), top: v(128, 770), width: v(920, 920) }}>
            {COPY.topics.map(([t, s], i) => {
              const p = ramp(c, 6 + i * 6, 22 + i * 6);
              return (
                <div key={t} style={{ borderBottom: `2px solid rgba(227,176,75,${0.35 * p})`, padding: v('13px 0 13px', '10px 0 10px'), opacity: p, transform: `translateX(${(1 - p) * 160}px)` }}>
                  <div style={{ fontFamily: 'Bebas Neue', fontSize: v(78, 74), lineHeight: 0.98, color: C.cream }}>{t.toUpperCase()}</div>
                  <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 31, color: C.goldL }}>{s}</div>
                </div>
              );
            })}
          </div>
        </AbsoluteFill>
      ) : null}

      {d > -6 ? (
        <AbsoluteFill>
          <StarRing x={W / 2} y={H / 2 - v(0, 60)} r={mix(ramp(d, -4, 18), 1500, v(500, 505))} rot={d * 0.5} w={4} fill="rgba(227,176,75,.08)" />
          <StarRing x={W / 2} y={H / 2 - v(0, 60)} r={mix(ramp(d, 0, 22), 1700, v(620, 640))} rot={22.5 - d * 0.4} w={2} o={0.5} />
          <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', paddingBottom: v(0, 120) }}>
            <Letters text="HRD CORP" f={d} at={0} size={v(360, 300)} gold stagger={1} align="center" />
            {v(['ACCREDITED TRAINER'], ['ACCREDITED', 'TRAINER']).map((l, i) => <Letters key={l} text={l} f={d} at={8 + i * 5} size={v(176, 190)} stagger={0.6} align="center" style={{ marginTop: -14 }} />)}
            <Line f={d} at={24} size={v(40, 34)} dx={0} color={C.mute} style={{ marginTop: 26 }}>{COPY.accreditation}</Line>
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
      <Chapter f={f} lines={v(['LATIHAN', '& CERAMAH'], ['LATIHAN', '&', 'CERAMAH'])} size={v(430, 330)} imgs={[PHOTOS.kelas1, PHOTOS.mic, PHOTOS.kelas2, PHOTOS.kelas3, PHOTOS.tangan]} />
    </AbsoluteFill>
  );
};
