// Renders every slide and overlay in specs.js into OUT/:
//   animated slides   -> v<n>-s<i>.mp4 (silent, 30 fps)
//   clip overlays     -> v<n>-s<i>-o<j>.png (transparent, 1080x1920)
// Usage: node render.js OUT [--vids 1,2,3] [--force] [--stills v,s,t1;t2]  (existing files are kept unless --force)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const out = path.resolve(process.argv[2]);
const arg = k => process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : null;
const force = process.argv.includes('--force');
const src = fs.readFileSync(path.join(__dirname, 'specs.js'), 'utf8');
const SPECS = JSON.parse(src.slice(src.indexOf('{'), src.lastIndexOf('}') + 1));
const vids = (arg('--vids') || Object.keys(SPECS).join(',')).split(',');
fs.mkdirSync(out, { recursive: true });
const url = (v, s, o) => 'file://' + path.join(__dirname, 'graphics.html') + `?v=${v}&s=${s}` + (o !== undefined ? `&o=${o}` : '');

const pick = arg('--only') ? arg('--only').split(',') : null;   // --only 2-0,11-3 : just these slides (v-s)
const jobs = [], copies = [], seen = {};   // identical slides/overlays are rendered once and copied
const skip = (process.env.SKIP_T || '').split(','), only = (process.env.ONLY_T || '').split(',').filter(Boolean);   // slide types to skip / to render alone
const add = (key, job) => { if (seen[key]) copies.push([seen[key], job.f]); else { seen[key] = job.f; jobs.push(job); } };
for (const v of vids) SPECS[v].seg.forEach((s, i) => {
  if (s.t === 'clip') (s.ov || []).forEach((o, j) => add('o' + JSON.stringify([o.k, o.a, o.n, o.r, o.txt, o.top, o.info, o.i]), { v, i, j, f: path.join(out, `v${v}-s${i}-o${j}.png`) }));
  else if (!skip.includes(s.t) && (!only[0] || only.includes(s.t)) && (!pick || pick.includes(`${v}-${i}`))) add('s' + JSON.stringify(s), { v, i, f: path.join(out, `v${v}-s${i}.mp4`) });
});

async function run(page, job) {
  if (!force && fs.existsSync(job.f)) return;
  await page.goto(url(job.v, job.i, job.j));
  await page.waitForFunction(() => window.READY === true);
  if (job.j !== undefined) { await page.screenshot({ path: job.f, omitBackground: true }); return; }
  const fps = 30, dur = await page.evaluate(() => window.DURATION), n = Math.round(dur * fps);
  const tmp = job.f + '.part.mp4';
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let k = 0; k < n; k++) {
    await page.evaluate(t => window.render(t), k / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  fs.renameSync(tmp, job.f);
  console.log('rendered', path.basename(job.f), n, 'frames');
}

(async () => {
  const browser = await chromium.launch();
  const st = arg('--stills');
  if (st) {   // --stills v,s,t1;t2 : PNG stills of one slide for checking
    const [v, s, ts] = st.split(',');
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    await page.goto(url(v, s)); await page.waitForFunction(() => window.READY === true);
    for (const t of ts.split(';')) { await page.evaluate(t => window.render(t), +t); await page.screenshot({ path: path.join(out, `still-v${v}-s${s}-${t}.png`) }); }
    await browser.close(); return;
  }
  const W = +(process.env.WORKERS || 3);
  let next = 0;
  await Promise.all(Array.from({ length: W }, async () => {
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    while (next < jobs.length) await run(page, jobs[next++]);
  }));
  await browser.close();
  for (const [a, b] of copies) if (force || !fs.existsSync(b)) fs.copyFileSync(a, b);
  console.log('done:', jobs.length, 'rendered/kept,', copies.length, 'copied');
})();
