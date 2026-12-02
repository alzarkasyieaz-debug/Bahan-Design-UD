import React from 'react';
import { useCurrentFrame, Img, staticFile, interpolate } from 'remotion';
import { C, F } from '../theme';
import { Glass, Hud, SheenTitle } from '../components/UI';
import { inP, pop, reveal } from '../components/anim';

/** Info Miqat — kandungan disalin daripada slaid kursus "Pengertian Miqat" & "Miqat Makani" (slaid asal 19–24).
 *  Jarak hanya dipaparkan jika dinyatakan dalam slaid. Radar = ilustrasi arah, bukan skala sebenar. */
const MQ = [
  { n: 'Bir Ali @ Zulhulaifah', d: 'Jemaah dari arah Madinah', km: '', img: 'mq-birali.jpg', x: 420, y: 70 },
  { n: 'Masjid Aisyah · Tan‘eim', d: 'Miqat paling hampir dengan Makkah', km: '', img: 'mq-tanim.jpg', x: 455, y: 215 },
  { n: 'Masjid Ja‘ranah', d: 'Kira-kira 24 km dari Masjidil Haram', km: '24 km', img: 'mq-jaranah.jpg', x: 680, y: 255 },
  { n: 'Qarnul Manazil (Al-Sail Al-Kabir)', d: 'Kira-kira 94 km di timur Makkah', km: '94 km', img: 'mq-qarnul.jpg', x: 820, y: 330 },
  { n: 'Masjid Syumaisi · Hudaibiah', d: 'Kira-kira 22 km, sempadan Makkah menuju Jeddah', km: '22 km', img: 'mq-hudaibiah.jpg', x: 250, y: 360 },
];
const CX = 520, CY = 330;

export const MiqatInfo: React.FC<{ width: number; pinsAt: number[]; makaniAt: number; zamaniAt: number }> = ({ width, pinsAt, makaniAt, zamaniAt }) => {
  const f = useCurrentFrame();
  let cur = -1; pinsAt.forEach((t, i) => { if (f >= t) cur = i; });
  const card = (at: number, icon: string, h: string, sub: string, pts: string[]) => {
    const p = inP(f, at, 16); const on = f >= at;
    return (
      <Glass active={on} glow={C.gold} style={{ ...reveal(Math.max(0.25, p)), padding: '18px 22px', gap: 8, opacity: on ? 1 : 0.35 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <span style={{ font: `800 34px/1 ${F.disp}`, color: C.gold }}>{icon}</span>
          <div><div style={{ font: `800 30px/1.1 ${F.disp}`, color: '#fff' }}>{h}</div><div style={{ font: `700 14px/1.3 ${F.hud}`, letterSpacing: '.16em', color: C.emer, textTransform: 'uppercase' }}>{sub}</div></div>
        </div>
        {pts.map((t) => <div key={t} style={{ font: `500 21px/1.35 ${F.sans}`, color: C.ink }}>◆ {t}</div>)}
      </Glass>
    );
  };
  return (
    <div style={{ width, display: 'flex', gap: 34 }}>
      <div style={{ width: 640, flex: 'none', display: 'flex', flexDirection: 'column', gap: 16 }}>
        <div style={reveal(inP(f, 0, 14))}><Hud>Info Miqat · Wajib Umrah</Hud></div>
        <div style={reveal(inP(f, 4, 16))}><SheenTitle size={50}>Miqat: masa & tempat berniat ihram</SheenTitle></div>
        <div style={{ ...reveal(inP(f, 10, 16)), font: `500 22px/1.4 ${F.sans}`, color: C.mut }}>Bahasa: <b style={{ color: C.gold }}>waktu</b>. Istilah: ketentuan masa atau tempat untuk berniat ihram haji atau umrah.</div>
        {card(makaniAt, '⌖', 'Miqat Makani', 'Ketentuan tempat', ['Sempadan tempat terakhir bagi jemaah dari luar Makkah untuk berniat ihram', 'Lokasi ditentukan mengikut arah jemaah datang'])}
        {card(zamaniAt, '⌛', 'Miqat Zamani', 'Ketentuan masa', ['Umrah: sepanjang tahun, selain masa seseorang berihram haji'])}
      </div>
      <Glass style={{ flex: 1, padding: 0, overflow: 'hidden', ...reveal(inP(f, 8, 18)) }}>
        <svg viewBox="0 0 1000 640" width="100%" height="100%" style={{ position: 'absolute', inset: 0 }}>
          {[90, 180, 270, 360].map((r) => <circle key={r} cx={CX} cy={CY} r={r} fill="none" stroke="rgba(46,242,176,.18)" strokeDasharray="4 8" />)}
          <line x1={CX} y1={CY} x2={CX + 380 * Math.cos(f / 30)} y2={CY + 380 * Math.sin(f / 30)} stroke="rgba(46,242,176,.35)" strokeWidth={3} />
          <circle cx={CX} cy={CY} r={18} fill={C.gold} />
          <text x={CX} y={CY + 48} textAnchor="middle" fill={C.gold} fontFamily={F.hud} fontSize={22} fontWeight={700} letterSpacing={4}>MAKKAH</text>
          {MQ.map((m, i) => {
            const s = Math.min(1, pop(f, pinsAt[i])); const act = i === cur;
            const ring = ((f - pinsAt[i]) % 40) / 40;
            return (
              <g key={m.n} opacity={s} transform={`translate(${m.x} ${m.y}) scale(${0.6 + 0.4 * s})`}>
                <line x1={0} y1={0} x2={(CX - m.x) * 0.15} y2={(CY - m.y) * 0.15} stroke={C.gold} strokeOpacity={0.4} />
                {act && <circle r={14 + ring * 30} fill="none" stroke={C.gold} strokeWidth={3} opacity={1 - ring} />}
                <circle r={13} fill={act ? C.gold : C.emer2} stroke="#fff" strokeWidth={2} />
                <text x={0} y={-24} textAnchor="middle" fill={act ? '#fff' : C.mut} fontFamily={F.disp} fontWeight={700} fontSize={act ? 22 : 18}>{m.n.split(' (')[0]}</text>
                {m.km && <text x={0} y={38} textAnchor="middle" fill={C.gold} fontFamily={F.hud} fontWeight={700} fontSize={18}>{m.km}</text>}
              </g>
            );
          })}
          <text x={980} y={625} textAnchor="end" fill={C.mut} fontSize={15} fontFamily={F.sans}>Ilustrasi arah · bukan skala sebenar</text>
        </svg>
        {cur >= 0 && (
          <div style={{ position: 'absolute', right: 20, bottom: 40, width: 300, borderRadius: '150px 150px 18px 18px', overflow: 'hidden', border: `2px solid ${C.gold}`, boxShadow: '0 0 40px rgba(242,196,109,.3)', background: '#081131', opacity: inP(f, pinsAt[cur], 10) }}>
            <Img src={staticFile(`img/${MQ[cur].img}`)} style={{ width: '100%', height: 230, objectFit: 'cover', objectPosition: '50% 60%', transform: `scale(${1.1 - interpolate(f - pinsAt[cur], [0, 60], [0, 0.1], { extrapolateRight: 'clamp' })})` }} />
            <div style={{ padding: '10px 14px' }}>
              <div style={{ font: `800 19px/1.2 ${F.disp}`, color: '#fff' }}>{MQ[cur].n}</div>
              <div style={{ font: `500 16px/1.3 ${F.sans}`, color: C.mut }}>{MQ[cur].d}</div>
            </div>
          </div>
        )}
      </Glass>
    </div>
  );
};
