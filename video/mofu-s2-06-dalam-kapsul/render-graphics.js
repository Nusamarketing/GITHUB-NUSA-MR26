// Renders the graphics in graphics.html into build/:
//   static overlays -> transparent PNG (1080x1080, or 1080x1920 with FORMAT=9x16)
//   animated graphics (hook, pengguna, penutup) -> silent MP4 at 30 fps
// Usage: node render-graphics.js [outDir] [--stills t1,t2]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const OVERLAYS = ['logo', 'tag-i1', 'tag-i2', 'tag-i3', 'tag-i4', 'tag-wawi', 'tag-razin', 'tag-anita', 'tag-rashimah', 'p-bio', 'cov-razin', 'pu-bio', 'pu-insulin', 'pu-tenaga', 'p-insulin', 'p-tenaga', 'p-turun', 'p-kebas', 'p-letih', 'p-sakit'];
const ANIMATED = (process.env.ONLY || 'hook,pengguna,penutup').split(',');

(async () => {
  const out = path.resolve(process.argv[2] || path.join(__dirname, 'build'));
  const stills = process.argv.includes('--stills') ? process.argv[process.argv.indexOf('--stills') + 1].split(',').map(Number) : null;
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: process.env.FORMAT === '9x16' ? 1920 : 1080 }, deviceScaleFactor: 1 });
  const url = g => 'file://' + path.join(__dirname, 'graphics.html') + '?g=' + g + (process.env.FORMAT === '9x16' ? '&f=v' : '');

  if (!stills) {
    for (const g of OVERLAYS) {
      await page.goto(url(g)); await page.evaluate(() => document.fonts.ready);
      await page.screenshot({ path: path.join(out, `ov-${g}.png`), omitBackground: true });
    }
  }
  for (const g of ANIMATED) {
    await page.goto(url(g)); await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(200);
    if (stills) {
      for (const t of stills) {
        await page.evaluate(t => window.render(t), t);
        await page.screenshot({ path: path.join(out, `still-${g}-${t}.png`) });
      }
      continue;
    }
    const fps = 30, dur = await page.evaluate(() => window.DURATION), n = Math.round(dur * fps);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', path.join(out, `gfx-${g}.mp4`)],
      { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) {
      await page.evaluate(t => window.render(t), i / fps);
      const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
    console.log('rendered', g, n, 'frames');
  }
  await browser.close();
})();
