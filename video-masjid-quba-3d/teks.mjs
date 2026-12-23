// Lukis setiap lapisan teks sebagai PNG lutsinar 1920x1080.  node teks.mjs <folder_keluar>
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
*{margin:0;box-sizing:border-box} html,body{width:1920px;height:1080px;background:transparent;overflow:hidden}
.a{position:absolute;white-space:nowrap;color:#fbf4e2;text-shadow:0 2px 14px rgba(6,12,28,.62),0 0 2px rgba(6,12,28,.55)}
.c{font-family:Cinzel;font-weight:600}.i{font-family:Inter;font-weight:500}
.g{color:#f3d290}.t{left:0;width:1920px;text-align:center}
.ar{font-family:Amiri;font-weight:700;font-size:1.38em;line-height:0;position:relative;top:.10em;margin:0 .06em}`;
const L = {
  gelap_kiri: `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 1180px 560px at 200px 930px,rgba(8,16,36,.74),rgba(8,16,36,.40) 48%,rgba(8,16,36,0) 100%)"></div>`,
  gelap_bawah: `<div style="position:absolute;inset:0;background:linear-gradient(to bottom,rgba(8,16,36,0) 860px,rgba(8,16,36,.58) 1080px)"></div>`,
  gelap_atas: `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 1240px 640px at 360px 200px,rgba(8,12,34,.62),rgba(8,12,34,.40) 50%,rgba(8,12,34,0) 100%)"></div>`,
  gelap_nota: `<div style="position:absolute;inset:0;background:linear-gradient(to bottom,rgba(8,12,34,0) 900px,rgba(8,12,34,.62) 1080px)"></div>`,
};
const bab = (k, tahun, tajuk, sub) => {
  if (tahun) L[`${k}_tahun`] = `<div class="a c g" style="left:116px;top:746px;font-size:104px;line-height:1;font-weight:700;letter-spacing:.01em">${tahun}</div>`;
  if (tajuk) {
    L[`${k}_garis`] = `<div class="a" style="left:88px;top:${tahun ? 756 : 852}px;width:4px;height:${tahun ? 202 : 106}px;background:#f3d290;box-shadow:0 0 12px rgba(6,12,28,.5)"></div>`;
    L[`${k}_tajuk`] = `<div class="a c" style="left:118px;top:856px;font-size:50px;line-height:1;letter-spacing:.035em">${tajuk}</div>`;
  }
  if (sub) L[`${k}_sub`] = `<div class="a i" style="left:120px;top:922px;font-size:31px;line-height:1.1">${sub}</div>`;
};
const SAW = '<span class="ar">ﷺ</span>';
bab('s1', '622 M', 'QUBA · 1 HIJRAH', `Masjid pertama dalam Islam, diasaskan oleh Rasulullah ${SAW}`);
bab('s2', '', 'BENTUK ASAL', 'Asas batu, bata lumpur, tiang dan bumbung pokok kurma');
bab('s3', '2 H', 'KIBLAT KE KAABAH', 'Menurut riwayat, dinding kiblat dialihkan ke kedudukan baharu');
bab('s4', '706–712', 'MENARA PERTAMA', 'Dibina semula dengan batu · Umar bin Abdul Aziz');
bab('s5a', '1829', 'KUBAH DAN MENARA UTHMANIYAH', 'Dibina semula · Sultan Mahmud II');
bab('s5b', '1968', 'ZAMAN RAJA FAISAL', 'Dinding luar baharu, bahagian utara ditambah');
bab('s6', '1984', 'DIBINA SEMULA SEPENUHNYA', 'Raja Fahd · arkitek Abdel-Wahed El-Wakil');
bab('s7', '1986', 'KUBAH BATA TANPA ACUAN', '6 kubah besar · 56 kubah kecil · 4 menara setinggi 47 meter');
bab('s8', '1987', 'HALAMAN BERTEDUH', 'Bumbung kanvas yang boleh dibuka dan dilipat');
// garis masa: jarak antara titik sama, bukan mengikut skala tahun
const TITIK = ['622', '2 H', '706', '1829', '1968', '1984', '1986', '1987'], X0 = 120, X1 = 1800, Y = 1010;
const px = (i) => X0 + (X1 - X0) * i / (TITIK.length - 1);
const garis = (w, warna, r, lab) => `<svg style="position:absolute;inset:0" width="1920" height="1080"><line x1="${X0}" x2="${X1}" y1="${Y}" y2="${Y}" stroke="${warna}" stroke-width="${w}"/>${TITIK.map((_, i) => `<circle cx="${px(i)}" cy="${Y}" r="${r}" fill="${warna}"/>`).join('')}</svg>`
  + (lab ? TITIK.map((n, i) => `<div class="a i" style="left:${px(i) - 80}px;width:160px;text-align:center;top:${Y + 17}px;font-size:21px;line-height:1;opacity:.86;letter-spacing:.03em">${n}</div>`).join('') : '');
L.masa_dasar = garis(2, 'rgba(251,244,226,.46)', 4, true);
L.masa_emas = garis(3, '#f3d290', 6.5, false);
// tajuk akhir dan hadis: ruang langit di kiri, masjid di sebelah kanan
L.s9_garis = `<div class="a" style="left:88px;top:74px;width:4px;height:374px;background:#f3d290;box-shadow:0 0 12px rgba(6,12,28,.5)"></div>`;
L.s9_tajuk = `<div class="a c g" style="left:114px;top:62px;font-size:108px;line-height:1;font-weight:700;letter-spacing:.025em">MASJID QUBA</div>`;
L.s9_sub = `<div class="a c" style="left:119px;top:186px;font-size:41px;line-height:1;letter-spacing:.075em">MADINAH AL-MUNAWWARAH</div>`;
const hadis = ['“Sesiapa yang bersuci di rumahnya, kemudian datang', 'ke Masjid Quba dan solat di dalamnya satu solat,', 'baginya pahala seperti pahala umrah.”'];
hadis.forEach((v, i) => { L[`s9_h${i + 1}`] = `<div class="a i" style="left:120px;top:${266 + 46 * i}px;font-size:32px;line-height:1.2">${v}</div>`; });
L.s9_rawi = `<div class="a i g" style="left:120px;top:418px;font-size:24px;line-height:1.2;letter-spacing:.02em">Riwayat Ibn Majah, no. 1412</div>`;
L.s9_nota = `<div class="a i" style="left:120px;top:1026px;font-size:22px;opacity:.88">Ilustrasi 3D berdasarkan sumber sejarah; bentuk masjid sebelum 1829 ialah tafsiran &nbsp;·&nbsp; Data peta © OpenStreetMap</div>`;
const br = await pw.chromium.launch(), pg = await br.newPage({ viewport: { width: 1920, height: 1080 } });
for (const [k, v] of Object.entries(L)) {
  await pg.setContent(`<style>${css}</style>${v}`);
  await pg.evaluate(() => document.fonts.ready);
  await pg.screenshot({ path: path.join(out, `${k}.png`), omitBackground: true });
}
await br.close();
console.log('>>', Object.keys(L).length, 'lapisan teks');
