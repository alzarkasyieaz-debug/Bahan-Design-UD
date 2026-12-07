import React, { useState, useRef } from "react";
import { useRM, useLoop, Q } from "./common.jsx";

const A = 200, B = 900, Z1 = 470, Z2 = 630, TY = 300;
export const xAt = (pos) => {
  if (pos >= 7) return B;
  const n = Math.floor(pos + 1e-9), fr = pos - n;
  return n % 2 === 0 ? A + (B - A) * fr : B - (B - A) * fr;
};

const phase = (pos, run) => {
  if (pos >= 7 - 1e-9) return { sy: "Berakhir di Bukit Marwah, cukup tujuh perjalanan sehala.", ca: "Saie lengkap. Seterusnya bercukur atau bergunting (tahallul). Tiada solat sunat khusus selepas saie.", sa: "Bergunting sebelum saie lengkap: sempurnakan saie, tahallul semula dan semak dam." };
  const x = xAt(pos), fr = pos - Math.floor(pos + 1e-9);
  if (pos === 0) return { sy: "Dilakukan selepas tawaf yang sah dan bermula dari Bukit Safa.", ca: "Kali pertama di Safa: baca ayat al-Baqarah 158 dan \"Abda'u bimā bada'allāhu bih\". Hadap kiblat jika mampu, bertakbir, bertahlil dan berdoa.", sa: "Bermula di Marwah. Perjalanan pertama itu tidak dikira; mula kiraan dari Safa." };
  if (x > Z1 && x < Z2 && (run || fr > 0)) return { sy: "Menyempurnakan jarak kedua-dua bukit melalui laluan saie yang sah.", ca: "Zon lampu hijau: lelaki disunatkan berlari anak jika mampu. Wanita dan jemaah uzur berjalan biasa.", sa: "Keluar daripada laluan dan meninggalkan jarak. Lengkapkan bahagian yang tertinggal." };
  if (fr < 1e-6) return { sy: "Menyempurnakan jarak hingga penghujung bukit.", ca: "Di Safa atau Marwah: berzikir dan berdoa seperti di Safa, kemudian berpatah balik.", sa: "Berpatah balik terlalu awal. Lengkapkan jarak hingga penghujung kawasan yang sah." };
  return { sy: "Cukup tujuh perjalanan sehala.", ca: "Berzikir dan berdoa sepanjang perjalanan. Wuduk adalah sunat, bukan syarat sah saie.", sa: "Mengira pergi-balik sebagai satu. Safa → Marwah = 1, Marwah → Safa = 2." };
};

