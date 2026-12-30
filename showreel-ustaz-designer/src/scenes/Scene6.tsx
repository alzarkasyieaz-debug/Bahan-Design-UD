import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Backdrop, Chapter, Clip, Letters, Line, Lower, Phone, Rule } from '../components/core';
import { BODY, C, GOLD, inExpo, mix, ramp } from '../components/theme';
import { CLIPS, H, W, WORKS } from '../data/reel';

const PHONES = [CLIPS.gugup, CLIPS.empatA, CLIPS.tenang, CLIPS.empatC, CLIPS.caption];
const PROMPT = 'Tulis semula caption ini supaya lebih menarik. Mesti ada hook, manfaat dan ajakan bertindak.';

const TERAPUNG = [CLIPS.terapungSiang, CLIPS.terapungSenja, CLIPS.terapungMalam];

/** 54–72 s: video dan AI */
export const Scene6: React.FC<{ f: number; lead: number }> = ({ f, lead }) => {
  const a = f - 45; // barisan telefon
  const b = f - 180; // filem 40 tahun
  const c = f - 270; // tutorial
  const e = f - 330; // Masjid Terapung
  const d = f - 420; // AI
  const at = (n: number) => n + lead; // kedudukan dalam Sequence
  return (
    <AbsoluteFill>
      <Backdrop f={f} glow={[50, 55]} seed="s6" />

      {a > -14 && b < 6 ? (
        <AbsoluteFill style={{ perspective: 1700, opacity: 1 - ramp(b, -5, 4) }}>
          <div style={{ position: 'absolute', left: W / 2, top: H / 2 - 30, transformStyle: 'preserve-3d', transform: `rotateY(${mix(ramp(a, -8, 130, (n) => n), 9, -9)}deg) translateZ(${ramp(b, -12, 5, inExpo) * 700}px)` }}>
            {PHONES.map((s, i) => {
              const p = ramp(a, -13 + Math.abs(i - 2) * 4, 9 + Math.abs(i - 2) * 4);
              const o = i - 2;
              const w = 352;
              return (
                <div key={s} style={{ position: 'absolute', left: -w / 2, top: (-w * 16) / 18, transform: `translate3d(${o * 366}px, ${(1 - p) * 900 + Math.sin(a / 22 + i) * 10}px, ${Math.abs(o) * -110 + 60}px) rotateY(${o * -16}deg)`, zIndex: 5 - Math.abs(o) }}>
                  <Phone w={w}><Clip src={s} at={at(31)} /></Phone>
                </div>
              );
            })}
          </div>
          <AbsoluteFill style={{ background: 'linear-gradient(0deg, rgba(3,8,18,.94) 4%, rgba(3,8,18,0) 38%)' }} />
        </AbsoluteFill>
      ) : null}
      {a > 0 && b < 0 ? <Lower f={a} at={12} title="VIDEO MEDIA SOSIAL" sub="Skrip, suntingan, motion grafik dan sari kata" out={122} /> : null}

      {b > -5 && c < 6 ? (
        <AbsoluteFill style={{ opacity: ramp(b, -5, 4) * (1 - ramp(c, -6, 3)) }}>
          <AbsoluteFill style={{ filter: 'blur(40px) brightness(.32)', transform: 'scale(1.25)' }}><Clip src={CLIPS.empatB} at={at(175)} /></AbsoluteFill>
          {[CLIPS.empatA, CLIPS.empatC, CLIPS.empatB].map((s, i) => {
            const p = ramp(b, 8 - i * 3, 28 - i * 3);
            const main = i === 2;
            const k = main ? 1 : 0.8;
            const x = main ? 0 : (i ? 1 : -1) * 268 * p;
            return (
              <div key={s} style={{ position: 'absolute', left: 1165, top: 96, width: 500, height: 888, overflow: 'hidden', borderRadius: 26, transform: `translate(${x}px, ${main ? (1 - p) * 1000 : 0}px) scale(${k}) rotate(${main ? 0 : (i ? 3 : -3) * p}deg)`, opacity: main ? 1 : p, boxShadow: '0 40px 90px rgba(0,0,0,.6), 0 0 0 3px rgba(255,226,161,.6)' }}>
                <Clip src={s} at={at(175)} start={i * 8} />
                {main ? null : <div style={{ position: 'absolute', inset: 0, background: C.navy0, opacity: 0.45 }} />}
              </div>
            );
          })}
          <div style={{ position: 'absolute', left: 110, top: 0, height: H, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
            <Letters text="SELEPAS UMUR" f={b} at={4} size={164} stagger={0.7} />
            <Letters text="40 TAHUN" f={b} at={10} size={252} gold stagger={0.9} style={{ marginTop: -6 }} />
            <Rule f={b} at={18} w={760} style={{ margin: '14px 0 24px' }} />
            <Line f={b} at={20} size={44} color={C.goldL}>Video motivasi 120 saat</Line>
          </div>
        </AbsoluteFill>
      ) : null}

      {c > -4 && e < 6 ? (
        <AbsoluteFill style={{ opacity: ramp(c, -4, 3) * (1 - ramp(e, -5, 4)) }}>
          <div style={{ position: 'absolute', left: 96, top: 170, perspective: 1600 }}>
            <div style={{ width: 1160, height: 652, borderRadius: 18, overflow: 'hidden', border: '14px solid #0b101d', boxShadow: '0 50px 120px rgba(0,0,0,.6), 0 0 0 2px rgba(255,226,161,.5)', transform: `rotateY(${mix(ramp(c, -4, 18), 40, 9)}deg) translateX(${(1 - ramp(c, -4, 16)) * -400}px)` }}>
              <Clip src={CLIPS.jawi} at={at(266)} />
            </div>
          </div>
          <div style={{ position: 'absolute', left: 1340, top: 330 }}>
            <Letters text="TUTORIAL" f={c} at={2} size={170} gold stagger={0.7} />
            <Line f={c} at={8} size={42} style={{ marginTop: 14 }}>Setting Jawi dalam<br />Photoshop</Line>
          </div>
        </AbsoluteFill>
      ) : null}

      {e > -14 && d < 6 ? (
        <AbsoluteFill style={{ opacity: 1 - ramp(d, -9, -2, (n) => n) }}>
          <AbsoluteFill style={{ background: `linear-gradient(90deg, ${C.navy0} 30%, rgba(3,8,18,.7) 60%)`, opacity: ramp(e, -8, 4) }} />
          {TERAPUNG.map((s, i) => {
            const p = ramp(e, -13 + i * 4, 6 + i * 4);
            return (
              <div key={s} style={{ position: 'absolute', left: 730 + i * 392, top: 0, width: 540, height: H, clipPath: 'polygon(160px 0, 540px 0, 380px 100%, 0 100%)', transform: `translateY(${(1 - p) * (i % 2 ? -1 : 1) * H}px)` }}>
                <div style={{ width: 540, height: H, transform: `scale(${mix(ramp(e, -13, 90, (n) => n), 1.14, 1.01)})` }}>
                  <Clip src={s} at={at(316)} />
                </div>
              </div>
            );
          })}
          <div style={{ position: 'absolute', left: 110, top: 0, height: H, display: 'flex', flexDirection: 'column', justifyContent: 'center', opacity: 1 - ramp(d, -13, -7, (n) => n) }}>
            <Letters text="MASJID" f={e} at={-4} size={208} stagger={0.7} />
            <Letters text="TERAPUNG" f={e} at={1} size={208} gold stagger={0.7} />
            <Rule f={e} at={9} w={600} style={{ margin: '16px 0 24px' }} />
            <Line f={e} at={11} size={42} color={C.goldL}>Animasi 3D gaya dron FPV</Line>
          </div>
        </AbsoluteFill>
      ) : null}

      {d > -12 ? (
        <AbsoluteFill>
          <div style={{ position: 'absolute', left: 110, top: 112 }}>
            <Letters text="CAPTION JUALAN GUNA AI" f={d} at={-7} size={150} stagger={0.5} gold />
          </div>
          <div style={{ position: 'absolute', left: 110, top: 300, width: 1700, height: 190, borderRadius: 24, border: `2px solid ${C.gold}`, background: 'rgba(16,34,74,.75)', boxShadow: '0 0 80px rgba(227,176,75,.18)', padding: '30px 42px', boxSizing: 'border-box', transform: `scaleX(${mix(ramp(d, -4, 8), 0.6, 1)})`, opacity: ramp(d, -4, 3) }}>
            <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 26, letterSpacing: 5, color: C.gold }}>PROMPT</div>
            <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 40, lineHeight: 1.3, color: C.cream, marginTop: 6 }}>
              {PROMPT.slice(0, Math.round(PROMPT.length * ramp(d, 4, 32, (n) => n)))}
              <span style={{ opacity: d % 14 < 8 ? 1 : 0, color: C.gold }}>|</span>
            </div>
          </div>
          {[
            { h: 'SEBELUM', t: 'Kek coklat ada jual. PM untuk order.', w: 620, x: 110, at: 28 },
            { h: 'SELEPAS', t: 'Majlis hujung minggu ni? Kek coklat moist, siap hantar ke rumah.', w: 1040, x: 770, at: 40 },
          ].map((k, i) => {
            const p = ramp(d, k.at, k.at + 16);
            return (
              <div key={k.h} style={{ position: 'absolute', left: k.x, top: 540, width: k.w, height: 400, boxSizing: 'border-box', borderRadius: 24, padding: '34px 42px', background: i ? GOLD : 'rgba(8,18,38,.9)', border: i ? 'none' : '2px solid rgba(169,182,207,.35)', opacity: p, transform: `translateY(${(1 - p) * 140}px) scale(${mix(p, 0.92, 1)})` }}>
                <div style={{ fontFamily: 'Bebas Neue', fontSize: 72, lineHeight: 1, color: i ? C.navy1 : C.mute }}>{k.h}</div>
                <div style={{ fontFamily: BODY, fontWeight: i ? 700 : 600, fontSize: i ? 58 : 42, lineHeight: 1.22, marginTop: 14, color: i ? C.navy0 : C.mute }}>{k.t}</div>
              </div>
            );
          })}
        </AbsoluteFill>
      ) : null}
      <Chapter f={f} lines={['VIDEO', '& AI']} size={560} imgs={['img/video-tenang.jpg', 'img/video-keluarga.jpg', WORKS.coaching.src, 'img/video-senja.jpg', WORKS.kombo.src]} />
    </AbsoluteFill>
  );
};
