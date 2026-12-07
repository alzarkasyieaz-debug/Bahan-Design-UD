import React, { useState } from "react";
import { useRM, Q } from "./common.jsx";

const SKIN = "#d6ad85", BASE = "#5f6e7a", BASE2 = "#46525d", CLOTH = "#fdfcf7", CLOTHS = "#b9c2bb";

const LSTEPS = [
  { t: "Sedia: pakaian asas", d: "Ilustrasi berpakaian asas legap. Sediakan dua helai kain: izar (kain bawah) dan rida' (kain atas)." },
  { t: "Langkah 1 · Balut izar", d: "Balut bahagian bawah sehingga pusat hingga bawah lutut tertutup. Kaedah lazim: hujung kanan ke hadapan dahulu, kemudian hujung kiri menindih di atas." },
  { t: "Langkah 2 · Kemaskan balutan", d: "Lipat atau gulung kain di pinggang supaya tidak mudah terlucut. Tali pinggang boleh digunakan." },
  { t: "Langkah 3 · Pakai rida'", d: "Letakkan kain atas pada kedua-dua bahu." },
  { t: "Langkah 4 · Uji pemakaian", d: "Cuba berjalan, duduk, rukuk dan sujud tanpa mendedahkan aurat." },
];
const WSTEPS = [
  { t: "Pakaian biasa wanita", d: "Tiada warna wajib. Pakaian berjahit dibenarkan." },
  { t: "1 · Longgar dan tidak jarang", d: "Pakaian biasa yang longgar, tidak jarang dan menutup aurat." },
  { t: "2 · Tudung menutup aurat, muka terbuka", d: "Rambut, leher dan dada ditutup. Elak penutup muka mengikut hukum asal ihram." },
  { t: "3 · Tanpa sarung tangan", d: "Elak memakai sarung tangan ketika ihram. Keperluan khusus dirujuk kepada pembimbing." },
  { t: "4 · Stoking menutup kaki", d: "Stoking dibenarkan untuk menutup kaki." },
];

const Arrow = ({ id, c }) => (
  <marker id={id} viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
    <path d="M0,0 L10,5 L0,10 z" fill={c} />
  </marker>
);

