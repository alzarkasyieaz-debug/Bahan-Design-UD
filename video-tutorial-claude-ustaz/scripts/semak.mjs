// Bingkai contoh: node scripts/semak.mjs <folder> <saat> [<saat> ...]
import path from 'node:path';
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition, openBrowser } from '@remotion/renderer';
const [ke, ...saat] = process.argv.slice(2);
const browserExecutable = process.env.REMOTION_BROWSER ?? null;
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const puppeteerInstance = await openBrowser('chrome', { browserExecutable });
const composition = await selectComposition({ serveUrl, id: 'Tutorial', browserExecutable, puppeteerInstance });
const giliran = [...saat];
await Promise.all([0, 1, 2].map(async () => { while (giliran.length) { const s = giliran.shift(); await renderStill({ serveUrl, composition, frame: Math.round(s * 30), output: path.join(ke, `s${String(Number(s).toFixed(1)).padStart(5, '0')}.jpeg`), imageFormat: 'jpeg', jpegQuality: 85, puppeteerInstance, browserExecutable, scale: 0.5 }); } }));
await puppeteerInstance.close({ silent: true }); process.exit(0);
