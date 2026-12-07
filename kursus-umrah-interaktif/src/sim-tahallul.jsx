import React, { useState } from "react";
import { useRM, Q } from "./common.jsx";

const SKIN = "#d6ad85";

function Scissors({ x, y, rot = 0, k }) {
  return (
    <g key={"sc" + k} transform={`translate(${x},${y}) rotate(${rot})`}>
      <g className={k ? "popin" : ""}>
        <circle cx="-30" cy="-16" r="14" fill="none" stroke="#0d6b53" strokeWidth="7" />
        <circle cx="-30" cy="18" r="14" fill="none" stroke="#0d6b53" strokeWidth="7" />
        <path d="M-18,-10 L52,10 M-18,12 L52,-8" stroke="#56616a" strokeWidth="8" strokeLinecap="round" />
      </g>
    </g>
  );
}

/* Lelaki: pandangan atas kepala, dahi di bawah */
function HeadTop({ mode, cut, shaved, k }) {
  const strands = [];
  for (let i = 0; i < 70; i++) {
    const a = (i * 137.5 * Math.PI) / 180, r = 30 + ((i * 47) % 170);
    const x = 400 + r * Math.cos(a) * 0.9, y = 300 + r * Math.sin(a);
    strands.push([x, y, a]);
  }
  const targets = [[300, 250], [285, 300], [300, 350], [315, 200], [280, 400], [320, 300]];
  return (
    <svg viewBox="0 0 800 640" role="img" aria-label="Pandangan atas kepala lelaki untuk tahallul">
      <ellipse cx="400" cy="320" rx="210" ry="250" fill={SKIN} />
      <g className={shaved && k ? "shave" : ""} style={{ opacity: shaved ? (k ? undefined : 0.08) : 1 }}>
        <ellipse cx="400" cy="300" rx="190" ry="225" fill="#3b2f27" opacity=".92" />
        {strands.map(([x, y, a], i) => <line key={i} x1={x} y1={y} x2={x + 10 * Math.cos(a + 1)} y2={y + 10 * Math.sin(a + 1)} stroke="#6a5644" strokeWidth="3" />)}
      </g>
      {mode === "gunting" && targets.map(([x, y], i) => (
        <g key={i}>
          {i >= cut && <line x1={x} y1={y} x2={x - 26} y2={y - 34} stroke="#f2c46d" strokeWidth="6" strokeLinecap="round" />}
          {i < cut && <line key={"f" + i} className={i === cut - 1 && k ? "fall" : ""} x1={x} y1={y} x2={x - 26} y2={y - 34} stroke="#f2c46d" strokeWidth="6" strokeLinecap="round" style={i === cut - 1 && k ? null : { opacity: 0 }} />}
          {i < cut && <circle cx={x} cy={y} r="7" fill="#11724a" />}
        </g>
      ))}
      {mode === "gunting" && cut < 6 && <Scissors x={targets[cut][0] - 70} y={targets[cut][1] - 40} rot={20} k={k} />}
      {mode === "cukur" && (
        <g key={"rz" + k} className={k ? "razor" : ""} style={k ? null : { transform: "translate(0,0)" }}>
          <rect x="560" y="120" width="60" height="150" rx="16" fill="#56616a" />
          <rect x="548" y="112" width="84" height="22" rx="6" fill="#0d6b53" />
        </g>
      )}
      <text x="400" y="608" textAnchor="middle" fontSize="24" fill="#4a5953">↓ dahi (depan)</text>
      <text x="120" y="320" textAnchor="middle" fontSize="26" fontWeight="900" fill="#8c6414">KANAN</text>
      <text x="680" y="320" textAnchor="middle" fontSize="26" fontWeight="900" fill="#4a5953">kiri</text>
    </svg>
  );
}

