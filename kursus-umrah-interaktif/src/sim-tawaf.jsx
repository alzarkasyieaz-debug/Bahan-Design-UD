import React, { useState, useRef } from "react";
import { useRM, useLoop, Q } from "./common.jsx";

const CX = 450, CY = 410, RX = 255, RY = 275, T0 = Math.PI / 4;
export const posAt = (f) => { const t = T0 - f * 2 * Math.PI; return [CX + RX * Math.cos(t), CY + RY * Math.sin(t)]; };
const ptsStr = (a, b, n = 80) => { const o = []; for (let i = 0; i <= n; i++) { const [x, y] = posAt(a + ((b - a) * i) / n); o.push(x.toFixed(1) + "," + y.toFixed(1)); } return o.join(" "); };

const PH = [
  { cap: "Di garisan mula, sejajar Hajar Aswad", sy: "Bermula dan berakhir sejajar Hajar Aswad.", ca: "Isyarat atau istilam jika mampu tanpa menyakiti. Ucap Bismillāh, Allāhu akbar.", sa: "Berebut untuk menyentuh atau mencium Hajar Aswad. Ia tidak perlu dan tidak membatalkan tawaf jika ditinggalkan." },
  { cap: "Kaabah di sebelah kiri", sy: "Kaabah berada di sebelah kiri ketika bergerak ke hadapan.", ca: "Bergerak melawan arah jam. Lelaki disunatkan idtiba' dan ramal pada tiga pusingan pertama jika selamat.", sa: "Kaabah tidak di kiri atau berjalan mengundur. Betulkan arah dan ulang bahagian yang terjejas." },
  { cap: "Melalui bahagian LUAR Hijir Ismail", sy: "Di dalam Masjidil Haram dan di luar binaan Kaabah, Hijir Ismail dan Syazarwan.", ca: "Kekalkan laluan di luar dinding Hijir Ismail.", sa: "Melalui Hijir Ismail atau menyentuh binaan Kaabah. Bahagian itu tidak sah dan perlu diperbetulkan." },
  { cap: "Menuju Rukun Yamani", sy: "Mengekalkan tujuan tawaf.", ca: "Berzikir dan berdoa. Tiada doa wajib untuk setiap pusingan.", sa: "Menyentuh dinding Kaabah ketika bergerak boleh menjejaskan syarat tawaf menurut Syafi'i." },
  { cap: "Rukun Yamani → Hajar Aswad", sy: "Cukup tujuh pusingan dengan yakin.", ca: "Doa: Rabbanā ātinā fid-dunyā ḥasanah… (al-Baqarah 201).", sa: "Ragu sama ada lima atau enam? Ambil bilangan yang lebih sedikit, kemudian lengkapkan baki." },
];
const phaseOf = (p) => { const fr = p - Math.floor(p); if (fr < 0.06 || fr > 0.985) return 0; if (fr < 0.25) return 1; if (fr < 0.5) return 2; if (fr < 0.75) return 3; return 4; };

function Kaabah() {
  return (
    <g>
      <path d="M385,375 A65,92 0 0,1 515,375" fill="#efe7d3" stroke="#a48a55" strokeWidth="14" />
      <text x="450" y="330" textAnchor="middle" fontSize="22" fontWeight="900" fill="#6d5626">Hijir Ismail</text>
      <rect x="375" y="375" width="150" height="150" fill="#1f2421" />
      <rect x="375" y="402" width="150" height="14" fill="#c9a24a" />
      <text x="450" y="470" textAnchor="middle" fontSize="24" fontWeight="900" fill="#fff">KAABAH</text>
      <circle cx="525" cy="525" r="11" fill="#c9a24a" stroke="#fff" strokeWidth="3" />
      <text x="545" y="520" fontSize="20" fontWeight="900" fill="#8c6414">Hajar Aswad</text>
      <text x="368" y="548" textAnchor="end" fontSize="18" fill="#4a5953">Rukun Yamani</text>
      <text x="532" y="366" fontSize="18" fill="#4a5953">Rukun Iraqi</text>
      <text x="368" y="366" textAnchor="end" fontSize="18" fill="#4a5953">Rukun Syami</text>
    </g>
  );
}
const StartLine = () => (
  <g>
    <line x1="525" y1="525" x2="700" y2="657" stroke="#b8862a" strokeWidth="8" strokeDasharray="16 8" />
    <text x="640" y="700" fontSize="22" fontWeight="900" fill="#8c6414">Garisan mula / tamat</text>
  </g>
);
const Chevs = ({ cw, c }) => (
  <g fill={c}>
    {[0.12, 0.37, 0.62, 0.87].map((f) => {
      const ff = cw ? -f : f; const [x, y] = posAt(ff); const [x2, y2] = posAt(ff + (cw ? -0.01 : 0.01));
      const ang = (Math.atan2(y2 - y, x2 - x) * 180) / Math.PI;
      return <path key={f} d="M-16,-14 L16,0 L-16,14Z" transform={`translate(${x},${y}) rotate(${ang})`} />;
    })}
  </g>
);

