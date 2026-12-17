// Mengimbas aset sebenar yang dibekalkan pengguna dan menjana src/data/assets.json.
// Jika fail tiada, video memaparkan PLACEHOLDER berlabel jelas.
//   public/img/foto/yb-rasmi.(jpg|png|webp)        Gambar rasmi YB (jangan diubah suai)
//   public/img/foto/program-01 … program-13.*       Foto dokumentasi program (Babak 12)
//   public/img/infografik/siri-1 … siri-8.png       8 infografik rujukan
//   public/img/media/keratan-01 … keratan-10.*      Keratan media SEBENAR yang disahkan (Babak 11)
//   public/video/udara-parit.mp4                    Rakaman udara kawasan Parit (Babak 1 & 14)
//   public/video/parlimen-ucapan.mp4                Rakaman sebenar ucapan di Dewan Rakyat (Babak 2)
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const pub = path.join(root, 'public');
const IMG = ['jpg', 'jpeg', 'png', 'webp'];
const find = (dir, base, exts) => {
  for (const e of exts) {
    const rel = `${dir}/${base}.${e}`;
    if (fs.existsSync(path.join(pub, rel))) return rel;
  }
  return null;
};
const series = (dir, prefix, n, exts, pad = 2) =>
  Array.from({ length: n }, (_, i) => find(dir, `${prefix}${String(i + 1).padStart(pad, '0')}`, exts) ?? find(dir, `${prefix}${i + 1}`, exts));

const assets = {
  portrait: find('img/foto', 'yb-rasmi', IMG),
  program: series('img/foto', 'program-', 13, IMG),
  infografik: series('img/infografik', 'siri-', 8, IMG, 1),
  keratan: series('img/media', 'keratan-', 10, IMG),
  aerial: find('video', 'udara-parit', ['mp4', 'webm', 'mov']),
  ucapan: find('video', 'parlimen-ucapan', ['mp4', 'webm', 'mov']),
};
fs.writeFileSync(path.join(root, 'src/data/assets.json'), JSON.stringify(assets, null, 2) + '\n');
const count = (a) => a.filter(Boolean).length;
console.log(`Aset: potret ${assets.portrait ? 'ADA' : 'tiada'} · program ${count(assets.program)}/13 · infografik ${count(assets.infografik)}/8 · keratan ${count(assets.keratan)}/10 · udara ${assets.aerial ? 'ADA' : 'tiada'} · ucapan ${assets.ucapan ? 'ADA' : 'tiada'}`);
