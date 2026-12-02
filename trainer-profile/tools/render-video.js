/* Render showreel MP4 secara deterministik daripada index.html?render=1
   Guna: node tools/render-video.js [fps] [out.mp4] [landscape|portrait]
   portrait = 1080x1920 (TikTok / Reels / Shorts)
   Perlu: Playwright (Chromium), ffmpeg, pelayan statik pada port 8765
   (cth: python3 -m http.server 8765 dari folder trainer-profile). */
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
(async () => {
  const fps = +(process.argv[2] || 30);
  const out = process.argv[3] || path.join(__dirname, '..', 'video', 'frames.mp4');
  const orient = process.argv[4] === 'portrait' ? 'portrait' : 'landscape';
  const vp = orient === 'portrait' ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 };
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: vp });
  await p.goto(`http://localhost:8765/index.html?render=1&orientation=${orient}`);
  await p.evaluate(() => window.__render.ready);
  await p.waitForTimeout(800);
  const total = await p.evaluate(() => window.__render.total);
  const frames = Math.round(total / 1000 * fps);
  const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'ignore', 'inherit'] });
  for (let f = 0; f < frames; f++) {
    await p.evaluate(t => window.__render.frame(t), f * 1000 / fps);
    const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(`frame ${f}/${frames}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  console.log('done', out, total, 'ms');
  await b.close();
})();
