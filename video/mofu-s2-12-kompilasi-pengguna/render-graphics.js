// Renders the graphics in graphics.html into build/:
//   static overlays -> transparent PNG (1080x1920)
//   animated graphics (hook1-5, komen1-5, bridge, cta) -> silent MP4 at 30 fps
//   ONLY=a,b renders just those animations; NO_OVERLAYS=1 skips the overlay PNGs
// Usage: node render-graphics.js [outDir] [--stills t1,t2]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const OVERLAYS = ['logo', 'tag-razin', 'tag-anita', 'tag-azrin', 'tag-rashimah', 'tag-intan', 'tag-noraini', 'kz-dose', 'st-razin', 'ch-razin-turun', 'ch-anita-10', 'st-anita', 'st-azrin', 'ch-rash-dt', 'ch-rash-gula', 'pr-intan', 'sn-anita', 'ch-nor-mengah', 'ch-razin-ringan', 'ch-razin-jarak', 'ch-anita-jaga', 'ch-anita-kebas', 'ch-anita-tidur', 'ch-anita-toilet', 'ch-razin-kebas', 'ch-razin-malam', 'ch-nor-kebas', 'ch-razin-sijil', 'ch-azrin-botani', 'ch-rash-border', 'ch-rash-doktor', 'w1a', 'w1b', 'w1c', 'f1', 'f2', 'f3', 'f4', 't1', 't2', 't3', 't4', 'a1', 'a2', 'a3', 'k1', 'k2', 'k3', 'k4', 'k5'];
const ANIMATED = (process.env.ONLY || 'hook1,hook2,hook3,hook4,hook5,komen1,komen2,komen3,komen4,komen5,bridge,cta').split(',');

(async () => {
  const out = path.resolve(process.argv[2] || path.join(__dirname, 'build'));
  const stills = process.argv.includes('--stills') ? process.argv[process.argv.indexOf('--stills') + 1].split(',').map(Number) : null;
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const url = g => 'file://' + path.join(__dirname, 'graphics.html') + '?g=' + g;

  if (!stills && !process.env.NO_OVERLAYS) {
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
