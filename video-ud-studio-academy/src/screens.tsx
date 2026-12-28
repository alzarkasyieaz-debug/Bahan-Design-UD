import React from 'react';
import { Img, staticFile } from 'remotion';
import { C, goldText, lerp } from './theme';
import { Icon, Motif, Spark } from './ui';

/* ---------- Bahagian kecil antara muka (warna & bentuk ikut UD Studio 2.0) ---------- */
const Panel: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ background: 'linear-gradient(145deg,#3a1420,#240e17)', border: `1px solid #6b3441`, borderRadius: 18, padding: 18, ...style }}>{children}</div>
);
const Kicker: React.FC<{ children: React.ReactNode; s?: number }> = ({ children, s = 10.5 }) => (
  <div style={{ fontSize: s, letterSpacing: '.15em', fontWeight: 700, color: '#e5bf87' }}>{children}</div>
);
const Bar: React.FC<{ v: number; h?: number }> = ({ v, h = 9 }) => (
  <div style={{ height: h, borderRadius: h, background: '#1c0810', overflow: 'hidden' }}>
    <div style={{ height: '100%', width: `${v * 100}%`, borderRadius: h, background: 'linear-gradient(90deg,#ffe6ae,#e8b265)' }} />
  </div>
);
const Skel: React.FC<{ w: number | string; o?: number; h?: number; g?: boolean }> = ({ w, o = 0.4, h = 7, g }) => (
  <div style={{ width: w, height: h, borderRadius: h, background: g ? C.gold : C.dim, opacity: o }} />
);
const Ring: React.FC<{ v: number; s: number; w?: number; fs: number }> = ({ v, s, w = 10, fs }) => {
  const r = (s - w) / 2, c = 2 * Math.PI * r;
  return (
    <div style={{ width: s, height: s, position: 'relative', flex: 'none' }}>
      <svg width={s} height={s} style={{ transform: 'rotate(-90deg)' }}>
        <circle cx={s / 2} cy={s / 2} r={r} fill="none" stroke="#7a3a48" strokeWidth={w} />
        <circle cx={s / 2} cy={s / 2} r={r} fill="none" stroke="#f7cf86" strokeWidth={w} strokeLinecap="round" strokeDasharray={`${c * v} ${c}`} />
      </svg>
      <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', fontWeight: 800, fontSize: fs }}>{Math.round(v * 100)}%</div>
    </div>
  );
};
const Hero: React.FC<{ children: React.ReactNode; style?: React.CSSProperties; motif?: number }> = ({ children, style, motif = 190 }) => (
  <div style={{ position: 'relative', overflow: 'hidden', borderRadius: 19, border: `1px solid ${C.lineGold}`, background: 'linear-gradient(120deg,#6b1c2e,#3b1120 78%)', padding: 20, ...style }}>
    <Motif size={motif} style={{ position: 'absolute', right: -motif * 0.4, top: '50%', marginTop: -motif / 2, opacity: 0.6 }} />
    <div style={{ position: 'relative' }}>{children}</div>
  </div>
);
const Thumb: React.FC<{ h: number; s: number }> = ({ h, s }) => (
  <div style={{ height: h, position: 'relative', overflow: 'hidden', background: 'linear-gradient(140deg,#7a2438,#451322)', display: 'grid', placeItems: 'center' }}>
    <svg viewBox="0 0 100 50" preserveAspectRatio="none" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}>
      <path d="M0 40C18 40 24 30 40 32S66 20 78 16 92 8 100 10V50H0z" fill="#a4485a" opacity=".38" />
    </svg>
    <Icon n="play" s={s} c={C.goldLit} w={1} />
  </div>
);

