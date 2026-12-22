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
*{margin:0;box-sizing:border-box} html,body{width:1920px;height:1080px;background:transparent;overflow:hidden}
.a{position:absolute;white-space:nowrap;color:#fff;text-shadow:0 2px 14px rgba(20,8,0,.55),0 0 2px rgba(20,8,0,.5)}
.c{font-family:Cinzel;font-weight:600}.i{font-family:Inter;font-weight:500}
.g{color:#ffd58c}.t{left:0;width:1920px;text-align:center}`;
const bab = (no, tajuk, sub) => ({
  no: `<div class="a c g" style="left:112px;top:866px;font-size:84px;line-height:1">${no}</div>`,
  garis: `<div class="a" style="left:236px;top:868px;width:4px;height:92px;background:#ffd58c;box-shadow:0 0 12px rgba(20,8,0,.5)"></div>`,
  tajuk: `<div class="a c" style="left:266px;top:862px;font-size:58px;line-height:1;letter-spacing:.03em">${tajuk}</div>`,
  sub: `<div class="a i" style="left:268px;top:928px;font-size:30px;line-height:1">${sub}</div>`,
});
const L = {
  gelap_kiri: `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 1150px 520px at 230px 1010px,rgba(18,8,2,.72),rgba(18,8,2,.38) 48%,rgba(18,8,2,0) 100%)"></div>`,
  gelap_atas: `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 1250px 330px at 960px 190px,rgba(30,14,34,.52),rgba(30,14,34,.26) 55%,rgba(30,14,34,0) 100%)"></div>`,
  s1_tempat: `<div class="a i g" style="left:118px;top:742px;font-size:32px;font-weight:600;letter-spacing:.30em">IPOH, PERAK</div>`,
  s1_tahun: `<div class="a c" style="left:106px;top:776px;font-size:176px;line-height:1.05;font-weight:700">1914</div>`,
  s1_sub: `<div class="a i" style="left:118px;top:966px;font-size:34px;line-height:1">Pembinaan stesen bermula</div>`,
  s6_tajuk: `<div class="a c t" style="top:112px;font-size:104px;line-height:1;font-weight:700;letter-spacing:.045em">STESEN KERETAPI IPOH</div>`,
  s6_garis: `<div class="a" style="left:810px;top:242px;width:300px;height:3px;background:#ffd58c"></div>`,
  s6_sub: `<div class="a i t" style="top:270px;font-size:38px;line-height:1.1;letter-spacing:.02em">Siap 1917 &nbsp;·&nbsp; Arkitek A.B. Hubback</div>`,
  s6_nota: `<div class="a i t" style="top:1020px;font-size:23px;opacity:.78">Ilustrasi 3D. Urutan pembinaan ialah tafsiran kreatif.</div>`,
};
[['01', 'ASAS &amp; ARKED', 'Deretan gerbang di aras bawah'], ['02', 'BERANDA &amp; HOTEL', 'Hotel stesen di tingkat atas'],
 ['03', 'KUBAH UTAMA', 'Mercu di tengah bangunan'], ['04', 'KEMASAN PUTIH', 'Digelar “Taj Mahal Ipoh”']]
  .forEach((b, i) => Object.entries(bab(...b)).forEach(([k, v]) => { L[`s${i + 2}_${k}`] = v; }));
const br = await pw.chromium.launch(), pg = await br.newPage({ viewport: { width: 1920, height: 1080 } });
for (const [k, v] of Object.entries(L)) {
  await pg.setContent(`<style>${css}</style>${v}`);
  await pg.evaluate(() => document.fonts.ready);
  await pg.screenshot({ path: path.join(out, `${k}.png`), omitBackground: true });
}
await br.close();
console.log('>>', Object.keys(L).length, 'lapisan teks');
