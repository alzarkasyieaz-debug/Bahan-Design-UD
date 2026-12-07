import React, { useState } from "react";
import { Top, Ar, Q, Checklist, Reveal, Steps, StepCard, useNav } from "./common.jsx";
import { Klasifikasi, Situasi, Larangan, Kes, Kuiz, Susun, SimLink } from "./activities.jsx";
import { SimIhram } from "./sim-ihram.jsx";
import { SimTawaf } from "./sim-tawaf.jsx";
import { SimSaie } from "./sim-saie.jsx";
import { SimTahallul } from "./sim-tahallul.jsx";
import { EXTRA } from "./extra.jsx";

export const CHAPTERS = [
  { id: 0, name: "Pembukaan" },
  { id: 1, name: "1 · Mengenali Ibadah Umrah", pg: "3–5" },
  { id: 2, name: "2 · Persediaan Sebelum Berangkat", pg: "6–10" },
  { id: 3, name: "3 · Ihram dan Miqat", pg: "11–15" },
  { id: 4, name: "4 · Tawaf, Saie dan Tahallul", pg: "16–23" },
  { id: 5, name: "5 · Dam dan Perkara yang Menyebabkan Dam", pg: "24–28" },
  { id: 6, name: "6 · Penutup", pg: "29–31" },
];
export const SIMS = [
  { id: "sim-ihram", t: "A · Pemakaian Ihram", d: "Demonstrasi berperingkat lelaki & wanita" },
  { id: "sim-tawaf", t: "B · Tawaf", d: "Arah, laluan Hijir Ismail, kiraan 7 pusingan" },
  { id: "sim-saie", t: "C · Saie", d: "Satu perjalanan vs pergi balik, 7 tamat di Marwah" },
  { id: "sim-tahallul", t: "D · Tahallul", d: "Masa yang betul dan kadar 3 helai" },
];

function Opening() {
  const [v, setV] = useState(null);
  return (
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.5fr) minmax(0,1fr)", flex: 1, alignItems: "center", gap: 50 }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 26 }}>
        <div className="t26" style={{ color: "var(--goldD)", fontWeight: 900 }}>Kursus Umrah Interaktif | Dari Persediaan hingga Tahallul</div>
        <h1 style={{ fontSize: 66 }}>Seorang jemaah sudah memakai dua helai kain ihram di hotel. Adakah beliau sudah berada dalam keadaan ihram?</h1>
        <div className="row">
          <button className={"btn" + (v === "ya" ? " pri" : "")} onClick={() => setV("ya")}>Ya, sudah</button>
          <button className={"btn" + (v === "belum" ? " pri" : "")} onClick={() => setV("belum")}>Belum</button>
          <span className="t26 mut">Angkat tangan dahulu, kemudian klik.</span>
        </div>
        <Reveal label="Lihat penjelasan" gold>
          <div className="card em" style={{ gap: 12 }}>
            <p style={{ fontSize: 36, fontWeight: 900, color: "var(--em2)" }}>Belum, jika beliau belum berniat.</p>
            <p className="t30">Memakai kain ihram hanyalah <b>persediaan</b>. Seseorang masuk ke dalam ihram apabila <b>berniat</b>: niat di hati ialah rukun. Selepas niat barulah larangan ihram berkuat kuasa hingga tahallul yang sah.</p>
            <p className="t26 mut">Kita akan kembali kepada situasi ini dalam Bab 3: Miqat. (Modul hlm. 5 & 11)</p>
          </div>
        </Reveal>
      </div>
      <svg viewBox="0 0 520 600" role="img" aria-label="Dua helai kain ihram terlipat di bilik hotel" style={{ width: "100%" }}>
        <path d="M30,580 L30,250 Q30,90 260,20 Q490,90 490,250 L490,580Z" fill="#b8862a" fillOpacity=".1" stroke="#b8862a" strokeWidth="3" />
        <path d="M46,566 L46,256 Q46,110 260,40 Q474,110 474,256 L474,566Z" fill="#fffdf7" stroke="#0d6b53" strokeWidth="3" />
        <g fill="none" stroke="#b8862a" strokeOpacity=".5" strokeWidth="2" transform="translate(260,120)"><rect x="-22" y="-22" width="44" height="44" /><rect x="-22" y="-22" width="44" height="44" transform="rotate(45)" /><circle r="9" /></g>
        <rect x="320" y="170" width="120" height="180" rx="10" fill="#e7f0ec" stroke="#9fd1bd" strokeWidth="4" />
        <circle cx="340" cy="265" r="8" fill="#b8862a" />
        <text x="380" y="160" textAnchor="middle" fontSize="22" fill="#4a5953">bilik hotel</text>
        <rect x="80" y="420" width="360" height="70" rx="12" fill="#fdfcf7" stroke="#b9c2bb" strokeWidth="4" />
        <rect x="100" y="360" width="320" height="64" rx="12" fill="#fdfcf7" stroke="#b9c2bb" strokeWidth="4" />
        <text x="260" y="400" textAnchor="middle" fontSize="24" fontWeight="900" fill="#0d6b53">rida'</text>
        <text x="260" y="463" textAnchor="middle" fontSize="24" fontWeight="900" fill="#0d6b53">izar</text>
        <text x="120" y="320" fontSize="120" fontWeight="900" fill="#b8862a">?</text>
        <text x="260" y="540" textAnchor="middle" fontSize="24" fill="#4a5953">kain sudah dipakai… niat?</text>
      </svg>
    </div>
  );
}

function Peta() {
  const { goId, goCh } = useNav();
  return (
    <>
      <h1>Hasil sesi ini: anda boleh…</h1>
      <div className="grid g4">
        {[["Menunjukkan", "cara memakai ihram", "sim-ihram"], ["Mengenal pasti", "arah tawaf", "sim-tawaf"], ["Mengira", "perjalanan saie", "sim-saie"], ["Menerangkan", "bila boleh bergunting", "sim-tahallul"]].map(([a, b, id]) => (
          <button key={id} className="simbtn" onClick={() => goId(id)}><span>{a}</span><b>{b}</b><span>Buka simulasi ›</span></button>
        ))}
      </div>
      <h3>Bab mengikut turutan modul</h3>
      <div className="grid g3">
        {CHAPTERS.slice(1).map((c) => (
          <button key={c.id} className="opt" onClick={() => goCh(c.id)}><span className="l">{c.id}</span><span>{c.name.replace(/^\d · /, "")}<span className="why">{c.pg ? "Modul hlm. " + c.pg : ""}</span></span></button>
        ))}
      </div>
    </>
  );
}

