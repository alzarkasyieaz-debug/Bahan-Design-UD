// Semakan pra-render: garis masa, aset dan data peribadi.
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const read = (p) => readFileSync(join(root, p), 'utf8');
const data = read('src/data/reel.ts');

// 1. Babak bersambung tanpa jurang, jumlah 2700 bingkai, sempadan ikut spec
const scenes = [...data.matchAll(/\{ id: '(\w+)', from: (\d+), dur: (\d+) \}/g)].map((m) => ({ id: m[1], from: +m[2], dur: +m[3] }));
assert.equal(scenes.length, 9, 'mesti ada 9 babak');
let t = 0;
for (const s of scenes) { assert.equal(s.from, t, `jurang sebelum ${s.id}`); t += s.dur; }
assert.equal(t, 2700, 'jumlah mesti 2700 bingkai');
assert.deepEqual(scenes.map((s) => s.from / 30), [0, 4, 9, 13, 28, 42, 54, 72, 80]);

// 2. Setiap aset yang dirujuk wujud
const files = [];
const walk = (d) => readdirSync(join(root, d), { withFileTypes: true }).forEach((e) => (e.isDirectory() ? walk(join(d, e.name)) : files.push(join(d, e.name))));
walk('src');
const code = files.map((f) => read(f)).join('\n');
const refs = new Set([...code.matchAll(/['"`]((?:img|video|audio|fonts)\/[\w.-]+)['"`]/g)].map((m) => m[1]));
assert.ok(refs.size > 20, 'rujukan aset terlalu sedikit');
for (const r of refs) assert.ok(existsSync(join(root, 'public', r)), `aset tiada: ${r}`);

// 2b. Video Studio 2027: 30 s dan semua tekstur wujud
const st = read('src/studio/data.ts');
assert.match(st, /DUR = 900/); assert.match(st, /CUT = 450/);
const nama = read('src/studio/Studio.tsx').match(/const NAMA = \[([^\]]+)\]/)[1].match(/[\w-]+/g);
for (const n of nama) assert.ok(existsSync(join(root, 'public/studio', `${n}.webp`)), `tekstur tiada: ${n}`);
for (const [, n] of st.matchAll(/\['([\w-]+)', [\d.]+\]/g)) assert.ok(nama.includes(n), `karya tidak dimuatkan: ${n}`);
assert.ok(existsSync(join(root, 'public/studio/dinding.mp4')), 'jalankan dahulu: npm run dinding');

// 3. Tiada data peribadi, atau karya yang pemilik minta dikeluarkan, dalam teks
const banned = { telefon: /\b01\d[- ]?\d{3,4}[- ]?\d{3,4}\b/, KP: /\b\d{6}-?\d{2}-?\d{4}\b/, emel: /[\w.]+@[\w-]+\.\w+/, Parit: /parlimen|parit/i, MyFix: /my ?fix/i };
for (const [n, re] of Object.entries(banned)) assert.ok(!re.test(code), `teks mengandungi ${n}`);

console.log(`LULUS: ${scenes.length} babak, ${t} bingkai, ${refs.size} aset; Studio 2027: ${nama.length} tekstur`);