function Laluan() {
  const mini = (bad) => (
    <svg viewBox="150 100 600 660" style={{ width: "100%", height: 330 }}>
      <Kaabah />
      {bad ? (
        <path d="M630,604 C760,420 640,330 525,360 L380,360 C260,320 160,430 290,640 C380,720 560,700 630,604Z" fill="none" stroke="#3a6ea5" strokeWidth="9" />
      ) : (
        <polyline points={ptsStr(0, 1)} fill="none" stroke="#3a6ea5" strokeWidth="9" />
      )}
    </svg>
  );
  return (
    <div style={{ position: "absolute", inset: 0, padding: "20px 30px", display: "flex", flexDirection: "column", gap: 12, overflow: "auto" }}>
      <h3>Cabaran: pilih laluan yang betul</h3>
      <div className="grid g2" style={{ gap: 20 }}>
        <div className="card" style={{ padding: 10, alignItems: "center" }}><b className="t26">Laluan 1</b>{mini(true)}</div>
        <div className="card" style={{ padding: 10, alignItems: "center" }}><b className="t26">Laluan 2</b>{mini(false)}</div>
      </div>
      <Q small cols={2} opts={[
        { t: "Laluan 1", why: "Laluan ini masuk di antara Kaabah dan dinding Hijir Ismail. Bahagian itu tidak sah dan perlu diperbetulkan." },
        { t: "Laluan 2", ok: true, why: "Laluan ini kekal di luar Hijir Ismail dengan Kaabah di sebelah kiri." },
      ]} />
    </div>
  );
}

