import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, interpolate } from 'remotion';
import { C, F } from '../theme';
import { SpaceBackground, LightSweep, Particles } from '../components/Background';
import { Hud, SheenTitle, Glass, CatBadge } from '../components/UI';
import { inP, outP, reveal, pop } from '../components/anim';
import { Item } from './Board';
import { EP } from '../data/episode';

/** PEMBUKAAN SINEMATIK (~12 s) — Kaabah, partikel emas, tajuk 3D, nama penceramah & organisasi */
export const Opening: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const fadeOut = outP(f, dur - 18, 18);
  const camZ = interpolate(f, [0, dur], [1.18, 1.0]);
  const t3d = inP(f, 40, 30);
  return (
    <AbsoluteFill style={{ background: '#000', opacity: fadeOut }}>
      <AbsoluteFill style={{ opacity: inP(f, 0, 30) }}>
        <Img src={staticFile('img/kaabah-tawaf.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 55%', transform: `scale(${camZ}) translateY(${(1 - f / dur) * -30}px)`, filter: 'brightness(.55) saturate(1.05)' }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'linear-gradient(90deg,rgba(4,8,24,.95) 0%,rgba(4,8,24,.75) 45%,rgba(4,8,24,.15) 100%)' }} />
      <AbsoluteFill style={{ background: 'radial-gradient(circle at 70% 40%,transparent 30%,rgba(0,0,0,.6) 100%)' }} />
      <Particles n={70} />
      <LightSweep at={55} dur={50} />
      <div style={{ position: 'absolute', left: 120, top: 200, width: 1100, display: 'flex', flexDirection: 'column', gap: 26 }}>
        <div style={reveal(inP(f, 14, 20))}><Hud size={22}>{EP.series} · Modul {EP.moduleNo} · {EP.moduleName}</Hud></div>
        <div style={{ transform: `perspective(1200px) rotateX(${(1 - t3d) * 50}deg) translateZ(${(1 - t3d) * -200}px)`, opacity: t3d, transformOrigin: '0 100%' }}>
          <div style={{ font: `800 112px/0.98 ${F.disp}`, letterSpacing: '-.02em', color: '#fff', textShadow: `0 1px 0 #c9a44c,0 2px 0 #b8933f,0 3px 0 #a6832f,0 4px 0 #8f6f24,0 10px 30px rgba(0,0,0,.6)` }}>{EP.courseTitle[0]}</div>
          <div style={{ font: `800 112px/1.02 ${F.disp}`, letterSpacing: '-.02em', color: 'transparent', WebkitTextStroke: `2px ${C.gold}`, textShadow: '0 0 40px rgba(242,196,109,.35)' }}>{EP.courseTitle[1]}</div>
        </div>
        <div style={reveal(inP(f, 80, 20))}><SheenTitle size={58}>{EP.episodeTitle}</SheenTitle></div>
        <div style={{ ...reveal(inP(f, 100, 20)), font: `600 34px/1.2 ${F.disp}`, color: C.emer, textShadow: '0 0 24px rgba(46,242,176,.45)' }}>{EP.tagline}</div>
        <div style={{ ...reveal(inP(f, 135, 20)), display: 'flex', gap: 26, alignItems: 'center', marginTop: 20 }}>
          <div style={{ width: 70, height: 2, background: C.gold }} />
          <div>
            <div style={{ font: `500 22px/1.3 ${F.sans}`, color: C.mut }}>Bersama</div>
            <div style={{ font: `800 32px/1.2 ${F.disp}`, color: '#fff' }}>{EP.speaker.name}</div>
            <div style={{ font: `700 18px/1.4 ${F.hud}`, letterSpacing: '.2em', color: C.gold, textTransform: 'uppercase' }}>{EP.speaker.org}</div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** PENUTUP: rumusan animasi (senarai semak 7 perkara) + nota + outro */
export const Closing: React.FC<{ dur: number; items: Item[] }> = ({ dur, items }) => {
  const f = useCurrentFrame();
  const out = interpolate(f, [dur - 150, dur - 120], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const outro = inP(f, dur - 130, 25) * outP(f, dur - 20, 20);
  return (
    <AbsoluteFill>
      <SpaceBackground particles={50} />
      <AbsoluteFill style={{ opacity: out, padding: '110px 110px 0' }}>
        <div style={reveal(inP(f, 0, 16))}><Hud>Rumusan Pembelajaran</Hud></div>
        <div style={{ ...reveal(inP(f, 6, 18)), marginTop: 18 }}><SheenTitle size={70}>Rukun & Wajib Umrah — semak semula</SheenTitle></div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '18px 40px', marginTop: 40 }}>
          {items.map((it, i) => {
            const at = 30 + i * 16; const s = pop(f, at); const tick = inP(f, at + 12, 10);
            return (
              <div key={it.name} style={{ display: 'flex', alignItems: 'center', gap: 20, padding: '16px 22px', borderRadius: 18, background: 'rgba(14,26,64,.7)', border: `1.5px solid ${tick > 0.5 ? C.emer : C.line}`, opacity: Math.min(1, s), transform: `translateX(${(1 - Math.min(1, s)) * -40}px)` }}>
                <div style={{ width: 46, height: 46, borderRadius: 12, border: `2px solid ${C.gold}`, display: 'grid', placeItems: 'center', background: tick > 0.5 ? C.emer2 : 'transparent', boxShadow: tick > 0.5 ? `0 0 18px ${C.emer}99` : 'none' }}>
                  <span style={{ color: '#fff', font: `800 30px/1 ${F.sans}`, transform: `scale(${tick})` }}>✓</span>
                </div>
                <div style={{ font: `700 32px/1.1 ${F.disp}`, color: '#fff', flex: 1 }}>{i + 1}. {it.name}</div>
                <CatBadge c={it.cat} size={17} />
              </div>
            );
          })}
          <Glass style={{ ...reveal(inP(f, 160, 18)), padding: '16px 22px', justifyContent: 'center' }} active glow={C.gold}>
            <div style={{ font: `600 24px/1.35 ${F.sans}`, color: C.ink }}>◆ <b style={{ color: C.rukun }}>Rukun</b>: tinggal = umrah tidak sah<br />● <b style={{ color: C.wajib }}>Wajib</b>: tinggal = dikenakan dam</div>
          </Glass>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: outro, display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 22, background: 'radial-gradient(circle,rgba(8,17,49,.4),rgba(4,8,24,.95))' }}>
        <Hud size={22} style={{ justifyContent: 'center' }}>{EP.series}</Hud>
        <div style={{ font: `800 84px/1 ${F.disp}`, color: '#fff' }}>{EP.courseTitle.join(' ')}</div>
        <div style={{ font: `600 34px/1.2 ${F.disp}`, color: C.emer }}>{EP.tagline}</div>
        <div style={{ width: 160, height: 2, background: C.gold, margin: '10px 0' }} />
        <div style={{ font: `800 30px/1.2 ${F.disp}`, color: '#fff' }}>{EP.speaker.name}</div>
        <div style={{ font: `700 22px/1.3 ${F.hud}`, letterSpacing: '.24em', color: C.gold, textTransform: 'uppercase' }}>{EP.speaker.org}</div>
        <div style={{ font: `500 20px/1.3 ${F.sans}`, color: C.mut, marginTop: 14 }}>Episod seterusnya: {EP.next}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
