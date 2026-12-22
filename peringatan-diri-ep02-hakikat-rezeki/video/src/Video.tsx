import React from 'react';
import { AbsoluteFill, Img, OffthreadVideo, Audio, interpolate, staticFile, useVideoConfig } from 'remotion';
import { AYAT, BLESSINGS, BLESSING_END, BLESSING_SUMMARY, KEYWORDS, QURAN_SECTION, RAZZAQ, SCENES, SUBS, DURATION_S } from './data';
import { EMERALD_DEEP, GOLD, GOLD_LIGHT, GoldParticles, Medallion, Ornament, StudioBackground, easeOut, goldText, useFade, useT } from './ui';

const PANEL = { x: 50, y: 285, size: 980 };
const arabicDigits = (n: number) => String(n).replace(/\d/g, (d) => '٠١٢٣٤٥٦٧٨٩'[Number(d)]);

/* ---------- Avatar (video lip-sync atau foto sandaran) ---------- */
const AvatarPanel: React.FC<{ hasVideo: boolean }> = ({ hasVideo }) => {
  const t = useT();
  const scene = SCENES.find((s) => t >= s.start && t < s.end) ?? SCENES[SCENES.length - 1];
  const p = (t - scene.start) / (scene.end - scene.start);
  // Push-in perlahan setiap babak; close-up lebih rapat untuk babak 1 & 7
  const zoomTo = scene.id === 1 || scene.id === 7 ? 1.2 : scene.id === 6 ? 1.06 : 1.1;
  const zoomFrom = scene.id === 1 ? 1.0 : scene.id === 7 ? 1.06 : 1.02;
  const scale = interpolate(p, [0, 1], [zoomFrom, zoomTo], { easing: easeOut });
  // Babak 06: malapkan avatar semasa ayat dipaparkan
  const dim = interpolate(t, [64.4, 65.4, 85.6, 86.5], [1, 0.28, 0.28, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const outro = interpolate(t, [118.2, 119.4], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const intro = interpolate(t, [0, 1.2], [0, 1], { extrapolateRight: 'clamp' });
  const media: React.CSSProperties = {
    width: '100%',
    height: '100%',
    objectFit: 'cover',
    transform: `scale(${scale})`,
    transformOrigin: '52% 30%',
    filter: `brightness(${dim}) saturate(${0.92 + 0.1 * dim}) contrast(1.05) sepia(0.08)`,
  };
  return (
    <div
      style={{
        position: 'absolute',
        left: PANEL.x,
        top: PANEL.y,
        width: PANEL.size,
        height: PANEL.size,
        borderRadius: 34,
        overflow: 'hidden',
        opacity: Math.min(outro, intro),
        boxShadow: `0 30px 80px rgba(0,0,0,0.6), 0 0 0 3px ${GOLD}, 0 0 0 9px rgba(212,175,55,0.18)`,
      }}
    >
      {hasVideo ? <OffthreadVideo src={staticFile('media/avatar.mp4')} muted style={media} /> : <Img src={staticFile('media/rujukan-watak.jpg')} style={media} />}
      {/* Gred warna hangat & bayang bawah untuk teks */}
      <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(20,60,40,0.25) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 55%, rgba(3,19,13,0.88) 100%)' }} />
      <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(70% 60% at 50% 35%, rgba(255,200,120,0.10), rgba(0,0,0,0) 70%)', mixBlendMode: 'screen' }} />
    </div>
  );
};

/* ---------- Kepala siri ---------- */
const Header: React.FC = () => {
  const o = useFade(0.3, 118.6, 0.8, 0.8);
  return (
    <div style={{ position: 'absolute', top: 92, width: '100%', textAlign: 'center', opacity: o }}>
      <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 46, letterSpacing: 14, ...goldText }}>PERINGATAN DIRI</div>
      <Ornament width={420} />
      <div style={{ fontFamily: 'Cinzel', fontWeight: 600, fontSize: 24, letterSpacing: 10, color: GOLD_LIGHT, opacity: 0.85, marginTop: 6 }}>EPISOD 02 · HAKIKAT REZEKI</div>
    </div>
  );
};