/* Wanita: dekat pada hujung rambut, satu ruas jari */
function Lock({ cut, k }) {
  const xs = [330, 360, 390, 420, 450];
  return (
    <svg viewBox="0 0 800 640" role="img" aria-label="Hujung rambut wanita dipotong sekitar satu ruas jari">
      <rect x="0" y="0" width="800" height="70" fill="#e7f0ec" />
      <text x="400" y="45" textAnchor="middle" fontSize="24" fill="#0d6b53" fontWeight="900">Di bilik hotel / tempat tertutup</text>
      {xs.map((x, i) => (
        <g key={i}>
          <path d={`M${x},90 C${x - 10},250 ${x + 12},360 ${x},440`} stroke="#3b2f27" strokeWidth="10" fill="none" strokeLinecap="round" />
          {i >= cut && <path d={`M${x},440 L${x - 2},500`} stroke="#3b2f27" strokeWidth="10" strokeLinecap="round" />}
          {i < cut && <path key={"c" + i} className={i === cut - 1 && k ? "fall" : ""} d={`M${x},440 L${x - 2},500`} stroke="#3b2f27" strokeWidth="10" strokeLinecap="round" style={i === cut - 1 && k ? null : { opacity: 0 }} />}
        </g>
      ))}
      {/* fingers holding the lock */}
      <rect x="270" y="380" width="250" height="44" rx="22" fill={SKIN} stroke="#b88e66" strokeWidth="3" />
      <rect x="270" y="330" width="230" height="44" rx="22" fill={SKIN} stroke="#b88e66" strokeWidth="3" />
      {/* ruas jari ruler */}
      <path d="M560,440 L580,440 L580,500 L560,500" fill="none" stroke="#b8862a" strokeWidth="5" />
      <text x="595" y="465" fontSize="26" fontWeight="900" fill="#8c6414">± satu</text>
      <text x="595" y="497" fontSize="26" fontWeight="900" fill="#8c6414">ruas jari</text>
      <line x1="300" y1="440" x2="500" y2="440" stroke="#b8862a" strokeWidth="3" strokeDasharray="8 6" />
      {cut < 5 && <Scissors x={xs[cut] - 70} y={470} rot={0} k={k} />}
    </svg>
  );
}

