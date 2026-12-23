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
  gelap_atas: `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 1180px 400px at 380px 110px,rgba(8,12,34,.56),rgba(8,12,34,.30) 52%,rgba(8,12,34,0) 100%)"></div>`,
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
bab('s1', '622 M', 'MADINAH · 1 HIJRAH', `Dibina oleh Rasulullah ${SAW} dan para sahabat`);
bab('s2', '', 'BENTUK ASAL', 'Bata lumpur, batang kurma dan pelepah · kira-kira 1,060 m²');
bab('s3', '7 H', 'PEMBESARAN PERTAMA', 'Selepas Khaibar · luas menjadi 2,475 m²');
bab('s4', '707', 'EMPAT MENARA PERTAMA', 'Dibina semula dengan batu · Khalifah al-Walid I');
bab('s5a', '1279', 'KUBAH PERTAMA', 'Kayu berlapis plumbum · Sultan Qalawun');
bab('s5b', '1818', 'KUBAH HIJAU', 'Dibina semula · Sultan Mahmud II');
bab('s5c', '1837', '', 'Dicat hijau buat pertama kali');
bab('s6', '1848–1860', 'DEWAN SOLAT UTHMANIYAH', 'Batu merah dan deretan kubah · Sultan Abdulmajid I');
bab('s7a', '1955', 'PEMBESARAN SAUDI PERTAMA', 'Luas menjadi 16,327 m²');
bab('s7b', '1994', 'PEMBESARAN SAUDI KEDUA', '10 menara · 27 kubah gelongsor · kira-kira 98,000 m²');
bab('s8', '2010', '250 PAYUNG GERGASI', 'Meneduhkan jemaah di dataran masjid');
// garis masa: jarak antara titik sama, bukan mengikut skala tahun
const TITIK = ['622', '7 H', '707', '1279', '1837', '1860', '1955', '1994', '2010'], X0 = 120, X1 = 1800, Y = 1010;
const px = (i) => X0 + (X1 - X0) * i / (TITIK.length - 1);
const garis = (w, warna, r, lab) => `<svg style="position:absolute;inset:0" width="1920" height="1080"><line x1="${X0}" x2="${X1}" y1="${Y}" y2="${Y}" stroke="${warna}" stroke-width="${w}"/>${TITIK.map((_, i) => `<circle cx="${px(i)}" cy="${Y}" r="${r}" fill="${warna}"/>`).join('')}</svg>`
  + (lab ? TITIK.map((n, i) => `<div class="a i" style="left:${px(i) - 80}px;width:160px;text-align:center;top:${Y + 17}px;font-size:21px;line-height:1;opacity:.86;letter-spacing:.03em">${n}</div>`).join('') : '');
L.masa_dasar = garis(2, 'rgba(251,244,226,.46)', 4, true);
L.masa_emas = garis(3, '#f3d290', 6.5, false);
// tajuk akhir: ruang langit di kiri, menara utama mengimbangi bahagian kanan
L.s9_garis = `<div class="a" style="left:88px;top:74px;width:4px;height:166px;background:#f3d290;box-shadow:0 0 12px rgba(6,12,28,.5)"></div>`;
L.s9_tajuk = `<div class="a c g" style="left:114px;top:62px;font-size:114px;line-height:1;font-weight:700;letter-spacing:.025em">MASJID NABAWI</div>`;
L.s9_sub = `<div class="a c" style="left:119px;top:192px;font-size:45px;line-height:1;letter-spacing:.075em">MADINAH AL-MUNAWWARAH</div>`;
L.s9_nota = `<div class="a i" style="left:120px;top:1026px;font-size:22px;opacity:.88">Ilustrasi 3D berdasarkan sumber sejarah; perincian setiap zaman ialah tafsiran &nbsp;·&nbsp; Data peta © OpenStreetMap</div>`;
const br = await pw.chromium.launch(), pg = await br.newPage({ viewport: { width: 1920, height: 1080 } });
for (const [k, v] of Object.entries(L)) {
  await pg.setContent(`<style>${css}</style>${v}`);
  await pg.evaluate(() => document.fonts.ready);
  await pg.screenshot({ path: path.join(out, `${k}.png`), omitBackground: true });
}
await br.close();
console.log('>>', Object.keys(L).length, 'lapisan teks');
