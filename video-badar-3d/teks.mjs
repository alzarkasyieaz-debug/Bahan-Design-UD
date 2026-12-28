// Lukis setiap lapisan teks dan label sebagai PNG lutsinar.  node teks.mjs <folder_keluar>
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(process.execPath.replace(/bin\/node$/, 'lib/node_modules/playwright')); }
const here = path.dirname(fileURLToPath(import.meta.url)), out = process.argv[2];
fs.mkdirSync(out, { recursive: true });
const f = (n) => `data:font/woff2;base64,${fs.readFileSync(path.join(here, 'fon', n)).toString('base64')}`;
const css = `
@font-face{font-family:Cinzel;font-weight:600;src:url(${f('cinzel-latin-600-normal.woff2')})}
@font-face{font-family:Cinzel;font-weight:700;src:url(${f('cinzel-latin-700-normal.woff2')})}
@font-face{font-family:Inter;font-weight:500;src:url(${f('inter-latin-500-normal.woff2')})}
@font-face{font-family:Inter;font-weight:600;src:url(${f('inter-latin-600-normal.woff2')})}
@font-face{font-family:Amiri;font-weight:700;src:url(${f('amiri-arabic-700-normal.woff2')})}
@font-face{font-family:Quran;font-weight:400;src:url(${f('amiri-quran-arabic-400-normal.woff2')})}
*{margin:0;box-sizing:border-box} html,body{width:1920px;height:1080px;background:transparent;overflow:hidden}
.a{position:absolute;white-space:nowrap;color:#fbf4e2;text-shadow:0 2px 14px rgba(6,12,28,.62),0 0 2px rgba(6,12,28,.55)}
.c{font-family:Cinzel;font-weight:600}.i{font-family:Inter;font-weight:500}
.g{color:#f3d290}.t{left:0;width:1920px;text-align:center}
.ar{font-family:Amiri;font-weight:700;font-size:1.38em;line-height:0;position:relative;top:.10em;margin:0 .06em}
.lab{position:absolute;left:100px;top:100px;white-space:nowrap;padding:13px 22px 14px 19px;background:rgba(8,16,36,.62);border-left:4px solid #f3d290;border-radius:2px;color:#fbf4e2}
.lab b{display:block;font-family:Cinzel;font-weight:600;font-size:31px;line-height:1;letter-spacing:.04em}
.lab span{display:block;font-family:Inter;font-weight:500;font-size:23px;line-height:1;margin-top:10px;color:#f3d290;font-variant-numeric:tabular-nums}
.kap{position:absolute;left:0;top:954px;width:1920px;text-align:center;font-family:Inter;font-weight:600;font-size:48px;line-height:1;color:#fbf4e2;white-space:nowrap}
.kap span{display:inline-block;padding:14px 28px 16px;background:rgba(8,16,36,.64);border-radius:5px}.kap b{font-weight:600;color:#f3d290}
.no{font-family:Cinzel;font-weight:700;line-height:1}
.bb{font-family:Cinzel;font-weight:600;font-size:34px;line-height:1;letter-spacing:.05em}
.kd{position:absolute;white-space:nowrap;color:#fbf4e2;text-shadow:0 2px 14px rgba(6,12,28,.7),0 0 2px rgba(6,12,28,.6)}
.kd b{display:block;font-family:Cinzel;font-weight:700;font-size:104px;line-height:1;color:#f3d290}.kd.p b{color:#dfe7f2}
.kd span{display:block;font-family:Inter;font-weight:500;font-size:28px;line-height:1.25;margin-top:6px}
.lab i{display:block;font-family:Inter;font-style:normal;font-weight:600;font-size:40px;line-height:1;color:#f3d290;font-variant-numeric:tabular-nums}`;
const SAW = '<span class="ar">ﷺ</span>';
const bayang = (w, h, x, y, k = .76) => `<div style="position:absolute;inset:0;background:radial-gradient(ellipse ${w}px ${h}px at ${x}px ${y}px,rgba(8,14,30,${k}),rgba(8,14,30,${(k * .55).toFixed(2)}) 48%,rgba(8,14,30,0) 100%)"></div>`;
const L = {
  gelap_kiri: bayang(1220, 520, 220, 900), gelap_kecil: bayang(820, 300, 300, 905, .62), gelap_atas: bayang(1160, 420, 300, 110), gelap_dua: `<div style="position:absolute;inset:0;background:linear-gradient(to bottom,rgba(10,14,28,.62),rgba(10,14,28,.54) 190px,rgba(10,14,28,.32) 320px,rgba(10,14,28,0) 500px)"></div>`,
  gelap_buka: bayang(1480, 560, 400, 870, .80), gelap_kad: `<div style="position:absolute;inset:0;background:linear-gradient(to bottom,rgba(10,16,34,.66),rgba(10,16,34,.60) 190px,rgba(10,16,34,.34) 300px,rgba(10,16,34,0) 470px)"></div>`, gelap_unta: bayang(600, 320, 1640, 335, .52), gelap_tajuk: `<div style="position:absolute;inset:0;background:linear-gradient(to right,rgba(38,16,34,.70),rgba(38,16,34,.66) 900px,rgba(38,16,34,.58) 1400px,rgba(38,16,34,.06) 1900px);-webkit-mask-image:linear-gradient(to bottom,#000 0,#000 270px,rgba(0,0,0,.55) 420px,transparent 640px)"></div>`, gelap_ayat: `<div style="position:absolute;inset:0;background:linear-gradient(to bottom,rgba(10,16,38,.70),rgba(10,16,38,.68) 270px,rgba(10,16,38,.64) 385px,rgba(10,16,38,.26) 485px,rgba(10,16,38,0) 600px)"></div>`,
  gelap_nota: `<div style="position:absolute;inset:0;background:linear-gradient(to bottom,rgba(10,8,22,0) 860px,rgba(10,8,22,.78) 1080px)"></div>`,
  gelap_kapsyen: `<div style="position:absolute;inset:0;background:linear-gradient(to bottom,rgba(10,8,22,0) 780px,rgba(10,8,22,.42) 1080px)"></div>`,
};
const G = (y, h) => `<div class="a" style="left:88px;top:${y}px;width:4px;height:${h}px;background:#f3d290;box-shadow:0 0 12px rgba(6,12,28,.5)"></div>`;
const bab = (k, tajuk, sub, atas = false, nota = '') => {
  const y = atas ? 84 : 852;
  L[`${k}_garis`] = G(y, nota ? 144 : 106);
  L[`${k}_tajuk`] = `<div class="a c" style="left:118px;top:${y + 4}px;font-size:50px;line-height:1;letter-spacing:.035em">${tajuk}</div>`;
  L[`${k}_sub`] = `<div class="a i" style="left:120px;top:${y + 70}px;font-size:31px;line-height:1.1">${sub}</div>`;
  if (nota) L[`${k}_nota`] = `<div class="a i" style="left:120px;top:${y + 116}px;font-size:23px;line-height:1.1;opacity:.9">${nota}</div>`;
};
// syot 1: tajuk pembuka
L.s1_garis = G(742, 226);
L.s1_tajuk = `<div class="a c g" style="left:114px;top:732px;font-size:104px;line-height:1;font-weight:700;letter-spacing:.015em">BADAR AL-KUBRA</div>`;
L.s1_kota = `<div class="a c" style="left:119px;top:852px;font-size:41px;line-height:1;letter-spacing:.06em">17 RAMADAN · 2 HIJRAH · 624 M</div>`;
L.s1_sub = `<div class="a i" style="left:120px;top:924px;font-size:33px;line-height:1.1">Jabal Malaikat &nbsp;·&nbsp; Medan Badar &nbsp;·&nbsp; Madinah</div>`;
bab('s2', 'MADINAH', 'Ramadan, tahun kedua Hijrah');
bab('s3', 'DARI MADINAH KE BADAR', '±150 km melalui jalan &nbsp;·&nbsp; ±112 km garis lurus', false, 'Garis emas ialah laluan anggaran; ketinggian gunung ditegaskan 1.8 kali');
bab('s4', 'BADAR HARI INI', 'Lembah di barat daya Madinah');
bab('s6', 'MALAM SEBELUM PERTEMPURAN', 'Al-‘Arish, pondok kecil di tepi medan');
bab('s7', 'FAJAR 17 RAMADAN', 'Badar, tahun kedua Hijrah');
bab('s10', 'MAKAM SYUHADA BADAR', 'Tanah perkuburan di medan Badar, hari ini');
// dua ekor kuda, tujuh puluh ekor unta
const kad = (k, x, y, n, t, p = '', w = 0) => { L[k] = `<div class="kd ${p}" style="left:${x}px;top:${y}px${w ? `;width:${w}px` : ''}"><b>${n}</b><span>${t}</span></div>`; };
kad('s3_kuda', 1452, 272, '2', 'ekor kuda');
kad('s3_unta', 1640, 272, '70', 'ekor unta');
// dua pasukan: angka dikira naik (dg_ dan dp_), tajuk dan nota
L.s5_garis = G(76, 306);
L.s5_kiri = `<div class="a bb" style="left:118px;top:80px">TENTERA ISLAM</div>`;
L.s5_kiri2 = `<div class="a i" style="left:120px;top:292px;font-size:27px;line-height:1">di tepi lembah yang dekat</div>`;
L.s5_nota = `<div class="a i" style="left:120px;top:340px;font-size:23px;line-height:1.45;opacity:.92;top:336px">Setiap cahaya mewakili seorang tentera.<br>Rasulullah ${SAW} tidak digambarkan.</div>`;
L.s5_garis2 = `<div class="a" style="left:1828px;top:76px;width:4px;height:250px;background:#dfe7f2;box-shadow:0 0 12px rgba(6,12,28,.5)"></div>`;
L.s5_kanan = `<div class="a bb" style="right:120px;top:80px">TENTERA QURAISY</div>`;
L.s5_kanan2 = `<div class="a i" style="right:120px;top:292px;font-size:27px;line-height:1">kira-kira, di tepi lembah yang jauh</div>`;
L.s5_nisbah = `<div class="a t"><div class="no" style="margin-top:118px;font-size:128px;letter-spacing:.02em"><span class="g">1</span> : <span style="color:#dfe7f2">3</span></div></div>`;
for (const [k, w] of [['dg', '#f3d290'], ['dp', '#dfe7f2']]) for (const c of '0123456789,') L[`${k}_${c === ',' ? 'koma' : c}`] = `<div class="a no" style="left:100px;top:100px;width:${c === ',' ? 50 : 118}px;text-align:center;font-size:160px;color:${w}">${c}</div>`;
// ayat: rasm Uthmani dan terjemahan (sebahagian ayat, sama dengan yang dibaca)
L.s8_ruj = `<div class="a i g t" style="top:892px;font-size:29px;line-height:1.2;letter-spacing:.02em">Surah al-Anfal, ayat 9</div>`;
L.ayat_ar = `<div class="a t" dir="rtl" lang="ar" style="top:20px;font-family:Quran;font-size:88px;line-height:1.75;color:#fff6df">وَلَقَدْ نَصَرَكُمُ ٱللَّهُ بِبَدْرٍ وَأَنتُمْ أَذِلَّةٌ</div>`;
L.ayat_ms = `<div class="a i t" style="top:224px;font-size:36px;line-height:1.42">“Dan sesungguhnya Allah telah menolong kamu mencapai kemenangan<br>dalam peperangan Badar, sedang kamu berkeadaan lemah …”</div>`;
L.ayat_ru = `<div class="a i g t" style="top:346px;font-size:25px;line-height:1.2;letter-spacing:.02em">Surah Ali ‘Imran, sebahagian ayat 123 &nbsp;·&nbsp; terjemahan Abdullah Muhammad Basmeih</div>`;
// selepas pertempuran
kad('s10_a', 1010, 70, '14', 'sahabat gugur<br>syahid');
kad('s10_b', 1310, 70, '70', 'Quraisy<br>terbunuh', 'p');
kad('s10_c', 1610, 70, '70', 'Quraisy<br>ditawan', 'p');
// tajuk akhir
L.s11_garis = G(74, 306);
L.s11_tajuk = `<div class="a c g" style="left:113px;top:62px;font-size:112px;line-height:1;font-weight:700;letter-spacing:.02em">BADAR AL-KUBRA</div>`;
L.s11_sub = `<div class="a c" style="left:119px;top:190px;font-size:41px;line-height:1;letter-spacing:.075em">17 RAMADAN · 2 HIJRAH</div>`;
L.s11_nota = `<div class="a i" style="left:120px;top:954px;font-size:21px;line-height:1.5;opacity:.94">Ilustrasi 3D berdasarkan data peta dan satelit sebenar; kedudukan pasukan, laluan dan binaan tahun 2 Hijrah ialah tafsiran daripada sirah<br>© OpenStreetMap contributors, Microsoft, Overture Maps &nbsp;·&nbsp; mengandungi data Copernicus Sentinel 2026 dan Copernicus DEM yang diubah suai<br>Suara latar: ElevenLabs</div>`;
const kap = JSON.parse(fs.readFileSync(path.join(here, 'suara', 'narasi.json'), 'utf8')).ayat;
kap.flatMap((v) => v.kapsyen || []).forEach(([, v], i) => { L[`kap_${String(i + 1).padStart(2, '0')}`] = `<div class="kap"><span>${v.replace(/\*(.+?)\*/g, '<b>$1</b>').replace('ﷺ', SAW)}</span></div>`; });
kap.flatMap((v) => v.penutup || []).forEach(([, v], i) => { L[`s11_k${i + 1}`] = `<div class="a i" style="left:120px;top:${276 + 52 * i}px;font-size:37px;line-height:1.2">${v}</div>`; });
// kompas: U utara, T timur, S selatan, B barat (diputar mengikut arah kamera dalam gabung.py)
const tik = Array.from({ length: 36 }, (_, i) => `<line x1="150" y1="${i % 9 ? (i % 3 ? 76 : 72) : 68}" x2="150" y2="80" stroke="#fbf4e2" stroke-opacity="${i % 9 ? .55 : .95}" stroke-width="${i % 9 ? 1.6 : 2.6}" transform="rotate(${i * 10} 150 150)"/>`).join('');
L.kompas = `<svg style="position:absolute;left:0;top:0" width="300" height="300"><circle cx="150" cy="150" r="84" fill="rgba(8,16,36,.56)"/><circle cx="150" cy="150" r="82" fill="none" stroke="#fbf4e2" stroke-opacity=".75" stroke-width="2"/>${tik}<path d="M150 54 L161 76 L150 71 L139 76 Z" fill="#f3d290"/><circle cx="150" cy="150" r="4" fill="#f3d290"/></svg>`;
for (const [h, w] of [['U', '#f3d290'], ['T', '#fbf4e2'], ['S', '#fbf4e2'], ['B', '#fbf4e2']]) L[`arah_${h}`] = `<svg style="position:absolute;left:0;top:0" width="60" height="60"><text x="30" y="39" text-anchor="middle" font-family="Inter" font-weight="600" font-size="25" fill="${w}">${h}</text></svg>`;
// label tempat: penjuru kiri atas plat di (100, 100)
const K = {
  l_nabawi: '<b>MASJID NABAWI</b><span>binaan asal</span>', l_uhud: '<b>JABAL UHUD</b>', l_madinah: '<b>MADINAH</b>', l_badar: '<b>BADAR</b>', l_merah: '<b>LAUT MERAH</b>',
  l_malaikat: '<b>JABAL MALAIKAT</b><span>±4.7 km dari medan</span>', l_malaikat0: '<b>JABAL MALAIKAT</b>', l_medan: '<b>MEDAN BADAR</b><span>Makam Syuhada</span>', l_bandar: '<b>BANDAR BADAR</b>',
  l_arish: '<b>MASJID AL-‘ARISH</b><span>tapak pondok al-‘Arish</span>',
};
for (let i = 0; i <= 150; i++) K[`km_${String(i).padStart(3, '0')}`] = `<i>${i === 150 ? '±' : ''}${i} km</i>`;
const br = await pw.chromium.launch(), pg = await br.newPage({ viewport: { width: 1920, height: 1080 } });
const lukis = async (html, k, clip) => {
  await pg.evaluate((h) => { document.body.innerHTML = h; }, html);
  await pg.evaluate(() => Promise.all([...document.fonts].map((x) => x.load())).then(() => document.fonts.ready));
  await pg.screenshot({ path: path.join(out, `${k}.png`), omitBackground: true, ...(clip ? { clip } : {}) });
};
await pg.setContent(`<style>${css}</style>`);
for (const [k, v] of Object.entries(L)) await lukis(v, k);
for (const [k, v] of Object.entries(K)) await lukis(`<div class="lab">${v}</div>`, k, { x: 0, y: 0, width: 640, height: 260 });
await br.close();
console.log('>>', Object.keys(L).length, 'lapisan teks,', Object.keys(K).length, 'label');
