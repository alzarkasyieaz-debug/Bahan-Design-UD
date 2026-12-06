// Pratonton pantas: bundle sekali, render beberapa bingkai pegun.
// Guna: node scripts/preview-stills.mjs <outdir> <comp> <saat1> <saat2> ...
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import path from 'node:path';
const [outDir, comp, ...secs] = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const browserExecutable = process.env.REMOTION_BROWSER || null;
const composition = await selectComposition({ serveUrl, id: comp, browserExecutable });
for (const s of secs) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(Number(s) * composition.fps));
  await renderStill({ composition, serveUrl, frame, output: path.join(outDir, `${comp}_${String(s).padStart(6, '0')}.jpg`), imageFormat: 'jpeg', jpegQuality: 80, scale: 0.4, browserExecutable });
  console.log('ok', s);
}
