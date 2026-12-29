// Mechanism animation for slides of type "anim" (part: problem | solution), 1080x1920, deterministic in t.
// Canvas: blood vessel with glucose, cell with its door, insulin keys from the pancreas, inflammation, sugar gauge.
// DOM: titles, labels, ingredient rings, pack and word-synced captions. Beats come from s.cues (seconds, from specs.py).
(function () {
  const W = 1080, H = 1920;
  const C = { gold: '#ffd400', green: '#3ddc84', red: '#e0303a', ink: '#1d1d1f', navy: '#1f2a56' };
  const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const ease = x => { x = cl(x); return x * x * (3 - 2 * x); };
  const lerp = (a, b, k) => a + (b - a) * k;
  const up = (t, a, d = .5) => ease((t - a) / d);                       // 0 -> 1 from a over d
  const win = (t, a, b, fi = .35, fo = .35) => Math.min(up(t, a, fi), 1 - up(t, b - fo, fo));   // on between a and b
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const mix = (c1, c2, k) => { const a = c1.match(/\w\w/g).map(h => parseInt(h, 16)), b = c2.match(/\w\w/g).map(h => parseInt(h, 16));
    return 'rgb(' + a.map((v, i) => Math.round(lerp(v, b[i], cl(k)))).join(',') + ')'; };

  // geometry
  const VY0 = 830, VY1 = 990, VC = (VY0 + VY1) / 2;        // vessel
  const CX = 790, CY = 560, CR = 185, DY = CY + CR;         // cell and its door (bottom of the membrane)
  const PX = 230, PY = 1165;                                 // pancreas
  const GX = 120, GT = 420, GB = 760;                        // sugar gauge

  let S, Q, ctx, dom = {};

  function label(id, html, x, y, cls = '', anchor = 'c') {
    const d = document.createElement('div'); d.className = 'lbl ' + cls; d.innerHTML = html; d.style.opacity = 0;
    d.style.left = x + 'px'; d.style.top = y + 'px';
    d.dataset.ax = anchor; document.getElementById('mech').appendChild(d); dom[id] = d; return d;
  }
  function show(id, a, extra = '') {
    const d = dom[id]; if (!d) return;
    d.style.opacity = a;
    const ax = d.dataset.ax === 'c' ? 'translateX(-50%)' : d.dataset.ax === 'r' ? 'translateX(-100%)' : '';
    d.style.transform = `${ax} translateY(${(1 - a) * 24}px) ${extra}`;
  }

  // ---------- drawing ----------
  function hex(x, y, r, a = 1, col = C.gold) {
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha *= a; ctx.beginPath();
    for (let i = 0; i < 6; i++) { const q = Math.PI / 3 * i + Math.PI / 6; ctx[i ? 'lineTo' : 'moveTo'](x + r * Math.cos(q), y + r * Math.sin(q)); }
    ctx.closePath(); ctx.fillStyle = col; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(90,60,0,.55)'; ctx.stroke(); ctx.restore();
  }
  function key(x, y, s = 1, rot = 0, a = 1, col = C.green) {
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
    ctx.shadowColor = col; ctx.shadowBlur = 14; ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = 7; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(0, -22, 13, 0, Math.PI * 2); ctx.stroke();          // bow
    ctx.beginPath(); ctx.moveTo(0, -9); ctx.lineTo(0, 26); ctx.stroke();         // shaft
    ctx.beginPath(); ctx.moveTo(0, 14); ctx.lineTo(10, 14); ctx.moveTo(0, 24); ctx.lineTo(8, 24); ctx.stroke();   // teeth
    ctx.restore();
  }
  function vessel(t, glow) {
    const g = ctx.createLinearGradient(0, VY0, 0, VY1);
    g.addColorStop(0, '#5a0d18'); g.addColorStop(.5, '#8c1626'); g.addColorStop(1, '#5a0d18');
    ctx.fillStyle = g; ctx.fillRect(0, VY0, W, VY1 - VY0);
    ctx.fillStyle = 'rgba(255,140,150,.35)'; ctx.fillRect(0, VY0, W, 6); ctx.fillRect(0, VY1 - 6, W, 6);
    for (let i = 0; i < 26; i++) {                                         // red blood cells drifting right
      const x = ((hash(i) * 1300 + 55 * t) % 1300) - 110, y = VY0 + 22 + hash(i + 50) * (VY1 - VY0 - 44);
      ctx.save(); ctx.translate(x, y); ctx.rotate(hash(i + 9) * 3); ctx.fillStyle = 'rgba(190,40,58,.75)';
      ctx.beginPath(); ctx.ellipse(0, 0, 22, 13, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(120,15,30,.6)'; ctx.beginPath(); ctx.ellipse(0, 0, 9, 5, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore();
    }
    if (glow > 0) { ctx.fillStyle = `rgba(255,212,0,${.10 * glow})`; ctx.fillRect(0, VY0, W, VY1 - VY0); }
  }
  function glucoseFlow(t, dens) {                                         // glucose carried along the vessel
    const N = 64;
    for (let i = 0; i < N; i++) {
      const vis = cl(dens * N - i); if (vis <= 0) continue;
      const x = ((hash(i + 200) * 1300 + 80 * t) % 1300) - 110, y = VY0 + 26 + hash(i + 300) * (VY1 - VY0 - 52);
      hex(x, y + Math.sin(t * 2 + i) * 4, 15, vis);
    }
  }
  function cell(t, o, lock, sens, energy, shake, healthy) {
    const sx = shake * Math.sin(t * 60) * 5;
    ctx.save(); ctx.translate(sx, 0);
    const g = ctx.createRadialGradient(CX - 50, CY - 60, 20, CX, CY, CR);
    g.addColorStop(0, mix('3a4ea8', '3f9a74', healthy)); g.addColorStop(1, mix('1c2654', '1d4a3c', healthy));
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(CX, CY, CR, 0, Math.PI * 2); ctx.fill();
    ctx.lineWidth = 12; ctx.strokeStyle = mix('8fa0e8', '8fe0b8', healthy); ctx.stroke();
    ctx.fillStyle = mix('5568c0', '58b88e', healthy); ctx.beginPath(); ctx.arc(CX + 60, CY - 50, 58, 0, Math.PI * 2); ctx.fill();
    if (energy > 0) {                                                      // energy: glowing bolt
      ctx.save(); ctx.globalAlpha *= energy; ctx.shadowColor = C.gold; ctx.shadowBlur = 40 + 20 * Math.sin(t * 8);
      ctx.fillStyle = C.gold; ctx.beginPath();
      const b = [[0, -95], [-42, 8], [-6, 8], [-26, 95], [44, -18], [6, -18], [26, -95]];
      b.forEach(([x, y], i) => ctx[i ? 'lineTo' : 'moveTo'](CX - 50 + x * .9, CY + 10 + y * .9)); ctx.closePath(); ctx.fill(); ctx.restore();
    }
    // door: two leaves sliding apart on the membrane, receptor ring coloured by sensitivity
    const gap = 70 * o, dw = 62, dh = 44;
    ctx.save(); ctx.shadowColor = sens > .5 ? C.green : '#000'; ctx.shadowBlur = 24 * sens;
    ctx.fillStyle = '#0d1430'; ctx.fillRect(CX - 75, DY - dh / 2, 150, dh);
    ctx.fillStyle = mix('9aa3bf', 'b9f5d4', sens); ctx.strokeStyle = mix('5d6580', '1f9d5c', sens); ctx.lineWidth = 4;
    ctx.fillRect(CX - dw - gap / 2 - 2, DY - dh / 2, dw, dh); ctx.strokeRect(CX - dw - gap / 2 - 2, DY - dh / 2, dw, dh);
    ctx.fillRect(CX + gap / 2 + 2, DY - dh / 2, dw, dh); ctx.strokeRect(CX + gap / 2 + 2, DY - dh / 2, dw, dh);
    ctx.restore();
    if (lock > 0) {                                                        // padlock over the door
      ctx.save(); ctx.globalAlpha *= lock; ctx.translate(CX, DY + 6);
      ctx.strokeStyle = '#c8ccd8'; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(0, -26, 20, Math.PI, 0); ctx.stroke();
      ctx.fillStyle = '#c8ccd8'; ctx.fillRect(-30, -26, 60, 46); ctx.fillStyle = '#5d6580'; ctx.beginPath(); ctx.arc(0, -6, 7, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }
    ctx.restore();
  }
  function pancreas(t, stress, calm) {
    const k = 1 + (.07 * stress) * Math.abs(Math.sin(t * (4 + 6 * stress)));
    ctx.save(); ctx.translate(PX, PY); ctx.scale(k, k);
    ctx.shadowColor = stress > .3 ? C.red : 'rgba(0,0,0,0)'; ctx.shadowBlur = 40 * stress;
    const pink = [232, 163, 160], hot = [255, 59, 71], soft = [240, 184, 176];
    ctx.fillStyle = 'rgb(' + pink.map((v, i) => Math.round(lerp(lerp(v, hot[i], stress), soft[i], calm))).join(',') + ')';
    ctx.beginPath(); ctx.moveTo(-150, 10);
    ctx.bezierCurveTo(-160, -60, -40, -70, 10, -40); ctx.bezierCurveTo(60, -10, 130, -60, 160, -20);
    ctx.bezierCurveTo(185, 15, 140, 55, 90, 40); ctx.bezierCurveTo(30, 25, -10, 70, -80, 60); ctx.bezierCurveTo(-130, 55, -145, 40, -150, 10);
    ctx.fill(); ctx.shadowBlur = 0;
    ctx.fillStyle = 'rgba(120,30,40,.25)'; for (let i = 0; i < 14; i++) { ctx.beginPath(); ctx.arc(-120 + i * 19, 5 + 18 * Math.sin(i * 1.7), 7, 0, Math.PI * 2); ctx.fill(); }
    if (stress > .4) for (let i = 0; i < 3; i++) {                        // sweat drops
      const ph = ((t * 1.3 + i / 3) % 1); ctx.save(); ctx.globalAlpha *= (stress - .4) / .6 * (1 - ph);
      ctx.fillStyle = '#9fd8ff'; ctx.beginPath(); const dx = -60 + i * 70, dy = -70 - 10 + ph * 50;
      ctx.moveTo(dx, dy - 14); ctx.quadraticCurveTo(dx + 10, dy, dx, dy + 6); ctx.quadraticCurveTo(dx - 10, dy, dx, dy - 14); ctx.fill(); ctx.restore();
    }
    ctx.restore();
  }
  function keyPath(u) {                                                    // pancreas -> vessel -> along -> up to the door
    const P = [[PX + 40, PY - 60], [300, VY1 - 40], [CX - 30, VC + 10], [CX, DY + 36]];
    const segs = [.25, .6, .15]; let k = u;
    for (let i = 0; i < 3; i++) { if (k <= segs[i] || i === 2) { const f = cl(k / segs[i]); return [lerp(P[i][0], P[i + 1][0], f), lerp(P[i][1], P[i + 1][1], f) + Math.sin(u * 20) * 4 * (i === 1)]; } k -= segs[i]; }
  }
  function keys(t, normalOn, stressOn, openAt) {                           // emitted keys; at the door: go in if open, else bounce back
    const T = 3.0;
    const run = (period, off, active, s) => {
      for (let n = Math.floor((t - T - 1) / period); n <= Math.floor(t / period); n++) {
        const te = n * period + off; if (te < 0 || !active(te)) continue;
        const u = (t - te) / T; if (u < 0) continue;
        if (u <= 1) { const [x, y] = keyPath(u); key(x, y, s, 0, up(u, 0, .06)); continue; }
        const v = (t - te - T); if (v > .7) continue;
        if (openAt(te + T) > .5) key(CX, DY + 36 - 70 * ease(v / .5), s, 0, 1 - ease(v / .6));
        else key(CX + 6 * Math.sin(v * 40), DY + 36 + 40 * Math.sin(Math.min(1, v / .35) * Math.PI) * .6 + 30 * ease((v - .35) / .35), s, 0, 1 - ease((v - .3) / .4));
      }
    };
    run(1.5, 0, normalOn, 1);
    run(.42, .2, stressOn, .9);
  }
  function entering(t, rate) {                                             // glucose going from the vessel into the cell
    const P = .16;
    for (let n = Math.floor((t - 1.4) / P); n <= Math.floor(t / P); n++) {
      const te = n * P; if (te < 0 || hash(n + 900) > rate(te)) continue;
      const u = (t - te) / 1.3; if (u < 0 || u > 1) continue;
      const x0 = CX + (hash(n + 77) - .5) * 60, y = lerp(VC, CY + 40, ease(u)), x = lerp(x0, CX - 30 + (hash(n + 5) - .5) * 160, ease(u));
      hex(x, y, 14, 1 - up(u, .75, .25));
    }
  }
  function flames(t, a) {                                                  // inflammation around the door
    if (a <= 0) return;
    const pos = [[-150, -10], [-95, 30], [95, 30], [150, -10], [-40, 55], [40, 55]];
    pos.forEach(([dx, dy], i) => {
      const s = a * (0.85 + .25 * Math.sin(t * 9 + i * 2)), x = CX + dx, y = DY + dy;
      ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.shadowColor = '#ff5a1f'; ctx.shadowBlur = 25;
      const g = ctx.createLinearGradient(0, -50, 0, 18); g.addColorStop(0, '#ffd400'); g.addColorStop(.5, '#ff7a1a'); g.addColorStop(1, '#e0303a');
      ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, -52); ctx.bezierCurveTo(20, -26, 26, -6, 18, 8); ctx.bezierCurveTo(10, 22, -10, 22, -18, 8);
      ctx.bezierCurveTo(-24, -6, -6, -20, 0, -52); ctx.fill(); ctx.restore();
    });
  }
  function stream(t, from, to, col, a, n0) {                              // particles from an ingredient ring to a target
    if (a <= 0) return;
    for (let i = 0; i < 18; i++) {
      const ph = (t * .55 + hash(i + n0)) % 1, x = lerp(from[0], to[0], ease(ph)) + Math.sin(ph * 9 + i) * 26, y = lerp(from[1], to[1], ease(ph)) - Math.sin(ph * Math.PI) * 120;
      ctx.save(); ctx.globalAlpha *= a * Math.sin(ph * Math.PI); ctx.fillStyle = col; ctx.shadowColor = col; ctx.shadowBlur = 18;
      ctx.beginPath(); ctx.arc(x, y, 8, 0, Math.PI * 2); ctx.fill(); ctx.restore();
    }
  }
  function waves(t, a, ok) {                                               // insulin signal from the key to the door
    if (a <= 0) return;
    for (let i = 0; i < 3; i++) {
      const ph = (t * 1.2 + i / 3) % 1, r = 30 + ph * 70;
      ctx.save(); ctx.globalAlpha *= a * (1 - ph); ctx.strokeStyle = ok ? C.green : '#8a90a6'; ctx.lineWidth = 6;
      if (!ok) ctx.setLineDash([10, 14]);
      ctx.beginPath(); ctx.arc(CX, DY + 70, r, -Math.PI * .85, -Math.PI * .15); ctx.stroke(); ctx.restore();
    }
  }
  function gauge(t, a, lvl) {
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha *= a;
    ctx.fillStyle = 'rgba(255,255,255,.12)'; roundRect(GX - 38, GT, 76, GB - GT, 38); ctx.fill();
    const col = lvl > .7 ? C.red : lvl > .55 ? '#ff9a1a' : C.green;
    const h = (GB - GT - 16) * lvl; ctx.fillStyle = col; ctx.shadowColor = col; ctx.shadowBlur = 20;
    roundRect(GX - 28, GB - 8 - h, 56, h, 28); ctx.fill(); ctx.shadowBlur = 0;
    ctx.strokeStyle = 'rgba(255,255,255,.7)'; ctx.lineWidth = 5; roundRect(GX - 38, GT, 76, GB - GT, 38); ctx.stroke();
    ctx.restore();
  }
  function roundRect(x, y, w, h, r) { r = Math.min(r, h / 2, w / 2); ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function bowl(t, a, burst) {                                             // rice bowl; at burst the rice turns into glucose
    if (a <= 0) return;
    const bx = 250, by = 560;
    ctx.save(); ctx.globalAlpha *= a;
    ctx.fillStyle = '#ffffff'; for (let i = 0; i < 40; i++) { const k = 1 - burst; if (k <= 0) break;
      ctx.save(); ctx.globalAlpha *= k; ctx.translate(bx - 110 + hash(i) * 220, by - 18 - hash(i + 3) * 60 * (1 - Math.abs(hash(i) - .5) * 1.6)); ctx.rotate(hash(i + 8) * 3);
      ctx.beginPath(); ctx.ellipse(0, 0, 11, 6, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
    const g = ctx.createLinearGradient(0, by, 0, by + 120); g.addColorStop(0, '#e9eefc'); g.addColorStop(1, '#9fb0e0');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(bx - 140, by); ctx.lineTo(bx + 140, by); ctx.quadraticCurveTo(bx + 130, by + 120, bx, by + 125);
    ctx.quadraticCurveTo(bx - 130, by + 120, bx - 140, by); ctx.fill();
    ctx.fillStyle = C.red; ctx.fillRect(bx - 128, by + 26, 256, 10);
    ctx.restore();
    if (burst > 0) for (let i = 0; i < 16; i++) {                          // glucose falling into the vessel
      const ph = cl(burst * 1.6 - hash(i + 40) * .6), x = lerp(bx - 90 + hash(i) * 180, 150 + hash(i + 11) * 260, ease(ph)), y = lerp(by - 30, VC + (hash(i + 2) - .5) * 90, ph * ph) - Math.sin(ph * Math.PI) * 80;
      hex(x, y, 15, a * cl(ph * 6) * (1 - up(ph, .9, .1)));
    }
  }

  // ---------- captions ----------
  function chunks(ws) {
    const out = [], ph = []; let cur = [];
    ws.forEach((w, i) => { cur.push(i); if (/[,.?]$/.test(w[0])) { ph.push(cur); cur = []; } });
    if (cur.length) ph.push(cur);
    for (const p of ph) { const n = Math.ceil(p.length / 6), k = Math.ceil(p.length / n); for (let i = 0; i < p.length; i += k) out.push(p.slice(i, i + k)); }
    return out;
  }

  // ---------- build & tick ----------
  window.buildAnim = function (s) {
    S = s; Q = s.cues;
    const sc = document.createElement('div'); sc.className = 'sc dark'; sc.id = 'mech'; root.appendChild(sc);
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H; cv.style.position = 'absolute'; cv.style.left = cv.style.top = 0; sc.appendChild(cv);
    ctx = cv.getContext('2d');
    const vig = document.createElement('div'); vig.id = 'vig'; sc.appendChild(vig); dom.vig = vig;
    if (s.part === 'problem') {
      label('title', 'Apa sebenarnya yang berlaku dalam <b>badan?</b>', 540, 660, 'title');
      label('kick', '<span>APA YANG BERLAKU DALAM BADAN?</span>', 540, 250, 'kick');
      label('glu', 'GLUKOSA', 60, 1010, '', 'l');
      label('pan', 'PANKREAS', PX, 1250);
      label('ins', 'INSULIN', 450, 1060, 'green');
      label('sel', 'SEL BADAN', CX, 300);
      label('ten', 'TENAGA', CX - 50, 680, 'gold');
      label('res', 'RINTANGAN INSULIN', 590, 1060, 'red');
      label('kur', 'KURANG SENSITIF', CX, 300, 'red');
      label('tok', 'TOK! TOK!', 470, 700, 'big', 'r');
      label('tgl', 'GULA TERTINGGAL', 1020, 1010, 'red', 'r');
      label('gd', 'GULA DARAH', 30, GB + 24, '', 'l');
      label('krs', 'KERJA LEBIH KERAS', PX + 60, 1250, 'red');
      label('hi', 'BACAAN GULA <b>KEKAL TINGGI</b>', 540, 1100, 'red');
    } else {
      label('title', 'Bagaimana konsep <b>Metabolic Reset</b> berfungsi?', 540, 660, 'title');
      label('kick', '<span>KONSEP METABOLIC RESET™</span>', 540, 250, 'kick');
      label('pack', '<img src="assets/pack-crop.png" style="width:440px">', 540, 420, 'plain');
      label('fokus', 'Fokus: <b>sokongan fungsi metabolisme badan</b>', 540, 1120, 'wide');
      label('ringK', '<img class="ring" src="assets/ing-maxicuma.png"><b>Kurkumin</b><span>Maxicuma®</span>', 0, 0, 'ingL', 'l');
      label('ringP', '<img class="ring" src="assets/ing-bittermelon.png"><b>Ekstrak peria</b><span>Peria katak</span>', 0, 0, 'ingL', 'l');
      label('rad', 'KURANGKAN <b>RADANG</b>', CX, 300, 'gold');
      label('sig', 'ISYARAT INSULIN <b>SAMPAI</b>', 590, 1060, 'green');
      label('sns', 'SENSITIVITI INSULIN ↑', CX, 300, 'green');
      label('upt', 'GLUKOSA DIAMBIL OLEH SEL', 540, 1060, 'green');
      label('pin', 'PINTU SEL <b>MUDAH TERBUKA</b>', CX, 300, 'green');
      label('ten', 'TENAGA', CX - 50, 680, 'gold');
      label('gd', 'GULA DARAH', 30, GB + 24, '', 'l');
      label('pan', 'PANKREAS <b>TAK PERLU KERJA KERAS</b>', 560, 1250, 'green');
      label('fin', 'Bacaan gula lebih <b>stabil & terkawal</b>', 540, 560, 'title2');
      label('c1', '✓ Pemakanan', 540, 820, 'chip');
      label('c2', '✓ Gaya hidup sihat', 540, 930, 'chip');
      label('c3', '✓ Rawatan doktor', 540, 1040, 'chip');
    }
    const cap = document.createElement('div'); cap.className = 'a full cap'; cap.style.top = '1400px'; sc.appendChild(cap); dom.cap = cap;
    S._chunks = chunks(s.words);
  };

  function captions(t) {
    const ws = S.words, ch = S._chunks;
    let k = -1; ch.forEach((c, i) => { if (ws[c[0]][1] - .05 <= t) k = i; });
    const last = ch[ch.length - 1], endT = ws[last[last.length - 1]][2] + .6;
    if (k < 0 || t > endT) { dom.cap.style.opacity = 0; return; }
    const c = ch[k];
    dom.cap.innerHTML = c.map(i => { const w = ws[i][0].replace(/[,.]$/, ''); return ws[i][1] - .05 <= t && (i + 1 >= ws.length || ws[i + 1][1] - .05 > t) ? `<b>${w}</b>` : w; }).join(' ');
    dom.cap.style.opacity = 1;
  }

  window.animTick = function (t) {
    ctx.clearRect(0, 0, W, H);
    if (S.part === 'problem') tickProblem(t); else tickSolution(t);
    captions(t);
  };

  function tickProblem(t) {
    const q = Q;
    const stage = up(t, q.food - .3, .6);
    show('title', win(t, .15, q.food, .4, .4)); show('kick', up(t, q.food, .5));
    // hook: a few glucose floating behind the title
    for (let i = 0; i < 14; i++) hex(120 + hash(i) * 840, 420 + hash(i + 4) * 900 + Math.sin(t + i) * 20, 18, (1 - stage) * .35 * up(t, 0, .6));
    const stress = up(t, q.akibat, q.keras - q.akibat + .4);
    dom.vig.style.opacity = .55 * stress;
    ctx.save(); ctx.globalAlpha = stage;
    const dens = lerp(up(t, q.gluc + .6, 2.4) * .22, 1, up(t, q.akibat, q.inilah - q.akibat));
    vessel(t, 0); glucoseFlow(t, dens);
    bowl(t, win(t, q.food, q.panc + .3, .4, .6), up(t, q.gluc - .3, 2.2));
    const openD = tt => win(tt, q.cell - .2, q.energy + .9, .4, .5);
    const lockA = up(t, q.resist, .5);
    const ketuk = win(t, q.ketuk - .2, q.akibat + .2, .2, .3);
    cell(t, openD(t), lockA, 1 - lockA * .9, win(t, q.energy - .2, q.namun + .4, .4, .6), ketuk * (Math.sin(t * 18) > .6 ? 1 : 0), 0);
    entering(t, tt => win(tt, q.cell - .1, q.energy + .5, .2, .2) * .9);
    pancreas(t, stress, 0);
    keys(t, tt => tt > q.ins - .4 && !(tt > q.ketuk - 3 && tt < q.akibat - 2.6), tt => tt > q.keras - 3.2, tt => openD(tt));
    waves(t, win(t, q.isyarat - .2, q.bayang + .2), false);
    if (ketuk > 0) { const b = Math.abs(Math.sin((t - q.ketuk) * Math.PI * 2.6)); key(CX, DY + 50 + 26 * b, 2.0, 0, ketuk); }
    gauge(t, up(t, q.akibat, .6), lerp(.4, .92, up(t, q.akibat + .8, q.keras - q.akibat)));
    ctx.restore();
    show('glu', win(t, q.gluc + .4, q.panc + .6) * stage);
    show('pan', win(t, q.panc, q.cell + .6)); show('ins', win(t, q.ins, q.namun));
    show('sel', win(t, q.cell, q.namun)); show('ten', win(t, q.energy, q.namun + .3));
    show('res', win(t, q.resist, q.bayang)); show('kur', win(t, q.sens - .1, q.bayang));
    show('tok', ketuk, `scale(${1 + .12 * Math.abs(Math.sin((t - q.ketuk) * Math.PI * 2.6))})`);
    show('tgl', win(t, q.tinggal - .1, q.inilah)); show('gd', up(t, q.akibat + .2, .5));
    show('krs', win(t, q.keras - .3, S.dur + 1)); show('hi', win(t, q.kekal - .2, S.dur + 1));
  }

  function tickSolution(t) {
    const q = Q;
    show('title', win(t, .1, q.mr, .4, .4)); show('kick', up(t, q.mr, .5));
    show('pack', win(t, q.mr - .1, q.bahan + .2), `translateY(${Math.sin(t * 2) * 8}px)`); show('fokus', win(t, q.fungsi - .2, q.bahan + .2));
    // ingredient rings: big pair (bahan) -> small column on the left (kurkumin, peria) -> away
    const sm = up(t, q.kur - .2, .8), out = up(t, q.apabila - .2, .6), ina = up(t, q.bahan, .5);
    const rk = dom.ringK, rp = dom.ringP;
    [[rk, 120, 0], [rp, 600, 1]].forEach(([d, bigX, i]) => {
      const x = lerp(bigX, 40, sm), y = lerp(560, i ? 615 : 385, sm), s = lerp(1, .52, sm);
      d.style.left = x + 'px'; d.style.top = y + 'px'; d.style.transformOrigin = '0 0';
      const focus = sm < 1 ? 1 : (i ? lerp(.35, 1, up(t, q.peria - .2, .5)) : lerp(1, .5, up(t, q.peria - .2, .5)));
      d.style.opacity = ina * (1 - out) * focus; d.style.transform = `scale(${s * (.8 + .2 * ina)})`;
    });
    const stage = up(t, q.kur - .1, .7) * (1 - .82 * up(t, q.inilah + .2, .8));
    ctx.save(); ctx.globalAlpha = stage;
    const healthy = up(t, q.pintu, 3);
    const dens = lerp(1, .3, up(t, q.bolehkan, q.sama - q.bolehkan + 1));
    vessel(t, 0); glucoseFlow(t, dens);
    const fl = win(t, q.radang - .4, q.isyarat + 1.6, .5, 1.4);
    const sens = up(t, q.sens, 1.2);
    const lock = 1 - up(t, q.sens + .2, 1.0);
    const openD = tt => up(tt, q.pintu + .1, .7);
    cell(t, openD(t), lock * .9, Math.max(.1, sens), up(t, q.tenaga - .2, .6), 0, healthy);
    flames(t, fl);
    stream(t, [150, 470], [CX, DY - 10], C.gold, win(t, q.radang, q.peria + .3), 0);
    stream(t, [150, 720], [CX, DY - 10], C.green, win(t, q.sens - .3, q.apabila + .4), 50);
    waves(t, win(t, q.isyarat - .1, q.peria), true);
    entering(t, tt => up(tt, q.ambil, 1) * .35 + up(tt, q.bolehkan, 1) * .6);
    const stress = 1 - up(t, q.panc - .2, 1.6);
    pancreas(t, stress * .9, 1 - stress);
    keys(t, tt => tt > q.kur - 2, tt => tt < q.panc - 2.5, tt => openD(tt));
    gauge(t, up(t, q.tenaga - .5, .6), lerp(.9, .42, up(t, q.tenaga, q.panc - q.tenaga + 2)));
    ctx.restore();
    show('rad', win(t, q.radang, q.peria)); show('sig', win(t, q.isyarat, q.peria + .2));
    show('sns', win(t, q.sens - .1, q.pintu - .1)); show('upt', win(t, q.ambil, q.apabila + .5));
    show('pin', win(t, q.pintu, q.bolehkan + .2)); show('ten', win(t, q.tenaga - .3, q.inilah) * stage);
    show('gd', up(t, q.tenaga - .3, .5) * (1 - up(t, q.inilah + .2, .6)));
    show('pan', win(t, q.panc, q.inilah + .2));
    show('fin', up(t, q.stabil - .6, .5)); show('c1', up(t, q.makan - .1, .4)); show('c2', up(t, q.gaya - .1, .4)); show('c3', up(t, q.rawat - .1, .4));
  }
})();