export function SimTawaf() {
  const rm = useRM();
  const [dir, setDir] = useState(null);
  const [p, setP] = useState(0);
  const [run, setRun] = useState(false);
  const [ask, setAsk] = useState(false);
  const [view, setView] = useState("demo");
  const pRef = useRef(0), target = useRef(1), asked = useRef(false), speed = useRef(1 / 6), acc = useRef(0);
  const set = (v) => { pRef.current = v; setP(v); };

  useLoop(run, (dt) => {
    const prev = pRef.current;
    let np;
    if (rm) { acc.current += dt; if (acc.current < 0.8) return; acc.current = 0; np = Math.round(prev * 4) / 4 + 0.25; }
    else np = prev + dt * speed.current;
    let stop = false;
    if (!asked.current && prev < 1 && np >= 1) { np = 1; stop = true; asked.current = true; setAsk(true); }
    if (np >= target.current - 1e-9) { np = target.current; stop = true; }
    set(np);
    if (stop) setRun(false);
  });

  const count = Math.floor(p + 1e-9);
  const ok = dir === "ccw";
  const go = (tgt, spd) => { if (!ok || p >= 7) return; target.current = Math.min(7, tgt); speed.current = spd; acc.current = 0; setAsk(false); setRun(true); };
  const main = () => go(Math.floor(p + 1e-9) + 1, 1 / 6);
  const stepQ = () => go(Math.floor(p * 4 + 1e-6) / 4 + 0.25, 1 / 6);
  const all = () => go(7, 1 / 3.2);
  const reset = () => { setRun(false); set(0); setAsk(false); asked.current = false; acc.current = 0; };
  const ph = PH[phaseOf(p)];
  const [mx, my] = posAt(p);
  const fr = p - Math.floor(p);
  const moving = run || (fr > 0.001);

  return (
    <div className="simwrap">
      <div className="simfig">
        {view === "demo" ? (
          <svg viewBox="40 40 820 760" role="img" aria-label="Rajah pandangan atas tawaf">
            <ellipse cx={CX} cy={CY} rx={RX} ry={RY} fill="none" stroke="#e7e0cf" strokeWidth="46" />
            {count > 0 && <ellipse cx={CX} cy={CY} rx={RX} ry={RY} fill="none" stroke="#9fd1bd" strokeWidth="6" strokeDasharray="4 10" />}
            <Kaabah />
            <StartLine />
            {dir === "ccw" && <Chevs c="#0d6b53" />}
            {dir === "cw" && <Chevs cw c="#b3261e" />}
            {ok && fr > 0.001 && <polyline points={ptsStr(Math.floor(p), p, Math.max(4, Math.round(fr * 90)))} fill="none" stroke="#0d6b53" strokeWidth="10" strokeLinecap="round" />}
            {dir && (
              <g transform={`translate(${mx},${my})`}>
                <circle r="24" fill={ok ? "#b8862a" : "#b3261e"} stroke="#fff" strokeWidth="5" />
                <circle r="7" fill="#fff" />
              </g>
            )}
            {dir === "cw" && <g><rect x="250" y="590" width="400" height="80" rx="16" fill="#fbe3e0" stroke="#b3261e" strokeWidth="3" /><text x="450" y="640" textAnchor="middle" fontSize="27" fontWeight="900" fill="#b3261e">✗ Kaabah di sebelah KANAN</text></g>}
            {ok && p === 0 && !run && <g><rect x="190" y="160" width="520" height="70" rx="16" fill="#dcf3e7" stroke="#11724a" strokeWidth="3" /><text x="450" y="205" textAnchor="middle" fontSize="27" fontWeight="900" fill="#11724a">✓ Lawan arah jam · Kaabah di kiri</text></g>}
          </svg>
        ) : <Laluan />}
        {view === "demo" && !dir && (
          <div className="ask">
            <h2>Ke arah manakah jemaah bergerak ketika tawaf?</h2>
            <p className="t26 mut">Bincang dahulu, kemudian pilih satu arah.</p>
            <div className="grid g2">
              <button className="opt" onClick={() => setDir("cw")}><span className="l">A</span><span><b style={{ fontSize: 60 }}>↻</b><br />Ikut arah jam</span></button>
              <button className="opt" onClick={() => setDir("ccw")}><span className="l">B</span><span><b style={{ fontSize: 60 }}>↺</b><br />Lawan arah jam</span></button>
            </div>
          </div>
        )}
        {ask && view === "demo" && (
          <div className="ask">
            <Q q="Penanda sudah kembali ke garisan mula. Berapa pusingan sudah selesai?" cols={3} opts={[
              { t: "0", why: "Penanda telah mengelilingi Kaabah sepenuhnya dan kembali sejajar Hajar Aswad." },
              { t: "1", ok: true, why: "Setiap kali kembali sejajar Hajar Aswad selepas satu kelilingan penuh = satu pusingan." },
              { t: "2", why: "Baru sekali kembali ke garisan mula. Melintasi Hijir Ismail atau penjuru lain tidak dikira." },
            ]} />
            <div className="row"><button className="btn pri" onClick={() => setAsk(false)}>Tutup soalan · teruskan demonstrasi</button></div>
          </div>
        )}
        <span className="ill">Ilustrasi pembelajaran · bukan pelan berskala</span>
      </div>
      <div className="side">
        <div className="row">
          <button className="btn sm" aria-pressed={view === "demo"} onClick={() => setView("demo")}>Demonstrasi</button>
          <button className="btn sm" aria-pressed={view === "laluan"} onClick={() => { setView("laluan"); setRun(false); }}>Cabaran laluan</button>
        </div>
        <div className="row" style={{ alignItems: "baseline", gap: 14 }}>
          <span className="big" aria-live="polite">{count}/7</span>
          <span className="t26 mut">pusingan lengkap</span>
        </div>
        {dir === "cw" && <div className="pane warn"><p><b>Arah ini tidak sah.</b> Syarat tawaf: Kaabah di sebelah kiri. <button className="btn sm" onClick={() => setDir(null)}>Pilih semula</button></p></div>}
        {ok && (
          <>
            <div className="pane hot"><div className="k">Sekarang</div><p style={{ fontWeight: 900 }}>{count === 7 ? "Tawaf lengkap 7/7 di garisan Hajar Aswad" : ph.cap}</p>
              {moving && count < 3 && fr > 0.06 && <p className="t22">Pusingan 1–3: lelaki disunatkan ramal jika selamat.</p>}</div>
            <div className="pane"><div className="k">Syarat</div><p>{ph.sy}</p></div>
            <div className="pane"><div className="k">Cara</div><p>{count === 7 ? "Selepas tawaf: solat dua rakaat di belakang Maqam Ibrahim jika sesuai, tutup kedua-dua bahu, minum zamzam." : ph.ca}</p></div>
            <div className="pane warn"><div className="k">Kesalahan lazim</div><p>{ph.sa}</p></div>
          </>
        )}
        <div className="ctl" style={{ marginTop: "auto" }}>
          <button className="btn pri" onClick={main} disabled={!ok || run || p >= 7}>▶ Main</button>
          <button className="btn" onClick={() => setRun(false)} disabled={!run}>❚❚ Jeda</button>
          <button className="btn gold" onClick={stepQ} disabled={!ok || run || p >= 7}>Langkah seterusnya ›</button>
          <button className="btn" onClick={all} disabled={!ok || run || p >= 7}>Teruskan hingga 7/7</button>
          <button className="btn" onClick={reset}>↺ Ulang dari awal</button>
        </div>
      </div>
    </div>
  );
}
