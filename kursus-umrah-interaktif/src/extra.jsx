import React, { useState } from "react";
import { Top, Ar, Checklist } from "./common.jsx";

/* Senarai kesalahan → pembetulan, didedahkan satu demi satu */
function SalahBetul({ rows, size = 25 }) {
  const [open, setOpen] = useState([]);
  const all = open.length === rows.length;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
      {rows.map(([s, b], i) => {
        const o = open.includes(i);
        return (
          <button key={i} className={"chk" + (o ? " on" : "")} style={{ fontSize: size, alignItems: "flex-start" }} onClick={() => setOpen(o ? open.filter((x) => x !== i) : [...open, i])}>
            <span className="bx" style={{ background: o ? "var(--em)" : "var(--badL)", borderColor: o ? "var(--em)" : "var(--bad)", color: o ? "#fff" : "var(--bad)" }}>{o ? "✓" : "✗"}</span>
            <span><b>{s}</b>{o && <span className="fade" style={{ display: "block", color: "var(--em2)" }}>→ {b}</span>}</span>
          </button>
        );
      })}
      <div className="row">
        <button className="btn sm gold" onClick={() => setOpen(all ? [] : rows.map((_, i) => i))}>{all ? "Sembunyikan semua" : "Dedahkan semua pembetulan"}</button>
        <span className="t22 mut">Klik setiap kesalahan selepas audiens memberi pembetulan.</span>
      </div>
    </div>
  );
}

function Divider({ n, name, pg, heads, isi }) {
  return (
    <div className="divider">
      <svg className="div-ros" viewBox="-300 -300 600 600" aria-hidden="true">
        <g fill="none" stroke="#b8862a" strokeWidth="2">
          {[90, 150, 210, 270].map((r, i) => (
            <g key={r} strokeOpacity={0.5 - i * 0.1}>
              {[0, 22.5, 45, 67.5].map((a) => <rect key={a} x={-r * 0.707} y={-r * 0.707} width={r * 1.414} height={r * 1.414} transform={`rotate(${a})`} />)}
            </g>
          ))}
        </g>
      </svg>
      <div className="div-n">{n}</div>
      <div style={{ display: "flex", flexDirection: "column", gap: 20, maxWidth: 1050 }}>
        <span className="chip" style={{ alignSelf: "flex-start" }}>Bab {n}{pg ? " · Modul hlm. " + pg : ""}</span>
        <h1 style={{ fontSize: 76 }}>{name}</h1>
        {heads.map((h) => <p key={h} className="div-head">{h}</p>)}
        <p className="t30 mut">{isi}</p>
      </div>
    </div>
  );
}