function Lelaki({ step, k }) {
  const a = (cls) => (k > 0 ? cls : "");
  return (
    <svg viewBox="0 0 900 740" role="img" aria-label="Ilustrasi pemakaian ihram lelaki">
      <defs><Arrow id="ag" c="#b8862a" /><Arrow id="ae" c="#0d6b53" /></defs>
      <g transform="translate(180,10)">
        {/* base figure: opaque base clothing */}
        <circle cx="200" cy="82" r="44" fill={SKIN} />
        <path d="M168,62 Q200,30 232,62 Q226,46 200,40 Q174,46 168,62Z" fill="#3b2f27" />
        <rect x="186" y="120" width="28" height="24" fill={SKIN} />
        <rect x="92" y="246" width="24" height="112" rx="12" fill={SKIN} />
        <rect x="284" y="246" width="24" height="112" rx="12" fill={SKIN} />
        <circle cx="104" cy="364" r="15" fill={SKIN} /><circle cx="296" cy="364" r="15" fill={SKIN} />
        <path d="M124,296 L276,296 L270,660 L212,660 L200,410 L188,660 L130,660Z" fill={BASE2} />
        <path d="M128,148 Q200,130 272,148 L302,170 L314,252 L282,258 L276,206 L276,302 L124,302 L124,206 L118,258 L86,252 L98,170Z" fill={BASE} />
        <ellipse cx="160" cy="672" rx="36" ry="12" fill="#8a6b4a" /><ellipse cx="240" cy="672" rx="36" ry="12" fill="#8a6b4a" />
        {/* izar */}
        {step >= 1 && (
          <g>
            <rect key={"i1" + k} className={step === 1 ? a("sweepL") : ""} x="112" y="270" width="176" height="254" rx="6" fill={CLOTH} stroke={CLOTHS} strokeWidth="3" />
            <g key={"i2" + k} className={step === 1 ? a("sweepR d1") : ""}>
              <rect x="150" y="270" width="138" height="254" rx="6" fill={CLOTH} stroke={CLOTHS} strokeWidth="3" />
              <path d="M170,290 L166,510 M200,292 L204,512 M240,292 L236,512" stroke="#e4e6df" strokeWidth="3" />
            </g>
          </g>
        )}
        {step === 1 && (
          <g key={"ar" + k}>
            <path className={a("draw")} pathLength="1" d="M70,560 Q200,620 330,560" fill="none" stroke="#0d6b53" strokeWidth="9" markerEnd="url(#ae)" />
            <path className={a("draw d1")} pathLength="1" d="M330,600 Q240,660 150,600" fill="none" stroke="#b8862a" strokeWidth="9" markerEnd="url(#ag)" />
          </g>
        )}
        {/* kemaskan */}
        {step >= 2 && (
          <g key={"f" + k}>
            <rect className={step === 2 ? a("rollY") : ""} x="108" y="262" width="184" height="28" rx="8" fill="#eceae0" stroke={CLOTHS} strokeWidth="3" />
            <rect className={step === 2 ? a("popin d2") : ""} x="108" y="292" width="184" height="10" fill="#8a7a5a" />
          </g>
        )}
        {step === 2 && (
          <path key={"c" + k} className={a("draw")} pathLength="1" d="M300,250 A30,30 0 1,1 300,310" fill="none" stroke="#0d6b53" strokeWidth="8" markerEnd="url(#ae)" />
        )}
        {/* rida' */}
        {step >= 3 && (
          <g key={"r" + k} className={step === 3 ? a("drop") : ""}>
            <path d="M200,140 Q146,136 108,160 L88,262 L96,346 L180,350 L188,182Z" fill={CLOTH} stroke={CLOTHS} strokeWidth="3" />
            <path d="M200,140 Q254,136 292,160 L312,262 L304,346 L220,350 L212,182Z" fill={CLOTH} stroke={CLOTHS} strokeWidth="3" />
            <path d="M160,148 Q200,128 240,148" fill="none" stroke={CLOTHS} strokeWidth="5" />
          </g>
        )}
        {/* bracket pusat -> bawah lutut */}
        {step >= 1 && (
          <g>
            <path d="M350,276 L366,276 L366,520 L350,520" fill="none" stroke="#b8862a" strokeWidth="5" />
          </g>
        )}
      </g>
      {/* labels */}
      {step >= 1 && <text x="560" y="400" fontSize="28" fontWeight="900" fill="#8c6414">Pusat → bawah lutut</text>}
      {step >= 1 && <text x="560" y="436" fontSize="26" fill="#17261f">tertutup</text>}
      {step >= 1 && <g><line x1="470" y1="490" x2="560" y2="500" stroke="#0d6b53" strokeWidth="3" /><text x="566" y="508" fontSize="30" fontWeight="900" fill="#0d6b53">IZAR · kain bawah</text></g>}
      {step >= 3 && <g><line x1="480" y1="200" x2="560" y2="190" stroke="#0d6b53" strokeWidth="3" /><text x="566" y="198" fontSize="30" fontWeight="900" fill="#0d6b53">RIDA' · kain atas</text><text x="566" y="232" fontSize="24" fill="#17261f">menutup kedua-dua bahu</text></g>}
      {step === 1 && <g key={"t" + k}><text className={k ? "popin" : ""} x="560" y="610" fontSize="24" fill="#0d6b53" fontWeight="900">① hujung kanan ke hadapan</text><text className={k ? "popin d1" : ""} x="560" y="650" fontSize="24" fill="#8c6414" fontWeight="900">② hujung kiri menindih di atas</text></g>}
      {step === 2 && <text x="560" y="300" fontSize="24" fill="#17261f">lipat/gulung · tali pinggang (boleh)</text>}
      {step === 4 && (
        <g key={"u" + k}>
          {["Berjalan", "Duduk", "Rukuk", "Sujud"].map((t, i) => (
            <g key={t} className={k ? "popin" : ""} style={{ animationDelay: i * 0.5 + "s" }}>
              <rect x="40" y={120 + i * 74} width="190" height="58" rx="14" fill="#dcf3e7" stroke="#11724a" strokeWidth="3" />
              <text x="58" y={159 + i * 74} fontSize="28" fontWeight="900" fill="#11724a">✓ {t}</text>
            </g>
          ))}
          <text x="40" y="440" fontSize="22" fill="#4a5953">aurat tidak terdedah</text>
        </g>
      )}
      {step === 0 && <text x="560" y="300" fontSize="26" fill="#4a5953"><tspan x="560">Pakaian asas legap</tspan><tspan x="560" dy="34">(ilustrasi sahaja)</tspan></text>}
    </svg>
  );
}

function Bahu({ k }) {
  const fig = (x, mode, label, sub) => (
    <g transform={`translate(${x},70)`}>
      <circle cx="150" cy="110" r="50" fill="#3b2f27" />
      <rect x="134" y="150" width="32" height="34" fill={SKIN} />
      <path d="M44,222 Q150,176 256,222 L270,440 L30,440Z" fill={BASE} />
      {mode !== "idt" && <path d="M38,224 Q150,168 262,224 L276,446 L24,446Z" fill={CLOTH} stroke={CLOTHS} strokeWidth="3" />}
      {mode === "idt" && (
        <g key={"idt" + k} className={k ? "popin" : ""}>
          <path d="M38,224 Q100,186 150,190 L246,392 L276,446 L24,446Z" fill={CLOTH} stroke={CLOTHS} strokeWidth="3" />
          <circle cx="214" cy="226" r="46" fill="none" stroke="#b3261e" strokeWidth="5" strokeDasharray="10 8" />
        </g>
      )}
      <text x="150" y="500" textAnchor="middle" fontSize="30" fontWeight="900" fill="#084a3a">{label}</text>
      <text x="150" y="536" textAnchor="middle" fontSize="20" fill="#4a5953">{sub}</text>
      {mode === "idt" && <text x="150" y="40" textAnchor="middle" fontSize="24" fontWeight="900" fill="#b3261e">bahu kanan terbuka</text>}
    </g>
  );
  return (
    <svg viewBox="0 0 900 740" role="img" aria-label="Kedudukan bahu rida'">
      <text x="450" y="44" textAnchor="middle" fontSize="24" fill="#4a5953">Pandangan belakang: kanan jemaah = kanan skrin</text>
      {fig(0, "biasa", "Pemakaian biasa", "kedua-dua bahu tertutup")}
      {fig(300, "idt", "Idtiba'", "tawaf umrah · lelaki, sunat")}
      {fig(600, "biasa", "Selepas tawaf", "tutup semula, juga solat")}
    </svg>
  );
}

function Wanita({ step, k }) {
  const call = (s, el) => step >= s && <g key={"w" + s + (step === s ? k : "")} className={step === s && k ? "popin" : ""}>{el}</g>;
  return (
    <svg viewBox="0 0 900 740" role="img" aria-label="Ilustrasi pakaian ihram wanita">
      <g transform="translate(180,10)">
        <path d="M128,200 L272,200 L326,668 L74,668Z" fill="#e8e1d1" stroke="#cbbfa4" strokeWidth="3" />
        <path d="M134,214 L92,256 L80,420 L106,426 L126,286Z" fill="#e2dac8" stroke="#cbbfa4" strokeWidth="3" />
        <path d="M266,214 L308,256 L320,420 L294,426 L274,286Z" fill="#e2dac8" stroke="#cbbfa4" strokeWidth="3" />
        <circle cx="93" cy="438" r="15" fill={SKIN} /><circle cx="307" cy="438" r="15" fill={SKIN} />
        <path d="M200,28 C138,28 124,80 128,124 L106,250 Q200,282 294,250 L272,124 C276,80 262,28 200,28Z" fill="#d6ccb6" stroke="#bfb196" strokeWidth="3" />
        <ellipse cx="200" cy="100" rx="36" ry="44" fill={SKIN} />
        <ellipse cx="160" cy="680" rx="38" ry="13" fill="#6b625a" /><ellipse cx="240" cy="680" rx="38" ry="13" fill="#6b625a" />
        {call(1, <rect x="64" y="196" width="272" height="484" rx="30" fill="none" stroke="#0d6b53" strokeWidth="5" strokeDasharray="14 10" />)}
        {call(2, <circle cx="200" cy="140" r="120" fill="none" stroke="#b8862a" strokeWidth="6" strokeDasharray="14 10" />)}
        {call(3, <g fill="none" stroke="#b3261e" strokeWidth="5"><circle cx="93" cy="438" r="32" /><circle cx="307" cy="438" r="32" /></g>)}
        {call(4, <rect x="110" y="652" width="180" height="56" rx="24" fill="none" stroke="#0d6b53" strokeWidth="5" strokeDasharray="12 8" />)}
      </g>
      {call(1, <text x="600" y="560" fontSize="27" fontWeight="900" fill="#0d6b53"><tspan x="600">Longgar,</tspan><tspan x="600" dy="34">tidak jarang</tspan></text>)}
      {call(2, <text x="600" y="110" fontSize="27" fontWeight="900" fill="#8c6414"><tspan x="600">Rambut, leher, dada</tspan><tspan x="600" dy="34">tertutup</tspan><tspan x="600" dy="34" fill="#17261f" fontWeight="400">muka tidak ditutup</tspan></text>)}
      {call(3, <text x="20" y="520" fontSize="25" fontWeight="900" fill="#b3261e"><tspan x="20">Tiada sarung</tspan><tspan x="20" dy="32">tangan</tspan></text>)}
      {call(4, <text x="600" y="700" fontSize="27" fontWeight="900" fill="#0d6b53">Stoking menutup kaki</text>)}
      {step === 0 && <text x="600" y="330" fontSize="26" fill="#4a5953"><tspan x="600">Tiada warna wajib</tspan><tspan x="600" dy="34">Pakaian berjahit</tspan><tspan x="600" dy="34">dibenarkan</tspan></text>}
    </svg>
  );
}

export function SimIhram() {
  const rm = useRM();
  const [g, setG] = useState("L");
  const [view, setView] = useState("pakai");
  const [step, setStep] = useState(0);
  const [k, setK] = useState(0);
  const [paused, setPaused] = useState(false);
  const S = g === "L" ? LSTEPS : WSTEPS;
  const play = () => { setK(k + 1); setPaused(false); };
  const next = () => { if (step < S.length - 1) { setStep(step + 1); setK(k + 1); setPaused(false); } else setView("soalan"); };
  const reset = () => { setStep(0); setK(0); setPaused(false); setView("pakai"); };
  const tabs = [["pakai", "Langkah pemakaian"], ...(g === "L" ? [["bahu", "Kedudukan bahu"]] : []), ["soalan", "Soalan penutup"]];
  return (
    <div className="simwrap">
      <div className={"simfig" + (paused ? " paused" : "")}>
        {view === "pakai" && (g === "L" ? <Lelaki step={step} k={rm ? 0 : k} /> : <Wanita step={step} k={rm ? 0 : k} />)}
        {view === "bahu" && <Bahu k={rm ? 0 : k} />}
        {view === "soalan" && (
          <div className="ask" style={{ background: "var(--paper)" }}>
            <Q q="Bilakah larangan ihram mula terpakai?" opts={[
              { t: "Sebaik sahaja kain ihram dipakai di hotel", why: "Memakai kain ialah persediaan. Tanpa niat, jemaah belum berada dalam ihram." },
              { t: "Selepas berniat ihram, di miqat atau sebelumnya", ok: true, why: "Niat ialah rukun. Larangan berkuat kuasa selepas niat hingga tahallul yang sah." },
              { t: "Selepas tiba di Makkah", why: "Miqat dilepasi sebelum Makkah. Larangan sudah bermula sejak niat." },
            ]} />
          </div>
        )}
        <span className="ill">Ilustrasi pembelajaran · pakaian asas legap untuk demonstrasi</span>
      </div>
      <div className="side">
        <div className="row">
          <button className="btn sm" aria-pressed={g === "L"} onClick={() => { setG("L"); reset(); }}>Lelaki</button>
          <button className="btn sm" aria-pressed={g === "W"} onClick={() => { setG("W"); reset(); setView("pakai"); }}>Wanita</button>
        </div>
        <div className="row">
          {tabs.map(([v, t]) => <button key={v} className="btn sm" aria-pressed={view === v} onClick={() => { setView(v); setK(0); }}>{t}</button>)}
        </div>
        {view === "pakai" && (
          <div className="pane hot">
            <div className="k">Langkah {step}/{S.length - 1}</div>
            <p style={{ fontWeight: 900, fontSize: 30 }}>{S[step].t}</p>
            <p>{S[step].d}</p>
          </div>
        )}
        {view === "bahu" && (
          <div className="pane hot"><div className="k">Idtiba'</div>
            <p>Membuka bahu kanan ialah sunat untuk lelaki <b>ketika tawaf umrah sahaja</b>, bukan sepanjang ihram. Tutup semula kedua-dua bahu selepas tawaf dan ketika solat.</p></div>
        )}
        {view === "soalan" && <div className="pane"><div className="k">Bincang dahulu</div><p>Beri audiens 30 saat berbincang, kemudian klik pilihan atau "Dedahkan jawapan".</p></div>}
        <div className="pane warn"><div className="k">Kesalahan lazim</div>
          <p>{g === "L" ? (view === "bahu" ? "Membuka bahu kanan sepanjang perjalanan — idtiba' hanya sunat ketika tawaf umrah." : "Menganggap kain ihram sama dengan niat — niat dalam hati ialah rukun.") : "Memakai penutup muka atau sarung tangan selepas niat — elakkan mengikut hukum asal ihram."}</p></div>
        <div className="ctl" style={{ marginTop: "auto" }}>
          <button className="btn pri" onClick={play} disabled={view === "soalan"}>▶ Main</button>
          <button className="btn" aria-pressed={paused} onClick={() => setPaused(!paused)} disabled={view === "soalan"}>❚❚ {paused ? "Sambung" : "Jeda"}</button>
          <button className="btn gold" onClick={next} disabled={view !== "pakai"}>Langkah seterusnya ›</button>
          <button className="btn" onClick={reset}>↺ Ulang dari awal</button>
        </div>
      </div>
    </div>
  );
}
