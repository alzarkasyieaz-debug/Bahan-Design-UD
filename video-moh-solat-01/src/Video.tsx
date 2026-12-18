import React from 'react';
import { AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { SCENES, s } from './timeline';
import {
  ArchCard,
  Background,
  Banner,
  C,
  FONT,
  GoldDivider,
  GoldPill,
  GreenPill,
  HeaderBug,
  Logo,
  Particles,
  Rosette,
  SpeechBubble,
  Watak,
  clamp,
  easeOut,
  fadeIO,
  pop,
  rise,
} from './components';
import { POSTERS, PosterContext, pad2, usePoster } from './content';

type SceneProps = { dur: number };

/* ---------- Babak 0: Watak hos memberi salam ---------- */
const SceneIntro: React.FC<SceneProps> = ({ dur }) => {
  const f = useCurrentFrame();
  // latar kampung (landskap) dipotong ke 9:16 dengan Ken Burns perlahan
  const bgH = 1920 * (1 + f * 0.0015);
  const bgW = (bgH * 1672) / 941;
  const charIn = interpolate(f, [0, 22], [0, 1], { ...clamp, easing: easeOut });
  const out = interpolate(f, [dur - 14, dur], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ opacity: 1 - out, overflow: 'hidden' }}>
      <Img
        src={staticFile('img/latar-kampung.jpg')}
        style={{
          position: 'absolute',
          width: bgW,
          height: bgH,
          left: 540 - bgW * (1400 / 1672) - f * 0.3, // bahagian rumah kayu di kanan (tiada watak asal)
          top: 960 - bgH * 0.5,
          filter: 'blur(3px) saturate(1.1)',
        }}
      />
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(255,236,170,0.15), rgba(0,0,0,0) 40%, rgba(6,61,29,0.55))' }} />
      {/* sinaran matahari */}
      <AbsoluteFill style={{ background: `radial-gradient(circle at 85% 5%, rgba(255,240,190,${0.55 + Math.sin(f / 12) * 0.08}) 0%, rgba(255,255,255,0) 45%)` }} />
      <Watak height={1360} f={f} style={{ left: 540 - (1360 * 475) / 931 / 2, top: 1920 - 1360 + (1 - charIn) * 300 + out * 0, opacity: charIn }} />
      <SpeechBubble text={"Assalamualaikum,\nwarga Parit!"} f={f} delay={18} width={760} size={62} style={{ left: 160, top: 230 }} />
      <div style={{ position: 'absolute', top: 470, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <GreenPill size={40} style={rise(f, 70, 30)}>
          Jom hayati ayat solat hari ini!
        </GreenPill>
      </div>
      <Particles count={30} color="#fff1b8" />
      {/* kilatan peralihan ke logo */}
      <AbsoluteFill style={{ background: '#fffbe8', opacity: interpolate(f, [dur - 10, dur - 3, dur], [0, 0.9, 0], clamp) }} />
    </AbsoluteFill>
  );
};

