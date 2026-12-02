// Render still JPG bagi bingkai tertentu (sekali bundle). Guna: node scripts/stills.mjs outDir scale f1 f2 ...
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import path from 'node:path';
import fs from 'node:fs';
const [outDir, scale, ...frames] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const browserExecutable = process.env.REMOTION_BROWSER || '/opt/pw-browsers/chromium_headless_shell';
const composition = await selectComposition({ serveUrl, id: 'UmrahMasterclass', browserExecutable });
let i = 1;
for (const f of frames) {
  const out = path.join(outDir, `seg${String(i++).padStart(2, '0')}.jpg`);
  await renderStill({ composition, serveUrl, frame: Number(f), output: out, imageFormat: 'jpeg', jpegQuality: 85, scale: Number(scale), browserExecutable });
  console.log('ok', f, out);
}
