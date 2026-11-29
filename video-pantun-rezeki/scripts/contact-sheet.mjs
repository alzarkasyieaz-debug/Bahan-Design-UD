// Jana helaian sentuh (contact sheet) pratonton: node scripts/contact-sheet.mjs <Pantun1> <outdir> [frames...]
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import path from 'node:path';
const [, , id = 'Pantun1', out = 'out', ...fr] = process.argv;
const frames = fr.length ? fr.map(Number) : [40, 120, 170, 260, 320, 350, 420, 520, 560, 640, 720, 780, 830, 900, 990, 1060];
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const browserExecutable = process.env.REMOTION_BROWSER || null;
const composition = await selectComposition({ serveUrl, id, browserExecutable });
for (const frame of frames) {
  await renderStill({ serveUrl, composition, frame, output: `${out}/${id}-${String(frame).padStart(4, '0')}.png`, scale: 0.4, browserExecutable });
}
console.log('siap', frames.length);