const S = (o) => o;
const BASE = [
  S({ id: "buka", ch: 0, title: "Soalan pembukaan", body: () => <Opening />,
    notes: { t: "Mulakan tanpa salam panjang: paparkan soalan, beri 30–45 saat untuk audiens berbincang dengan jiran. Minta angkat tangan untuk 'Ya' dan 'Belum' sebelum klik.", soalan: "Bila sebenarnya seseorang mula berada dalam ihram?", jawapan: "Apabila berniat ihram. Memakai kain hanyalah persediaan.", hlm: "5, 11" } }),
  S({ id: "peta", ch: 0, title: "Peta kursus", body: () => <Peta />,
    notes: { t: "Terangkan empat hasil amali. Butang di slaid ini terus membuka simulasi; Menu Bab di bawah juga boleh digunakan bila-bila masa.", hlm: "2" } }),

  /* Bab 1 */
  S({ id: "b1-pengenalan", ch: 1, title: "Pengertian umrah", body: () => (<>
    <Top chip="Bab 1 · Mengenali Ibadah Umrah" pg="3" />
    <h1>Umrah: mengunjungi Baitullah untuk beribadah</h1>
    <div className="grid g2">
      <div className="card"><div className="k">Bahasa</div><p className="t30">Umrah (العمرة) bermaksud <b>ziarah</b>.</p>
        <div className="k" style={{ marginTop: 10 }}>Syarak</div><p className="t30">Mengunjungi Baitullah dengan <b>niat ihram, tawaf, saie dan bercukur atau bergunting</b> mengikut tertib serta syaratnya.</p></div>
      <Ar ar="وَأَتِمُّوا الْحَجَّ وَالْعُمْرَةَ لِلَّهِ" m="Sempurnakanlah ibadah haji dan umrah kerana Allah." s="Surah al-Baqarah: 196" />
    </div>
    <table className="t"><thead><tr><th>Aspek</th><th>Umrah</th><th>Haji</th></tr></thead><tbody>
      <tr><td>Waktu</td><td>Sepanjang tahun pada asasnya</td><td>Bulan haji dan hari tertentu</td></tr>
      <tr><td>Rukun</td><td>Ihram, tawaf, saie, bergunting, tertib</td><td>Termasuk wukuf di Arafah</td></tr>
      <tr><td>Tahallul</td><td>Satu</td><td>Awal dan Thani</td></tr></tbody></table>
  </>), notes: { t: "Tekankan bahawa umrah ialah ibadah yang menuntut ikhlas, ilmu dan ketepatan. Fadilat: umrah ke umrah berikutnya menghapus dosa antara keduanya (al-Bukhari & Muslim); dosa besar memerlukan taubat dan hak manusia perlu diselesaikan.", soalan: "Apakah beza paling ketara umrah berbanding haji?", jawapan: "Umrah boleh sepanjang tahun, tiada wukuf, dan hanya satu tahallul.", hlm: "3" } }),
  S({ id: "b1-hukum", ch: 1, title: "Hukum, waktu, syarat", body: () => (<>
    <Top chip="Bab 1 · Mengenali Ibadah Umrah" pg="4" />
    <h1>Wajib sekali seumur hidup bagi yang mampu</h1>
    <div className="grid g3" style={{ flex: 1 }}>
      <div className="card em"><div className="k">Hukum (muktamad Syafi'i)</div><p className="t30">Wajib <b>sekali</b> bagi Muslim yang memenuhi syarat. Umrah seterusnya sunat, kecuali diwajibkan seperti nazar.</p></div>
      <div className="card"><div className="k">Waktu</div><p className="t30">Sepanjang tahun pada asasnya. Ambil kira visa, permit dan akses. Umrah Ramadan tidak menggugurkan kewajipan haji.</p></div>
      <div className="card gold"><div className="k">Syarat wajib</div><p className="t30">Islam · Baligh dan berakal · Merdeka · <b>Istita'ah</b>: kewangan, kesihatan, keselamatan perjalanan dan tanggungan.</p></div>
    </div>
    <div className="note">Kanak-kanak boleh melakukan umrah yang sah dengan bimbingan wali, tetapi ia tidak menggugurkan kewajipan selepas baligh dan berkemampuan.</div>
  </>), notes: { t: "Mazhab lain berbeza pandangan tentang hukum wajib; modul mengikut pendapat muktamad Syafi'i [R2].", soalan: "Jika sudah berumrah semasa kanak-kanak, adakah kewajipan gugur?", jawapan: "Tidak. Wajib lagi selepas baligh dan berkemampuan.", hlm: "4" } }),
  S({ id: "b1-rukun", ch: 1, title: "Rukun dan wajib", body: () => (<>
    <Top chip="Bab 1 · Mengenali Ibadah Umrah" pg="4–5" />
    <h1>Lima rukun, dua wajib</h1>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.3fr) minmax(0,1fr)", gap: 26 }}>
      <Steps items={[["Niat ihram", "Berniat memasuki ibadah umrah."], ["Tawaf", "Mengelilingi Kaabah tujuh pusingan."], ["Saie", "Tujuh perjalanan sehala antara Safa dan Marwah."], ["Bercukur atau bergunting", "Menghilangkan rambut kepala selepas saie."], ["Tertib", "Melaksanakan semua rukun mengikut susunan."]]}
        render={([t, d], i) => <StepCard n={i + 1} t={t} d={d} />} />
      <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        <div className="card gold"><div className="k">Wajib umrah</div><p className="t26">1. Berniat ihram di miqat atau sebelumnya<br />2. Menjaga larangan ihram, dari niat hingga tahallul</p></div>
        <table className="t" style={{ fontSize: 23 }}><thead><tr><th>Rukun</th><th>Wajib</th><th>Sunat</th></tr></thead><tbody><tr><td>Tidak boleh diganti dengan dam</td><td>Pelanggaran boleh mewajibkan dam</td><td>Ditinggalkan: tiada dam</td></tr></tbody></table>
        <Ar ar="نَوَيْتُ الْعُمْرَةَ وَأَحْرَمْتُ بِهَا لِلَّهِ تَعَالَى" size={40} m="Sahaja aku mengerjakan umrah dan berihram dengannya kerana Allah Taala." s="Niat di hati ialah rukun; lafaz ialah panduan." />
      </div>
    </div>
  </>), notes: { t: "Klik 'Langkah seterusnya' untuk mendedahkan rukun satu demi satu. Syarat sah: Islam, niat ihram yang sah, rukun mengikut tertib, elak perkara yang merosakkan. Suci daripada hadas diperlukan ketika tawaf, bukan syarat niat ihram.", soalan: "Jika terlupa satu pusingan tawaf, bolehkah bayar dam?", jawapan: "Tidak. Tawaf ialah rukun dan mesti disempurnakan.", hlm: "4–5" } }),
  S({ id: "b1-aktiviti", ch: 1, title: "Aktiviti: rukun atau wajib?", body: () => (<>
    <Top chip="Bab 1 · Aktiviti" pg="4–5" />
    <h2>Aktiviti: kelaskan setiap contoh</h2>
    <Klasifikasi />
  </>), notes: { t: "Bacakan contoh, minta audiens menjawab beramai-ramai sebelum klik. Rukun: niat ihram, tawaf, saie, bercukur/bergunting, tertib. Wajib: niat di miqat, jaga larangan. Sunat sebagai pengecoh: cium Hajar Aswad, talbiah, idtiba'.", soalan: "Apakah kesan meninggalkan wajib?", jawapan: "Umrah sah tetapi boleh mewajibkan dam.", hlm: "4–5" } }),

  /* Bab 2 */
  S({ id: "b2-ilmu", ch: 2, title: "Persediaan ilmu dan rohani", body: () => (<>
    <Top chip="Bab 2 · Persediaan Sebelum Berangkat" pg="6" />
    <h1>Persediaan ilmu dan rohani</h1>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.5fr) minmax(0,1fr)", gap: 26 }}>
      <Checklist cols={1} size={25} items={["Hadiri kursus teori dan praktikal; catat soalan untuk mutawif", "Betulkan niat: demi keredaan Allah, bukan pujian", "Bertaubat dan pulangkan hak manusia jika berkaitan", "Selesaikan hutang yang sampai tempoh; sediakan nafkah keluarga", "Pastikan sumber kewangan halal", "Biasakan al-Quran, istighfar, selawat dan menjaga solat"]} />
      <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        <Ar ar="فَاسْأَلُوا أَهْلَ الذِّكْرِ إِنْ كُنْتُمْ لَا تَعْلَمُونَ" size={40} m="Bertanyalah kepada orang yang berpengetahuan jika kamu tidak mengetahui." s="Surah al-Nahl: 43" />
        <div className="note" style={{ fontSize: 24 }}>Cadangan amalan harian: tilawah 2–5 halaman, ulang kaji 15–20 minit. Ini latihan, bukan ketetapan ibadah khusus.</div>
      </div>
    </div>
  </>), notes: { t: "Minta peserta menanda secara senyap item yang sudah mereka lakukan. Kepentingan ilmu: menjaga kesahihan, mengelak kesalahan, membina keyakinan dan mengurus situasi khas (haid, solat musafir, rukhsah).", soalan: "Antara enam ini, yang mana paling sukar untuk anda?", jawapan: "Tiada jawapan tetap; gunakan untuk refleksi.", hlm: "6" } }),
  S({ id: "b2-fizikal", ch: 2, title: "Persediaan fizikal", body: () => (<>
    <Top chip="Bab 2 · Persediaan Sebelum Berangkat" pg="7" />
    <h1>Fizikal: latih kaki sebelum tawaf dan saie</h1>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1fr) minmax(0,1.2fr)", gap: 26 }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        <table className="t"><thead><tr><th>Minggu</th><th>Latihan berjalan (cadangan)</th></tr></thead><tbody>
          <tr><td>1</td><td>15 minit, santai dan regangan</td></tr><tr><td>2</td><td>20 minit setiap sesi</td></tr><tr><td>3</td><td>30 minit setiap sesi</td></tr><tr><td>4</td><td>40 minit jika sesuai</td></tr></tbody></table>
        <div className="note" style={{ fontSize: 24 }}>3–5 hari seminggu. Berhenti jika ada gejala membimbangkan dan dapatkan nasihat perubatan.</div>
      </div>
      <Checklist cols={1} size={25} items={["Dapatkan nasihat doktor; penyakit kronik terkawal, ubat mencukupi", "Jangan ubah dos ubat sendiri", "Semak vaksinasi dan syarat kesihatan terkini pihak berkuasa Saudi", "Sediakan surat doktor atau preskripsi jika perlu", "Biasakan kasut atau selipar yang sesuai", "Jaga pemakanan, hidrasi dan rehat"]} />
    </div>
  </>), notes: { t: "Wanita boleh berbincang dengan doktor mengenai pengurusan haid. Mulakan persediaan lebih awal mengikut umur dan kemampuan.", soalan: "Berapa lama latihan berjalan pada minggu keempat?", jawapan: "Sekitar 40 minit jika sesuai dengan kemampuan.", hlm: "7" } }),
  S({ id: "b2-mental", ch: 2, title: "Persediaan mental", body: () => {
    const M = [["Penerbangan tertunda / jadual berubah", "Bersabar, dapatkan maklumat, bersikap fleksibel."], ["Sesak, tidak dapat mencium Hajar Aswad", "Utamakan keselamatan; amalan itu sunat."], ["Berkongsi bilik / makanan berbeza", "Hormati privasi dan bertolak ansur."], ["Keletihan / terpisah daripada kumpulan", "Berehat, bertenang, hubungi petugas."], ["Slot Raudhah tidak diperoleh", "Terima keadaan; ziarah Raudhah bukan rukun umrah."]];
    return (<>
      <Top chip="Bab 2 · Persediaan Sebelum Berangkat" pg="7" />
      <h1>Mental: apa respons yang baik?</h1>
      <p className="t26 mut">Klik situasi untuk melihat respons selepas audiens memberi pendapat.</p>
      <div className="grid g2" style={{ gap: 14 }}>
        {M.map(([s, r], i) => <div key={i} className="card" style={{ padding: "16px 22px" }}><b className="t30">{s}</b><Reveal label="Lihat respons"><p className="t26" style={{ color: "var(--em2)", fontWeight: 700 }}>{r}</p></Reveal></div>)}
        <div className="note" style={{ fontSize: 24 }}>Sabar tidak bermakna berdiam diri apabila keselamatan, kesihatan atau hak terjejas. Gunakan saluran bantuan yang sesuai.</div>
      </div>
    </>);
  }, notes: { t: "Bacakan situasi, tanya 'Apa anda akan buat?', kemudian dedahkan respons.", soalan: "Jika terpisah daripada kumpulan di Masjidil Haram?", jawapan: "Berehat, bertenang dan hubungi petugas.", hlm: "7" } }),
  S({ id: "b2-pakaian", ch: 2, title: "Pakaian ihram", body: () => (<>
    <Top chip="Bab 2 · Persediaan Sebelum Berangkat" pg="8" />
    <h1>Pakaian ihram lelaki dan wanita</h1>
    <div className="grid g2">
      <div className="card em"><h3>Lelaki</h3><p className="t26">• Dua helai kain: <b>izar</b> (bawah) dan <b>rida'</b> (atas); putih disunatkan<br />• Elak pakaian dibentuk mengikut anggota (baju, seluar, stoking) selepas niat<br />• Elak penutup kepala yang dilarang; selipar yang memenuhi hukum</p></div>
      <div className="card gold"><h3>Wanita</h3><p className="t26">• Pakaian biasa yang longgar, tidak jarang, menutup aurat; tiada warna wajib<br />• Pakaian berjahit dibenarkan; stoking untuk menutup kaki<br />• Elak penutup muka dan sarung tangan mengikut hukum asal ihram</p></div>
    </div>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.3fr) auto", gap: 22, alignItems: "center" }}>
      <div><h3 style={{ marginBottom: 8 }}>Amalan sebelum berniat</h3><Checklist cols={3} size={22} items={["Potong kuku, urus rambut dan bulu badan", "Mandi sunat ihram (termasuk wanita haid/nifas)", "Pakai ihram, solat sunat jika sesuai, berdoa"]} /></div>
      <SimLink id="sim-ihram" label="Demonstrasi pemakaian ihram" />
    </div>
  </>), notes: { t: "Mandi, wuduk dan solat sunat bukan syarat sah niat ihram. Idtiba' hanya sunat ketika tawaf umrah. Teruskan ke simulasi A untuk demonstrasi.", soalan: "Bolehkah wanita memakai pakaian berjahit?", jawapan: "Boleh. Larangan pakaian berjahit/dibentuk anggota hanya untuk lelaki.", hlm: "8" } }),
  S({ id: "sim-ihram", ch: 2, sim: true, title: "Simulasi A · Pemakaian ihram", body: () => (<>
    <Top chip="Simulasi A · Pemakaian Ihram" pg="8, 11, 13" />
    <SimIhram />
  </>), notes: { t: "Minta peserta yang membawa kain berdiri. Tekan 'Langkah seterusnya', tunggu semua mengikut, kemudian langkah berikutnya. 'Main' mengulang animasi langkah semasa.", demo: "Lelaki: balut izar (pusat hingga bawah lutut), kemaskan di pinggang, letak rida' di kedua-dua bahu, uji berjalan-duduk-rukuk-sujud. Kemudian buka 'Kedudukan bahu' untuk idtiba'.", soalan: "Bilakah larangan ihram mula terpakai?", jawapan: "Selepas berniat ihram, bukan semasa memakai kain.", hlm: "8, 11, 13" } }),
  S({ id: "b2-adab", ch: 2, title: "Adab dan senarai semak", body: () => (<>
    <Top chip="Bab 2 · Persediaan Sebelum Berangkat" pg="9–10" />
    <h2>Senarai semak sebelum berangkat</h2>
    <Checklist cols={2} size={21} items={["Kursus umrah dan latihan praktikal", "Menguasai rukun, wajib dan larangan", "Mengetahui miqat perjalanan", "Taubat dan memperbetulkan niat", "Menyelesaikan hutang dan amanah", "Nafkah serta urusan keluarga", "Pemeriksaan kesihatan jika perlu", "Semak vaksinasi dan syarat semasa", "Bekalan ubat serta surat doktor", "Latihan berjalan dan rehat", "Kain ihram dalam beg kabin", "Kasut/selipar dan peralatan kebersihan", "Pasport, visa, tiket dan permit", "Salinan dokumen dan nombor kecemasan", "Nama hotel dan nombor mutawif", "Wang, perlindungan perjalanan dan doa"]} />
    <div className="note" style={{ fontSize: 23 }}><b>Adab tetamu Allah:</b> ikhlas dan jaga solat · jaga kebersihan Tanah Suci · tepati masa pembimbing · bantu jemaah uzur · jangan merakam orang tanpa izin atau menghalang laluan.</div>
  </>), notes: { t: "Kesilapan lazim: tidak hadir kursus, bergantung sepenuhnya kepada mutawif, tidak tahu miqat, kain ihram dalam bagasi daftar masuk, tidak semak pasport/visa/hotel. Garis masa: 30 hari (kursus, kesihatan), 14 hari (dokumen), 7 hari (simulasi ibadah), 1 hari (rehat).", soalan: "Di mana sepatutnya kain ihram diletakkan jika terbang terus ke Jeddah?", jawapan: "Dalam beg kabin atau dipakai awal, bukan dalam bagasi daftar masuk.", hlm: "9–10" } }),

  /* Bab 3 */
  S({ id: "b3-ihram", ch: 3, title: "Pengertian ihram", body: () => (<>
    <Top chip="Bab 3 · Ihram dan Miqat" pg="11" />
    <h1>Ihram bukan sekadar kain putih</h1>
    <p className="lead">Ihram ialah <b>niat</b> memasuki ibadah haji atau umrah yang mengikat jemaah dengan larangan tertentu sehingga tahallul.</p>
    <div className="grid g2">
      <div className="card"><div className="k">Sebelum niat</div><p className="t30">Pakaian ihram boleh dipakai tanpa memasuki ibadah. Masih boleh memotong kuku, rambut dan memakai wangian.</p></div>
      <div className="card em"><div className="k">Selepas niat</div><p className="t30">Telah memasuki ibadah; larangan mula berkuat kuasa. Perbuatan tadi kini dilarang.</p></div>
    </div>
    <div className="note"><b>Kembali kepada soalan pembukaan:</b> jemaah di hotel dengan dua helai kain masih di lajur "sebelum niat". Niat ialah rukun; menjaga larangan ialah wajib.</div>
  </>), notes: { t: "Hubungkan semula dengan soalan pembukaan. Tanya semula audiens: adakah jawapan mereka berubah?", soalan: "Bolehkah memotong kuku selepas memakai kain tetapi sebelum niat?", jawapan: "Boleh, kerana belum berniat ihram.", hlm: "11" } }),
  S({ id: "b3-miqat", ch: 3, title: "Miqat", body: () => {
    const M = [["Zulhulaifah (Bir Ali)", "Madinah", -90], ["Al-Juhfah", "Barat laut / Syam", -135], ["Zatu 'Irqin", "Timur laut / Iraq", -45], ["Qarn al-Manazil", "Timur / Najd", 0], ["Yalamlam", "Selatan / Yaman", 90]];
    return (<>
      <Top chip="Bab 3 · Ihram dan Miqat" pg="11" />
      <h1>Miqat: batas masa dan tempat untuk berniat</h1>
      <div className="grid" style={{ gridTemplateColumns: "minmax(0,1fr) 680px", gap: 26, flex: 1, minHeight: 0 }}>
        <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          <div className="card"><div className="k">Miqat zamani</div><p className="t26">Batas waktu. Umrah: sepanjang tahun pada asasnya.</p></div>
          <div className="card em"><div className="k">Miqat makani</div><p className="t26">Batas tempat, mengikut <b>laluan sebenar</b> perjalanan, bukan negara asal sahaja.</p></div>
          <div className="note" style={{ fontSize: 24 }}>Berniat di miqat atau sebelumnya ialah <b>wajib umrah</b>. Yang sudah di Tanah Haram dan mahu umrah baharu: keluar ke Tanah Halal (Tan'im, Ji'ranah).</div>
        </div>
        <svg viewBox="0 0 720 620" role="img" aria-label="Arah lima miqat dari Makkah">
          <text x="10" y="26" fontSize="18" fill="#4a5953">Rajah arah sahaja · bukan berskala</text>
          <circle cx="300" cy="310" r="66" fill="#0d6b53" /><text x="300" y="319" textAnchor="middle" fontSize="26" fontWeight="900" fill="#fff">Makkah</text>
          {M.map(([n, d, a]) => { const r = (a * Math.PI) / 180, x = 300 + 215 * Math.cos(r), y = 310 + 215 * Math.sin(r);
            const below = a === 0 || a === 90, anc = a === -135 ? "start" : "middle", lx = a === -135 ? x - 40 : x;
            return (<g key={n}><line x1={300 + 70 * Math.cos(r)} y1={310 + 70 * Math.sin(r)} x2={x} y2={y} stroke="#b8862a" strokeWidth="5" strokeDasharray="10 7" /><circle cx={x} cy={y} r="12" fill="#b8862a" />
              <text x={lx} y={y + (below ? 44 : -40)} textAnchor={anc} fontSize="23" fontWeight="900" fill="#084a3a">{n}</text>
              <text x={lx} y={y + (below ? 70 : -16)} textAnchor={anc} fontSize="19" fill="#4a5953">{d}</text></g>); })}
        </svg>
      </div>
    </>);
  }, notes: { t: "Tunjukkan bahawa miqat ditentukan oleh laluan, bukan negara asal. Jemaah Malaysia yang terus ke Jeddah berniat dalam pesawat sebelum atau ketika sejajar miqat.", soalan: "Apakah miqat bagi jemaah yang datang dari Madinah?", jawapan: "Zulhulaifah (Bir Ali).", hlm: "11" } }),
  S({ id: "b3-situasi", ch: 3, title: "Situasi perjalanan", body: () => (<>
    <Top chip="Bab 3 · Aktiviti situasi" pg="12" />
    <h2>Situasi: bila bersedia, bila berniat?</h2>
    <Situasi />
  </>), notes: { t: "Pilih laluan. Tanya Soalan 1 dahulu, biar audiens pilih hentian, klik untuk maklum balas. Kemudian Soalan 2. Hijau = tepat, emas = boleh dengan catatan, merah = tidak tepat.", soalan: "Jika terlepas miqat tanpa niat, apa tindakan?", jawapan: "Segera berniat dan rujuk pembimbing: kembali ke miqat yang sah jika mampu, atau dam mungkin wajib.", hlm: "12, 15" } }),
  S({ id: "b3-niat", ch: 3, title: "Niat dan talbiah", body: () => (<>
    <Top chip="Bab 3 · Ihram dan Miqat" pg="12–13" />
    <h2>Niat di hati, kemudian talbiah</h2>
    <div className="grid g2">
      <Ar ar="نَوَيْتُ الْعُمْرَةَ وَأَحْرَمْتُ بِهَا لِلَّهِ تَعَالَى" size={42} m="Sahaja aku mengerjakan umrah dan berihram dengannya kerana Allah Taala." s="Nawaitul 'umrata wa ahramtu bihā lillāhi ta'ālā" />
      <Ar ar="لَبَّيْكَ اللَّهُمَّ عُمْرَةً" size={42} m="Aku menyahut seruan-Mu, ya Allah, untuk menunaikan umrah." s="Labbaika Allāhumma 'umratan" />
    </div>
    <Ar ar="لَبَّيْكَ اللَّهُمَّ لَبَّيْكَ، لَبَّيْكَ لَا شَرِيكَ لَكَ لَبَّيْكَ، إِنَّ الْحَمْدَ وَالنِّعْمَةَ لَكَ وَالْمُلْكَ، لَا شَرِيكَ لَكَ" size={40}
      m="Aku menyahut seruan-Mu, ya Allah. Tiada sekutu bagi-Mu. Segala pujian, nikmat dan kerajaan adalah milik-Mu." s="Talbiah · Riwayat al-Bukhari dan Muslim" />
    <div className="note" style={{ fontSize: 24 }}>Lafaz membantu menghadirkan niat, bukan syarat sah. Talbiah sunat selepas niat; bagi umrah, hentikan apabila memulakan tawaf. Lelaki menyaringkan suara tanpa mengganggu; wanita dengan suara yang sesuai.</div>
  </>), notes: { t: "Pimpin audiens membaca talbiah bersama. Wanita haid atau nifas boleh berniat ihram; tawaf ditangguhkan sehingga suci. Niat bersyarat (Allahumma mahilli haitsu habastani) dirujuk kepada pembimbing.", soalan: "Bilakah talbiah dihentikan bagi umrah?", jawapan: "Apabila memulakan tawaf.", hlm: "12–13" } }),
  S({ id: "b3-larangan", ch: 3, title: "13 larangan ihram", body: () => (<>
    <Top chip="Bab 3 · Ihram dan Miqat" pg="14" />
    <h2>13 larangan ihram</h2>
    <Larangan />
  </>), notes: { t: "Guna penapis Lelaki/Wanita supaya setiap kumpulan nampak larangan mereka. Dibenarkan: mandi, menukar kain, jam, cermin mata, tali pinggang, payung, ubat, telefon; bahan pencuci tanpa wangian jika boleh.", soalan: "Bolehkah lelaki memakai tali pinggang berjahit?", jawapan: "Boleh; yang dilarang ialah pakaian dibentuk mengikut anggota.", hlm: "14–15" } }),
  S({ id: "b3-tindakan", ch: 3, title: "Tindakan jika terlanggar", body: () => (<>
    <Top chip="Bab 3 · Ihram dan Miqat" pg="15" />
    <h2>Terlupa atau terlanggar larangan: apa tindakan?</h2>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.2fr) minmax(0,1fr)", gap: 26 }}>
      <Steps items={[["Hentikan perbuatan", "Tanggalkan pakaian terlarang atau bersihkan wangian sebaik menyedarinya."], ["Kenal pasti keadaan", "Jenis, bilangan, tempoh; sengaja, terlupa, jahil atau uzur."], ["Rujuk pembimbing", "Jangan menetapkan dam hanya kerana waswas."], ["Sempurnakan ibadah", "Jaga ihram hingga tahallul sah; tunaikan dam jika diwajibkan."]]}
        render={([t, d], i) => <StepCard n={i + 1} t={t} d={d} />} />
      <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        <div className="card"><div className="k">Taraffuh (keselesaan)</div><p className="t26">Wangian, pakaian terlarang, penutup kepala. Terlupa/jahil yang dimaafkan: lazimnya tiada dosa dan fidyah; hentikan segera.</p></div>
        <div className="card gold"><div className="k">Itlaf (penghilangan)</div><p className="t26">Memotong kuku, mencabut rambut, memburu. Terlupa atau tidak sengaja: boleh tetap dikenakan fidyah.</p></div>
      </div>
    </div>
  </>), notes: { t: "Tekankan perbezaan taraffuh dan itlaf; ini asas aktiviti kes di Bab 5. Jika terlepas miqat: kembali ke miqat yang sah jika mampu; jika tidak, segera berniat, sempurnakan umrah, dam mungkin wajib [R4].", soalan: "Terlupa lalu memotong kuku: adakah gugur fidyah?", jawapan: "Tidak semestinya; itlaf boleh tetap dikenakan fidyah.", hlm: "15" } }),

  /* Bab 4 */
  S({ id: "b4-teras", ch: 4, title: "Tiga amalan teras", body: () => (<>
    <Top chip="Bab 4 · Tawaf, Saie dan Tahallul" pg="16–23" />
    <h1>Tiga amalan teras, ikut tertib</h1>
    <div className="grid g3" style={{ flex: 1 }}>
      {[["Tawaf", "7", "pusingan", "Mula dan tamat sejajar Hajar Aswad, Kaabah di kiri.", "sim-tawaf"], ["Saie", "7", "perjalanan sehala", "Bermula di Safa, berakhir di Marwah.", "sim-saie"], ["Tahallul", "3", "helai minimum", "Selepas tawaf dan saie yang sah.", "sim-tahallul"]].map(([t, n, u, d, id], i) => (
        <div key={id} className={"card " + (i === 1 ? "gold" : "em")} style={{ justifyContent: "space-between" }}>
          <h2>{t}</h2>
          <div><span className="big">{n}</span> <span className="t30">{u}</span></div>
          <p className="t26">{d}</p>
          <SimLink id={id} label={"Simulasi " + "BCD"[i]} />
        </div>
      ))}
    </div>
    <Ar ar="وَلْيَطَّوَّفُوا بِالْبَيْتِ الْعَتِيقِ" size={40} m="Hendaklah mereka melakukan tawaf mengelilingi Baitullah." s="Surah al-Hajj: 29" />
  </>), notes: { t: "Tawaf umrah ialah rukun; jenis lain termasuk ifadah, qudum, wada', sunat dan nazar. Syarat sah tawaf: tutup aurat, suci hadas dan najis, mula di Hajar Aswad, Kaabah di kiri, di luar Hijir Ismail dan Syazarwan, kekalkan tujuan, cukup tujuh dengan yakin.", soalan: "Apakah urutan tiga amalan ini?", jawapan: "Tawaf, kemudian saie, kemudian bercukur/bergunting.", hlm: "16, 19, 22" } }),
  S({ id: "sim-tawaf", ch: 4, sim: true, title: "Simulasi B · Tawaf", body: () => (<>
    <Top chip="Simulasi B · Tawaf" pg="16–18" />
    <SimTawaf />
  </>), notes: { t: "Mulakan dengan pilihan arah. Selepas pusingan pertama, demonstrasi berhenti dengan soalan. Kemudian guna 'Teruskan hingga 7/7'. Akhiri dengan 'Cabaran laluan'.", demo: "Gerakkan tangan anda melawan arah jam sambil penanda bergerak; tunjuk Kaabah di kiri. Tekan 'Langkah seterusnya' untuk berhenti di setiap penjuru (Iraqi, Syami, Yamani, Hajar Aswad).", soalan: "Berapa pusingan sudah selesai selepas penanda kembali ke garisan mula kali pertama?", jawapan: "Satu. Pusingan hanya dikira apabila kembali sejajar Hajar Aswad.", hlm: "16–18" } }),
  S({ id: "sim-saie", ch: 4, sim: true, title: "Simulasi C · Saie", body: () => (<>
    <Top chip="Simulasi C · Saie" pg="19–21" />
    <SimSaie />
  </>), notes: { t: "Tekan 'Perjalanan seterusnya' untuk satu perjalanan sehala, atau 'Main' untuk berterusan. Demonstrasi berhenti di Marwah selepas perjalanan pertama untuk soalan.", demo: "Minta audiens menunjuk ke kiri (Safa) dan kanan (Marwah) sambil mengira kuat-kuat setiap kali penanda tiba. Tukar 'Jemaah wanita' untuk menunjukkan tiada lari anak di zon hijau.", soalan: "Apabila kembali ke Safa, kiraannya berapa?", jawapan: "Dua. Safa→Marwah = 1, Marwah→Safa = 2; ketujuh tamat di Marwah.", hlm: "19–21" } }),
  S({ id: "sim-tahallul", ch: 4, sim: true, title: "Simulasi D · Tahallul", body: () => (<>
    <Top chip="Simulasi D · Tahallul" pg="22–23" />
    <SimTahallul />
  </>), notes: { t: "Mulakan dengan dua kad situasi. Selepas jawapan tepat, pilih jemaah lelaki atau wanita dan tekan 'Gunting sehelai' sambil audiens mengira.", demo: "Tunjukkan gunting kecil sebenar; gunting tiga helai rambut kepala sendiri (bermula sebelah kanan). Bagi wanita, tunjuk ukuran satu ruas jari pada hujung jari.", soalan: "Jika baru dua helai digunting sedangkan rambut mencukupi, apa tindakan?", jawapan: "Gunting sekurang-kurangnya sehelai lagi rambut kepala supaya cukup tiga.", hlm: "22–23" } }),

  /* Bab 5 */
  S({ id: "b5-pengenalan", ch: 5, title: "Pengenalan dam", body: () => (<>
    <Top chip="Bab 5 · Dam" pg="24" />
    <h1>Dam bukan sekadar denda, ia tanggungjawab ibadah</h1>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.2fr) minmax(0,1fr)", gap: 26 }}>
      <div className="card"><p className="t30">Dam ialah tanggungan syarak berupa <b>sembelihan</b> atau gantian seperti <b>makanan</b> dan <b>puasa</b> atas sebab tertentu dalam haji dan umrah.</p>
        <p className="t26 mut">Dam tidak menggantikan rukun yang tertinggal, dan tidak menjadikan pelanggaran sengaja dibenarkan.</p></div>
      <Ar ar="فَفِدْيَةٌ مِنْ صِيَامٍ أَوْ صَدَقَةٍ أَوْ نُسُكٍ" size={42} m="Maka fidyah dengan berpuasa, bersedekah atau menyembelih binatang." s="Surah al-Baqarah: 196" />
    </div>
    <div className="grid g4">
      {[["Tertib", "Mesti mengikut urutan"], ["Takhyir", "Boleh memilih kaedah"], ["Taqdir", "Kadar ditetapkan"], ["Ta'dil", "Nilai gantian ditaksir"]].map(([a, b]) => <div key={a} className="card em"><h3>{a}</h3><p className="t26">{b}</p></div>)}
    </div>
  </>), notes: { t: "Hikmah dam: mendidik tanggungjawab, kepatuhan dan membantu fakir miskin. Empat istilah ini digabungkan menjadi empat jenis dam.", soalan: "Bolehkah dam menggantikan saie yang tertinggal?", jawapan: "Tidak. Saie rukun, mesti disempurnakan.", hlm: "24" } }),
  S({ id: "b5-jenis", ch: 5, title: "Empat jenis dam", body: () => <JenisDam />,
    notes: { t: "Klik setiap jenis untuk melihat contoh dan cara menunaikan. Tekankan: pilihan 1 ekor/12 cupak/3 hari hanya untuk Takhyir dan Taqdir, bukan semua dam [R8].", soalan: "Melepasi miqat tanpa niat dan tidak diperbetulkan: jenis dam?", jawapan: "Tertib dan Taqdir: kambing; jika tidak mampu, puasa 10 hari.", hlm: "24–26" } }),
  S({ id: "b5-kes", ch: 5, title: "Aktiviti kes dam", body: () => (<>
    <Top chip="Bab 5 · Aktiviti kes" pg="27" />
    <h2>Aktiviti kes: apakah fakta yang menentukan?</h2>
    <Kes />
  </>), notes: { t: "Bacakan kes, beri masa berbincang, klik pilihan. Selepas jawapan, fakta penentu diserlahkan. Kadar fidyah rambut/kuku: 1 helai/kuku = 1 cupak; 2 = 2 cupak; 3 atau lebih = Takhyir dan Taqdir jika syarat dipenuhi.", soalan: "Mengapa kes kopiah dan kes kuku berbeza walaupun kedua-duanya terlupa?", jawapan: "Kopiah ialah taraffuh (dimaafkan jika terlupa); kuku ialah itlaf (fidyah tidak gugur).", hlm: "27" } }),
  S({ id: "b5-tunai", ch: 5, title: "Cara menunaikan dam", body: () => (<>
    <Top chip="Bab 5 · Dam" pg="28" />
    <h2>Cara membayar dan menunaikan dam</h2>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1fr) minmax(0,1fr)", gap: 26 }}>
      <Steps items={[["Hentikan pelanggaran", "Betulkan keadaan dan jaga baki larangan ihram."], ["Rekod kejadian", "Jenis, bilangan, tempoh, tempat dan sebab."], ["Sahkan hukum", "Rujuk pembimbing sebelum menentukan dam atau fidyah."], ["Tentukan kaedah", "Sembelihan, sedekah makanan atau puasa."], ["Laksana dan rekod", "Lantik wakil amanah jika perlu; simpan pengesahan."]]}
        render={([t, d], i) => <StepCard n={i + 1} t={t} d={d} />} />
      <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        <table className="t" style={{ fontSize: 23 }}><thead><tr><th>Kaedah</th><th>Tempat / ketetapan</th></tr></thead><tbody>
          <tr><td>Sembelihan dam</td><td>Tanah Haram Makkah; diagih kepada penerima layak</td></tr>
          <tr><td>Sedekah makanan</td><td>Fakir miskin di Tanah Haram</td></tr>
          <tr><td>Puasa 3 hari (Takhyir & Taqdir)</td><td>Boleh di Malaysia; niat sebelum fajar</td></tr>
          <tr><td>Bayaran kepada wakil</td><td>Boleh di Malaysia jika pelaksanaan memenuhi ketetapan</td></tr></tbody></table>
        <div className="note" style={{ fontSize: 22 }}>Wang kepada wakil ialah kos melaksanakan dam, bukan pengganti automatik. Harga SAR/RM tidak tetap; dapatkan pengesahan kos dan pelaksanaan.</div>
      </div>
    </div>
  </>), notes: { t: "Contoh wakalah: 'Saya mewakilkan pihak tuan untuk melaksanakan dam yang diwajibkan atas diri saya … dan mengagihkannya kepada penerima yang layak mengikut syarak kerana Allah Taala.' Ihsar: di tempat halangan mengikut hukum.", soalan: "Bolehkah puasa tiga hari dilakukan di Malaysia?", jawapan: "Boleh, bagi dam Takhyir dan Taqdir.", hlm: "28" } }),

  /* Bab 6 */
  S({ id: "b6-kuiz", ch: 6, title: "Kuiz ulang kaji", body: () => (<>
    <Top chip="Bab 6 · Penutup · Kuiz" pg="30–31" />
    <Kuiz />
  </>), notes: { t: "15 soalan daripada lampiran modul. Baca soalan, bincang 20 saat, kemudian klik pilihan. Skema: 1A 2C 3B 4A 5A 6B 7B 8A 9A 10A 11B 12C 13B 14A 15B.", soalan: "Soalan mana paling ramai tersilap?", jawapan: "Ulang kaji simulasi berkaitan jika perlu.", hlm: "30–31" } }),
  S({ id: "b6-ringkasan", ch: 6, title: "Ringkasan amali", body: () => (<>
    <Top chip="Bab 6 · Penutup · Ringkasan amali" pg="29" />
    <h2>Ringkasan amali</h2>
    <table className="t"><thead><tr><th>Aspek</th><th>Tawaf</th><th>Saie</th><th>Tahallul</th></tr></thead><tbody>
      <tr><td>Bilangan</td><td>7 pusingan</td><td>7 perjalanan</td><td>3 helai rambut jika mencukupi</td></tr>
      <tr><td>Mula</td><td>Hajar Aswad</td><td>Safa</td><td>Selepas saie</td></tr>
      <tr><td>Tamat</td><td>Hajar Aswad</td><td>Marwah</td><td>Rambut dihilangkan</td></tr>
      <tr><td>Wuduk</td><td>Syarat asal</td><td>Sunat</td><td>Tidak disyaratkan</td></tr>
      <tr><td>Ihram</td><td>Masih berihram</td><td>Masih berihram</td><td>Terangkat setelah sah</td></tr></tbody></table>
    <h3>Semakan sebelum tahallul</h3>
    <Checklist cols={3} size={22} items={["Tawaf sah dan lengkap", "Saie sah dan lengkap", "Rambut dihilangkan mengikut kadar", "Aurat terpelihara", "Larangan ihram dijaga hingga tahallul", "Kes pelanggaran dirujuk jika ada"]} />
  </>), notes: { t: "Senarai semak ini alat pembelajaran, bukan pengesahan fatwa tentang kesahihan ibadah seseorang.", soalan: "Antara tawaf dan saie, yang mana mensyaratkan wuduk?", jawapan: "Tawaf. Wuduk bagi saie adalah sunat.", hlm: "29" } }),
  S({ id: "b6-susun", ch: 6, title: "Susun perjalanan umrah saya", body: () => (<>
    <Top chip="Bab 6 · Penutup · Aktiviti bersama" pg="29" />
    <h2>Susun perjalanan umrah saya</h2>
    <Susun />
  </>), notes: { t: "Jawab bersama-sama: minta audiens menyebut kad seterusnya, penceramah klik. Tekan 'Semak susunan' apabila penuh.", soalan: "Mengapa saie tidak boleh mendahului tawaf?", jawapan: "Saie mesti dilakukan selepas tawaf yang sah; tertib ialah rukun.", hlm: "4, 19, 29" } }),
  S({ id: "b6-tutup", ch: 6, title: "Penutup", body: () => {
    const { goId } = useNav();
    return (<>
      <Top chip="Bab 6 · Penutup" />
      <h1>Semoga Allah menerima umrah kita</h1>
      <Ar ar="اللَّهُمَّ تَقَبَّلْ مِنَّا عُمْرَتَنَا وَاغْفِرْ لَنَا ذُنُوبَنَا" m="Ya Allah, terimalah umrah kami dan ampunilah dosa-dosa kami." s="Contoh doa umum; bukan lafaz wajib" />
      <div className="grid g4">
        {SIMS.map((s) => <button key={s.id} className="simbtn" onClick={() => goId(s.id)}><b>{s.t}</b><span>{s.d}</span></button>)}
      </div>
      <div className="note" style={{ fontSize: 24 }}>Bahan ini perlu disemak oleh pembimbing ibadah berkelayakan. Kes individu berkaitan dam, haid, rukhsah, ihsar dan kesahihan umrah memerlukan penilaian khusus.</div>
    </>);
  }, notes: { t: "Tutup dengan doa dan peringatan untuk merujuk pembimbing bagi kes individu. Butang simulasi boleh digunakan untuk sesi soal jawab.", hlm: "23, 32–33" } }),
];