/* ---------- Babak 1: Logo reveal ---------- */
const SceneLogo: React.FC<SceneProps> = ({ dur }) => {
  const f = useCurrentFrame();
  const sc = pop(f, 4, 10);
  const rot = interpolate(sc, [0, 1], [-25, 0]);
  const burst = interpolate(f, [4, 40], [0, 1], { ...clamp, easing: easeOut });
  const float = Math.sin(f / 22) * 8;
  return (
    <AbsoluteFill style={{ opacity: fadeIO(f, dur, 1, 14), alignItems: 'center' }}>
      {/* cincin cahaya */}
      {[0, 10, 20].map((d) => {
        const p = interpolate(f - d, [6, 46], [0, 1], { ...clamp, easing: easeOut });
        return (
          <div
            key={d}
            style={{
              position: 'absolute',
              left: 540 - 300 - p * 220,
              top: 720 - 300 - p * 220,
              width: 600 + p * 440,
              height: 600 + p * 440,
              borderRadius: '50%',
              border: `6px solid ${C.gold}`,
              opacity: (1 - p) * 0.8,
            }}
          />
        );
      })}
      <div
        style={{
          position: 'absolute',
          left: 540 - 450,
          top: 720 - 450,
          width: 900,
          height: 900,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(255,240,180,0.95) 0%, rgba(255,220,120,0.35) 40%, rgba(255,255,255,0) 70%)',
          transform: `scale(${0.4 + burst * 0.7})`,
          opacity: burst,
        }}
      />
      <div style={{ position: 'absolute', top: 720 - 290 + float, left: 540 - 290, transform: `scale(${sc}) rotate(${rot}deg)` }}>
        <Logo size={580} />
      </div>
      <div style={{ position: 'absolute', top: 1110, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <Banner width={900} style={{ ...rise(f, 40, 80, 18), padding: '26px 30px' }}>
          <div style={{ fontFamily: FONT.serif, fontWeight: 800, fontSize: 76, color: '#fff', letterSpacing: 1, lineHeight: 1, whiteSpace: 'nowrap' }}>
            {'KEMPEN '.split('').map((ch, i) => (
              <span key={i} style={{ display: 'inline-block', ...rise(f, 46 + i * 2, 30, 10) }}>
                {ch === ' ' ? '\u00a0' : ch}
              </span>
            ))}
            {'MOH SOLAT'.split('').map((ch, i) => (
              <span key={i} style={{ display: 'inline-block', color: C.goldLight, ...rise(f, 60 + i * 2, 30, 10) }}>
                {ch === ' ' ? '\u00a0' : ch}
              </span>
            ))}
          </div>
        </Banner>
      </div>
      <div style={{ position: 'absolute', top: 1290, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <GoldPill size={38} style={rise(f, 84, 40)}>
          Moh Solat, Parit! Jaga Waktu, Hidupkan Jemaah.
        </GoldPill>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Babak 2: Siri & tajuk ---------- */
const SceneTitle: React.FC<SceneProps> = ({ dur }) => {
  const f = useCurrentFrame();
  const P = usePoster();
  const words1 = P.title[0].split(' ');
  const words2 = P.title[1].split(' ');
  const badge = pop(f, 22, 9);
  return (
    <AbsoluteFill style={{ opacity: fadeIO(f, dur, 10, 12) }}>
      <div style={{ position: 'absolute', top: 470, left: 0, right: 0, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22 }}>
        <GreenPill size={40} style={{ opacity: interpolate(f, [4, 18], [0, 1], clamp), transform: `translateX(${interpolate(f, [4, 22], [-500, 0], { ...clamp, easing: easeOut })}px)` }}>
          10 Ayat al-Quran Tentang Solat
        </GreenPill>
        <GoldPill size={40} style={{ transform: `scale(${badge})` }}>
          Poster {P.no}/10
        </GoldPill>
      </div>
      <div style={{ position: 'absolute', top: 700, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <Banner width={960} style={{ padding: '34px 30px', transform: `scaleX(${interpolate(f, [26, 44], [0.2, 1], { ...clamp, easing: easeOut })})`, opacity: interpolate(f, [26, 36], [0, 1], clamp) }}>
          {[words1, words2].map((ws, li) => (
            <div key={li} style={{ fontFamily: FONT.serif, fontWeight: 800, fontSize: 66, lineHeight: 1.25, color: C.goldLight, whiteSpace: 'nowrap' }}>
              {ws.map((w, i) => (
                <span key={i} style={{ display: 'inline-block', margin: '0 10px', ...rise(f, 42 + (li * 3 + i) * 6, 50, 14) }}>
                  {w}
                </span>
              ))}
            </div>
          ))}
        </Banner>
      </div>
      <div style={{ position: 'absolute', top: 1110, left: 0, right: 0, textAlign: 'center', ...rise(f, 90, 30) }}>
        <div style={{ fontFamily: FONT.sans, fontWeight: 500, fontSize: 36, color: C.ink, letterSpacing: 6 }}>{P.ref.toUpperCase().replace(', ', ' · ')}</div>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Babak 3: Ayat (Arab) ---------- */
const SceneAyat: React.FC<SceneProps> = ({ dur }) => {
  const f = useCurrentFrame();
  const cardIn = interpolate(f, [0, 20], [0, 1], { ...clamp, easing: easeOut });
  const START = 22;
  const STEP = 26;
  let idx = 0;
  const P = usePoster();
  const AYAT = P.ayat;
  const allIn = START + AYAT.flat().length * STEP;
  const glow = interpolate(f, [allIn, allIn + 30], [0, 1], clamp) * (0.6 + 0.4 * Math.sin(f / 10));
  return (
    <AbsoluteFill style={{ opacity: fadeIO(f, dur, 1, 14) }}>
      <div style={{ position: 'absolute', top: 400, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <GreenPill size={38} italic={false} style={rise(f, 4, 30)}>
          {P.title.join(' ')}
        </GreenPill>
      </div>
      <div
        style={{
          position: 'absolute',
          top: 520,
          left: 60,
          opacity: cardIn,
          transform: `translateY(${(1 - cardIn) * 80}px) scale(${0.94 + cardIn * 0.06})`,
        }}
      >
        <ArchCard width={960} height={900}>
          <div style={{ position: 'absolute', top: 44, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
            <Rosette size={64} spin={f * 0.8} />
          </div>
          <div style={{ position: 'absolute', top: 140, left: 30, right: 30, direction: 'rtl', textAlign: 'center' }}>
            {AYAT.map((line, li) => (
              <div key={li} style={{ fontFamily: FONT.arab, fontSize: P.ayatSize, lineHeight: 2.15, color: C.ink, whiteSpace: 'nowrap' }}>
                {line.map((w, wi) => {
                  const d = START + idx++ * STEP;
                  const p = interpolate(f - d, [0, 20], [0, 1], { ...clamp, easing: easeOut });
                  return (
                    <span
                      key={wi}
                      style={{
                        display: 'inline-block',
                        margin: '0 14px',
                        opacity: p,
                        transform: `translateY(${(1 - p) * 34}px) scale(${0.85 + p * 0.15})`,
                        filter: `blur(${(1 - p) * 6}px)`,
                        textShadow: `0 0 ${24 * glow}px rgba(231,191,77,${0.9 * glow})`,
                      }}
                    >
                      {w.endsWith('\u06DA') ? (
                        <>
                          {w.slice(0, -1)}
                          {/* tanda waqaf: diletakkan rapat di atas hujung perkataan */}
                          <span style={{ display: 'inline-block', transform: 'translateY(0.5em)', marginRight: '-0.1em' }}>{'\u00A0\u06DA'}</span>
                        </>
                      ) : (
                        w
                      )}
                    </span>
                  );
                })}
              </div>
            ))}
          </div>
          <div style={{ position: 'absolute', top: 600, left: 0, right: 0 }}>
            <GoldDivider f={f} width={720} progress={interpolate(f, [allIn - 10, allIn + 25], [0, 1], { ...clamp, easing: easeOut })} />
          </div>
          <div style={{ position: 'absolute', top: 700, left: 0, right: 0, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 20, ...rise(f, allIn + 20, 40) }}>
            <Rosette size={56} spin={-f} />
            <GreenPill size={42}>{P.ref}</GreenPill>
            <Rosette size={56} spin={f} />
          </div>
        </ArchCard>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Babak 4: Maksud ---------- */
const SceneMaksud: React.FC<SceneProps> = ({ dur }) => {
  const f = useCurrentFrame();
  const P = usePoster();
  const label = pop(f, 6, 10);
  return (
    <AbsoluteFill style={{ opacity: fadeIO(f, dur, 12, 14) }}>
      <div style={{ position: 'absolute', top: 530, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <div
          style={{
            transform: `scale(${label}) rotate(${(1 - label) * -8}deg)`,
            padding: '14px 50px',
            borderRadius: 26,
            background: `linear-gradient(180deg, #fff6cf, ${C.goldLight})`,
            fontFamily: FONT.serif,
            fontStyle: 'italic',
            fontWeight: 700,
            fontSize: 64,
            color: C.ink,
            boxShadow: '0 10px 24px rgba(120,80,10,0.25)',
          }}
        >
          Maksud:
        </div>
      </div>
      <div style={{ position: 'absolute', top: 700, left: 70, right: 70, textAlign: 'center' }}>
        {P.maksud.map((line, i) => {
          const d = 22 + i * 26;
          const hl = interpolate(f - d, [14, 34], [0, 100], { ...clamp, easing: easeOut });
          return (
            <div key={i} style={{ fontFamily: FONT.serif, fontStyle: 'italic', fontWeight: 700, fontSize: P.maksudSize, lineHeight: 1.5, color: C.ink, ...rise(f, d, 60, 16) }}>
              {line.pre}
              {line.key ? (
                <span
                  style={{
                    color: C.green,
                    backgroundImage: `linear-gradient(180deg, transparent 58%, ${C.gold}99 58%, ${C.gold}99 92%, transparent 92%)`,
                    backgroundSize: `${hl}% 100%`,
                    backgroundRepeat: 'no-repeat',
                    padding: '0 6px',
                  }}
                >
                  {line.key}
                </span>
              ) : null}
              {line.post}
            </div>
          );
        })}
      </div>
      <div style={{ position: 'absolute', top: 1300, left: 0, right: 0, display: 'flex', justifyContent: 'center', ...rise(f, 140, 30) }}>
        <GreenPill size={38}>{P.ref}</GreenPill>
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Ikon nasihat ---------- */
const Icon: React.FC<{ kind: string; f: number }> = ({ kind, f }) => {
  const stroke = { fill: 'none', stroke: C.goldLight, strokeWidth: 7, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const };
  if (kind === 'jam')
    return (
      <svg viewBox="-60 -60 120 120" width={150} height={150}>
        <circle r={46} {...stroke} />
        <line x1={0} y1={0} x2={0} y2={-30} {...stroke} transform={`rotate(${f * 6})`} />
        <line x1={0} y1={0} x2={22} y2={0} {...stroke} transform={`rotate(${f * 0.5})`} />
        <circle r={5} fill={C.goldLight} />
      </svg>
    );
  if (kind === 'bulan')
    return (
      <svg viewBox="-60 -60 120 120" width={150} height={150}>
        <path d="M14 -44 A46 46 0 1 0 14 44 A36 36 0 1 1 14 -44 Z" {...stroke} />
        <path d="M30 -16 l5 11 12 1 -9 8 3 12 -11 -6 -11 6 3 -12 -9 -8 12 -1 Z" fill={C.goldLight} opacity={0.6 + 0.4 * Math.sin(f / 6)} />
      </svg>
    );
  if (kind === 'hati')
    return (
      <svg viewBox="-60 -60 120 120" width={150} height={150}>
        <path d="M0 40 C-60 0 -40 -50 0 -22 C40 -50 60 0 0 40 Z" {...stroke} transform={`scale(${1 + Math.max(0, Math.sin(f / 5)) * 0.08})`} />
        <path d="M-34 0 L-14 0 L-6 -14 L4 14 L12 0 L34 0" {...stroke} strokeWidth={5} />
      </svg>
    );
  if (kind === 'doa')
    return (
      <svg viewBox="-60 -60 120 120" width={150} height={150}>
        <path d="M-8 44 L-8 4 Q-10 -30 -30 -40 Q-42 -20 -34 10 L-30 44" {...stroke} />
        <path d="M8 44 L8 4 Q10 -30 30 -40 Q42 -20 34 10 L30 44" {...stroke} />
        <circle cy={-48} r={6} fill={C.goldLight} opacity={0.5 + 0.5 * Math.sin(f / 6)} />
      </svg>
    );
  if (kind === 'jemaah')
    return (
      <svg viewBox="-70 -60 140 120" width={170} height={150}>
        {[-44, 0, 44].map((x, i) => (
          <g key={i} transform={`translate(${x} ${i === 1 ? -6 : 4})`}>
            <circle cy={-22} r={13} {...stroke} />
            <path d="M-20 34 Q-20 -2 0 -2 Q20 -2 20 34" {...stroke} />
          </g>
        ))}
      </svg>
    );
  if (kind === 'keluarga')
    return (
      <svg viewBox="-60 -60 120 120" width={150} height={150}>
        <path d="M-46 -2 L0 -44 L46 -2" {...stroke} />
        <path d="M-34 -10 L-34 44 L34 44 L34 -10" {...stroke} />
        <path d="M0 4 C-18 -14 -36 6 0 32 C36 6 18 -14 0 4 Z" fill={C.goldLight} opacity={0.6 + 0.4 * Math.sin(f / 6)} />
      </svg>
    );
  return (
    <svg viewBox="-60 -60 120 120" width={150} height={150}>
      <path d="M0 -50 L42 -34 L42 4 Q42 36 0 52 Q-42 36 -42 4 L-42 -34 Z" {...stroke} />
      <path d="M-18 2 L-4 16 L22 -12" {...stroke} />
    </svg>
  );
};

/* ---------- Babak 5: Nasihat solat ---------- */
const SceneNasihat: React.FC<SceneProps> = ({ dur }) => {
  const f = useCurrentFrame();
  const NASIHAT = usePoster().nasihat;
  const per = Math.floor(dur / NASIHAT.length);
  const cur = Math.min(NASIHAT.length - 1, Math.floor(f / per));
  return (
    <AbsoluteFill style={{ opacity: fadeIO(f, dur, 12, 14) }}>
      <div style={{ position: 'absolute', top: 440, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <GreenPill size={46} style={rise(f, 2, 30)}>
          Nasihat Solat Untuk Kita
        </GreenPill>
      </div>
      {NASIHAT.map((n, i) => {
        const lf = f - i * per;
        if (lf < -2 || lf > per + 2) return null;
        const inP = interpolate(lf, [0, 16], [0, 1], { ...clamp, easing: easeOut });
        const outP = i === NASIHAT.length - 1 ? 0 : interpolate(lf, [per - 12, per], [0, 1], clamp);
        const x = (1 - inP) * 700 - outP * 700;
        const num = pop(lf, 6, 9);
        return (
          <div key={i} style={{ position: 'absolute', top: 600, left: 70, width: 940, opacity: inP * (1 - outP), transform: `translateX(${x}px) rotate(${(1 - inP) * 4 - outP * 4}deg)` }}>
            <div
              style={{
                borderRadius: 48,
                background: `linear-gradient(160deg, ${C.greenLight}, ${C.green} 45%, ${C.greenDark})`,
                border: `7px solid ${C.gold}`,
                boxShadow: `0 0 0 4px ${C.goldLight}, 0 30px 60px rgba(6,61,29,0.4)`,
                padding: '60px 64px 54px',
                color: '#fff',
                position: 'relative',
                overflow: 'hidden',
              }}
            >
              <div style={{ position: 'absolute', right: -60, top: -60, opacity: 0.12 }}>
                <Rosette size={320} spin={lf * 0.6} />
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 30 }}>
                <div
                  style={{
                    width: 130,
                    height: 130,
                    borderRadius: '50%',
                    background: `linear-gradient(180deg, #fff6cf, ${C.gold})`,
                    border: `5px solid ${C.goldDeep}`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontFamily: FONT.serif,
                    fontWeight: 800,
                    fontSize: 64,
                    color: C.ink,
                    transform: `scale(${num})`,
                    flexShrink: 0,
                  }}
                >
                  {String(i + 1).padStart(2, '0')}
                </div>
                <div style={{ fontFamily: FONT.serif, fontWeight: 800, fontSize: n.title.length > 18 ? 54 : 66, color: C.goldLight, lineHeight: 1.1, ...rise(lf, 10, 30, 14) }}>{n.title}</div>
              </div>
              <div style={{ display: 'flex', justifyContent: 'center', margin: '34px 0 18px', ...rise(lf, 16, 30, 14) }}>
                <Icon kind={n.icon} f={lf} />
              </div>
              <div style={{ fontFamily: FONT.serif, fontStyle: 'italic', fontWeight: 700, fontSize: 50, lineHeight: 1.42, textAlign: 'center', ...rise(lf, 24, 40, 16) }}>
                “{n.body}”
              </div>
              <div style={{ marginTop: 30, textAlign: 'center', fontFamily: FONT.sans, fontWeight: 700, fontSize: 30, letterSpacing: 2, color: C.goldLight, ...rise(lf, 40, 20, 14) }}>
                — {n.source}
              </div>
            </div>
          </div>
        );
      })}
      {/* penunjuk kemajuan */}
      <div style={{ position: 'absolute', top: 1500, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 18 }}>
        {NASIHAT.map((_, i) => (
          <div key={i} style={{ width: i === cur ? 70 : 22, height: 22, borderRadius: 11, background: i === cur ? C.gold : `${C.green}55`, border: `3px solid ${C.goldDeep}` }} />
        ))}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Babak 6: Seruan ---------- */
const SceneCTA: React.FC<SceneProps> = ({ dur }) => {
  const f = useCurrentFrame();
  const lines = [
    { t: 'Hayati ayat,', c: C.green },
    { t: 'jaga solat,', c: C.goldDeep },
    { t: 'hidupkan jemaah.', c: C.green },
  ];
  return (
    <AbsoluteFill style={{ opacity: fadeIO(f, dur, 12, 14) }}>
      <div style={{ position: 'absolute', top: 380, left: 0, right: 0, textAlign: 'center' }}>
        {lines.map((l, i) => {
          const p = pop(f, 6 + i * 18, 9);
          return (
            <div
              key={i}
              style={{
                fontFamily: FONT.serif,
                fontWeight: 800,
                fontSize: 98,
                lineHeight: 1.2,
                color: l.c,
                transform: `scale(${p}) translateY(${(1 - p) * 40}px)`,
                opacity: Math.min(1, p * 1.5),
                textShadow: `0 4px 0 ${C.goldLight}, 0 8px 0 ${C.goldDeep}55, 0 18px 30px rgba(6,61,29,0.25)`,
              }}
            >
              {l.t}
            </div>
          );
        })}
      </div>
      <div style={{ position: 'absolute', top: 790, left: 0, right: 0 }}>
        <GoldDivider f={f} width={760} progress={interpolate(f, [60, 90], [0, 1], { ...clamp, easing: easeOut })} />
      </div>
      <div style={{ position: 'absolute', top: 880, left: 0, right: 0, display: 'flex', justifyContent: 'center', ...rise(f, 80, 40) }}>
        <Banner width={900} style={{ padding: '30px 40px' }}>
          <div style={{ fontFamily: FONT.sans, fontWeight: 700, fontSize: 44, color: '#fff', lineHeight: 1.35 }}>
            Jom solat berjemaah di <span style={{ color: C.goldLight }}>masjid & surau</span> berhampiran!
          </div>
        </Banner>
      </div>
      <Watak height={820} f={f} style={{ left: 600, top: 1920 - 820 + interpolate(f, [70, 92], [820, 0], { ...clamp, easing: easeOut }) }} />
      <SpeechBubble text="Jom ke masjid!" f={f} delay={96} width={480} tail="right" size={52} style={{ left: 90, top: 1260 }} />
    </AbsoluteFill>
  );
};

/* ---------- Babak 7: End card ---------- */
const SceneEnd: React.FC<SceneProps> = ({ dur }) => {
  const f = useCurrentFrame();
  const sc = pop(f, 2, 11);
  return (
    <AbsoluteFill style={{ opacity: fadeIO(f, dur, 12, 1), alignItems: 'center' }}>
      <div
        style={{
          position: 'absolute',
          left: 540 - 420,
          top: 680 - 420,
          width: 840,
          height: 840,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(255,240,180,0.9) 0%, rgba(255,220,120,0.3) 45%, rgba(255,255,255,0) 70%)',
        }}
      />
      <div style={{ position: 'absolute', top: 680 - 260, left: 540 - 260, transform: `scale(${sc})` }}>
        <Logo size={520} />
      </div>
      <div style={{ position: 'absolute', top: 1010, left: 0, right: 0, textAlign: 'center', ...rise(f, 14, 40) }}>
        <div style={{ fontFamily: FONT.serif, fontWeight: 800, fontSize: 92, color: C.green, lineHeight: 1 }}>
          KEMPEN <span style={{ color: C.goldDeep }}>MOH SOLAT</span>
        </div>
      </div>
      <div style={{ position: 'absolute', top: 1140, left: 0, right: 0, display: 'flex', justifyContent: 'center', ...rise(f, 24, 30) }}>
        <GoldPill size={38}>Moh Solat, Parit! Jaga Waktu, Hidupkan Jemaah.</GoldPill>
      </div>
      <div style={{ position: 'absolute', top: 1270, left: 0, right: 0, textAlign: 'center', ...rise(f, 34, 20) }}>
        <div style={{ fontFamily: FONT.sans, fontWeight: 700, fontSize: 34, letterSpacing: 8, color: C.ink }}>KAWASAN PARIT · POSTER {usePoster().no}/10</div>
      </div>
      <Watak height={520} f={f + 200} style={{ left: 790, top: 1920 - 520 + interpolate(f, [20, 40], [520, 0], { ...clamp, easing: easeOut }) }} />
    </AbsoluteFill>
  );
};

/* ---------- Komposisi ---------- */
const SCENE_LIST: [keyof typeof SCENES, React.FC<SceneProps>][] = [
  ['intro', SceneIntro],
  ['logo', SceneLogo],
  ['title', SceneTitle],
  ['ayat', SceneAyat],
  ['maksud', SceneMaksud],
  ['nasihat', SceneNasihat],
  ['cta', SceneCTA],
  ['end', SceneEnd],
];

export const MohSolatVideo: React.FC<{ posterNo: number }> = ({ posterNo }) => {
  const P = POSTERS.find((x) => x.no === posterNo) ?? POSTERS[0];
  return (
    <PosterContext.Provider value={P}>
      <MohSolatInner />
    </PosterContext.Provider>
  );
};

const MohSolatInner: React.FC = () => {
  const P = usePoster();
  const f = useCurrentFrame();
  const [hStart] = SCENES.title;
  const [hEnd] = SCENES.end;
  const header = Math.min(
    interpolate(f, [hStart - 6, hStart + 14], [0, 1], { ...clamp, easing: easeOut }),
    interpolate(f, [hEnd - 12, hEnd], [1, 0], clamp),
  );
  return (
    <AbsoluteFill style={{ background: C.cream }}>
      <Background />
      <HeaderBug opacity={header} />
      {SCENE_LIST.map(([key, Comp]) => {
        const [a, b] = SCENES[key];
        return (
          <Sequence key={key} from={a} durationInFrames={b - a}>
            <Comp dur={b - a} />
          </Sequence>
        );
      })}
      {/* garis bawah tagline kekal */}
      <div style={{ position: 'absolute', bottom: 46, left: 0, right: 0, textAlign: 'center', fontFamily: FONT.serif, fontStyle: 'italic', fontWeight: 700, fontSize: 34, color: '#fff7dc', opacity: interpolate(f, [s(5), s(6)], [0, 1], clamp) }}>
        — Hayati ayat, jaga solat, hidupkan jemaah. —
      </div>
      <Audio src={staticFile('audio/latar.wav')} volume={(fr) => interpolate(fr, [0, 20, s(63), s(65)], [0, 0.4, 0.4, 0], clamp)} />
      <Audio src={staticFile(`audio/sfx-${pad2(P.no)}.wav`)} volume={0.6} />
    </AbsoluteFill>
  );
};
