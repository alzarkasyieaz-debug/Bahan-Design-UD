import React from 'react';
import { AbsoluteFill, useCurrentFrame, interpolate } from 'remotion';
import { C, F } from '../theme';
import { Hud, Glass, CatBadge } from '../components/UI';
import { inP, reveal } from '../components/anim';
import { Khatam } from '../components/Background';
import { NIAT_AR } from '../data/episode';

/** LAYOUT F — Lafaz niat: tipografi Arab elegan, pendedahan berperingkat mengikut bacaan.
 *  `wordTimes` = bingkai (relatif) setiap perkataan dibaca. Teks tidak diubah. */
export const NiatArabic: React.FC<{ wordTimes: number[]; wordTimes2?: number[] }> = ({ wordTimes, wordTimes2 = [] }) => {
  const f = useCurrentFrame();
  const words = NIAT_AR.split(' ');
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <Khatam size={760} color={C.gold} style={{ left: 580, top: 120 }} opacity={0.22} speed={0.08} />
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 34, marginTop: -40 }}>
        <div style={reveal(inP(f, 0, 14))}><Hud color={C.gold}>Lafaz Niat Umrah · Rukun 1</Hud></div>
        <div dir="rtl" style={{ display: 'flex', gap: 26, font: `700 96px/1.7 ${F.ar}`, direction: 'rtl' }}>
          {words.map((w, i) => {
            const at = wordTimes[i] ?? i * 10; const p = inP(f, at, 10);
            const win = (arr: number[]) => arr[i] !== undefined && f >= arr[i] && f < (arr[i + 1] ?? arr[i] + 18) + 4;
            const lit = win(wordTimes) || win(wordTimes2);
            return <span key={i} style={{ color: lit ? '#fff' : C.gold, opacity: 0.15 + 0.85 * p, textShadow: lit ? `0 0 30px ${C.gold}, 0 0 60px ${C.gold}88` : '0 0 20px rgba(242,196,109,.25)', transform: `translateY(${(1 - p) * 20}px)`, display: 'inline-block' }}>{w}</span>;
          })}
        </div>
        <div style={{ width: interpolate(f, [10, 60], [0, 900], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }), height: 2, background: `linear-gradient(90deg,transparent,${C.gold},transparent)` }} />
        <div style={{ ...reveal(inP(f, 20, 16)), font: `500 22px/1.3 ${F.hud}`, letterSpacing: '.2em', color: C.mut, textTransform: 'uppercase' }}>Teks Arab disalin daripada slaid kursus · niat di dalam hati, lafaz membantu</div>
      </div>
    </AbsoluteFill>
  );
};

/** Perbandingan animasi Rukun vs Wajib (berdasarkan legenda slaid 12) */
export const Compare: React.FC<{ rukunAt: number; wajibAt: number; width: number }> = ({ rukunAt, wajibAt, width }) => {
  const f = useCurrentFrame();
  const Col: React.FC<{ c: 'rukun' | 'wajib'; at: number; head: string; list: string; res: string }> = ({ c, at, head, list, res }) => {
    const p = inP(f, at, 18); const col = c === 'rukun' ? C.rukun : C.wajib;
    return (
      <Glass active glow={col} style={{ flex: 1, ...reveal(p), padding: '30px 34px', gap: 18, transform: `${reveal(p).transform} perspective(900px) rotateY(${(1 - p) * (c === 'rukun' ? 18 : -18)}deg)` }}>
        <CatBadge c={c} size={22} />
        <div style={{ font: `800 58px/1.05 ${F.disp}`, color: '#fff' }}>{head}</div>
        <div style={{ font: `600 26px/1.4 ${F.sans}`, color: C.mut }}>{list}</div>
        <div style={{ marginTop: 'auto', padding: '16px 20px', borderRadius: 14, background: `${col}22`, border: `1.5px solid ${col}`, font: `700 30px/1.25 ${F.disp}`, color: '#fff' }}>Jika ditinggalkan → <span style={{ color: c === 'rukun' ? C.bad : C.gold }}>{res}</span></div>
      </Glass>
    );
  };
  return (
    <div style={{ width, display: 'flex', flexDirection: 'column', gap: 24 }}>
      <div style={reveal(inP(f, 0, 14))}><Hud>Dua perkara yang perlu dibezakan</Hud></div>
      <div style={{ display: 'flex', gap: 30, height: 560, alignItems: 'stretch' }}>
        <Col c="rukun" at={rukunAt} head="Rukun Umrah" list="Niat ihram umrah · Tawaf · Sa‘ie · Tahallul · Tertib" res="umrah tidak sah" />
        <div style={{ alignSelf: 'center', font: `800 46px/1 ${F.disp}`, color: C.gold, opacity: inP(f, wajibAt, 12) }}>VS</div>
        <Col c="wajib" at={wajibAt} head="Wajib Umrah" list="Berniat ihram di miqat · Menjaga larangan ihram" res="dikenakan dam" />
      </div>
    </div>
  );
};

/** LAYOUT F — Dalil: terjemahan seperti dalam slaid kursus (Hukum & Dalil), didedahkan mengikut bacaan.
 *  Teks Arab ayat TIDAK dipaparkan kerana tiada dalam bahan slaid asal (perlu semakan & kelulusan). */
export const DalilScene: React.FC<{ recite: [number, number]; words: number[] }> = ({ recite, words }) => {
  const f = useCurrentFrame();
  const W = ['“…dan', 'sempurnakanlah', 'ibadah', 'haji', 'dan', 'umrah', 'kerana', 'Allah', 'SWT.”'];
  const rec = f >= recite[0] && f < recite[1];
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <Khatam size={820} color={C.gold} style={{ left: 550, top: 90 }} opacity={0.2} speed={0.06} />
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30, width: 1500, marginTop: -60 }}>
        <div style={reveal(inP(f, 0, 14))}><Hud color={C.gold}>Firman Allah SWT</Hud></div>
        <div style={{ height: 40, display: 'flex', alignItems: 'center', gap: 12, opacity: rec ? 1 : 0.0, font: `700 20px/1 ${F.hud}`, letterSpacing: '.2em', color: C.emer }}>
          <span style={{ width: 14, height: 14, borderRadius: 7, background: C.emer, boxShadow: `0 0 ${10 + 8 * Math.sin(f / 4)}px ${C.emer}` }} />BACAAN AYAT AL-QURAN
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '6px 20px', font: `700 72px/1.3 ${F.disp}`, textAlign: 'center' }}>
          {W.map((w, i) => { const at = words[Math.min(i, words.length - 1)] + (i >= words.length ? (i - words.length + 1) * 6 : 0); const p = inP(f, at, 10);
            return <span key={i} style={{ color: ['sempurnakanlah', 'haji', 'umrah'].includes(w) ? C.gold : '#fff', opacity: 0.12 + 0.88 * p, transform: `translateY(${(1 - p) * 18}px)`, filter: `blur(${(1 - p) * 6}px)`, display: 'inline-block' }}>{w}</span>; })}
        </div>
        <div style={{ width: interpolate(f, [10, 60], [0, 700], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }), height: 2, background: `linear-gradient(90deg,transparent,${C.gold},transparent)` }} />
        <div style={{ ...reveal(inP(f, words[words.length - 1] ?? 30, 16)), font: `700 30px/1 ${F.hud}`, letterSpacing: '.2em', color: C.gold }}>SURAH AL-BAQARAH : 196</div>
      </div>
    </AbsoluteFill>
  );
};