export function SimTahallul() {
  const rm = useRM();
  const [stage, setStage] = useState("pilih");
  const [pick, setPick] = useState(null);
  const [g, setG] = useState(null);
  const [mode, setMode] = useState("gunting");
  const [cut, setCut] = useState(0);
  const [shaved, setShaved] = useState(false);
  const [k, setK] = useState(0);
  const kk = rm ? 0 : k;
  const reset = () => { setStage("pilih"); setPick(null); setG(null); setCut(0); setShaved(false); setK(0); setMode("gunting"); };
  const doCut = () => { setCut(Math.min(g === "W" ? 5 : 6, cut + 1)); setK(k + 1); };
  const enough = g === "L" && mode === "cukur" ? shaved : cut >= 3;

  return (
    <div className="simwrap">
      <div className="simfig">
        {stage === "pilih" && (
          <div className="ask" style={{ background: "var(--paper)" }}>
            <h2>Situasi manakah membolehkan jemaah meneruskan amalan bergunting?</h2>
            <div className="grid g2">
              {[["tawaf", "Baru selesai tawaf", "7 pusingan tawaf sudah lengkap."], ["saie", "Sudah menyempurnakan tawaf dan saie", "7 pusingan tawaf dan 7 perjalanan saie sah."]].map(([id, t, d]) => (
                <button key={id} className={"opt" + (pick === id ? (id === "saie" ? " right" : " wrong") : "")} style={{ minHeight: 220, flexDirection: "column" }} onClick={() => setPick(id)}>
                  <b style={{ fontSize: 36 }}>{t}</b><span className="t26 mut">{d}</span>
                </button>
              ))}
            </div>
            {pick === "tawaf" && <div className="note">Belum. Saie belum dilakukan. Tertib rukun: tawaf → saie → bercukur/bergunting. Jika bergunting sebelum saie sempurna: lengkapkan saie, tahallul semula dan semak dam.</div>}
            {pick === "saie" && <div className="row"><div className="note" style={{ flex: 1 }}>Tepat. Tawaf dan saie sah mengikut tertib, jadi jemaah boleh bercukur atau bergunting.</div><button className="btn pri" onClick={() => setStage("jantina")}>Teruskan ›</button></div>}
          </div>
        )}
        {stage === "jantina" && (
          <div className="ask" style={{ background: "var(--paper)" }}>
            <h2>Pilih jemaah</h2>
            <div className="grid g2">
              <button className="opt" style={{ minHeight: 200, flexDirection: "column" }} onClick={() => { setG("L"); setStage("buat"); }}><b style={{ fontSize: 40 }}>Lelaki</b><span className="t26 mut">Bercukur (afdal) atau bergunting</span></button>
              <button className="opt" style={{ minHeight: 200, flexDirection: "column" }} onClick={() => { setG("W"); setStage("buat"); }}><b style={{ fontSize: 40 }}>Wanita</b><span className="t26 mut">Bergunting hujung rambut, jaga aurat</span></button>
            </div>
          </div>
        )}
        {stage === "buat" && g === "L" && <HeadTop mode={mode} cut={cut} shaved={shaved} k={kk} />}
        {stage === "buat" && g === "W" && <Lock cut={cut} k={kk} />}
        {stage === "soalan" && (
          <div className="ask" style={{ background: "var(--paper)" }}>
            <Q q="Jika baru dua helai digunting sedangkan rambut mencukupi, apakah tindakan seterusnya?" opts={[
              { t: "Sudah memadai, terus bertahallul", why: "Kadar minimum ialah tiga helai rambut kepala sendiri apabila rambut mencukupi." },
              { t: "Gunting sekurang-kurangnya sehelai lagi rambut kepala", ok: true, why: "Kurang tiga helai sedangkan rambut mencukupi: cukupkan kadar minimum (hlm. 23)." },
              { t: "Gunting sehelai misai untuk menggenapkan tiga", why: "Misai, janggut atau rambut gugur tidak memadai; mesti rambut kepala." },
              { t: "Ulang tawaf dan saie dari awal", why: "Tawaf dan saie sudah sah. Yang kurang hanyalah kadar rambut." },
            ]} />
          </div>
        )}
        <span className="ill">Ilustrasi pembelajaran</span>
      </div>
      <div className="side">
        <div className="row">
          {[["pilih", "1 · Situasi"], ["jantina", "2 · Jemaah"], ["soalan", "3 · Soalan"]].map(([s, t]) => <button key={s} className="btn sm" aria-pressed={stage === s || (s === "jantina" && stage === "buat")} onClick={() => setStage(s)}>{t}</button>)}
        </div>
        {stage === "buat" && g === "L" && (
          <div className="row">
            <button className="btn sm" aria-pressed={mode === "cukur"} onClick={() => { setMode("cukur"); setCut(0); setShaved(false); setK(0); }}>Bercukur (afdal)</button>
            <button className="btn sm" aria-pressed={mode === "gunting"} onClick={() => { setMode("gunting"); setShaved(false); setK(0); }}>Bergunting</button>
          </div>
        )}
        {stage === "buat" && (
          <>
            {!(g === "L" && mode === "cukur") && (
              <div className="row" style={{ alignItems: "baseline", gap: 14 }}><span className="big" aria-live="polite">{cut}</span><span className="t26 mut">helai digunting · minimum 3</span></div>
            )}
            <div className={"pane " + (enough ? "hot" : "")}><div className="k">{enough ? "Kadar dicapai" : "Cara"}</div>
              <p>{g === "L" ? (mode === "cukur" ? (shaved ? "Keseluruhan rambut kepala dicukur. Tahallul sah; semua larangan ihram terangkat." : "Afdal bagi lelaki: mencukur keseluruhan rambut kepala. Sunat bermula di bahagian kanan.") : (enough ? "Tiga helai rambut kepala sendiri sudah dihilangkan. Tahallul sah; semua larangan ihram terangkat." : "Gunting sekurang-kurangnya tiga helai rambut kepala sendiri. Sunat bermula di bahagian kanan."))
                : (enough ? "Kadar minimum tiga helai dicapai. Tahallul sah." : "Sunat memotong hujung rambut sekitar satu ruas jari; minimum tiga helai jika mencukupi. Jangan cukur keseluruhan kepala.")}</p></div>
            <div className="pane"><div className="k">{g === "W" ? "Jaga aurat" : "Syarat"}</div>
              <p>{g === "W" ? "Lakukan di bilik hotel atau tempat tertutup supaya rambut tidak terdedah kepada lelaki bukan mahram." : "Selepas tawaf dan saie yang sah. Rambut masih pada kepala, bukan rambut gugur atau bulu badan."}</p></div>
            <div className="pane warn"><div className="k">Kesalahan lazim</div><p>Menggunting misai, janggut atau rambut gugur. Tidak memadai; lakukan pada rambut kepala.</p></div>
          </>
        )}
        {stage !== "buat" && (
          <div className="pane"><div className="k">Syarat sah tahallul umrah</div><p>Selesai tawaf dan saie yang sah mengikut tertib. Hilangkan sekurang-kurangnya tiga helai rambut kepala sendiri jika mencukupi. Wuduk tidak disyaratkan.</p></div>
        )}
        <div className="ctl" style={{ marginTop: "auto" }}>
          {stage === "buat" && !(g === "L" && mode === "cukur") && <button className="btn pri" onClick={doCut} disabled={cut >= (g === "W" ? 5 : 6)}>✂ Gunting sehelai</button>}
          {stage === "buat" && g === "L" && mode === "cukur" && <button className="btn pri" onClick={() => { setShaved(true); setK(k + 1); }} disabled={shaved}>▶ Main: cukur</button>}
          {stage === "buat" && <button className="btn gold" onClick={() => setStage("soalan")}>Langkah seterusnya ›</button>}
          {stage === "buat" && <button className="btn" onClick={() => { setCut(0); setShaved(false); setK(0); }}>Ulang guntingan</button>}
          <button className="btn" onClick={reset}>↺ Ulang dari awal</button>
        </div>
      </div>
    </div>
  );
}
