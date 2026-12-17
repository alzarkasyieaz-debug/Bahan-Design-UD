// Menjana sari kata daripada src/data/vo-timing.json + narration.json
//  -> src/data/subtitles.json (digunakan oleh komponen <Subtitle/>)
//  -> out/parlimen-parit-rekod-khidmat.srt
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const narr = JSON.parse(fs.readFileSync(path.join(root, 'src/data/narration.json'), 'utf8'));
const timing = JSON.parse(fs.readFileSync(path.join(root, 'src/data/vo-timing.json'), 'utf8'));
const MAX = 46;

const cues = [];
for (const sc of narr.scenes) {
  const t = timing[String(sc.id)];
  if (!t) continue;
  // Padankan token teks asal (dengan tanda baca) kepada pemasaan perkataan
  const tokens = sc.vo.split(/\s+/);
  const words = t.words;
  const base = sc.start + sc.voDelay;
  let cur = [];
  const flush = () => {
    if (!cur.length) return;
    cues.push({ scene: sc.id, start: +(base + cur[0].s).toFixed(3), end: +(base + cur[cur.length - 1].e).toFixed(3), text: cur.map((c) => c.tok).join(' ') });
    cur = [];
  };
  // Jajarkan token kepada perkataan pemasaan berdasarkan aksara (enjin TTS kadang-kadang menggabung token)
  const norm = (x) => x.toLowerCase().replace(/[^a-z0-9]/g, '');
  let j = 0;
  const timed = tokens.map((tok) => {
    const target = norm(tok);
    const s = words[Math.min(j, words.length - 1)].s;
    let acc = '';
    let e = words[Math.min(j, words.length - 1)].e;
    while (j < words.length && acc.length < target.length) {
      const nw = norm(words[j].w);
      if (acc.length && !target.startsWith(acc + nw)) break;
      acc += nw; e = words[j].e; j++;
      if (acc.length >= target.length) break;
    }
    if (!acc.length && j > 0) { /* token dikongsi dengan perkataan sebelumnya */ }
    return { tok, s, e };
  });
  const textLen = (arr) => arr.reduce((a, c) => a + c.tok.length + 1, 0) - 1;
  timed.forEach((w, i) => {
    if (cur.length && textLen([...cur, w]) > MAX) flush();
    cur.push(w);
    const rest = timed.slice(i + 1);
    if (/[.,;:]$/.test(w.tok) && textLen(cur) >= 20 && textLen(rest) >= 12) flush();
  });
  flush();
}
// Panjangkan setiap kiu sedikit (bacaan selesa) tanpa bertindih
cues.forEach((c, i) => {
  const next = cues[i + 1];
  c.end = +Math.min(c.end + 0.35, next ? next.start - 0.04 : c.end + 0.35, narr.durationSec).toFixed(3);
});
fs.writeFileSync(path.join(root, 'src/data/subtitles.json'), JSON.stringify(cues, null, 1) + '\n');
const ts = (s) => {
  const ms = Math.round(s * 1000);
  const p = (n, w = 2) => String(n).padStart(w, '0');
  return `${p(Math.floor(ms / 3600000))}:${p(Math.floor(ms / 60000) % 60)}:${p(Math.floor(ms / 1000) % 60)},${p(ms % 1000, 3)}`;
};
const srt = cues.map((c, i) => `${i + 1}\n${ts(c.start)} --> ${ts(c.end)}\n${c.text}\n`).join('\n');
fs.mkdirSync(path.join(root, 'out'), { recursive: true });
fs.writeFileSync(path.join(root, 'out/parlimen-parit-rekod-khidmat.srt'), srt);
console.log(`${cues.length} kiu sari kata -> src/data/subtitles.json & out/parlimen-parit-rekod-khidmat.srt`);