/* ---------- Tajuk pembuka (Babak 01) ---------- */
const OpeningTitle: React.FC = () => {
  const t = useT();
  const o = useFade(0.2, 7.4, 0.9, 0.9);
  const rise = interpolate(t, [0.2, 1.6], [40, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeOut });
  const spacing = interpolate(t, [0.2, 3], [30, 8], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeOut });
  return (
    <div style={{ position: 'absolute', top: PANEL.y + 640, width: '100%', textAlign: 'center', opacity: o, transform: `translateY(${rise}px)` }}>
      <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 92, letterSpacing: spacing, ...goldText }}>HAKIKAT</div>
      <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 120, letterSpacing: spacing, marginTop: -10, ...goldText }}>REZEKI</div>
    </div>
  );
};

/* ---------- Kata kunci kinetik ---------- */
const Keywords: React.FC = () => {
  const t = useT();
  const active = KEYWORDS.filter((k) => t >= k.start - 0.1 && t <= k.end + 0.1);
  if (!active.length) return null;
  const numbered = active.some((k) => k.num);
  return (
    <div style={{ position: 'absolute', top: PANEL.y + PANEL.size - (numbered ? 300 : 330), width: '100%', display: 'flex', flexDirection: numbered ? 'row' : 'column', justifyContent: 'center', alignItems: 'center', gap: numbered ? 26 : 10 }}>
      {active.map((k) => {
        const o = interpolate(t, [k.start, k.start + 0.5, k.end - 0.4, k.end], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
        const y = interpolate(t, [k.start, k.start + 0.7], [26, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeOut });
        const blur = interpolate(t, [k.start, k.start + 0.5], [8, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
        if (k.num)
          return (
            <div key={k.text} style={{ opacity: o, transform: `translateY(${y}px)`, filter: `blur(${blur}px)`, width: 270, height: 200, borderRadius: 24, border: `2px solid ${GOLD}`, background: 'rgba(3,19,13,0.72)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
              <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 40, color: GOLD_LIGHT, opacity: 0.8 }}>{k.num}</div>
              <div style={{ width: 70, height: 2, background: GOLD, margin: '10px 0' }} />
              <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 52, letterSpacing: 4, ...goldText }}>{k.text}</div>
            </div>
          );
        return (
          <div key={k.text} style={{ opacity: o, transform: `translateY(${y}px)`, filter: `blur(${blur}px)`, fontFamily: 'Cinzel', fontWeight: 700, fontSize: k.big ? 56 : 50, letterSpacing: 5, textAlign: 'center', padding: '0 40px', ...goldText }}>
            {k.text}
          </div>
        );
      })}
    </div>
  );
};

/* ---------- Senarai nikmat (Babak 03) ---------- */
const Blessings: React.FC = () => {
  const t = useT();
  const wrap = useFade(26.0, BLESSING_END, 0.4, 0.6);
  if (t < 26 || t > BLESSING_END) return null;
  const sumO = interpolate(t, [BLESSING_SUMMARY.start, BLESSING_SUMMARY.start + 0.8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <div style={{ position: 'absolute', top: PANEL.y + 430, left: 0, width: 1080, opacity: wrap }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 16, padding: '0 90px', opacity: 1 - sumO * 0.35 }}>
        {BLESSINGS.map((b) => {
          const o = interpolate(t, [b.t, b.t + 0.45], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          const s = interpolate(t, [b.t, b.t + 0.6], [0.85, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeOut });
          return (
            <div key={b.text} style={{ opacity: o, transform: `scale(${s})`, padding: '14px 26px', borderRadius: 999, border: `2px solid ${GOLD}`, background: 'rgba(3,19,13,0.74)', fontFamily: 'Cinzel', fontWeight: 700, fontSize: 34, letterSpacing: 3, color: GOLD_LIGHT }}>
              {b.text}
            </div>
          );
        })}
      </div>
      <div style={{ marginTop: 34, textAlign: 'center', opacity: sumO, transform: `translateY(${(1 - sumO) * 20}px)`, fontFamily: 'Cinzel', fontWeight: 700, fontSize: 50, letterSpacing: 4, padding: '0 50px', ...goldText }}>
        {BLESSING_SUMMARY.text}
      </div>
    </div>
  );
};

/* ---------- Ayat al-Quran (Babak 06) — paparan senyap ---------- */
const QuranVerses: React.FC = () => {
  const t = useT();
  if (t < QURAN_SECTION.start - 0.5 || t > QURAN_SECTION.end + 0.5) return null;
  const refO = useFadeInline(t, 65.0, 107.6);
  return (
    <>
      {AYAT.map((a) => {
        const o = interpolate(t, [a.start, a.start + 1.0, a.end - 0.8, a.end], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
        const y = interpolate(t, [a.start, a.start + 1.4], [24, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeOut });
        if (o <= 0) return null;
        return (
          <div key={a.no} style={{ position: 'absolute', top: PANEL.y + 230, left: PANEL.x + 40, width: PANEL.size - 80, textAlign: 'center', opacity: o, transform: `translateY(${y}px)` }}>
            <div dir="rtl" lang="ar" style={{ fontFamily: 'Amiri Quran', fontSize: 72, lineHeight: 2.0, color: '#FFFDF4', textShadow: `0 0 28px rgba(212,175,55,0.55), 0 4px 12px rgba(0,0,0,0.8)` }}>
              {a.text} <span style={{ color: GOLD_LIGHT }}>﴿{arabicDigits(a.no)}﴾</span>
            </div>
            <div style={{ marginTop: 26, fontFamily: 'Cinzel', fontWeight: 600, fontSize: 30, letterSpacing: 6, color: GOLD_LIGHT }}>AYAT {a.no}</div>
          </div>
        );
      })}
      {/* Rujukan */}
      <div style={{ position: 'absolute', top: PANEL.y + 40, width: '100%', textAlign: 'center', opacity: refO }}>
        <div style={{ display: 'inline-block', padding: '12px 30px', borderRadius: 999, background: 'rgba(3,19,13,0.75)', border: `1.5px solid ${GOLD}`, fontFamily: 'Playfair Display', fontStyle: 'italic', fontSize: 34, color: GOLD_LIGHT }}>
          Surah az-Zariyat (51): 56–58
        </div>
      </div>
      <Razzaq />
    </>
  );
};
const useFadeInline = (t: number, s: number, e: number) =>
  interpolate(t, [s, s + 1, e - 0.8, e], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

const Razzaq: React.FC = () => {
  const t = useT();
  const o = useFadeInline(t, RAZZAQ.start, RAZZAQ.end);
  if (o <= 0) return null;
  const glow = 0.5 + 0.5 * Math.sin((t - RAZZAQ.start) * 2.2);
  return (
    <div style={{ position: 'absolute', top: PANEL.y + PANEL.size - 340, width: '100%', textAlign: 'center', opacity: o }}>
      <div dir="rtl" lang="ar" style={{ fontFamily: 'Amiri Quran', fontSize: 150, lineHeight: 1.6, ...goldText, filter: `drop-shadow(0 0 ${18 + glow * 22}px rgba(243,223,162,0.7))` }}>
        {RAZZAQ.ar}
      </div>
      <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 46, letterSpacing: 4, marginTop: -6, ...goldText }}>{RAZZAQ.ms}</div>
    </div>
  );
};

/* ---------- Sari kata BM ---------- */
const HIGHLIGHT = /^(rezeki|allah|allah,|allah\.|rezeki,|rezeki\.)$/i;
const Subtitles: React.FC = () => {
  const t = useT();
  const cue = SUBS.find((c) => t >= c.start - 0.05 && t <= c.end + 0.25);
  if (!cue) return null;
  const o = interpolate(t, [cue.start - 0.05, cue.start + 0.2, cue.end, cue.end + 0.25], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <div style={{ position: 'absolute', top: PANEL.y + PANEL.size + 46, left: 60, width: 960, textAlign: 'center', opacity: o }}>
      {cue.lines.filter(Boolean).map((line, i) => (
        <div key={i} style={{ fontFamily: 'Inter', fontWeight: 700, fontSize: 44, lineHeight: 1.32, color: '#FFFFFF', textShadow: '0 3px 10px rgba(0,0,0,0.85)' }}>
          {line!.split(' ').map((w, j) => (
            <span key={j} style={{ color: HIGHLIGHT.test(w.replace(/["']/g, '')) ? GOLD_LIGHT : '#FFFFFF' }}>
              {w}{' '}
            </span>
          ))}
        </div>
      ))}
    </div>
  );
};

/* ---------- Kad penutup ---------- */
export const ClosingCard: React.FC<{ startAt?: number }> = ({ startAt = 118.6 }) => {
  const t = useT();
  const o = interpolate(t, [startAt, startAt + 1.2], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const fadeOut = interpolate(t, [DURATION_S - 0.8, DURATION_S], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const rise = interpolate(t, [startAt, startAt + 1.6], [30, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeOut });
  if (o <= 0) return null;
  return (
    <AbsoluteFill style={{ opacity: o * fadeOut, alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ position: 'absolute', top: 360, left: 0, width: 1080, display: 'flex', justifyContent: 'center' }}>
        <Medallion size={720} rotate={(t - startAt) * 6} opacity={0.32} />
      </div>
      <div style={{ textAlign: 'center', transform: `translateY(${rise}px)`, marginTop: -60 }}>
        <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 62, letterSpacing: 14, ...goldText }}>PERINGATAN DIRI</div>
        <Ornament width={520} />
        <div style={{ fontFamily: 'Cinzel', fontWeight: 700, fontSize: 104, letterSpacing: 6, marginTop: 14, ...goldText }}>HAKIKAT REZEKI</div>
        <div style={{ marginTop: 70, fontFamily: 'Inter', fontWeight: 700, fontSize: 40, color: '#FFFFFF' }}>Datuk Wira Dr. Khairuddin at-Takiri</div>
        <div style={{ marginTop: 12, fontFamily: 'Inter', fontWeight: 500, fontSize: 32, color: GOLD_LIGHT, letterSpacing: 3 }}>22 Disember 2026</div>
        <div style={{ marginTop: 70, fontFamily: 'Playfair Display', fontStyle: 'italic', fontSize: 46, color: GOLD_LIGHT }}>"Mengingatkan Diri, Menghidupkan Hati."</div>
      </div>
      <div style={{ position: 'absolute', bottom: 300, width: '100%', textAlign: 'center', fontFamily: 'Inter', fontWeight: 500, fontSize: 24, color: 'rgba(255,255,255,0.6)' }}>
        Visual dan penyampaian AI berdasarkan penulisan asal.
      </div>
    </AbsoluteFill>
  );
};

/* ---------- Komposisi utama ---------- */
export const HakikatRezeki: React.FC<{ hasVideo: boolean }> = ({ hasVideo }) => {
  const t = useT();
  const { fps } = useVideoConfig();
  const inQuran = t > QURAN_SECTION.start && t < QURAN_SECTION.end;
  const warmth = interpolate(t, [0, 60, 110, 125], [0.3, 0.6, 0.9, 1]);
  return (
    <AbsoluteFill style={{ backgroundColor: EMERALD_DEEP }}>
      <StudioBackground warmth={warmth} />
      <GoldParticles intensity={inQuran ? 0.45 : 1} />
      <AvatarPanel hasVideo={hasVideo} />
      <Header />
      <OpeningTitle />
      <Keywords />
      <Blessings />
      <QuranVerses />
      <Subtitles />
      <ClosingCard />
      <Audio src={staticFile('media/vo-master.wav')} />
      <Audio src={staticFile('media/pad.wav')} volume={0.9} />
      {/* kosmetik: grain halus */}
      <AbsoluteFill style={{ pointerEvents: 'none', opacity: 0.05, background: `repeating-radial-gradient(circle at ${(t * fps * 37) % 100}% ${(t * fps * 53) % 100}%, #fff 0 1px, transparent 1px 3px)` }} />
    </AbsoluteFill>
  );
};
