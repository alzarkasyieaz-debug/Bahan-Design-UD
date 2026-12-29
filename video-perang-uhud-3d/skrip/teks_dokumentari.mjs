// Lukis semua teks, label dan kapsyen gaya Dokumentari Islamik sebagai PNG lutsinar 1920x1080.
// node teks_dokumentari.mjs <kandungan.json> <narasi.json> <folder_keluar>        (narasi.json = - jika video tanpa suara latar)
// Fon, warna, saiz dan kedudukan dalam fail ini dikunci; hanya kandungan.json bertukar setiap video (contoh lengkap: ../kandungan.json).
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(process.execPath.replace(/bin\/node$/, 'lib/node_modules/playwright')); }
const here = path.dirname(fileURLToPath(import.meta.url)), [fk, fn, out] = process.argv.slice(2);
const D = JSON.parse(fs.readFileSync(fk, 'utf8')), kap = fn === '-' ? [] : JSON.parse(fs.readFileSync(fn, 'utf8')).ayat;
fs.mkdirSync(out, { recursive: true });
const f = (n) => `data:font/woff2;base64,${fs.readFileSync(path.join(here, '..', 'fon', n)).toString('base64')}`;

for (const m of JSON.stringify([D, kap.map((v) => [v.kapsyen, v.penutup])]).matchAll(/(Nabi Muhammad|Rasulullah)(?! ?ﷺ)[^",]*/g)) console.warn(`!! selawat ﷺ tiada: ${m[0].slice(0, 60)}`);

// ---------------------------------------------------------------- dikunci: fon, warna, saiz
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
.kap>span{display:inline-block;padding:14px 28px 16px;background:rgba(8,16,36,.64);border-radius:5px}.kap b{font-weight:600;color:#f3d290}
.no{font-family:Cinzel;font-weight:700;line-height:1}
.bb{font-family:Cinzel;font-weight:600;font-size:34px;line-height:1;letter-spacing:.05em}
.kd{position:absolute;white-space:nowrap;color:#fbf4e2;text-shadow:0 2px 14px rgba(6,12,28,.7),0 0 2px rgba(6,12,28,.6)}
.kd b{display:block;font-family:Cinzel;font-weight:700;font-size:104px;line-height:1;color:#f3d290}.kd.p b{color:#dfe7f2}
.kd span{display:block;font-family:Inter;font-weight:500;font-size:28px;line-height:1.25;margin-top:6px}
.lab i{display:block;font-family:Inter;font-style:normal;font-weight:600;font-size:40px;line-height:1;color:#f3d290;font-variant-numeric:tabular-nums}`;
const SAW = '<span class="ar">ﷺ</span>';

// ---------------------------------------------------------------- dikunci: bayang di belakang teks (teks mesti jelas di atas apa-apa gambar)
const bayang = (w, h, x, y, k = .76) => `<div style="position:absolute;inset:0;background:radial-gradient(ellipse ${w}px ${h}px at ${x}px ${y}px,rgba(8,14,30,${k}),rgba(8,14,30,${(k * .55).toFixed(2)}) 48%,rgba(8,14,30,0) 100%)"></div>`;
const jalur = (s) => `<div style="position:absolute;inset:0;background:linear-gradient(${s})"></div>`;
const L = {
  gelap_kiri: bayang(1220, 520, 220, 900), gelap_kecil: bayang(820, 300, 300, 905, .62), gelap_atas: bayang(1160, 420, 300, 110), gelap_buka: bayang(1480, 560, 400, 870, .80), gelap_unta: bayang(700, 400, 1640, 335, .74),
  gelap_dua: jalur('to bottom,rgba(10,14,28,.62),rgba(10,14,28,.54) 190px,rgba(10,14,28,.32) 320px,rgba(10,14,28,0) 500px'),
  gelap_kad: jalur('to bottom,rgba(10,16,34,.66),rgba(10,16,34,.60) 190px,rgba(10,16,34,.34) 300px,rgba(10,16,34,0) 470px'),
  gelap_tajuk: '<div style="position:absolute;inset:0;background:linear-gradient(to right,rgba(38,16,34,.70),rgba(38,16,34,.66) 900px,rgba(38,16,34,.58) 1400px,rgba(38,16,34,.06) 1900px);-webkit-mask-image:linear-gradient(to bottom,#000 0,#000 270px,rgba(0,0,0,.55) 420px,transparent 640px)"></div>',
  gelap_ayat: jalur('to bottom,rgba(10,16,38,.70),rgba(10,16,38,.68) 270px,rgba(10,16,38,.64) 385px,rgba(10,16,38,.26) 485px,rgba(10,16,38,0) 600px'),
  gelap_nota: jalur('to bottom,rgba(10,8,22,0) 860px,rgba(10,8,22,.78) 1080px'),
  gelap_kapsyen: jalur('to bottom,rgba(10,8,22,0) 780px,rgba(10,8,22,.42) 1080px'),
};
const garis = (y, h) => `<div class="a" style="left:88px;top:${y}px;width:4px;height:${h}px;background:#f3d290;box-shadow:0 0 12px rgba(6,12,28,.5)"></div>`;

// ---------------------------------------------------------------- pembukaan: tajuk besar emas, kiri bawah
const p = D.pembukaan;
L.s1_garis = garis(742, 226);
L.s1_tajuk = `<div class="a c g" style="left:114px;top:732px;font-size:104px;line-height:1;font-weight:700;letter-spacing:.015em">${p.tajuk}</div>`;
L.s1_kota = `<div class="a c" style="left:119px;top:852px;font-size:41px;line-height:1;letter-spacing:.06em">${p.baris}</div>`;
L.s1_sub = `<div class="a i" style="left:120px;top:924px;font-size:33px;line-height:1.1">${p.sub}</div>`;
// tajuk babak: kiri bawah, atau kiri atas dengan "atas": true
for (const [k, b] of Object.entries(D.bab || {})) {
  const y = b.atas ? 84 : 852;
  L[`${k}_garis`] = garis(y, b.nota ? 144 : 106);
  L[`${k}_tajuk`] = `<div class="a c" style="left:118px;top:${y + 4}px;font-size:50px;line-height:1;letter-spacing:.035em">${b.tajuk}</div>`;
  L[`${k}_sub`] = `<div class="a i" style="left:120px;top:${y + 70}px;font-size:31px;line-height:1.1">${b.sub}</div>`;
  if (b.nota) L[`${k}_nota`] = `<div class="a i" style="left:120px;top:${y + 116}px;font-size:23px;line-height:1.1;opacity:.9">${b.nota}</div>`;
}
// kad nombor: emas, atau perak dengan "perak": true
for (const [k, v] of Object.entries(D.kad || {})) L[k] = `<div class="kd ${v.perak ? 'p' : ''}" style="left:${v.x}px;top:${v.y}px"><b>${v.angka}</b><span>${v.teks}</span></div>`;
// digit kiraan besar (dg emas, dp perak); lebar tetap supaya nombor tidak bergoyang
if (D.digit) for (const [k, w] of [['dg', '#f3d290'], ['dp', '#dfe7f2']]) for (const c of '0123456789,') L[`${k}_${c === ',' ? 'koma' : c}`] = `<div class="a no" style="left:100px;top:100px;width:${c === ',' ? 50 : 118}px;text-align:center;font-size:160px;color:${w}">${c}</div>`;
// ayat al-Quran: rasm Uthmani, terjemahan, rujukan (atas, tengah)
for (const [k, v] of Object.entries(D.rujukan || {})) L[k] = `<div class="a i g t" style="top:884px;font-size:29px;line-height:1.2;letter-spacing:.02em"><span style="display:inline-block;padding:7px 18px 9px;background:rgba(8,16,36,.64);border-radius:5px">${v}</span></div>`;      // plat seperti kapsyen: rujukan hadis mesti jelas walaupun di atas bangunan putih
if (D.ayat) {
  L.ayat_ar = `<div class="a t" dir="rtl" lang="ar" style="top:20px;font-family:Quran;font-size:88px;line-height:1.75;color:#fff6df">${D.ayat.arab}</div>`;
  L.ayat_ms = `<div class="a i t" style="top:224px;font-size:36px;line-height:1.42">${D.ayat.terjemahan}</div>`;
  L.ayat_ru = `<div class="a i g t" style="top:346px;font-size:25px;line-height:1.2;letter-spacing:.02em">${D.ayat.rujukan}</div>`;
}
// penutup: tajuk besar kiri atas, pesan daripada narasi.json (penutup), nota sumber di bawah
const z = D.penutup;
L.s11_garis = garis(74, 306);
L.s11_tajuk = `<div class="a c g" style="left:113px;top:62px;font-size:112px;line-height:1;font-weight:700;letter-spacing:.02em">${z.tajuk}</div>`;
L.s11_sub = `<div class="a c" style="left:119px;top:190px;font-size:41px;line-height:1;letter-spacing:.075em">${z.sub}</div>`;
L.s11_nota = `<div class="a i" style="left:120px;top:954px;font-size:21px;line-height:1.5;opacity:.94">${z.nota}</div>`;
kap.flatMap((v) => v.penutup || []).forEach(([, v], i) => { L[`s11_k${i + 1}`] = `<div class="a i" style="left:120px;top:${276 + 52 * i}px;font-size:37px;line-height:1.2">${v}</div>`; });
// kapsyen: satu baris, *bintang* = emas
kap.flatMap((v) => v.kapsyen || []).forEach(([, v], i) => { L[`kap_${String(i + 1).padStart(2, '0')}`] = `<div class="kap"><span>${v.replace(/\*(.+?)\*/g, '<b>$1</b>')}</span></div>`; });
// kompas: U utara, T timur, S selatan, B barat (diputar mengikut arah kamera semasa komposit)
const tik = Array.from({ length: 36 }, (_, i) => `<line x1="150" y1="${i % 9 ? (i % 3 ? 76 : 72) : 68}" x2="150" y2="80" stroke="#fbf4e2" stroke-opacity="${i % 9 ? .55 : .95}" stroke-width="${i % 9 ? 1.6 : 2.6}" transform="rotate(${i * 10} 150 150)"/>`).join('');
L.kompas = `<svg style="position:absolute;left:0;top:0" width="300" height="300"><circle cx="150" cy="150" r="84" fill="rgba(8,16,36,.56)"/><circle cx="150" cy="150" r="82" fill="none" stroke="#fbf4e2" stroke-opacity=".75" stroke-width="2"/>${tik}<path d="M150 54 L161 76 L150 71 L139 76 Z" fill="#f3d290"/><circle cx="150" cy="150" r="4" fill="#f3d290"/></svg>`;
for (const [h, w] of [['U', '#f3d290'], ['T', '#fbf4e2'], ['S', '#fbf4e2'], ['B', '#fbf4e2']]) L[`arah_${h}`] = `<svg style="position:absolute;left:0;top:0" width="60" height="60"><text x="30" y="39" text-anchor="middle" font-family="Inter" font-weight="600" font-size="25" fill="${w}">${h}</text></svg>`;
// lapisan khas satu video sahaja, dalam HTML yang memakai kelas di atas ({garis:y,h} = garis emas)
for (const [k, v] of Object.entries(D.khas || {})) L[k] = Array.isArray(v) ? garis(...v) : v;
// label tempat dan kiraan jarak: plat biru gelap dengan garis emas, penjuru kiri atas plat di (100, 100)
const K = Object.fromEntries(Object.entries(D.label || {}).map(([k, [a, b]]) => [k, `<b>${a}</b>${b ? `<span>${b}</span>` : ''}`]));
for (let i = 0; i <= (D.km || -1); i++) K[`km_${String(i).padStart(3, '0')}`] = `<i>${i === D.km ? '±' : ''}${i} km</i>`;

const br = await pw.chromium.launch(), pg = await br.newPage({ viewport: { width: 1920, height: 1080 } });
const lukis = async (html, k, clip) => {
  await pg.evaluate((h) => { document.body.innerHTML = h; }, html.replaceAll('ﷺ', SAW));
  await pg.evaluate(() => Promise.all([...document.fonts].map((x) => x.load())).then(() => document.fonts.ready));
  const [kiri, kanan] = await pg.evaluate(() => {                                    // hujung sebenar huruf, bukan kotak
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), r = document.createRange(), o = [960, 960];
    while (w.nextNode()) { r.selectNodeContents(w.currentNode); const b = r.getBoundingClientRect(); if (b.width) { o[0] = Math.min(o[0], b.left); o[1] = Math.max(o[1], b.right); } }
    return o;
  });
  if (kanan > 1860 || (kiri < 60 && !clip && !k.startsWith('arah_'))) console.warn(`!! ${k}: teks terlalu panjang (${Math.round(kiri)}-${Math.round(kanan)} px, had 60-1860)`);
  await pg.screenshot({ path: path.join(out, `${k}.png`), omitBackground: true, ...(clip ? { clip } : {}) });
};
await pg.setContent(`<style>${css}</style>`);
for (const [k, v] of Object.entries(L)) await lukis(v, k);
for (const [k, v] of Object.entries(K)) await lukis(`<div class="lab">${v}</div>`, k, { x: 0, y: 0, width: 640, height: 260 });
await br.close();
console.log('>>', Object.keys(L).length, 'lapisan teks,', Object.keys(K).length, 'label');
