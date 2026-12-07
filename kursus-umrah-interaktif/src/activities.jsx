import React, { useState } from "react";
import { Q, useNav } from "./common.jsx";

/* ---------- Bab 1: klasifikasi rukun / wajib / sunat ---------- */
const KITEMS = [
  ["Niat ihram", "R"], ["Berniat ihram di miqat atau sebelumnya", "W"], ["Tawaf tujuh pusingan", "R"], ["Mencium Hajar Aswad", "S"],
  ["Menjaga larangan ihram", "W"], ["Saie tujuh perjalanan", "R"], ["Membaca talbiah", "S"], ["Bercukur atau bergunting", "R"],
  ["Idtiba' ketika tawaf", "S"], ["Tertib: rukun mengikut susunan", "R"],
];
const KCAT = {
  R: { n: "Rukun", c: "var(--em)", why: "Tidak boleh diganti dengan dam; mesti disempurnakan." },
  W: { n: "Wajib", c: "var(--gold)", why: "Jika dilanggar, umrah sah tetapi boleh mewajibkan dam." },
  S: { n: "Sunat", c: "#5b6f8a", why: "Meninggalkannya tidak mewajibkan dam." },
};
export function Klasifikasi() {
  const [i, setI] = useState(0);
  const [ans, setAns] = useState(null);
  const [done, setDone] = useState([]);
  const [item, cat] = KITEMS[i] || [];
  const choose = (c) => { if (ans) return; setAns(c); setDone([...done, { item, cat, ok: c === cat }]); };
  const next = () => { setI(i + 1); setAns(null); };
  const reset = () => { setI(0); setAns(null); setDone([]); };
  const fin = i >= KITEMS.length;
  return (
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.25fr) minmax(0,1fr)", flex: 1, minHeight: 0 }}>
      <div className="card" style={{ justifyContent: "center", gap: 22, padding: 36 }}>
        {!fin ? (
          <>
            <div className="k">Contoh {i + 1} daripada {KITEMS.length} · bincang dahulu</div>
            <div style={{ fontSize: 58, fontWeight: 900, lineHeight: 1.15, color: "var(--em2)" }}>{item}</div>
            <div className="grid g3">
              {Object.entries(KCAT).map(([k, v]) => (
                <button key={k} className={"opt" + (ans ? (k === cat ? " right" : k === ans ? " wrong" : "") : "")} style={{ justifyContent: "center", fontSize: 34, fontWeight: 900 }} onClick={() => choose(k)}>{v.n}</button>
              ))}
            </div>
            {ans && (
              <div className="note fade"><b>{ans === cat ? "Tepat!" : "Belum tepat."} Ini {KCAT[cat].n.toLowerCase()}.</b> {KCAT[cat].why}</div>
            )}
            <div className="row">
              {ans && <button className="btn pri" onClick={next}>{i < KITEMS.length - 1 ? "Contoh seterusnya ›" : "Lihat keputusan ›"}</button>}
              <button className="btn sm" onClick={reset}>↺ Ulang aktiviti</button>
            </div>
          </>
        ) : (
          <>
            <h2>{done.filter((d) => d.ok).length}/{KITEMS.length} dikelaskan dengan tepat</h2>
            <p className="t30">Rukun mesti disempurnakan. Wajib yang ditinggalkan boleh mewajibkan dam. Sunat tidak mewajibkan dam.</p>
            <div><button className="btn pri" onClick={reset}>↺ Cuba semula</button></div>
          </>
        )}
      </div>
      <div className="grid" style={{ gridTemplateRows: "repeat(3,minmax(0,1fr))", gap: 14 }}>
        {Object.entries(KCAT).map(([k, v]) => (
          <div key={k} className="card" style={{ borderColor: v.c, padding: "14px 20px", gap: 6, overflow: "hidden" }}>
            <b style={{ fontSize: 28, color: v.c }}>{v.n}</b>
            <div className="t22">{done.filter((d) => d.cat === k).map((d) => (d.ok ? "✓ " : "✗ ") + d.item).join(" · ") || <span className="mut">—</span>}</div>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ---------- Bab 3: situasi perjalanan ---------- */
const ROUTES = [
  { n: "Malaysia → Jeddah → Makkah", stops: [
    ["Rumah / hotel", "ok", "Paling selesa: mandi sunat dan pakai ihram lebih awal. Belum berniat, jadi larangan belum terpakai.", "mid", "Niat sebelum miqat adalah sah, tetapi larangan bermula sepanjang perjalanan panjang. Ikut makluman pembimbing."],
    ["KLIA sebelum berlepas", "ok", "Boleh. Pastikan kain ihram dalam beg kabin, bukan bagasi daftar masuk.", "mid", "Sah kerana sebelum miqat, tetapi larangan bermula lebih awal. Ikut makluman pembimbing."],
    ["Dalam pesawat, sebelum miqat", "mid", "Masih sempat tetapi ruang sempit. Modul menyarankan pakai ihram lebih awal.", "ok", "Sah: berniat sebelum miqat mengikut makluman pembimbing atau pengumuman."],
    ["Sejajar miqat (dalam pesawat)", "bad", "Terlalu lewat untuk bersiap. Saat ini jemaah sepatutnya sudah bersedia untuk berniat.", "ok", "Tepat: berniat ketika sejajar miqat dalam pesawat."],
    ["Lapangan terbang Jeddah", "bad", "Sudah melepasi miqat. Jangan tunggu sampai di Jeddah.", "bad", "Melepasi miqat tanpa niat. Segera berniat dan rujuk pembimbing: kembali ke miqat yang sah atau dam."],
    ["Makkah", "bad", "Terlalu lewat; miqat sudah lama dilepasi.", "bad", "Melepasi miqat tanpa niat. Rujuk pembimbing tentang kembali ke miqat atau dam."],
  ] },
  { n: "Malaysia → Madinah → Makkah", stops: [
    ["Hotel di Madinah", "ok", "Ziarah Madinah dengan pakaian biasa. Sediakan dan pakai ihram sebelum berangkat ke Makkah.", "mid", "Sah kerana sebelum miqat, tetapi larangan bermula lebih awal. Ikut makluman pembimbing."],
    ["Bir Ali (Zulhulaifah)", "ok", "Boleh bersiap di Bir Ali sebelum berniat.", "ok", "Tepat: berniat sebelum atau di Bir Ali."],
    ["Dalam bas selepas Bir Ali", "bad", "Miqat sudah dilepasi.", "bad", "Melepasi miqat tanpa niat. Rujuk pembimbing."],
    ["Makkah", "bad", "Terlalu lewat.", "bad", "Melepasi miqat tanpa niat. Rujuk pembimbing."],
  ] },
  { n: "Makkah → Tanah Halal → Makkah", stops: [
    ["Hotel di Makkah", "ok", "Boleh bersiap di hotel selepas umrah terdahulu selesai.", "bad", "Masih di Tanah Haram. Untuk umrah baharu, keluar ke Tanah Halal untuk berniat."],
    ["Tan'im / Ji'ranah (Tanah Halal)", "ok", "Boleh bersiap di sini sebelum berniat.", "ok", "Tepat: berniat di Tanah Halal sebelum kembali."],
    ["Masjidil Haram", "bad", "Terlalu lewat.", "bad", "Niat perlu dibuat di Tanah Halal terlebih dahulu."],
  ] },
];
export function Situasi() {
  const [r, setR] = useState(0);
  const [mode, setMode] = useState(0);
  const [sel, setSel] = useState([null, null]);
  const R = ROUTES[r], N = R.stops.length;
  const cur = sel[mode];
  const pct = (i) => 6 + (88 * i) / (N - 1);
  const st = cur != null ? R.stops[cur] : null;
  const res = st ? (mode === 0 ? [st[1], st[2]] : [st[3], st[4]]) : null;
  const lab = { ok: ["Tepat", "ok"], mid: ["Boleh, dengan catatan", "mid"], bad: ["Tidak tepat", "bad"] };
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20, flex: 1 }}>
      <div className="row">
        {ROUTES.map((x, i) => <button key={i} className="btn sm" aria-pressed={r === i} onClick={() => { setR(i); setSel([null, null]); }}>{x.n}</button>)}
      </div>
      <div className="row">
        <button className="btn" aria-pressed={mode === 0} onClick={() => setMode(0)}>Soalan 1 · Bila perlu BERSEDIA?</button>
        <button className="btn" aria-pressed={mode === 1} onClick={() => setMode(1)}>Soalan 2 · Bila BERNIAT?</button>
      </div>
      <div className="card" style={{ position: "relative", height: 300, padding: 0 }}>
        <div style={{ position: "absolute", left: "6%", right: "6%", top: 120, height: 10, background: "var(--line)", borderRadius: 9 }} />
        {cur != null && <div style={{ position: "absolute", left: `calc(${pct(cur)}% - 34px)`, top: 40, fontSize: 56, transition: "left .9s ease", color: "var(--em)" }} aria-hidden="true">✈</div>}
        {R.stops.map((s, i) => {
          const v = sel[mode] === i ? s[mode === 0 ? 1 : 3] : null;
          return (
            <button key={i} onClick={() => { const n = [...sel]; n[mode] = i; setSel(n); }}
              style={{ all: "unset", cursor: "pointer", position: "absolute", left: `calc(${pct(i)}% - 110px)`, top: 100, width: 220, textAlign: "center" }}>
              <span style={{ display: "block", margin: "0 auto", width: 50, height: 50, borderRadius: "50%", border: "5px solid var(--em)", background: v ? (v === "ok" ? "var(--ok)" : v === "mid" ? "var(--gold)" : "var(--bad)") : "var(--paper)" }} />
              <span style={{ display: "block", fontSize: 24, fontWeight: 900, marginTop: 12, lineHeight: 1.2 }}>{s[0]}</span>
            </button>
          );
        })}
      </div>
      {res ? (
        <div className={"card fade " + (res[0] === "ok" ? "em" : res[0] === "mid" ? "gold" : "")} key={mode + "-" + cur} style={res[0] === "bad" ? { background: "var(--badL)", borderColor: "#e0a7a2" } : null}>
          <div><span className={"tag " + lab[res[0]][1]}>{lab[res[0]][0]}</span></div>
          <p className="t30">{res[1]}</p>
        </div>
      ) : <p className="t30 mut">Klik satu hentian untuk menjawab. Beri audiens masa berbincang dahulu.</p>}
      <div className="note">Ingat soalan pembukaan: memakai kain di hotel ialah <b>persediaan</b>. Ihram bermula apabila <b>berniat</b> di miqat atau sebelumnya.</div>
    </div>
  );
}

/* ---------- Bab 3: larangan dengan penapis ---------- */
const LAR = [
  ["Memakai pakaian dibentuk mengikut anggota badan (baju, seluar, stoking)", "L"], ["Menutup kepala dengan penutup yang dilarang", "L"],
  ["Menutup muka mengikut hukum asal", "W"], ["Memakai sarung tangan", "W"], ["Memakai wangian", "K"], ["Memakai minyak pada rambut atau janggut", "K"],
  ["Memotong kuku", "K"], ["Menghilangkan rambut atau bulu badan", "K"], ["Akad nikah atau menikahkan orang lain", "K"],
  ["Pendahuluan persetubuhan dengan syahwat", "K"], ["Persetubuhan", "K"], ["Memburu binatang buruan darat yang halal dimakan", "K"], ["Merosakkan tumbuhan dilindungi di Tanah Haram", "H"],
];
const LTAG = { L: "Lelaki", W: "Wanita", K: "Kedua-duanya", H: "Semua di Tanah Haram" };
export function Larangan() {
  const [f, setF] = useState("A");
  const on = (t) => f === "A" || t === f || t === "K" || t === "H";
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16, flex: 1 }}>
      <div className="row">
        <span className="t26"><b>Tapis:</b></span>
        {[["A", "Semua"], ["L", "Jemaah lelaki"], ["W", "Jemaah wanita"]].map(([k, t]) => <button key={k} className="btn sm" aria-pressed={f === k} onClick={() => setF(k)}>{t}</button>)}
      </div>
      <div className="grid" style={{ gridTemplateColumns: "repeat(3,minmax(0,1fr))", gap: 10 }}>
        {LAR.map(([t, g], i) => (
          <div key={i} className="card" style={{ padding: "10px 16px", gap: 4, opacity: on(g) ? 1 : 0.25, transition: "opacity .3s", borderColor: on(g) && f !== "A" ? "var(--em)" : undefined }}>
            <div className="t22"><b style={{ color: "var(--goldD)" }}>{i + 1}.</b> {t}</div>
            <div style={{ fontSize: 18, fontWeight: 900, color: "var(--em)" }}>{LTAG[g]}</div>
          </div>
        ))}
      </div>
      <div className="note" style={{ fontSize: 23 }}>Pakaian lelaki tidak dilarang hanya kerana kainnya berjahit; yang dimaksudkan ialah pakaian yang dibentuk mengikut anggota. Larangan tumbuhan ialah hukum kehormatan Tanah Haram.</div>
    </div>
  );
}