/* ---------- Skrin telefon (lebar logik 390) ---------- */
const AppBar = () => (
  <div style={{ display: 'flex', alignItems: 'center', gap: 11, padding: '0 20px', height: 58 }}>
    <div style={{ width: 54, height: 38, borderRadius: 9, background: '#fffdf9', display: 'grid', placeItems: 'center' }}>
      <Img src={staticFile('img/udc-logo.png')} style={{ width: 47, height: 32, objectFit: 'contain' }} />
    </div>
    <div style={{ fontWeight: 700, fontSize: 18, letterSpacing: '-.03em' }}>UD Studio Academy</div>
    <div style={{ marginLeft: 'auto', width: 34, height: 34, borderRadius: 11, border: '1px solid #b98a50', background: '#44202a', display: 'grid', placeItems: 'center' }}><Spark s={15} /></div>
  </div>
);
const TabBar: React.FC<{ on: number }> = ({ on }) => (
  <div style={{ position: 'absolute', left: 14, right: 14, bottom: 20, height: 68, borderRadius: 24, background: '#2b0f19f5', border: '1px solid #6b3441', display: 'flex', alignItems: 'center', justifyContent: 'space-around' }}>
    {['home', 'layers', 'bolt', 'chart'].map((n, i) => (
      <div key={n} style={{ width: 52, height: 46, borderRadius: 15, display: 'grid', placeItems: 'center', background: i === on ? 'linear-gradient(140deg,#7d2a3c,#531828)' : 'none', border: i === on ? '1px solid #b98a50' : '1px solid transparent' }}>
        <Icon n={n} s={24} c={i === on ? C.goldLit : '#c9a6ab'} />
      </div>
    ))}
  </div>
);
const Body: React.FC<{ on: number; children: React.ReactNode; scroll?: number }> = ({ on, children, scroll = 0 }) => (
  <div style={{ position: 'absolute', inset: 0, overflow: 'hidden' }}>
    <div style={{ position: 'absolute', top: 116, left: 0, right: 0, bottom: 0, overflow: 'hidden' }}>
      <div style={{ padding: '6px 18px 0', display: 'grid', gap: 14, transform: `translateY(${-scroll}px)` }}>{children}</div>
    </div>
    <div style={{ position: 'absolute', top: 56, left: 0, right: 0 }}><AppBar /></div>
    <TabBar on={on} />
  </div>
);

const Row: React.FC<{ i: number; done?: boolean; now?: number }> = ({ i, done, now = 0 }) => (
  <div style={{ display: 'flex', alignItems: 'center', gap: 14, borderRadius: 16, border: `1px solid ${now > 0 ? `rgba(242,198,128,${now})` : '#6b3441'}`, background: now > 0 ? `linear-gradient(120deg,rgba(122,36,56,${0.5 + now * 0.5}),#331019)` : 'linear-gradient(145deg,#35131f,#240e17)', padding: 11 }}>
    <div style={{ width: 84, borderRadius: 11, overflow: 'hidden', flex: 'none' }}><Thumb h={60} s={24} /></div>
    <div style={{ display: 'grid', gap: 9, flex: 1 }}>
      <div style={{ fontWeight: 700, fontSize: 17 }}>Modul {i}</div>
      <Skel w="82%" g o={0.6} />
      <Skel w="52%" o={0.3} />
    </div>
    <div style={{ width: 30, height: 30, borderRadius: '50%', border: `1.500px solid ${done ? C.gold : '#8d5460'}`, background: done ? C.gold : 'none', display: 'grid', placeItems: 'center' }}>
      {done ? <Icon n="check" s={18} w={3} c="#4a1221" /> : null}
    </div>
  </div>
);

export const ScreenHome: React.FC<{ p?: number; scroll?: number }> = ({ p = 0.7, scroll = 0 }) => (
  <Body on={0} scroll={scroll}>
    <Hero>
      <Kicker>KEMAJUAN PEMBELAJARAN</Kicker>
      <div style={{ display: 'flex', alignItems: 'center', gap: 18, marginTop: 12 }}>
        <Ring v={p} s={104} fs={23} />
        <div style={{ flex: 1, display: 'grid', gap: 10 }}>
          <div style={{ fontWeight: 800, fontSize: 32, letterSpacing: '-.03em', color: '#fff3dc' }}>30 hari</div>
          <Bar v={p} />
        </div>
      </div>
    </Hero>
    <div style={{ fontWeight: 700, fontSize: 19, marginTop: 4 }}>Sambung belajar</div>
    <Row i={1} done /><Row i={2} done /><Row i={3} now={0.9} /><Row i={4} /><Row i={5} /><Row i={6} /><Row i={7} />
  </Body>
);

