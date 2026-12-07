import React, { useState, useEffect, useCallback } from "react";
import { createRoot } from "react-dom/client";
import { RMContext, NavContext } from "./common.jsx";
import { SLIDES, CHAPTERS, SIMS, INFO } from "./slides.jsx";

function useScale() {
  const calc = () => Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
  const [s, setS] = useState(calc);
  useEffect(() => { const f = () => setS(calc()); window.addEventListener("resize", f); return () => window.removeEventListener("resize", f); }, []);
  return s;
}

function Rosette({ cls }) {
  const rings = [60, 110, 165, 225, 290];
  return (
    <svg className={"ros " + cls} viewBox="-350 -350 700 700" aria-hidden="true">
      <g fill="none" strokeWidth="1.6">
        {rings.map((r, i) => (
          <g key={r} stroke={i % 2 ? "#0d6b53" : "#b8862a"} strokeOpacity={i % 2 ? 0.16 : 0.28}>
            {[0, 45].concat(i > 1 ? [22.5, 67.5] : []).map((a) => <rect key={a} x={-r * 0.707} y={-r * 0.707} width={r * 1.414} height={r * 1.414} transform={`rotate(${a})`} />)}
            <circle r={r * 0.55} />
          </g>
        ))}
        {Array.from({ length: 16 }, (_, i) => <line key={i} x1="0" y1="0" x2="0" y2="-330" stroke="#b8862a" strokeOpacity=".12" transform={`rotate(${i * 22.5})`} />)}
        <circle r="330" stroke="#b8862a" strokeOpacity=".3" strokeDasharray="2 10" />
      </g>
    </svg>
  );
}