/* ---------- Bab 5: aktiviti kes ---------- */
const KES = [
  { n: "Kopiah terlupa", t: ["Ahmad sudah berniat ihram. Dia ", { m: "terlupa" }, " lalu memakai kopiah semasa turun bas, dan ", { m: "menanggalkannya sebaik teringat" }, "."],
    o: [["Dam Takhyir dan Taqdir", 0, "Itu bagi pelanggaran sengaja yang memenuhi syarat."], ["Hentikan segera; lazimnya tiada dam", 1, "Taraffuh kerana terlupa yang dimaafkan: hentikan segera, lazimnya tiada dosa dan fidyah."], ["Umrahnya batal", 0, "Memakai kopiah tidak membatalkan umrah."]] },
  { n: "Satu kuku terpotong", t: ["Kak Siti dalam ihram ", { m: "terpotong satu kuku" }, " kerana ", { m: "terlupa" }, "."],
    o: [["Tiada apa-apa kerana terlupa", 0, "Itlaf (memotong kuku) tidak gugur fidyahnya walaupun terlupa."], ["Fidyah satu cupak makanan jika memenuhi syarat", 1, "1 kuku = 1 cupak makanan (hlm. 27)."], ["Dam seekor kambing", 0, "Dam penuh bagi tiga atau lebih jika syarat dipenuhi."]] },
  { n: "Bergunting terlalu awal", t: ["Pak Ali bergunting selepas ", { m: "enam perjalanan saie" }, " kerana tersilap kira."],
    o: [["Tahallulnya sah", 0, "Saie belum cukup tujuh, jadi tahallul belum sah."], ["Sempurnakan saie, tahallul semula dan semak dam", 1, "Tertib: saie mesti lengkap sebelum bergunting."], ["Ulang umrah dari awal", 0, "Tidak perlu; sempurnakan bahagian yang tertinggal."]] },
  { n: "Terlepas miqat", t: ["Encik Rahman ", { m: "melepasi miqat tanpa niat" }, " dan ", { m: "tidak kembali ke miqat" }, " untuk membetulkannya."],
    o: [["Tiada dam", 0, "Berniat di miqat ialah wajib umrah."], ["Dam Tertib dan Taqdir", 1, "Terlepas miqat yang tidak diperbetulkan: Tertib dan Taqdir (kambing; jika tidak mampu, puasa 10 hari)."], ["Dam Takhyir dan Taqdir", 0, "Itu bagi wangian, pakaian, rambut atau kuku."]] },
  { n: "Wangian sengaja", t: ["Seorang jemaah ", { m: "sengaja" }, " memakai ", { m: "minyak wangi" }, " selepas berniat ihram."],
    o: [["Hentikan, bertaubat; Takhyir dan Taqdir jika memenuhi syarat", 1, "Pilih satu: seekor kambing, 12 cupak kepada 6 fakir miskin, atau puasa 3 hari."], ["Tiada apa-apa", 0, "Wangian dilarang selepas niat."], ["Tertib dan Ta'dil", 0, "Itu bagi persetubuhan yang merosakkan umrah."]] },
  { n: "Hajar Aswad", t: ["Puan Aminah ", { m: "tidak dapat mencium Hajar Aswad" }, " kerana kawasan terlalu sesak."],
    o: [["Fidyah satu cupak", 0, "Tiada fidyah bagi meninggalkan sunat."], ["Tiada dam; ia perkara sunat", 1, "Utamakan keselamatan; meninggalkan sunat tidak mewajibkan dam."], ["Tawafnya tidak sah", 0, "Tidak mencium Hajar Aswad tidak membatalkan tawaf."]] },
];
export function Kes() {
  const [i, setI] = useState(0);
  const [rev, setRev] = useState(false);
  const K = KES[i];
  return (
    <div className="grid" style={{ gridTemplateColumns: "360px minmax(0,1fr)", flex: 1, minHeight: 0 }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        {KES.map((k, j) => <button key={j} className="btn" aria-pressed={i === j} style={{ justifyContent: "flex-start" }} onClick={() => { setI(j); setRev(false); }}>Kes {j + 1} · {k.n}</button>)}
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 16 }} key={i}>
        <div className="card em"><p style={{ fontSize: 36, lineHeight: 1.35 }}>{K.t.map((s, j) => typeof s === "string" ? s : <mark key={j} className={rev ? "on" : ""}>{s.m}</mark>)}</p></div>
        <Q small q="Apakah hukum asas atau tindakan?" opts={K.o.map(([t, ok, why]) => ({ t, ok: !!ok, why }))} onRight={() => setRev(true)} />
        <div className="row">
          <button className="btn sm gold" onClick={() => setRev(true)}>Dedahkan fakta penentu</button>
          {rev && <span className="t26 fade">Fakta yang menentukan jawapan diserlahkan di atas.</span>}
        </div>
        <div className="note" style={{ fontSize: 23 }}>Kes sebenar mungkin berbeza (bilangan, tempoh, sengaja, terlupa, jahil atau uzur). <b>Rujuk pembimbing ibadah</b> sebelum menentukan dam atau fidyah.</div>
      </div>
    </div>
  );
}