export const ScreenAccess: React.FC<{ days?: number; ok?: boolean }> = ({ days = 30, ok }) => (
  <Body on={0}>
    <Hero motif={210}>
      <Kicker>AKSES PESERTA</Kicker>
      <div style={{ fontWeight: 800, fontSize: 28, lineHeight: 1.14, letterSpacing: '-.035em', color: '#fff3dc', marginTop: 10 }}>Belajar. Praktik.<br />Berkembang.</div>
    </Hero>
    <Panel>
      <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between' }}>
        <div style={{ fontSize: 16, fontWeight: 600, color: C.dim }}>Baki akses</div>
        <div style={{ fontWeight: 800, fontSize: 30, letterSpacing: '-.03em', fontVariantNumeric: 'tabular-nums', ...goldText }}>{days} hari</div>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(6,1fr)', gap: 9, marginTop: 14 }}>
        {Array.from({ length: 30 }, (_, i) => (
          <div key={i} style={{ height: 36, borderRadius: 10, display: 'grid', placeItems: 'center', fontWeight: 700, fontSize: 14, border: `1px solid ${i < days ? '#ffe2a2' : '#6b3441'}`, color: i < days ? '#4a1221' : '#a87a83', background: i < days ? 'linear-gradient(160deg,#ffe9b8,#e6b061)' : '#1e0a11' }}>{i + 1}</div>
        ))}
      </div>
    </Panel>
    {ok ? (
      <Panel style={{ display: 'flex', alignItems: 'center', gap: 14, borderColor: C.gold }}>
        <div style={{ width: 42, height: 42, borderRadius: '50%', background: 'linear-gradient(160deg,#ffe9b8,#e6b061)', display: 'grid', placeItems: 'center' }}><Icon n="check" s={25} w={3} c="#4a1221" /></div>
        <div><div style={{ fontWeight: 700, fontSize: 18 }}>Akses aktif</div><div style={{ fontSize: 14.5, color: C.dim, fontWeight: 500, marginTop: 2 }}>Kelas: Claude AI</div></div>
      </Panel>
    ) : null}
  </Body>
);

export const ScreenModules: React.FC<{ t?: number }> = ({ t = 99 }) => (
  <Body on={1}>
    <div>
      <div style={{ fontWeight: 800, fontSize: 27, letterSpacing: '-.035em' }}>Modul latihan</div>
      <div style={{ fontSize: 15, color: C.dim, marginTop: 5, fontWeight: 500 }}>Langkah demi langkah yang mudah diikuti</div>
    </div>
    {[1, 2, 3, 4, 5, 6].map((i) => {
      const at = 6 + i * 6;
      const done = i <= 3 && t >= at;
      return <Row key={i} i={i} done={done} now={i === 4 ? lerp(t, 26, 34, 0, 0.95) : 0} />;
    })}
  </Body>
);

