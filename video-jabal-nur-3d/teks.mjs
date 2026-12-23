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
.lab i{display:block;font-family:Inter;font-style:normal;font-weight:600;font-size:40px;line-height:1;color:#f3d290;font-variant-numeric:tabular-nums}`;
const SAW = '<span class="ar">ﷺ</span>';
const L = {
  gelap_kiri: `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 1220px 560px at 220px 930px,rgba(8,16,36,.76),rgba(8,16,36,.42) 48%,rgba(8,16,36,0) 100%)"></div>`,
  gelap_atas: `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 1160px 400px at 300px 110px,rgba(8,16,36,.76),rgba(8,16,36,.42) 48%,rgba(8,16,36,0) 100%)"></div>`,
  gelap_tajuk: `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 880px 400px at 290px 190px,rgba(18,12,34,.62),rgba(18,12,34,.44) 50%,rgba(18,12,34,0) 100%)"></div>`,
  gelap_ayat: `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 1240px 470px at 960px 190px,rgba(4,7,18,.80),rgba(4,7,18,.52) 52%,rgba(4,7,18,0) 100%)"></div>`,
  gelap_nota: `<div style="position:absolute;inset:0;background:linear-gradient(to bottom,rgba(10,8,22,0) 880px,rgba(10,8,22,.74) 1080px)"></div>`,
};
const bab = (k, tahun, tajuk, sub, atas = false) => {
  const y = atas ? 84 : 852;
  if (tahun) L[`${k}_tahun`] = `<div class="a c g" style="left:116px;top:746px;font-size:104px;line-height:1;font-weight:700;letter-spacing:.01em">${tahun}</div>`;
  L[`${k}_garis`] = `<div class="a" style="left:88px;top:${tahun ? 756 : y}px;width:4px;height:${tahun ? 202 : 106}px;background:#f3d290;box-shadow:0 0 12px rgba(6,12,28,.5)"></div>`;
  L[`${k}_tajuk`] = `<div class="a c" style="left:118px;top:${y + 4}px;font-size:50px;line-height:1;letter-spacing:.035em">${tajuk}</div>`;
  L[`${k}_sub`] = `<div class="a i" style="left:120px;top:${y + 70}px;font-size:31px;line-height:1.1">${sub}</div>`;
};
// syot 1: tajuk pembuka
L.s1_garis = `<div class="a" style="left:88px;top:742px;width:4px;height:226px;background:#f3d290;box-shadow:0 0 12px rgba(6,12,28,.5)"></div>`;
L.s1_tajuk = `<div class="a c g" style="left:115px;top:736px;font-size:90px;line-height:1;font-weight:700;letter-spacing:.015em">JABAL NUR &amp; GUA HIRA’</div>`;
L.s1_kota = `<div class="a c" style="left:119px;top:850px;font-size:41px;line-height:1;letter-spacing:.085em">MAKKAH AL-MUKARRAMAH</div>`;
L.s1_sub = `<div class="a i" style="left:120px;top:924px;font-size:33px;line-height:1.1">Tempat wahyu pertama diterima Nabi Muhammad ${SAW}</div>`;
bab('s2', '', 'MASJIDIL HARAM', 'Kaabah, kiblat umat Islam');
bab('s3', '', 'KEDUDUKAN JABAL NUR', '±5.2 km ke timur laut Kaabah, diukur garis lurus', true);
bab('s4', '', 'MERENTASI BANDAR MAKKAH', 'Dari Masjidil Haram ke arah timur laut');
bab('s5', '', 'JABAL NUR', '“Gunung Cahaya” · puncak ±640 meter dari aras laut');
bab('s6', '', 'LALUAN KE PUNCAK', 'Lebih 1,000 anak tangga untuk sampai ke Gua Hira’');
bab('s7', '610 M', 'GUA HIRA’ · RAMADAN', `Di sinilah wahyu pertama diterima Nabi Muhammad ${SAW}`);
// ayat pertama surah al-'Alaq (rasm Uthmani) dan terjemahan
L.ayat_ar = `<div class="a t" dir="rtl" lang="ar" style="top:26px;font-family:Quran;font-size:92px;line-height:1.75;color:#fff6df">ٱقْرَأْ بِٱسْمِ رَبِّكَ ٱلَّذِى خَلَقَ</div>`;
L.ayat_ms = `<div class="a i t" style="top:236px;font-size:35px;line-height:1.2">“Bacalah (wahai Muhammad) dengan nama Tuhanmu yang menciptakan (sekalian makhluk),”</div>`;
L.ayat_ru = `<div class="a i g t" style="top:294px;font-size:25px;line-height:1.2;letter-spacing:.02em">Surah al-‘Alaq, ayat 1 &nbsp;·&nbsp; terjemahan Abdullah Muhammad Basmeih</div>`;
// tajuk akhir: ruang langit di kiri, gunung di tengah
L.s8_garis = `<div class="a" style="left:88px;top:74px;width:4px;height:290px;background:#f3d290;box-shadow:0 0 12px rgba(6,12,28,.5)"></div>`;
L.s8_tajuk = `<div class="a c g" style="left:114px;top:62px;font-size:112px;line-height:1;font-weight:700;letter-spacing:.025em">JABAL NUR</div>`;
L.s8_sub = `<div class="a c" style="left:119px;top:190px;font-size:41px;line-height:1;letter-spacing:.075em">MAKKAH AL-MUKARRAMAH</div>`;
['Di Gua Hira’, hampir di puncak gunung ini, bermulalah', `penurunan al-Quran kepada Nabi Muhammad ${SAW}`].forEach((v, i) => { L[`s8_b${i + 1}`] = `<div class="a i" style="left:120px;top:${270 + 50 * i}px;font-size:34px;line-height:1.2">${v}</div>`; });
L.s8_nota = `<div class="a i" style="left:120px;top:988px;font-size:21px;line-height:1.5;opacity:.92">Ilustrasi 3D berdasarkan data peta dan satelit sebenar; butiran gua dan suasana 610 M ialah tafsiran<br>© OpenStreetMap contributors, Microsoft, Overture Maps &nbsp;·&nbsp; mengandungi data Copernicus Sentinel 2026 dan Copernicus DEM yang diubah suai</div>`;
// versi bersuara: kapsyen pendek di bawah tengah, dan ayat penutup di bawah tajuk akhir (suara/narasi.json)
const kap = JSON.parse(fs.readFileSync(path.join(here, 'suara', 'narasi.json'), 'utf8')).ayat;
kap.flatMap((v) => v.kapsyen || []).forEach(([, v], i) => { L[`kap_${String(i + 1).padStart(2, '0')}`] = `<div class="kap"><span>${v.replace(/\*(.+?)\*/g, '<b>$1</b>')}</span></div>`; });
kap.flatMap((v) => v.penutup || []).forEach(([, v], i) => { L[`s8_k${i + 1}`] = `<div class="a i" style="left:120px;top:${270 + 50 * i}px;font-size:36px;line-height:1.2">${v.replace('ﷺ', SAW)}</div>`; });
// kompas: U utara, T timur, S selatan, B barat (diputar mengikut arah kamera dalam gabung.py)
const tik = Array.from({ length: 36 }, (_, i) => `<line x1="150" y1="${i % 9 ? (i % 3 ? 76 : 72) : 68}" x2="150" y2="80" stroke="#fbf4e2" stroke-opacity="${i % 9 ? .55 : .95}" stroke-width="${i % 9 ? 1.6 : 2.6}" transform="rotate(${i * 10} 150 150)"/>`).join('');
L.kompas = `<svg style="position:absolute;left:0;top:0" width="300" height="300"><circle cx="150" cy="150" r="84" fill="rgba(8,16,36,.56)"/><circle cx="150" cy="150" r="82" fill="none" stroke="#fbf4e2" stroke-opacity=".75" stroke-width="2"/>${tik}<path d="M150 54 L161 76 L150 71 L139 76 Z" fill="#f3d290"/><circle cx="150" cy="150" r="4" fill="#f3d290"/></svg>`;
for (const [h, w] of [['U', '#f3d290'], ['T', '#fbf4e2'], ['S', '#fbf4e2'], ['B', '#fbf4e2']]) L[`arah_${h}`] = `<svg style="position:absolute;left:0;top:0" width="60" height="60"><text x="30" y="39" text-anchor="middle" font-family="Inter" font-weight="600" font-size="25" fill="${w}">${h}</text></svg>`;
// label tempat: penjuru kiri atas plat di (100, 100)
const K = {
  l_kaabah: '<b>KAABAH</b><span>Masjidil Haram</span>', l_nur: '<b>JABAL NUR</b><span>Gua Hira’</span>', l_gua: '<b>GUA HIRA’</b>',
  l_haram: '<b>MASJIDIL HARAM</b><span>±5.2 km dari sini</span>', l_makkah: '<b>MAKKAH</b><span>pada tahun 610 M</span>',
};
for (let i = 0; i <= 52; i++) K[`km_${String(i).padStart(2, '0')}`] = `<i>${i === 52 ? '±' : ''}${(i / 10).toFixed(1)} km</i>`;
for (let i = 12; i <= 45; i++) K[`lagi_${String(i).padStart(2, '0')}`] = `<b>JABAL NUR</b><span>${(i / 10).toFixed(1)} km lagi</span>`;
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