/* ---------- Penutup: kuiz ---------- */
const KUIZ = [
  ["Hukum umrah menurut Syafi'i bagi yang mampu?", [["Wajib sekali", 1, "Muktamad Syafi'i: wajib sekali seumur hidup; seterusnya sunat."], ["Wajib setiap tahun", 0, "Tiada kewajipan tahunan."], ["Harus sahaja", 0, "Syafi'i: wajib sekali bagi yang memenuhi syarat."]]],
  ["Berapakah rukun umrah?", [["3", 0, "Ada lima rukun."], ["4", 0, "Ada lima rukun."], ["5", 1, "Niat ihram, tawaf, saie, bercukur atau bergunting, tertib."]]],
  ["Bilakah larangan ihram bermula?", [["Memakai kain", 0, "Memakai kain hanyalah persediaan."], ["Berniat ihram", 1, "Larangan bermula selepas niat hingga tahallul yang sah."], ["Sampai Makkah", 0, "Larangan sudah bermula sejak niat."]]],
  ["Miqat bagi laluan dari Madinah?", [["Bir Ali", 1, "Zulhulaifah (Bir Ali) bagi kedatangan dari Madinah."], ["Tan'im", 0, "Tan'im ialah Tanah Halal bagi yang sudah berada di Tanah Haram."], ["Hudaibiyah", 0, "Bukan miqat bagi laluan Madinah dalam modul ini."]]],
  ["Wanita haid boleh berniat ihram?", [["Ya", 1, "Boleh; tawaf ditangguhkan sehingga suci."], ["Tidak", 0, "Haid tidak menghalang niat ihram."]]],
  ["Kaabah berada di sebelah mana semasa tawaf?", [["Kanan", 0, "Kaabah mesti di sebelah kiri."], ["Kiri", 1, "Syarat sah: Kaabah di sebelah kiri, bergerak melawan arah jam."], ["Hadapan", 0, "Kaabah mesti di sebelah kiri."]]],
  ["Berapakah pusingan tawaf?", [["5", 0, "Mesti cukup tujuh."], ["7", 1, "Tujuh pusingan, mula dan tamat sejajar Hajar Aswad."], ["9", 0, "Tujuh pusingan."]]],
  ["Jika ragu lima atau enam ketika tawaf?", [["Ambil 5", 1, "Ambil bilangan yang diyakini lebih sedikit, lengkapkan baki."], ["Ambil 6", 0, "Ambil bilangan yang lebih sedikit."]]],
  ["Saie bermula di mana?", [["Safa", 1, "Bermula dari Bukit Safa."], ["Marwah", 0, "Perjalanan dari Marwah dahulu tidak dikira."]]],
  ["Safa ke Marwah dikira berapa kali?", [["1", 1, "Satu perjalanan sehala."], ["2", 0, "Marwah ke Safa barulah kiraan kedua."]]],
  ["Wuduk ialah syarat sah saie?", [["Ya", 0, "Wuduk sunat bagi saie, bukan syarat sah."], ["Tidak", 1, "Wuduk dan suci daripada hadas adalah sunat bagi saie."]]],
  ["Minimum rambut untuk tahallul jika mencukupi?", [["1", 0, "Minimum tiga helai."], ["2", 0, "Minimum tiga helai."], ["3 helai", 1, "Sekurang-kurangnya tiga helai rambut kepala sendiri."]]],
  ["Terlupa memakai kopiah: tindakan?", [["Terus pakai", 0, "Mesti dihentikan."], ["Tanggalkan segera", 1, "Hentikan segera; lazimnya tiada dam jika benar-benar terlupa."]]],
  ["Dam penuh Takhyir dan Taqdir: boleh dipilih puasa berapa hari?", [["3", 1, "Pilih satu: seekor kambing, 12 cupak atau puasa 3 hari."], ["7", 0, "Bukan kadar Takhyir dan Taqdir."], ["10", 0, "10 hari ialah kadar dam Tertib dan Taqdir."]]],
  ["Dam boleh menggantikan tawaf yang tidak cukup?", [["Ya", 0, "Rukun tidak boleh diganti dengan dam."], ["Tidak", 1, "Tawaf ialah rukun; mesti disempurnakan."]]],
];
export function Kuiz() {
  const [i, setI] = useState(0);
  const [q, opts] = KUIZ[i];
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18, flex: 1 }}>
      <div className="row">
        <span className="tag mid" style={{ fontSize: 26 }}>Soalan {i + 1}/15</span>
        <div className="meter"><i style={{ width: ((i + 1) / 15) * 100 + "%" }} /></div>
      </div>
      <div key={i} className="fade" style={{ flex: 1 }}>
        <Q q={q} cols={opts.length === 2 ? 2 : 3} opts={opts.map(([t, ok, why]) => ({ t, ok: !!ok, why }))} />
      </div>
      <div className="row">
        <button className="btn" onClick={() => setI(Math.max(0, i - 1))} disabled={i === 0}>‹ Soalan sebelumnya</button>
        <button className="btn pri" onClick={() => setI(Math.min(14, i + 1))} disabled={i === 14}>Soalan seterusnya ›</button>
        <button className="btn sm" onClick={() => setI(0)}>↺ Mula semula kuiz</button>
      </div>
    </div>
  );
}