function JenisDam() {
  const D = [
    { n: "Tertib dan Taqdir", c: "Meninggalkan wajib miqat (terlepas miqat tanpa niat, tidak diperbetulkan).", s: ["Sembelih seekor kambing", "Jika tidak mampu: puasa 10 hari (3 di Tanah Suci, 7 selepas kembali)", "Jika tidak mampu berpuasa kerana uzur berterusan: sedekah 10 cupak kepada 10 fakir miskin di Tanah Haram", "Jika masih tidak mampu: tanggungan kekal atas zimmah"] },
    { n: "Takhyir dan Taqdir", c: "Wangian, pakaian dilarang, penutup kepala lelaki, penutup muka wanita, minyak rambut, rambut/kuku (dam penuh), pendahuluan persetubuhan.", s: ["Pilih SATU sahaja:", "1 ekor kambing, disembelih di Tanah Haram", "12 cupak: 2 cupak seorang kepada 6 fakir miskin di Tanah Haram", "Puasa 3 hari; boleh dilakukan di Malaysia"] },
    { n: "Tertib dan Ta'dil", c: "Persetubuhan sengaja sebelum tahallul yang merosakkan umrah.", s: ["Seekor unta → jika tidak mampu, seekor lembu", "→ tujuh ekor kambing → sedekah makanan senilai unta", "→ puasa sehari bagi setiap cupak", "Umrah tetap diteruskan, diqada dan damnya ditunaikan"] },
    { n: "Takhyir dan Ta'dil", c: "Memburu binatang buruan darat yang halal dimakan; tumbuhan dilindungi di Tanah Haram.", s: ["Pilih: sembelihan ternakan yang sebanding", "atau sedekah makanan berdasarkan nilai", "atau puasa sehari bagi setiap cupak", "Ta'dil memerlukan penilaian yang sah"] },
  ];
  const [i, setI] = useState(1);
  return (<>
    <Top chip="Bab 5 · Dam" pg="24–26" />
    <h2>Empat jenis dam</h2>
    <div className="grid g4">
      {D.map((d, j) => <button key={j} className="btn" aria-pressed={i === j} style={{ justifyContent: "center", minHeight: 80 }} onClick={() => setI(j)}>{d.n}</button>)}
    </div>
    <div className="grid fade" key={i} style={{ gridTemplateColumns: "minmax(0,1fr) minmax(0,1.3fr)", gap: 26, flex: 1 }}>
      <div className="card gold"><div className="k">Contoh sebab</div><p className="t30">{D[i].c}</p></div>
      <div className="card em"><div className="k">Cara menunaikan</div>{D[i].s.map((s, j) => <p key={j} className="t30">{s}</p>)}</div>
    </div>
    <div className="note" style={{ fontSize: 23 }}>Jangan memilih kaedah dam mengikut kemudahan semata-mata. Pastikan kategori dan hukum melalui pembimbing.</div>
  </>);
}

export const SLIDES = (() => {
  const out = [];
  for (const s of BASE) {
    EXTRA.filter((e) => e.before === s.id).forEach((e) => out.push(e));
    out.push(s);
    EXTRA.filter((e) => e.after === s.id).forEach((e) => out.push(e));
  }
  return out;
})();
