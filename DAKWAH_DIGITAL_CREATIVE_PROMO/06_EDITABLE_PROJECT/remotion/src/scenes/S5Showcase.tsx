import React from 'react';
import { AbsoluteFill, Sequence, interpolate, useVideoConfig } from 'remotion';
import { C, Chip, EmeraldBG, StarPattern, Particles, FONT, GOLD_GRAD, KineticIn, Text3D, tw, useT, easeOut, easeIn, LightSweep } from '../components/core';
import { BlurFill, Clip, Phone, Screen } from '../components/Devices';
import TL from '../data/timeline.json';

/**
 * 00:50.0–01:18.5  Showcase contoh video SEBENAR daripada Google Drive.
 * Mengikut arahan pemilik: bahagian ini TANPA suara (tiada VO, audio asal dimatikan) — visual + muzik sahaja.
 */
const SCENE_START = TL.scenes[4].start;
type Item = (typeof TL.showcase)[number];

const Label: React.FC<{ it: Item; dur: number }> = ({ it, dur }) => (
  <div style={{ position: 'absolute', top: 190, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14 }}>
    <KineticIn at={0.1} out={dur - 0.35} from="down">
      <Chip size={24}>SHOWCASE {it.n}</Chip>
    </KineticIn>
    <KineticIn at={0.2} out={dur - 0.35} from="up">
      <Text3D size={62} depth={8}>
        {it.title}
      </Text3D>
    </KineticIn>
    <KineticIn at={0.35} out={dur - 0.35} from="up">
      <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 28, color: C.goldLight }}>{it.sub}</div>
    </KineticIn>
  </div>
);

/** Pergerakan masuk/keluar dengan kabur gerakan (motion blur) */
const useMove = (dur: number) => {
  const t = useT();
  const pin = tw(t, [0, 0.45], [0, 1], easeOut);
  const pout = tw(t, [dur - 0.35, dur], [0, 1], easeIn);
  return {
    x: (1 - pin) * 900 - pout * 900,
    blur: (1 - pin) * 18 + pout * 18,
    o: Math.min(tw(t, [0, 0.2], [0, 1]), 1 - tw(t, [dur - 0.12, dur], [0, 1])),
    t,
  };
};

const Portrait: React.FC<{ it: Item }> = ({ it }) => {
  const m = useMove(it.dur);
  return (
    <AbsoluteFill>
      <BlurFill src={it.clip} dim={0.62} />
      <StarPattern opacity={0.06} drift={m.t * 8} />
      <Particles n={16} seed={it.n} />
      <div
        style={{
          position: 'absolute',
          top: 440,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          opacity: m.o,
          filter: m.blur > 0.4 ? `blur(${m.blur}px)` : undefined,
          transform: `translateX(${m.x}px) perspective(1600px) rotateY(${interpolate(m.t, [0, it.dur], [-9, 7])}deg) scale(${interpolate(m.t, [0, it.dur], [0.98, 1.03])})`,
        }}
      >
        <Phone width={460}>
          <Clip src={it.clip} />
        </Phone>
      </div>
      <Label it={it} dur={it.dur} />
    </AbsoluteFill>
  );
};

const Landscape: React.FC<{ it: Item }> = ({ it }) => {
  const m = useMove(it.dur);
  const kb = interpolate(m.t, [0, it.dur], [1.0, 1.06]);
  return (
    <AbsoluteFill>
      <BlurFill src={it.clip} dim={0.5} />
      <AbsoluteFill style={{ background: 'radial-gradient(80% 50% at 50% 55%, rgba(7,38,28,0.25) 0%, rgba(4,20,15,0.85) 100%)' }} />
      <div
        style={{
          position: 'absolute',
          top: 610,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          opacity: m.o,
          filter: m.blur > 0.4 ? `blur(${m.blur}px)` : undefined,
          transform: `translateX(${m.x}px) perspective(1800px) rotateX(${interpolate(m.t, [0, it.dur], [8, 2])}deg) rotateY(${interpolate(m.t, [0, it.dur], [6, -4])}deg)`,
        }}
      >
        <Screen width={1000}>
          <div style={{ position: 'absolute', inset: 0, transform: `scale(${kb})` }}>
            <Clip src={it.clip} />
          </div>
        </Screen>
      </div>
      {/* pantulan lantai */}
      <div style={{ position: 'absolute', top: 1200, left: 40, right: 40, height: 200, opacity: 0.18 * m.o, transform: `translateX(${m.x}px) scaleY(-1)`, filter: 'blur(6px)', maskImage: 'linear-gradient(0deg, black, transparent)', overflow: 'hidden', borderRadius: 22 }}>
        <Clip src={it.clip} />
      </div>
      <Label it={it} dur={it.dur} />
    </AbsoluteFill>
  );
};

