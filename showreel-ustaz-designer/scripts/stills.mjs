// Ambil bingkai pilihan untuk semakan: [COMP=ShowreelPotret] node scripts/stills.mjs <folder> 30 60 90 ...
import { bundle } from '@remotion/bundler';
import { openBrowser, renderStill, selectComposition } from '@remotion/renderer';
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
const [dir, ...frames] = process.argv.slice(2);
mkdirSync(dir, { recursive: true });
const browserExecutable = process.env.REMOTION_BROWSER || null;
const serveUrl = await bundle({ entryPoint: 'src/index.ts' });
const chromiumOptions = { gl: process.env.GL || 'swangle' }; // babak 3D perlukan WebGL
const browser = await openBrowser('chrome', { browserExecutable, chromiumOptions });
const composition = await selectComposition({ serveUrl, id: process.env.COMP || 'Showreel', browserExecutable, puppeteerInstance: browser });
const q = frames.map(Number);
await Promise.all(Array.from({ length: 4 }, async () => {
  while (q.length) {
    const frame = q.shift();
    await renderStill({ serveUrl, composition, frame, output: join(dir, `f${String(frame).padStart(4, '0')}.jpg`), imageFormat: 'jpeg', jpegQuality: 85, puppeteerInstance: browser, browserExecutable, chromiumOptions });
  }
}));
await browser.close({ silent: true });