/** Tajuk prompt sebenar daripada koleksi Academy. Isi prompt tidak didedahkan. */
const PROMPTS = ['Copywriting AIDA', 'Hook video pendek', 'Kalendar pemasaran 7 hari', 'Analisis iklan', 'Brand Voice'];
export const ScreenPrompts: React.FC<{ t?: number }> = ({ t = 99 }) => {
  const press = lerp(t, 13, 16, 0, 1) - lerp(t, 16, 21, 0, 1);
  const copied = t >= 16;
  return (
    <Body on={2}>
      <div>
        <div style={{ fontWeight: 800, fontSize: 27, letterSpacing: '-.035em' }}>Prompt eksklusif</div>
        <div style={{ fontSize: 15, color: C.dim, marginTop: 5, fontWeight: 500 }}>Salin dan guna dalam Claude atau ChatGPT</div>
      </div>
      {PROMPTS.map((title, i) => {
        const hot = i === 0;
        return (
          <Panel key={title} style={{ padding: '14px 15px', display: 'grid', gap: 12, borderColor: hot && copied ? C.gold : '#6b3441' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <div style={{ fontWeight: 700, fontSize: 17, flex: 1, letterSpacing: '-.02em' }}>{title}</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '8px 12px', borderRadius: 10, fontSize: 13.5, fontWeight: 700, transform: `scale(${hot ? 1 - press * 0.12 : 1})`, background: hot && copied ? 'linear-gradient(160deg,#ffe9b8,#e6b061)' : 'linear-gradient(155deg,#782a38,#4a1221 76%)', color: hot && copied ? '#4a1221' : '#ffe9df', border: `1px solid ${hot && copied ? '#ffe2a2' : '#96505b'}` }}>
                <Icon n={hot && copied ? 'check' : 'copy'} s={15} w={hot && copied ? 3 : 1.9} />{hot && copied ? 'Disalin' : 'Salin'}
              </div>
            </div>
            <Skel w="94%" o={0.26} /><Skel w="66%" o={0.26} />
          </Panel>
        );
      })}
    </Body>
  );
};

export const ScreenProgress: React.FC<{ t?: number }> = ({ t = 99 }) => {
  const v = lerp(t, 4, 32, 0, 0.7);
  const hs = [0.34, 0.5, 0.42, 0.66, 0.58, 0.82, 0.95];
  return (
    <Body on={3}>
      <Hero motif={230} style={{ padding: 22 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 20 }}>
          <Ring v={v} s={138} w={14} fs={31} />
          <div>
            <Kicker>KEMAJUAN</Kicker>
            <div style={{ fontWeight: 800, fontSize: 24, letterSpacing: '-.03em', lineHeight: 1.15, marginTop: 8, color: '#fff3dc' }}>Teruskan<br />belajar!</div>
          </div>
        </div>
      </Hero>
      <Panel>
        <div style={{ fontWeight: 700, fontSize: 17 }}>Aktiviti minggu ini</div>
        <div style={{ display: 'flex', alignItems: 'flex-end', gap: 13, height: 150, marginTop: 12 }}>
          {hs.map((h, i) => (
            <div key={i} style={{ flex: 1, display: 'grid', gap: 8, alignContent: 'end', height: '100%', textAlign: 'center', fontSize: 13, fontWeight: 700, color: C.dim }}>
              <div style={{ height: 118 * h * lerp(t, 6 + i * 2, 22 + i * 2, 0.04, 1), borderRadius: 9, background: i === 6 ? 'linear-gradient(180deg,#ffe9b8,#e2a23f)' : 'linear-gradient(180deg,#a44a5c,#642331)' }} />
              {['I', 'S', 'R', 'K', 'J', 'S', 'A'][i]}
            </div>
          ))}
        </div>
      </Panel>
      <Row i={1} done /><Row i={2} done />
    </Body>
  );
};