const D = (o) => o;
export const EXTRA = [
  /* Pembuka bab — tajuk paparan daripada lampiran hlm. 32 */
  D({ before: "b1-pengenalan", id: "d1", ch: 1, title: "Pembuka Bab 1", body: () => <Divider n="1" name="Mengenali Ibadah Umrah" pg="3–5" heads={["Kenali rukun, sempurnakan ibadah"]} isi="Pengertian, hukum, waktu, rukun dan wajib umrah." />,
    notes: { t: "Tajuk paparan modul 1. Tanya: 'Siapa pernah mendengar perkataan rukun dan wajib? Apa bezanya?' Jawapan akan ditemui dalam bab ini.", hlm: "3, 32" } }),
  D({ before: "b2-ilmu", id: "d2", ch: 2, title: "Pembuka Bab 2", body: () => <Divider n="2" name="Persediaan Sebelum Berangkat" pg="6–10" heads={["Sebelum kaki melangkah, biarkan hati kembali kepada Allah"]} isi="Ilmu, rohani, fizikal, mental, pakaian dan adab." />,
    notes: { t: "Petikan modul: 'Sebelum menyusun pakaian ke dalam beg, susunlah kembali kehidupan.'", hlm: "6, 9, 32" } }),
  D({ before: "b3-ihram", id: "d3", ch: 3, title: "Pembuka Bab 3", body: () => <Divider n="3" name="Ihram dan Miqat" pg="11–15" heads={["Ihram bukan sekadar kain putih"]} isi="Niat, miqat, talbiah, larangan ihram dan tindakan jika terlanggar." />,
    notes: { t: "Hubungkan dengan soalan pembukaan. Petikan modul: 'Ihram mengajar kita membatasi kehendak diri demi ketaatan kepada Allah.'", hlm: "11, 13, 32" } }),
  D({ before: "b4-teras", id: "d4", ch: 4, title: "Pembuka Bab 4", body: () => <Divider n="4" name="Tawaf, Saie dan Tahallul" pg="16–23" heads={["Tujuh pusingan, satu tujuan: mencari keredaan Allah", "Bermula di Safa, berakhir di Marwah"]} isi="Syarat sah, tatacara, kesalahan dan pembetulan." />,
    notes: { t: "Bab amali. Minta peserta yang membawa kain ihram bersedia untuk demonstrasi.", hlm: "16, 32" } }),
  D({ before: "b5-pengenalan", id: "d5", ch: 5, title: "Pembuka Bab 5", body: () => <Divider n="5" name="Dam dan Perkara yang Menyebabkan Dam" pg="24–28" heads={["Dam bukan sekadar denda, ia tanggungjawab ibadah"]} isi="Jenis, sebab, kadar dan cara menunaikan." />,
    notes: { t: "Tekankan: dam bukan alasan untuk melanggar; kes individu dirujuk kepada pembimbing.", hlm: "24, 32" } }),

  /* Bab 1 */
  D({ after: "b1-pengenalan", id: "b1-fadilat", ch: 1, title: "Fadilat dan syarat sah", body: () => (<>
    <Top chip="Bab 1 · Mengenali Ibadah Umrah" pg="3, 5" />
    <h1>Fadilat umrah dan syarat sahnya</h1>
    <Ar ar="الْعُمْرَةُ إِلَى الْعُمْرَةِ كَفَّارَةٌ لِمَا بَيْنَهُمَا" m="Umrah ke umrah yang berikutnya menjadi penghapus dosa antara kedua-duanya." s="Riwayat al-Bukhari dan Muslim" />
    <div className="note" style={{ fontSize: 24 }}>Galakan menunaikan umrah dengan ikhlas. Dosa besar memerlukan taubat, dan hak manusia perlu diselesaikan.</div>
    <h3>Syarat sah umrah</h3>
    <div className="grid g4">
      {[["Islam", "Memenuhi ketetapan niat; wali menguruskan niat kanak-kanak belum mumayyiz."], ["Niat ihram yang sah", "Niat umrah di hati."], ["Rukun mengikut tertib", "Semua rukun beserta syarat sahnya."], ["Elak perkara merosakkan", "Suci daripada hadas diperlukan ketika tawaf, bukan syarat niat ihram."]].map(([a, b], i) => (
        <div key={a} className="card em"><div className="k">{i + 1}</div><b className="t30">{a}</b><p className="t22">{b}</p></div>
      ))}
    </div>
  </>), notes: { t: "Bezakan syarat wajib (siapa yang diwajibkan) dengan syarat sah (apa yang menjadikan umrah sah).", soalan: "Adakah wuduk syarat untuk berniat ihram?", jawapan: "Tidak. Suci daripada hadas diperlukan ketika tawaf.", hlm: "3, 5" } }),

  /* Bab 2 */
  D({ after: "b2-ilmu", id: "b2-kepentingan", ch: 2, title: "Kepentingan ilmu", body: () => (<>
    <Top chip="Bab 2 · Persediaan Sebelum Berangkat" pg="6" />
    <h1>Mengapa perlu belajar sebelum berangkat?</h1>
    <div className="grid g2" style={{ flex: 1 }}>
      {[["Menjaga kesahihan", "Kuasai rukun, syarat sah dan wajib umrah."], ["Mengelakkan kesalahan", "Kenali larangan ihram serta keadaan yang menyebabkan dam."], ["Membina keyakinan", "Latih pemakaian ihram, tawaf, saie dan kiraan."], ["Mengurus situasi khas", "Pelajari taharah, solat musafir, haid, nifas dan rukhsah yang berkaitan."]].map(([a, b], i) => (
        <div key={a} className={"card " + (i % 3 ? "" : "em")} style={{ justifyContent: "center" }}><h3>{a}</h3><p className="t30">{b}</p></div>
      ))}
    </div>
  </>), notes: { t: "Tanya audiens: antara empat ini, yang mana paling anda perlukan? Gunakan jawapan untuk memberi fokus sesi.", soalan: "Apakah contoh 'situasi khas' bagi jemaah wanita?", jawapan: "Haid dan nifas: boleh berniat ihram, tawaf ditangguhkan sehingga suci.", hlm: "6" } }),
  D({ after: "b2-adab", id: "b2-garismasa", ch: 2, title: "Garis masa dan kesilapan", body: () => (<>
    <Top chip="Bab 2 · Persediaan Sebelum Berangkat" pg="9–10" />
    <h2>Garis masa persediaan dan kesilapan yang perlu dielakkan</h2>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,0.9fr) minmax(0,1.1fr)", gap: 26, flex: 1, minHeight: 0 }}>
      <div className="tl">
        {[["30 hari+", "Kursus, kesihatan, vaksinasi, latihan berjalan"], ["21 hari", "Ulang kaji, atur kewangan, selesaikan hak manusia"], ["14 hari", "Semak dokumen, ubat dan kelengkapan"], ["7 hari", "Simulasi ibadah, susun pakaian dan doa"], ["3 hari", "Semak bagasi dan maklumat penerbangan"], ["1 hari", "Rehat, semak dokumen dan kelengkapan"], ["Hari berangkat", "Perbaharui niat, hadir awal, ikut arahan"]].map(([a, b]) => (
          <div key={a} className="tl-i"><b>{a}</b><span>{b}</span></div>
        ))}
      </div>
      <SalahBetul size={24} rows={[["Tidak menghadiri kursus", "Pelajari hukum dan buat simulasi ibadah."], ["Bergantung sepenuhnya kepada mutawif", "Kuasai asas secara peribadi."], ["Tidak mengetahui miqat", "Semak laluan penerbangan atau perjalanan."], ["Mengabaikan hutang dan amanah", "Selesaikan hak dan atur tanggungjawab."], ["Kain ihram dalam bagasi daftar masuk", "Jika terus ke Makkah, simpan dalam beg kabin atau pakai awal."], ["Tidak menyemak pasport, visa atau hotel", "Semak dokumen, simpan salinan dan nombor kecemasan."], ["Membawa barang berlebihan", "Semak keperluan serta peraturan penerbangan."]]} />
    </div>
  </>), notes: { t: "Garis masa ialah cadangan. Urusan kesihatan, visa dan vaksinasi mungkin memerlukan masa lebih panjang; semak dengan agensi dan pihak berkuasa.", soalan: "Bilakah sebaiknya simulasi ibadah dibuat?", jawapan: "Sekitar 7 hari sebelum berangkat (dan lebih awal melalui kursus).", hlm: "9–10" } }),

  /* Bab 3 */
  D({ after: "b3-niat", id: "b3-bersyarat", ch: 3, title: "Niat bersyarat dan kesalahan lazim", body: () => (<>
    <Top chip="Bab 3 · Ihram dan Miqat" pg="12–13" />
    <h2>Kesalahan lazim ketika dalam ihram</h2>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.25fr) minmax(0,1fr)", gap: 26 }}>
      <SalahBetul size={24} rows={[["Menganggap kain ihram sama dengan niat", "Niat dalam hati ialah rukun."], ["Melepasi miqat tanpa niat", "Segera berniat dan rujuk pembimbing tentang kembali ke miqat atau dam."], ["Menganggap wuduk atau mandi wajib untuk niat", "Kedua-duanya sunat, bukan syarat niat."], ["Menukar kain dianggap membatalkan ihram", "Boleh menukar kain tanpa mengulangi niat."], ["Membuka bahu kanan sepanjang perjalanan", "Idtiba' hanya sunat ketika tawaf umrah."], ["Memakai wangian selepas niat", "Elakkan produk yang digunakan untuk berwangian."], ["Menggunting rambut atau kuku sebelum waktunya", "Urus sebelum niat; jika berlaku, semak hukum fidyah."]]} />
      <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        <Ar ar="اللَّهُمَّ مَحِلِّي حَيْثُ حَبَسْتَنِي" size={42} m="Ya Allah, tempat tahallulku adalah di mana Engkau menghalangku." s="Niat ihram bersyarat" />
        <div className="note" style={{ fontSize: 22 }}>Syarat boleh dibuat ketika berniat apabila ada kebimbangan berasas terhadap halangan yang diiktiraf syarak. Ia bukan kebenaran menamatkan umrah sesuka hati. Rujuk pembimbing sebelum menggunakan rukhsah.</div>
      </div>
    </div>
  </>), notes: { t: "Bacakan setiap kesalahan, minta audiens menyebut pembetulan, kemudian klik. Wanita haid atau nifas boleh berniat ihram; tawaf ditangguhkan sehingga suci.", soalan: "Jika kain ihram kotor, perlukah berniat semula selepas menukarnya?", jawapan: "Tidak. Boleh menukar kain tanpa mengulangi niat.", hlm: "12–13" } }),
  D({ after: "b3-larangan", id: "b3-boleh", ch: 3, title: "Boleh atau tidak?", body: () => {
    const ITEMS = [["Mandi dan menukar kain ihram", 1], ["Memakai jam dan cermin mata", 1], ["Memakai minyak wangi pada badan", 0], ["Menggunakan payung", 1], ["Memakai tali pinggang dan beg", 1], ["Memotong kuku yang panjang", 0], ["Makan ubat yang diperlukan", 1], ["Menggunakan telefon", 1], ["Lelaki memakai kopiah", 0], ["Sabun tanpa wangian untuk kebersihan", 1]];
    const [ans, setAns] = useState({});
    return (<>
      <Top chip="Bab 3 · Aktiviti" pg="14–15" />
      <h2>Ketika berihram: boleh atau tidak?</h2>
      <div className="grid g2" style={{ gap: 12 }}>
        {ITEMS.map(([t, ok], i) => {
          const a = ans[i];
          return (
            <div key={i} className="card" style={{ flexDirection: "row", alignItems: "center", gap: 14, padding: "10px 18px", borderColor: a == null ? undefined : a === ok ? "var(--ok)" : "var(--bad)" }}>
              <b className="t26" style={{ flex: 1 }}>{t}</b>
              {a == null ? (<>
                <button className="btn sm" onClick={() => setAns({ ...ans, [i]: 1 })}>Boleh</button>
                <button className="btn sm" onClick={() => setAns({ ...ans, [i]: 0 })}>Tidak</button>
              </>) : <span className={"tag " + (a === ok ? "ok" : "bad")}>{ok ? "Dibenarkan" : "Dilarang"}</span>}
            </div>
          );
        })}
      </div>
      <div className="row"><button className="btn sm" onClick={() => setAns({})}>↺ Ulang aktiviti</button>
        <span className="t22 mut">Bahan pencuci: pilih tanpa wangian jika boleh, dan patuhi hukum wangian.</span></div>
    </>);
  }, notes: { t: "Bacakan item, audiens jawab serentak 'boleh' atau 'tidak', kemudian klik. Perkara dibenarkan (hlm. 15): mandi, menukar kain, tidur, jam, cermin mata, tali pinggang, beg, payung, makan, minum, ubat, telefon.", soalan: "Bolehkah memakai tali pinggang berjahit?", jawapan: "Boleh.", hlm: "14–15" } }),

  /* Bab 4 */
  D({ after: "sim-tawaf", id: "b4-tawaf-lepas", ch: 4, title: "Bacaan dan kesalahan tawaf", body: () => (<>
    <Top chip="Bab 4 · Tawaf" pg="17–18" />
    <h2>Bacaan, selepas tawaf dan kesalahan lazim</h2>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1fr) minmax(0,1.1fr)", gap: 26 }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        <Ar ar="رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ" size={38} m="Wahai Tuhan kami, kurniakanlah kebaikan di dunia dan akhirat serta peliharalah kami daripada azab neraka." s="Al-Baqarah: 201 · antara Rukun Yamani dan Hajar Aswad" />
        <div className="card gold"><div className="k">Selepas tawaf</div><p className="t26">Solat dua rakaat di belakang Maqam Ibrahim jika sesuai, atau di tempat lain yang tidak menghalang jemaah. Lelaki tutup kedua-dua bahu. Sunat minum zamzam dan berdoa.</p></div>
      </div>
      <SalahBetul size={24} rows={[["Wuduk terbatal / najis / aurat terbuka", "Berhenti, pulihkan syarat dan sempurnakan bahagian yang terjejas."], ["Melalui Hijir Ismail atau menyentuh binaan Kaabah", "Perbetulkan bahagian perjalanan yang tidak sah."], ["Kaabah tidak di kiri / berjalan mengundur", "Betulkan arah dan ulang bahagian terjejas."], ["Ragu: lima atau enam?", "Ambil bilangan yang lebih sedikit; lengkapkan baki."], ["Tidak ramal, idtiba', cium Hajar Aswad atau solat sunat tawaf", "Tidak membatalkan tawaf."]]} />
    </div>
    <div className="note" style={{ fontSize: 22 }}>Boleh berhenti untuk solat, berehat atau mengambil wuduk, kemudian sambung dari kedudukan yang sah. Tiada doa wajib untuk setiap pusingan.</div>
  </>), notes: { t: "Pimpin bacaan Rabbana atina bersama. Lafaz niat tawaf ialah panduan, bukan syarat sah.", soalan: "Jika wuduk terbatal pada pusingan keempat, apa tindakan?", jawapan: "Berhenti, ambil wuduk, sambung dari kedudukan yang sah.", hlm: "17–18" } }),
  D({ after: "sim-saie", id: "b4-safa", ch: 4, title: "Zikir di Safa dan kesalahan saie", body: () => (<>
    <Top chip="Bab 4 · Saie" pg="19–21" />
    <h2>Di Bukit Safa: ayat, zikir dan doa</h2>
    <div className="grid g2">
      <Ar ar="إِنَّ الصَّفَا وَالْمَرْوَةَ مِنْ شَعَائِرِ اللَّهِ" size={40} m="Sesungguhnya Safa dan Marwah ialah sebahagian daripada syiar Allah." s="Surah al-Baqarah: 158" />
      <Ar ar="أَبْدَأُ بِمَا بَدَأَ اللَّهُ بِهِ" size={40} m="Aku memulakan dengan apa yang Allah mulakan." s="Dibaca ketika menghampiri Safa kali pertama" />
    </div>
    <Ar ar={<>لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ، وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ<br />لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ، أَنْجَزَ وَعْدَهُ، وَنَصَرَ عَبْدَهُ، وَهَزَمَ الْأَحْزَابَ وَحْدَهُ</>} size={34}
      m="Tiada Tuhan selain Allah Yang Esa, tiada sekutu bagi-Nya. Milik-Nya kerajaan dan pujian, dan Dia Maha Berkuasa atas segala sesuatu. Dia menunaikan janji-Nya, menolong hamba-Nya dan mengalahkan golongan bersekutu dengan kekuasaan-Nya sendiri." s="Riwayat Muslim, hadis Jabir RA · sunat diulang tiga kali dengan doa di antaranya" />
    <div className="note" style={{ fontSize: 22 }}>Boleh berehat, minum zamzam atau kembali ke hotel selepas tawaf sebelum saie jika perlu. Kerusi roda dibenarkan. Wanita yang didatangi haid selepas tawaf yang sah boleh bersaie dan bertahallul.</div>
  </>), notes: { t: "Hadap kiblat jika mampu, bertakbir, bertahlil dan berdoa. Kesalahan saie: saie sebelum tawaf sah, bermula di Marwah, berpatah balik terlalu awal, kiraan kurang tujuh, menganggap batal wuduk membatalkan saie, bergunting sebelum saie lengkap.", soalan: "Adakah ada solat sunat khusus selepas saie?", jawapan: "Tiada.", hlm: "19–21" } }),
  D({ after: "sim-tahallul", id: "b4-tahallul-banding", ch: 4, title: "Tahallul umrah dan haji", body: () => (<>
    <Top chip="Bab 4 · Tahallul" pg="22–23" />
    <h2>Tahallul: keluar daripada ihram</h2>
    <Ar ar="مُحَلِّقِينَ رُءُوسَكُمْ وَمُقَصِّرِينَ لَا تَخَافُونَ" size={40} m="Dengan mencukur kepala kamu dan memendekkan rambut kamu, sedang kamu tidak merasa takut." s="Surah al-Fath: 27" />
    <div className="grid g2">
      <div className="card em"><h3>Umrah: satu tahallul</h3><p className="t26">Selepas tawaf, saie dan bercukur atau bergunting. Semua larangan ihram terangkat selepas sempurna.</p></div>
      <div className="card gold"><h3>Haji: Awal dan Thani</h3><p className="t26">Awal: dua daripada tiga amalan (lontar Jamrah Kubra, bercukur/bergunting, tawaf dan saie). Thani: ketiga-tiganya.</p></div>
    </div>
    <SalahBetul size={24} rows={[["Bergunting sebelum saie sempurna", "Lengkapkan saie dan tahallul semula; semak dam."], ["Menggunting misai, janggut atau rambut gugur", "Tidak memadai; lakukan pada rambut kepala."], ["Tawaf tidak sah, baru disedari selepas tahallul", "Rujuk pembimbing untuk menyempurnakan tawaf, saie dan tahallul semula."]]} />
  </>), notes: { t: "Orang yang menggunting tidak disyaratkan telah bertahallul dahulu jika orang yang digunting sudah sampai waktu tahallul. Wuduk, lafaz khusus dan tempat tertentu tidak disyaratkan.", soalan: "Bolehkah dua jemaah yang sudah selesai saie saling menggunting?", jawapan: "Boleh, kedua-duanya sudah sampai waktu tahallul.", hlm: "22–23" } }),

  /* Bab 5 */
  D({ after: "b5-kes", id: "b5-fidyah", ch: 5, title: "Kadar fidyah dan ihsar", body: () => (<>
    <Top chip="Bab 5 · Dam" pg="26–27" />
    <h2>Kadar fidyah rambut atau kuku</h2>
    <div className="grid g3">
      {[["1 helai / 1 kuku", "1 cupak makanan"], ["2 helai / 2 kuku", "2 cupak makanan"], ["3 atau lebih", "Dam Takhyir dan Taqdir jika syarat dam penuh dipenuhi"]].map(([a, b], i) => (
        <div key={a} className={"card " + (i === 2 ? "gold" : "em")} style={{ alignItems: "center", textAlign: "center" }}><span className="big" style={{ fontSize: 80 }}>{i + 1}{i === 2 ? "+" : ""}</span><b className="t30">{a}</b><p className="t26">{b}</p></div>
      ))}
    </div>
    <div className="grid g2">
      <div className="card"><div className="k">Taraffuh vs itlaf</div><p className="t26">Taraffuh (wangian, pakaian): terlupa atau jahil yang dimaafkan lazimnya menggugurkan fidyah. Itlaf (rambut, kuku): terlupa tidak semestinya menggugurkan fidyah.</p></div>
      <div className="card"><div className="k">Dam ihsar</div><p className="t26">Jika terhalang dengan halangan yang diiktiraf: sembelihan di tempat halangan dan tahallul mengikut hukum. Jangan tamatkan ihram sendiri hanya kerana sakit atau jadual berubah.</p></div>
    </div>
  </>), notes: { t: "Masa, tempat dan bilangan pelanggaran berulang perlu diperiksa oleh pembimbing [R4, R8].", soalan: "Terpotong dua kuku kerana terlupa: kadar asas?", jawapan: "Dua cupak makanan.", hlm: "26–27" } }),
  D({ after: "b5-tunai", id: "b5-rekod", ch: 5, title: "Rekod pengurusan dam", body: () => (<>
    <Top chip="Bab 5 · SOP" pg="31" />
    <h2>Borang rekod pengurusan dam jemaah</h2>
    <div className="grid" style={{ gridTemplateColumns: "minmax(0,1.2fr) minmax(0,1fr)", gap: 26 }}>
      <Checklist cols={1} size={22} items={["Nama jemaah", "Tarikh dan lokasi kejadian", "Jenis kesalahan, bilangan dan tempoh", "Keadaan: sengaja / terlupa / jahil / uzur", "Kategori dam / fidyah yang disahkan", "Kaedah dan kadar pelaksanaan", "Nama pembimbing yang mengesahkan", "Nama wakil / pelaksana", "Jumlah bayaran, mata wang, resit", "Status dan tarikh pelaksanaan"]} />
      <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        <div className="card em"><div className="k">Prinsip SOP</div>
          {["Sahkan hukum sebelum mengenakan bayaran", "Terangkan pilihan kepada jemaah", "Nyatakan caj pengurusan", "Dapatkan wakalah", "Rekod bukti pelaksanaan"].map((t, i) => <p key={t} className="t26"><b style={{ color: "var(--goldD)" }}>{i + 1}.</b> {t}</p>)}</div>
        <div className="note" style={{ fontSize: 22 }}>Jangan mengenakan bayaran berdasarkan keraguan jemaah semata-mata.</div>
      </div>
    </div>
  </>), notes: { t: "Slaid untuk pembimbing dan petugas. Tanda item ketika menerangkan aliran pengurusan dam.", soalan: "Apakah yang perlu dilakukan sebelum mengenakan bayaran dam?", jawapan: "Sahkan hukum melalui pembimbing.", hlm: "31" } }),
];

