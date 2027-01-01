// Semakan sebelum render: fail wujud, garis masa sah, kapsyen sama dengan skrip, tiada data peribadi.
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
const akar = new URL('../', import.meta.url), baca = (p) => readFileSync(new URL(p, akar), 'utf8'), salah = [];
const pasti = (ok, t) => { if (!ok) salah.push(t); };
const perlu = ['public/video/avatar.mp4', 'public/audio/campuran.wav', 'public/fonts/BebasNeue.woff2', ...['400', '600', '700'].map((w) => `public/fonts/inter-latin-${w}-normal.woff2`)];
for (const p of perlu) pasti(existsSync(new URL(p, akar)), `Fail tiada: ${p}`);
const m = JSON.parse(baca('src/data/masa.json')), s = JSON.parse(baca('skrip/skrip.json')), lama = m.bingkai / m.fps;
pasti(m.kuat.length === m.bingkai, 'Data kelantangan tidak sama panjang dengan video');
pasti(m.kapsyen.map((k) => k.t).join(' ') === s.flatMap((b) => b.baris).join(' '), 'Kapsyen tidak sama dengan skrip');
m.kapsyen.forEach((k, i) => { pasti(k.t.length <= 46, `Kapsyen terlalu panjang: ${k.t}`); pasti(k.b > k.a && k.b <= lama, `Masa kapsyen salah: ${k.t}`); if (i) pasti(k.a >= m.kapsyen[i - 1].b - 0.001, `Kapsyen bertindih: ${k.t}`); });
if (!salah.length) for (const p of perlu.slice(0, 2)) { const d = Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', new URL(p, akar).pathname])); pasti(Math.abs(d - lama) < 0.1, `Durasi ${p} ${d}s, sepatutnya ${lama.toFixed(2)}s`); }
const src = ['src', 'src/babak'].flatMap((d) => readdirSync(new URL(d, akar)).filter((f) => f.endsWith('.tsx')).map((f) => baca(`${d}/${f}`))).join('\n') + baca('skrip/skrip.json');
pasti(!/\b0\d{1,2}[- ]?\d{7,8}\b|\b\d{6}-\d{2}-\d{4}\b|[\w.]+@[\w-]+\.\w{2,}/.test(src), 'Ada corak nombor telefon, IC atau e-mel');
if (salah.length) { console.error(salah.join('\n')); process.exit(1); }
console.log(`Semakan lulus: ${lama.toFixed(1)} s, ${m.kapsyen.length} kapsyen`);