const Field: React.FC<{ l: string; v: string; f?: boolean; drop?: boolean }> = ({ l, v, f, drop }) => (
  <div>
    <div style={{ fontWeight: 700, fontSize: 14.5, marginBottom: 7 }}>{l}</div>
    <div style={{ height: 46, borderRadius: 11, border: `1px solid ${f ? C.gold : '#80434d'}`, background: '#1e0a11', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 14px', fontSize: 15.5, fontWeight: 500, color: f ? C.cream : '#b8979c' }}>
      {v}{drop ? <Icon n="down" s={18} c="#ecd7ce" /> : null}
    </div>
  </div>
);
const GoldBtn: React.FC<{ children: React.ReactNode; h?: number; fs?: number }> = ({ children, h = 52, fs = 16.5 }) => (
  <div style={{ height: h, borderRadius: 13, display: 'grid', placeItems: 'center', fontWeight: 800, fontSize: fs, color: '#4a1221', background: 'linear-gradient(160deg,#ffeabb,#eab86c)' }}>{children}</div>
);
export const ScreenRegister: React.FC = () => (
  <Body on={0}>
    <Hero motif={170} style={{ padding: 18 }}>
      <div style={{ fontWeight: 800, fontSize: 26, letterSpacing: '-.035em', color: '#fff3dc', lineHeight: 1.15 }}>Pendaftaran<br />Peserta</div>
    </Hero>
    <Field l="Nama penuh" v="Ahmad Ilmam bin Khalid" f />
    <Field l="E-mel" v="ilmam@contoh.com" f />
    <Field l="No. WhatsApp" v="+60  12-345 6789" />
    <Field l="Pilih kelas / kohort" v="Claude AI" drop />
    <GoldBtn>Daftar & Aktifkan Akaun</GoldBtn>
    <div style={{ height: 50, borderRadius: 13, display: 'grid', placeItems: 'center', fontWeight: 700, fontSize: 15.5, color: '#ffe9df', border: '1px solid #96505b', background: 'linear-gradient(155deg,#782a38,#4a1221 76%)' }}>Sudah ada akaun? Log masuk</div>
  </Body>
);

/* ---------- Skrin komputer riba (1200 × 750) ---------- */
const NAV: [string, string][] = [['home', 'Dashboard'], ['layers', 'Modul'], ['bolt', 'Prompt eksklusif'], ['chart', 'Kemajuan']];
const DeskShell: React.FC<{ on: number; children: React.ReactNode }> = ({ on, children }) => (
  <div style={{ position: 'absolute', inset: 0 }}>
    <div style={{ height: 78, background: '#240a12', borderBottom: `1px solid ${C.line}`, display: 'flex', alignItems: 'center', gap: 15, padding: '0 26px' }}>
      <div style={{ width: 74, height: 52, borderRadius: 11, background: '#fffdf9', display: 'grid', placeItems: 'center' }}><Img src={staticFile('img/udc-logo.png')} style={{ width: 64, height: 44, objectFit: 'contain' }} /></div>
      <div style={{ fontWeight: 600, fontSize: 25, letterSpacing: '-.04em' }}>UD Studio</div>
      <div style={{ color: C.goldLit, border: '1px solid #87523d', borderRadius: 7, fontSize: 15, fontWeight: 700, padding: '1px 8px' }}>2.0</div>
    </div>
    <div style={{ position: 'absolute', top: 100, left: 26, bottom: 26, width: 262, background: '#240d16', border: '1px solid #63313e', borderRadius: 18, padding: 16 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, paddingBottom: 18, borderBottom: '1px solid #64313d' }}>
        <div style={{ width: 44, height: 44, borderRadius: 13, border: '1px solid #b98a50', background: '#44202a', display: 'grid', placeItems: 'center' }}><Spark s={20} /></div>
        <div><div style={{ fontWeight: 700, fontSize: 19 }}>UD Studio</div><Kicker>ACADEMY</Kicker></div>
      </div>
      <div style={{ display: 'grid', gap: 9, marginTop: 18 }}>
        {NAV.map(([n, t], i) => (
          <div key={t} style={{ display: 'flex', alignItems: 'center', gap: 12, height: 50, padding: '0 14px', borderRadius: 12, fontSize: 17, fontWeight: i === on ? 700 : 500, color: i === on ? C.goldLit : '#e1c9cc', background: i === on ? 'linear-gradient(120deg,#6c2435,#451522)' : 'none', border: `1px solid ${i === on ? '#a66c49' : 'transparent'}` }}><Icon n={n} s={22} />{t}</div>
        ))}
      </div>
    </div>
    <div style={{ position: 'absolute', top: 100, left: 312, right: 26, bottom: 26, overflow: 'hidden' }}>{children}</div>
  </div>
);
const BENEFITS: [string, string, string][] = [
  ['calendar', 'Akses 30 hari peserta', 'Modul dan kandungan'],
  ['bolt', 'Prompt eksklusif', 'Siap guna untuk marketing'],
  ['layers', 'Kandungan latihan tersusun', 'Langkah demi langkah'],
  ['chart', 'Pemantauan kemajuan', 'Status modul dan aktiviti'],
];
export const DeskRegister: React.FC = () => (
  <DeskShell on={0}>
    <Hero motif={330} style={{ height: 178, padding: '26px 32px', boxSizing: 'border-box' }}>
      <Kicker s={14}>UD STUDIO ACADEMY</Kicker>
      <div style={{ fontWeight: 800, fontSize: 42, letterSpacing: '-.035em', color: '#fff3dc', margin: '10px 0 8px' }}>Pendaftaran Peserta</div>
      <div style={{ fontSize: 17, color: '#f0d9d2', fontWeight: 500 }}>Daftar akaun, pilih kohort dan aktifkan akses.</div>
    </Hero>
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 18, marginTop: 18 }}>
      <Panel style={{ display: 'grid', gap: 13, padding: 22, height: 428, boxSizing: 'border-box', alignContent: 'start' }}>
        <Field l="Nama penuh" v="Ahmad Ilmam bin Khalid" f /><Field l="E-mel" v="ilmam@contoh.com" f /><Field l="Pilih kelas / kohort" v="Claude AI" drop /><div style={{ height: 4 }} /><GoldBtn>Daftar & Aktifkan Akaun</GoldBtn>
      </Panel>
      <Panel style={{ padding: 22 }}>
        <div style={{ fontWeight: 700, fontSize: 21, marginBottom: 14 }}>Apa yang anda peroleh</div>
        {BENEFITS.map(([n, a, b]) => (
          <div key={a} style={{ display: 'flex', gap: 15, alignItems: 'center', padding: '12px 0', borderTop: '1px solid #64313d' }}>
            <div style={{ width: 48, height: 48, borderRadius: 13, border: '1px solid #b98a50', background: '#44202a', display: 'grid', placeItems: 'center', color: C.goldLit }}><Icon n={n} s={25} /></div>
            <div><div style={{ fontWeight: 700, fontSize: 17 }}>{a}</div><div style={{ fontSize: 14.5, color: C.dim, marginTop: 3, fontWeight: 500 }}>{b}</div></div>
          </div>
        ))}
      </Panel>
    </div>
  </DeskShell>
);
export const DeskHome: React.FC<{ p: number }> = ({ p }) => (
  <DeskShell on={3}>
    <Hero motif={390} style={{ height: 262, padding: '30px 34px', boxSizing: 'border-box' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 40 }}>
        <Ring v={p} s={196} w={20} fs={44} />
        <div style={{ width: 330 }}>
          <Kicker s={14}>KEMAJUAN PEMBELAJARAN</Kicker>
          <div style={{ fontWeight: 800, fontSize: 56, letterSpacing: '-.04em', color: '#fff3dc', margin: '8px 0 18px' }}>30 hari</div>
          <Bar v={p} h={15} />
        </div>
      </div>
    </Hero>
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 18, marginTop: 20 }}>
      {[1, 2, 3].map((i) => (
        <div key={i} style={{ borderRadius: 18, border: '1px solid #8d4a57', overflow: 'hidden', background: 'linear-gradient(145deg,#3d1522,#240e17)' }}>
          <Thumb h={200} s={64} />
          <div style={{ padding: 20, display: 'grid', gap: 13 }}><div style={{ fontWeight: 700, fontSize: 21 }}>Modul {i}</div><Skel w="86%" h={10} g o={0.65} /><Skel w="54%" h={10} o={0.35} /></div>
        </div>
      ))}
    </div>
  </DeskShell>
);
