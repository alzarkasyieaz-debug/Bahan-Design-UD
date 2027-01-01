// Kapsyen SRT daripada garis masa sebenar -> out/tutorial-claude-ustaz.srt
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
const m = JSON.parse(readFileSync(new URL('../src/data/masa.json', import.meta.url)));
const t = (s) => { const x = Math.max(0, Math.round(s * 1000)); const p = (n, d = 2) => String(n).padStart(d, '0'); return `${p(Math.floor(x / 36e5))}:${p(Math.floor(x / 6e4) % 60)}:${p(Math.floor(x / 1e3) % 60)},${p(x % 1000, 3)}`; };
mkdirSync(new URL('../out/', import.meta.url), { recursive: true });
writeFileSync(new URL('../out/tutorial-claude-ustaz.srt', import.meta.url), m.kapsyen.map((k, i) => `${i + 1}\n${t(k.a)} --> ${t(k.b)}\n${k.t}\n`).join('\n'));
console.log(m.kapsyen.length, 'kapsyen ditulis');