export function SimSaie() {
  const rm = useRM();
  const [pos, setPos] = useState(0);
  const [run, setRun] = useState(false);
  const [ask, setAsk] = useState(false);
  const [g, setG] = useState("L");
  const pRef = useRef(0), target = useRef(1), asked = useRef(false), acc = useRef(0);
  const set = (v) => { pRef.current = v; setPos(v); };

  useLoop(run, (dt) => {
    const prev = pRef.current;
    let np;
    if (rm) { acc.current += dt; if (acc.current < 0.9) return; acc.current = 0; np = Math.floor(prev + 1e-9) + 1; }
    else {
      const x = xAt(prev), inZ = x > Z1 && x < Z2;
      np = prev + (dt / 4.2) * (inZ && g === "L" ? 1.9 : 1);
    }
    let stop = false;
    if (!asked.current && prev < 1 && np >= 1) { np = 1; stop = true; asked.current = true; setAsk(true); }
    if (np >= target.current - 1e-9) { np = target.current; stop = true; }
    set(np);
    if (stop) setRun(false);
  });

  const done = Math.floor(pos + 1e-9);
  const atEnd = pos > 0 && Math.abs(pos - done) < 1e-9;
  const trip = atEnd ? done : done + 1;
  const right = trip % 2 === 1;
  const dest = right ? "Marwah" : "Safa";
  const go = (t) => { if (pos >= 7) return; target.current = Math.min(7, t); acc.current = 0; setAsk(false); setRun(true); };
  const reset = () => { setRun(false); set(0); setAsk(false); asked.current = false; acc.current = 0; };
  const x = xAt(pos);
  const glowM = atEnd && done % 2 === 1, glowS = atEnd && done % 2 === 0;
  const ph = phase(pos, run);

  const hill = (cx, name, glow) => (
    <g key={name + (glow ? done : "")} className={glow && !rm ? "pulse" : ""}>
      <path d={`M${cx - 120},${TY + 70} Q${cx},${TY - 120} ${cx + 120},${TY + 70}Z`} fill={glow ? "#f5e7c3" : "#ece5d3"} stroke={glow ? "#b8862a" : "#c8bfa8"} strokeWidth={glow ? 6 : 3} />
      <rect x={cx - 95} y={TY + 90} width="190" height="62" rx="14" fill={glow ? "#b8862a" : "#0d6b53"} />
      <text x={cx} y={TY + 132} textAnchor="middle" fontSize="34" fontWeight="900" fill="#fff">{name.toUpperCase()}</text>
    </g>
  );

  return (
    <div className="simwrap">
      <div className="simfig">
        <div style={{ position: "absolute", left: 20, right: 20, top: 16, display: "grid", gridTemplateColumns: "1fr 160px 1.2fr", gap: 14, zIndex: 2 }}>
          <div className="pane" style={{ textAlign: "center" }}><div className="k">Perjalanan</div><p style={{ fontSize: 44, fontWeight: 900 }}>ke-{trip}</p></div>
          <div className="pane" style={{ textAlign: "center", display: "grid", placeItems: "center" }}><span style={{ fontSize: 80, fontWeight: 900, color: "var(--em)", lineHeight: 1 }}>{right ? "→" : "←"}</span></div>
          <div className="pane hot" style={{ textAlign: "center" }}><div className="k">{atEnd ? "Sudah tiba" : "Destinasi semasa"}</div><p style={{ fontSize: 44, fontWeight: 900 }}>{atEnd ? "Di " : ""}{dest.toUpperCase()}{pos >= 7 ? " ✓" : ""}</p></div>
        </div>
        <svg viewBox="0 0 1100 700" role="img" aria-label="Laluan saie antara Safa dan Marwah" style={{ top: 120, height: "calc(100% - 120px)" }}>
          <rect x={Z1} y={TY - 70} width={Z2 - Z1} height="140" fill="#cdeedd" />
          {[Z1, Z2].map((zx) => <g key={zx}><line x1={zx} y1={TY - 110} x2={zx} y2={TY + 70} stroke="#11724a" strokeWidth="6" /><circle cx={zx} cy={TY - 116} r="14" fill="#2ecc71" stroke="#11724a" strokeWidth="3" /></g>)}
          <text x={(Z1 + Z2) / 2} y={TY - 145} textAnchor="middle" fontSize="24" fontWeight="900" fill="#11724a">Zon lampu hijau</text>
          <line x1={A} y1={TY} x2={B} y2={TY} stroke="#d9d2c0" strokeWidth="16" strokeLinecap="round" />
          {hill(110, "Safa", glowS)}
          {hill(990, "Marwah", glowM)}
          {pos < 7 && !ask && !atEnd && <path d={right ? `M${x + 40},${TY - 52} l60,0 m-20,-16 l20,16 l-20,16` : `M${x - 40},${TY - 52} l-60,0 m20,-16 l-20,16 l20,16`} stroke="#b8862a" strokeWidth="8" fill="none" strokeLinecap="round" />}
          <g transform={`translate(${x},${TY})`}><circle r="26" fill="#b8862a" stroke="#fff" strokeWidth="5" /><circle r="8" fill="#fff" /></g>
          {/* trip ledger */}
          {Array.from({ length: 7 }, (_, i) => {
            const y = 500 + (i % 7) * 0, cx = 170 + i * 128, r = i % 2 === 0, d = i < done, cur = i === done && pos < 7;
            const c = d ? "#0d6b53" : cur ? "#b8862a" : "#c8bfa8";
            return (
              <g key={i}>
                <rect x={cx - 56} y={y - 36} width="112" height="96" rx="14" fill={d ? "#e1f1ea" : "#fffdf7"} stroke={c} strokeWidth={cur ? 5 : 3} />
                <text x={cx} y={y - 4} textAnchor="middle" fontSize="28" fontWeight="900" fill={c}>{i + 1}</text>
                <path d={r ? `M${cx - 30},${y + 26} l60,0 m-14,-12 l14,12 l-14,12` : `M${cx + 30},${y + 26} l-60,0 m14,-12 l-14,12 l14,12`} stroke={c} strokeWidth="5" fill="none" />
              </g>
            );
          })}
          <text x="550" y="610" textAnchor="middle" fontSize="22" fill="#4a5953">Ganjil: Safa → Marwah · Genap: Marwah → Safa · Ke-7 tamat di Marwah</text>
        </svg>
        {ask && (
          <div className="ask">
            <p className="t26"><b>Tiba di Marwah: 1/7.</b> Sebelum berpatah balik…</p>
            <Q q="Apabila kembali ke Safa nanti, kiraannya berapa?" cols={3} opts={[
              { t: "1", why: "Pergi dan balik bukan satu kiraan. Setiap perjalanan sehala dikira." },
              { t: "2", ok: true, why: "Safa → Marwah = 1. Marwah → Safa = 2." },
              { t: "0", why: "Kiraan tidak bermula semula di Safa; ia terus bertambah." },
            ]} />
            <div className="row"><button className="btn pri" onClick={() => { setAsk(false); }}>Tutup soalan · teruskan</button></div>
          </div>
        )}
        <span className="ill">Ilustrasi pembelajaran · bukan pelan berskala</span>
      </div>
      <div className="side">
        <div className="row">
          <button className="btn sm" aria-pressed={g === "L"} onClick={() => setG("L")}>Jemaah lelaki</button>
          <button className="btn sm" aria-pressed={g === "W"} onClick={() => setG("W")}>Jemaah wanita</button>
        </div>
        <div className="row" style={{ alignItems: "baseline", gap: 14 }}>
          <span className="big" aria-live="polite">{done}/7</span><span className="t26 mut">perjalanan selesai</span>
        </div>
        <div className="pane"><div className="k">Syarat</div><p>{ph.sy}</p></div>
        <div className="pane hot"><div className="k">Cara</div><p>{ph.ca}</p></div>
        <div className="pane warn"><div className="k">Kesalahan lazim</div><p>{ph.sa}</p></div>
        <div className="ctl" style={{ marginTop: "auto" }}>
          <button className="btn pri" onClick={() => go(7)} disabled={run || pos >= 7}>▶ Main</button>
          <button className="btn" onClick={() => setRun(false)} disabled={!run}>❚❚ Jeda</button>
          <button className="btn gold" onClick={() => go(done + 1)} disabled={run || pos >= 7}>Perjalanan seterusnya ›</button>
          <button className="btn" onClick={reset}>↺ Ulang dari awal</button>
        </div>
      </div>
    </div>
  );
}