const Multi: React.FC<{ it: Item }> = ({ it }) => {
  const m = useMove(it.dur);
  const t = m.t;
  const fan = tw(t, [0.1, 0.9], [0, 1], easeOut);
  const card = (i: number, child: React.ReactNode) => {
    const rot = [-11, 0, 11][i] * fan;
    const x = [-300, 0, 300][i] * fan;
    const y = [70, 0, 70][i] * fan;
    return (
      <div key={i} style={{ position: 'absolute', left: 540 - 180 + x, top: 470 + y, transform: `rotate(${rot}deg) scale(${i === 1 ? 1.06 : 0.92})`, zIndex: i === 1 ? 2 : 1 }}>
        <Phone width={360} glow={0.25}>
          {child}
        </Phone>
      </div>
    );
  };
  return (
    <AbsoluteFill>
      <EmeraldBG pattern={0.07} particles={30} seed="multi" glowY={0.55} />
      <AbsoluteFill style={{ opacity: m.o, transform: `translateX(${m.x}px) scale(${interpolate(t, [0, it.dur], [0.96, 1.02])})`, filter: m.blur > 0.4 ? `blur(${m.blur}px)` : undefined }}>
        {/* Video berbeza daripada showcase lain (arahan pemilik): Umrah & Haji, kad penutup Ketenangan, Kuliah Dhuha */}
        {card(0, <Clip src="sc07_brand_umrahhaji_a.mp4" />)}
        {card(
          2,
          <>
            <Clip src="sc07_brand_kuliahdhuha.mp4" />
            <div style={{ position: 'absolute', top: 70, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
              <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 30, letterSpacing: 1, padding: '8px 18px', borderRadius: 12, background: GOLD_GRAD, color: C.emerald900, boxShadow: '0 6px 18px rgba(0,0,0,0.45)' }}>KULIAH DHUHA</div>
            </div>
          </>,
        )}
        {card(1, <Clip src="sc07_brand_ketenangan_end.mp4" />)}
      </AbsoluteFill>
      <LightSweep at={1.0} dur={1.2} opacity={0.4} />
      <Label it={it} dur={it.dur} />
    </AbsoluteFill>
  );
};

export const S5Showcase: React.FC = () => {
  const t = useT();
  const { fps } = useVideoConfig();
  const introEnd = TL.showcase[0].start - SCENE_START;
  return (
    <AbsoluteFill style={{ background: C.emerald900 }}>
      {/* intro showcase */}
      {t < introEnd + 0.1 && (
        <AbsoluteFill>
          <EmeraldBG glowY={0.45} pattern={0.08} seed="sci" />
          <div style={{ position: 'absolute', top: 680, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20 }}>
            <KineticIn at={0.0} out={introEnd - 0.2} from="down" dur={0.3}>
              <Chip>PORTFOLIO</Chip>
            </KineticIn>
            <KineticIn at={0.05} out={introEnd - 0.2} from="zoom" dur={0.3}>
              <Text3D size={84} depth={11}>{'CONTOH HASIL'}</Text3D>
              <Text3D size={84} gold depth={11}>{'KERJA KAMI'}</Text3D>
            </KineticIn>
          </div>
        </AbsoluteFill>
      )}
      {TL.showcase.map((it) => (
        <Sequence key={it.n} from={Math.round((it.start - SCENE_START) * fps)} durationInFrames={Math.round(it.dur * fps)}>
          {it.kind === 'portrait' ? <Portrait it={it} /> : it.kind === 'landscape' ? <Landscape it={it} /> : <Multi it={it} />}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