/* ---------- Penutup: susun perjalanan ---------- */
const SUSUN = [
  "Mandi sunat dan memakai pakaian ihram",
  "Berniat ihram di miqat atau sebelumnya, kemudian bertalbiah",
  "Tawaf tujuh pusingan, mula di Hajar Aswad",
  "Solat sunat tawaf dan minum zamzam",
  "Saie tujuh perjalanan, Safa ke Marwah",
  "Bercukur atau bergunting: tahallul",
];
const MIX = [3, 5, 0, 4, 2, 1];
export function Susun() {
  const [slots, setSlots] = useState([]);
  const [chk, setChk] = useState(false);
  const pool = MIX.filter((x) => !slots.includes(x));
  const full = slots.length === SUSUN.length;
  const right = slots.filter((x, i) => x === i).length;
  return (
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1fr) minmax(0,1.1fr)", flex: 1, minHeight: 0 }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        <h3>Kad amalan · klik mengikut urutan</h3>
        {pool.map((x) => <button key={x} className="opt" onClick={() => { setSlots([...slots, x]); setChk(false); }}><span className="l">+</span><span>{SUSUN[x]}</span></button>)}
        {!pool.length && <p className="t26 mut">Semua kad sudah disusun.</p>}
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        <h3>Perjalanan umrah saya</h3>
        {SUSUN.map((_, i) => {
          const x = slots[i];
          return (
            <button key={i} className={"slot" + (x != null ? " fill" : "") + (chk && x != null ? (x === i ? " ok" : " no") : "")} style={{ cursor: x != null ? "pointer" : "default", textAlign: "left" }}
              onClick={() => { if (x != null) { setSlots(slots.filter((_, j) => j !== i)); setChk(false); } }}>
              <span className="n">{i + 1}</span><span>{x != null ? SUSUN[x] : ""}</span>
            </button>
          );
        })}
        <div className="row">
          <button className="btn pri" disabled={!full} onClick={() => setChk(true)}>Semak susunan</button>
          <button className="btn gold" onClick={() => { setSlots([0, 1, 2, 3, 4, 5]); setChk(true); }}>Tunjuk jawapan</button>
          <button className="btn" onClick={() => { setSlots([]); setChk(false); }}>↺ Ulang</button>
        </div>
        {chk && <div className="note fade">{right === 6 ? "Tepat! Niat → tawaf → saie → tahallul mengikut tertib. Solat sunat tawaf dan zamzam ialah amalan sunat selepas tawaf." : `${right}/6 di kedudukan betul. Klik kad di slot untuk mengalihkannya, kemudian semak semula.`}</div>}
      </div>
    </div>
  );
}

export function SimLink({ id, label }) {
  const { goId } = useNav();
  return <button className="btn pri" onClick={() => goId(id)}>{label} ›</button>;
}
