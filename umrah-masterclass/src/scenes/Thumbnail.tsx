import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { C, F } from '../theme';
import { SpaceBackground } from '../components/Background';
import { Hud, CatBadge } from '../components/UI';
import { EP, ITEMS } from '../data/episode';

/** Thumbnail 1920×1080: bingkai sebenar penceramah (tiada ubahan wajah) + tajuk besar */
export const Thumbnail: React.FC = () => (
  <AbsoluteFill>
    <SpaceBackground particles={30} grid />
    <div style={{ position: 'absolute', right: 70, top: 60, width: 640, height: 960, borderRadius: '320px 320px 30px 30px', overflow: 'hidden', border: '3px solid rgba(242,196,109,.85)', boxShadow: '0 0 0 10px rgba(242,196,109,.1),0 0 80px rgba(242,196,109,.35)' }}>
      <Img src={staticFile('img/speaker_thumb.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 20%' }} />
    </div>
    <div style={{ position: 'absolute', left: 90, top: 110, width: 1150, display: 'flex', flexDirection: 'column', gap: 26 }}>
      <Hud size={26}>{EP.series} · {EP.courseTitle.join(' ')}</Hud>
      <div style={{ font: `800 150px/0.95 ${F.disp}`, color: '#fff', textShadow: '0 1px 0 #c9a44c,0 3px 0 #a6832f,0 6px 0 #8f6f24,0 14px 40px rgba(0,0,0,.7)' }}>RUKUN</div>
      <div style={{ font: `800 80px/1 ${F.disp}`, color: C.gold }}>&amp; WAJIB UMRAH</div>
      <div style={{ font: `700 44px/1.2 ${F.disp}`, color: C.emer, textShadow: '0 0 24px rgba(46,242,176,.5)' }}>Tujuh perkara utama yang perlu anda tahu</div>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, marginTop: 10 }}>
        {ITEMS.map((it, i) => (
          <div key={it.name} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 16px', borderRadius: 14, background: 'rgba(14,26,64,.85)', border: `1.5px solid ${it.cat === 'rukun' ? C.rukun : C.wajib}` }}>
            <span style={{ font: `800 24px/1 ${F.disp}`, color: C.gold }}>{i + 1}</span>
            <span style={{ font: `700 26px/1 ${F.disp}`, color: '#fff' }}>{it.name}</span>
          </div>
        ))}
      </div>
      <div style={{ display: 'flex', gap: 14 }}><CatBadge c="rukun" size={22} /><CatBadge c="wajib" size={22} /></div>
      <div style={{ font: `700 28px/1.2 ${F.disp}`, color: '#fff', marginTop: 6 }}>{EP.speaker.name}</div>
    </div>
  </AbsoluteFill>
);
