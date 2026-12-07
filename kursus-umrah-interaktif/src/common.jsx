import React, { useState, useEffect, useRef, createContext, useContext } from "react";

export const RMContext = createContext(false);
export const useRM = () => useContext(RMContext);
export const NavContext = createContext({ go: () => {} });
export const useNav = () => useContext(NavContext);

/* rAF loop that always calls the latest callback */
export function useLoop(active, cb) {
  const ref = useRef(cb);
  ref.current = cb;
  useEffect(() => {
    if (!active) return;
    let id, last = performance.now();
    const f = (now) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      ref.current(dt);
      id = requestAnimationFrame(f);
    };
    id = requestAnimationFrame(f);
    return () => cancelAnimationFrame(id);
  }, [active]);
}

export const Top = ({ chip, pg }) => (
  <div className="top">
    <span className="chip">{chip}</span>
    {pg && <span className="pg">Modul PDF hlm. {pg}</span>}
  </div>
);

export const Ar = ({ ar, m, s, size }) => (
  <div className="arbox">
    {ar && <div className="ar" lang="ar" style={size ? { fontSize: size } : null}>{ar}</div>}
    {m && <div className="m">{m}</div>}
    {s && <div className="s">{s}</div>}
  </div>
);

/* Question: audience discusses first; any option click shows its reason; reveal shows all */
export function Q({ q, opts, cols = 1, onRight, small }) {
  const [picked, setPicked] = useState([]);
  const [all, setAll] = useState(false);
  const pick = (i) => {
    if (!picked.includes(i)) setPicked([...picked, i]);
    if (opts[i].ok && onRight) onRight();
  };
  const shown = (i) => all || picked.includes(i);
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {q && <h3 style={small ? { fontSize: 30 } : null}>{q}</h3>}
      <div className="opts" style={{ gridTemplateColumns: `repeat(${cols},minmax(0,1fr))` }}>
        {opts.map((o, i) => (
          <button key={i} className={"opt" + (shown(i) ? (o.ok ? " right" : " wrong") : "")} onClick={() => pick(i)} style={small ? { fontSize: 25 } : null}>
            <span className="l">{shown(i) ? (o.ok ? "✓" : "✗") : "ABCDE"[i]}</span>
            <span>
              {o.t}
              {shown(i) && <span className="why">{o.ok ? "Tepat: " : "Kurang tepat: "}{o.why}</span>}
            </span>
          </button>
        ))}
      </div>
      <div className="row">
        <button className="btn sm gold" onClick={() => { setAll(true); onRight && onRight(); }}>Dedahkan jawapan</button>
        <button className="btn sm" onClick={() => { setPicked([]); setAll(false); }}>Cuba semula</button>
      </div>
    </div>
  );
}

export function Checklist({ items, cols = 2, size }) {
  const [on, setOn] = useState(() => items.map(() => false));
  const n = on.filter(Boolean).length;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
      <div className="grid" style={{ gridTemplateColumns: `repeat(${cols},minmax(0,1fr))`, gap: 12 }}>
        {items.map((t, i) => (
          <button key={i} className={"chk" + (on[i] ? " on" : "")} aria-pressed={on[i]} style={size ? { fontSize: size } : null}
            onClick={() => setOn(on.map((v, j) => (j === i ? !v : v)))}>
            <span className="bx">{on[i] ? "✓" : ""}</span><span>{t}</span>
          </button>
        ))}
      </div>
      <div className="row t26">
        <b>{n}/{items.length} ditanda</b>
        <div className="meter"><i style={{ width: (100 * n) / items.length + "%" }} /></div>
        <button className="btn sm" onClick={() => setOn(items.map(() => false))}>Kosongkan</button>
      </div>
    </div>
  );
}

export function Reveal({ label, children, gold }) {
  const [o, setO] = useState(false);
  return o ? <div className="fade">{children}</div> : (
    <div><button className={"btn " + (gold ? "gold" : "pri")} onClick={() => setO(true)}>{label}</button></div>
  );
}

/* Step-by-step reveal list, one click per item */
export function Steps({ items, render }) {
  const [n, setN] = useState(1);
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
      {items.slice(0, n).map((it, i) => <div key={i} className="fade">{render(it, i)}</div>)}
      <div className="row">
        {n < items.length && <button className="btn pri" onClick={() => setN(n + 1)}>Langkah seterusnya ({n}/{items.length})</button>}
        {n > 1 && <button className="btn sm" onClick={() => setN(1)}>Ulang dari awal</button>}
        {n < items.length && <button className="btn sm" onClick={() => setN(items.length)}>Tunjuk semua</button>}
      </div>
    </div>
  );
}

export const StepCard = ({ n, t, d }) => (
  <div className="card" style={{ flexDirection: "row", alignItems: "flex-start", gap: 20, padding: "16px 24px" }}>
    <span style={{ flex: "none", width: 56, height: 56, borderRadius: "50%", background: "var(--em)", color: "#fff", display: "grid", placeItems: "center", fontWeight: 900, fontSize: 28 }}>{n}</span>
    <div><div className="t30" style={{ fontWeight: 900, color: "var(--em2)" }}>{t}</div><div className="t26">{d}</div></div>
  </div>
);