function App() {
  const scale = useScale();
  const [idx, setIdx] = useState(0);
  const [menu, setMenu] = useState(false);
  const [notes, setNotes] = useState(false);
  const [info, setInfo] = useState(-1);
  const [rm, setRm] = useState(() => { try { return window.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) { return false; } });
  const N = SLIDES.length;
  const go = useCallback((i) => { setIdx(Math.max(0, Math.min(N - 1, i))); setMenu(false); setInfo(-1); }, [N]);
  const goId = useCallback((id) => go(SLIDES.findIndex((s) => s.id === id)), [go]);
  const goCh = useCallback((c) => go(SLIDES.findIndex((s) => s.ch === c)), [go]);

  useEffect(() => {
    const k = (e) => {
      const t = e.target;
      if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA")) return;
      if (e.key === "ArrowRight" || e.key === "PageDown") { e.preventDefault(); go(idx + 1); }
      else if (e.key === "ArrowLeft" || e.key === "PageUp") { e.preventDefault(); go(idx - 1); }
      else if (e.key === "Escape") { setMenu(false); setNotes(false); setInfo(-1); }
    };
    window.addEventListener("keydown", k);
    return () => window.removeEventListener("keydown", k);
  }, [idx, go]);

  const full = () => {
    try {
      if (document.fullscreenElement) document.exitFullscreen();
      else (document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen).call(document.documentElement);
    } catch (e) { /* ditolak oleh pelayar */ }
  };

  const base = SLIDES[idx];
  const infos = INFO(base.id);
  const sl = info >= 0 && infos[info] ? infos[info] : base;
  const Body = sl.body;
  const ch = CHAPTERS.find((c) => c.id === sl.ch);
  const left = (window.innerWidth - 1920 * scale) / 2, top = (window.innerHeight - 1080 * scale) / 2;
  const nt = sl.notes || {};

  return (
    <RMContext.Provider value={rm}>
      <NavContext.Provider value={{ go, goId, goCh }}>
        <div className={"stage" + (rm ? " rm" : "")} style={{ transform: `translate(${left}px,${top}px) scale(${scale})` }}>
          <Rosette cls="r1" /><Rosette cls="r2" />
          {sl !== base && (
            <div className="infobar" role="note">
              <span>＋ Info tambahan · {sl.title}</span>
              {infos.length > 1 && infos.map((e, i) => <button key={e.id} className="btn sm" style={{ marginLeft: i ? 0 : "auto" }} aria-pressed={i === info} onClick={() => setInfo(i)}>{i + 1}</button>)}
              <button className="btn sm gold" onClick={() => setInfo(-1)}>↩ Kembali ke slaid</button>
            </div>
          )}
          <section key={sl.id} className={"slide fade" + (sl !== base ? " info" : "")} aria-label={sl.title}><Body /></section>
          <div className="prog" style={{ width: ((idx + 1) / N) * 100 + "%" }} />
          {menu && (
            <div className="ovl" onClick={(e) => e.target === e.currentTarget && setMenu(false)}>
              <div className="menu" role="dialog" aria-label="Menu bab">
                <div className="row"><h2 style={{ flex: 1 }}>Menu bab</h2><button className="btn" onClick={() => setMenu(false)}>Tutup ✕</button></div>
                <div className="grid g4">
                  {SIMS.map((s) => <button key={s.id} className="simbtn" onClick={() => goId(s.id)}><b>Simulasi {s.t}</b><span>{s.d}</span></button>)}
                </div>
                <div className="grid g4" style={{ gap: 16 }}>
                  {CHAPTERS.map((c) => (
                    <div key={c.id} className="ch">
                      <b>{c.name}</b>{c.pg && <span className="t22 mut">Modul hlm. {c.pg}</span>}
                      {SLIDES.map((s, i) => s.ch === c.id && <button key={s.id} className={i === idx ? "cur" : ""} onClick={() => go(i)}>{s.sim ? "▶ " : ""}{s.title}{INFO(s.id).length ? " ＋" : ""}</button>)}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
          {notes && (
            <aside className="drawer" aria-label="Nota pembimbing">
              <div className="row"><h3 style={{ flex: 1 }}>Nota Pembimbing</h3><button className="btn sm" onClick={() => setNotes(false)}>Tutup ✕</button></div>
              <div className="lab">{sl.title}</div>
              {nt.t && <p className="nb">{nt.t}</p>}
              {nt.demo && <><div className="lab">Arahan demonstrasi</div><p className="nb">{nt.demo}</p></>}
              {nt.soalan && <><div className="lab">Soalan lisan</div><p className="nb">{nt.soalan}</p></>}
              {nt.jawapan && <><div className="lab">Jawapan ringkas</div><p className="nb">{nt.jawapan}</p></>}
              {nt.hlm && <><div className="lab">Rujukan PDF</div><p className="nb">Modul Kursus Umrah Lengkap, hlm. {nt.hlm}</p></>}
              <p className="nb mut" style={{ fontSize: 20 }}>Kekunci ← → untuk tukar slaid · Esc untuk tutup panel.</p>
            </aside>
          )}
          <nav className="nav" aria-label="Kawalan penceramah">
            <button className="btn" onClick={() => go(idx - 1)} disabled={idx === 0}>‹ Sebelumnya</button>
            <span className="cnt" aria-live="polite">{idx + 1} / {N}</span>
            <button className="btn pri" onClick={() => go(idx + 1)} disabled={idx === N - 1}>Seterusnya ›</button>
            <span className="ttl">{ch ? ch.name : ""} · {base.title}</span>
            {infos.length > 0 && <button className="btn gold" aria-pressed={info >= 0} onClick={() => { setInfo(info >= 0 ? -1 : 0); setMenu(false); }}>{info >= 0 ? "↩ Kembali" : "＋ Info tambahan"}</button>}
            <button className="btn" aria-pressed={menu} onClick={() => { setMenu(!menu); setNotes(false); }}>☰ Menu Bab</button>
            <button className="btn" aria-pressed={notes} onClick={() => { setNotes(!notes); setMenu(false); }}>Nota Pembimbing</button>
            <button className="btn" aria-pressed={rm} onClick={() => setRm(!rm)}>Kurangkan gerakan</button>
            <button className="btn" onClick={full}>⛶ Skrin Penuh</button>
          </nav>
        </div>
      </NavContext.Provider>
    </RMContext.Provider>
  );
}

createRoot(document.getElementById("root")).render(<App />);
