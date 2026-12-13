/* Final CTA background: Glyph Sonar (React Bits Pro), recreated in plain JS from its public docs and preview.
   Drifting "shoals" of glyphs rest faintly on the page; sonar pings sweep out from the Lepide mark and light them up,
   and a shoal keeps glowing for a moment after the wavefront passes. Ink mode (coloured glyphs) for the light page.
   Clicking the section sends a ping from that point. Honours prefers-reduced-motion. */
(() => {
  const host = document.getElementById('ctaSonar');
  const canvas = host && host.querySelector('canvas');
  if (!host || !canvas) return;
  const ctx = canvas.getContext('2d');
  const section = host.parentElement, markZone = document.getElementById('markZone');

  // ---- still-version watchdog (same in fx-mark, fx-glyph-sonar, fx-letter-glitch): graphics that crash or run too
  // slowly hand the whole page over to its still form; the first script to notice tells the others ----
  const flatNow = why => { if (window.lpFlat) return; window.lpFlat = why; console.info('[fx] switched to the still version:', why); dispatchEvent(new CustomEvent('lp-gl-off', { detail: why })); };
  const pace = { from: 0, gaps: [], bad: 0, prev: 0 };
  if (document.readyState === 'complete') pace.from = performance.now() + 1500; else addEventListener('load', () => { pace.from = performance.now() + 1500; });
  const checkPace = now => {
    if (window.lpFlat || !pace.from || now < pace.from || document.hidden) { pace.prev = 0; return; }
    const g = pace.prev ? now - pace.prev : 0; pace.prev = now;
    if (!g || g > 250) return;   // a pause, not a slow frame
    pace.gaps.push(g); if (pace.gaps.length < 60) return;
    const med = pace.gaps.sort((a, b) => a - b)[30]; pace.gaps = [];
    pace.bad = med > 42 ? pace.bad + 1 : 0;
    if (pace.bad >= 2) flatNow('too slow (' + Math.round(1000 / med) + ' frames a second)');
  };
  const S = {
    charset: ' ·+×○◎◉',            // brightness ramp, drawn as vector shapes
    rest: [112, 150, 209], echo: [28, 69, 153], crest: [46, 152, 212],   // Lepide blues: resting shoal → echo → crest
    glyphSize: 11, spacing: 1, weight: 1.1, density: .62, scale: 1, drift: 1, driftAngle: 20, ambient: .42,
    interval: 3.4, pingSpeed: 1, range: 1, ringWidth: 1, persistence: .6, reveal: .5, intensity: 1.15
  };

  // ---- gradient noise (2D Perlin) for the shoals ----
  const perm = new Uint8Array(512);
  { const p = Array.from({ length: 256 }, (_, i) => i); let s = 7;
    for (let i = 255; i > 0; i--) { s = (s * 16807) % 2147483647; const j = s % (i + 1); [p[i], p[j]] = [p[j], p[i]]; }
    for (let i = 0; i < 512; i++) perm[i] = p[i & 255]; }
  const fade = t => t * t * t * (t * (t * 6 - 15) + 10);
  const grad = (h, x, y) => ((h & 1) ? -x : x) + ((h & 2) ? -y : y);
  function noise(x, y) {
    const X = Math.floor(x) & 255, Y = Math.floor(y) & 255; x -= Math.floor(x); y -= Math.floor(y);
    const u = fade(x), v = fade(y), a = perm[X] + Y, b = perm[X + 1] + Y;
    const l1 = grad(perm[a], x, y) + u * (grad(perm[b], x - 1, y) - grad(perm[a], x, y));
    const l2 = grad(perm[a + 1], x, y - 1) + u * (grad(perm[b + 1], x - 1, y - 1) - grad(perm[a + 1], x, y - 1));
    return l1 + v * (l2 - l1);   // about −0.7…0.7
  }

  let W = 0, H = 0, dpr = 1, cell = 18, cols = 0, rows = 0, glow = new Float32Array(0);
  let origin = [0, 0], pings = [], lastAuto = -1e9, t = 0, last = 0, raf = 0, visible = false;
  const motionOff = () => (window.lpMotion ? !window.lpMotion.on() : matchMedia('(prefers-reduced-motion: reduce)').matches);
  let still = motionOff() || !!window.lpFlat;

  function resize() {
    const r = host.getBoundingClientRect();
    dpr = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    cell = S.glyphSize * S.spacing * 1.65;
    cols = Math.ceil(W / cell) + 1; rows = Math.ceil(H / cell) + 1; glow = new Float32Array(cols * rows);
    const m = markZone.getBoundingClientRect();
    origin = [m.left + m.width / 2 - r.left, m.top + m.height / 2 - r.top];
    draw(0);
  }

  // one glyph, as a crisp vector shape: 1 · 2 + 3 × 4 ○ 5 ◎ 6 ◉
  function glyph(k, x, y, s) {
    const r = s * .42, lw = Math.max(1, s * .11 * S.weight);
    ctx.lineWidth = lw; ctx.beginPath();
    switch (k) {
      case 1: ctx.arc(x, y, Math.max(1, s * .12), 0, 6.283); ctx.fill(); return;
      case 2: ctx.moveTo(x - r * .8, y); ctx.lineTo(x + r * .8, y); ctx.moveTo(x, y - r * .8); ctx.lineTo(x, y + r * .8); break;
      case 3: { const d = r * .62; ctx.moveTo(x - d, y - d); ctx.lineTo(x + d, y + d); ctx.moveTo(x + d, y - d); ctx.lineTo(x - d, y + d); break; }
      case 4: ctx.arc(x, y, r * .78, 0, 6.283); break;
      case 5: ctx.arc(x, y, r * .82, 0, 6.283); ctx.moveTo(x + r * .38, y); ctx.arc(x, y, r * .38, 0, 6.283); break;
      case 6: ctx.arc(x, y, r * .82, 0, 6.283); ctx.stroke(); ctx.beginPath(); ctx.arc(x, y, r * .42, 0, 6.283); ctx.fill(); return;
    }
    ctx.stroke();
  }
  const mix = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

  function draw(dt) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
    ctx.lineCap = 'round';
    const ang = S.driftAngle * Math.PI / 180, sc = .0058 / S.scale, dr = t * .05 * S.drift;
    const ox = Math.cos(ang) * dr, oy = -Math.sin(ang) * dr;
    const th = .32 - S.density * .38;                  // noise level where a shoal begins
    const decay = Math.exp(-dt / Math.max(.05, S.persistence));
    const maxR = Math.hypot(W, H) * .62 * S.range, speed = 260 * S.pingSpeed, ringW = 34 * S.ringWidth;
    const n = S.charset.length - 1;
    // the copy sits in the middle: keep that area quiet, strongest toward the sides
    const cx = W / 2, cy = H * .55, ex = W * .36, ey = H * .42;
    for (let j = 0; j < rows; j++) {
      const y = j * cell + cell / 2;
      for (let i = 0; i < cols; i++) {
        const x = i * cell + cell / 2, idx = j * cols + i;
        const nx = x * sc + ox, ny = y * sc + oy;
        const f = noise(nx, ny) * .7 + noise(nx * 2.1 + 5.2, ny * 2.1 + 1.3) * .3;
        const shoal = Math.min(1, Math.max(0, (f - th) / .22));
        // ping wavefronts
        let band = 0;
        for (const p of pings) {
          const r = (t - p.t0) * speed; if (r > maxR + ringW) continue;
          const d = Math.hypot(x - p.x, y - p.y) - r;
          band = Math.max(band, Math.exp(-(d * d) / (ringW * ringW)) * (1 - r / (maxR + ringW)));
        }
        glow[idx] = Math.max(glow[idx] * decay, band * shoal);
        const faint = band * S.reveal * Math.max(0, f + .45) * .85;   // the wavefront uncovers faint structure around the shoals
        let v = (S.ambient * shoal * .7 + glow[idx] + faint) * S.intensity;
        const q = ((x - cx) / ex) ** 2 + ((y - cy) / ey) ** 2;
        v *= Math.min(1, Math.max(.12, (q - .35) / .9));                 // quiet centre
        v *= Math.min(1, y / (H * .18), (H - y) / (H * .12));             // soft top and bottom edges
        if (v < .04) continue;
        const k = Math.min(n, Math.max(1, Math.round(v * n)));
        const e = Math.min(1, glow[idx] * 1.6);
        const c = mix(mix(S.rest, S.echo, e), S.crest, Math.max(0, band * shoal - .55) * 2);
        const a = Math.min(.95, .3 + v * .8);
        ctx.fillStyle = ctx.strokeStyle = `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
        glyph(k, x, y, S.glyphSize);
      }
    }
  }

  function frame(now) {
    raf = 0;
    if (!visible || still) return;
    checkPace(now);
    const dt = last ? Math.min(.1, (now - last) / 1000) : 1 / 60; last = now; t += dt;
    if (t - lastAuto >= S.interval) { lastAuto = t; pings.push({ x: origin[0], y: origin[1], t0: t }); }
    pings = pings.filter(p => (t - p.t0) * 260 * S.pingSpeed < Math.hypot(W, H) * .62 * S.range + 60);
    draw(dt);
    raf = requestAnimationFrame(frame);
  }
  const wake = () => { if (!raf && visible && !still) { last = 0; raf = requestAnimationFrame(frame); } };

  // reduced motion / paused: one still frame with a ring frozen mid-sweep
  function stillFrame() { pings = [{ x: origin[0], y: origin[1], t0: t - .9 }]; glow.fill(0); draw(.016); }

  section.addEventListener('pointerdown', e => {
    if (still || e.target.closest('a, button')) return;
    const r = host.getBoundingClientRect();
    pings.push({ x: e.clientX - r.left, y: e.clientY - r.top, t0: t }); wake();
  });
  new ResizeObserver(() => { resize(); if (still) stillFrame(); }).observe(host);
  new IntersectionObserver(es => { visible = es.some(e => e.isIntersecting); if (visible) { lastAuto = t - S.interval + .4; wake(); } }).observe(host);
  window.addEventListener('lp-motion-change', () => { still = motionOff() || !!window.lpFlat; if (still) stillFrame(); else wake(); });
  // still version: one frozen frame, as for reduced motion; a lost canvas just stays blank (it is only a backdrop)
  window.addEventListener('lp-gl-off', () => { still = true; stillFrame(); });
  canvas.addEventListener('contextlost', () => { still = true; host.style.visibility = 'hidden'; });
  resize(); if (still) stillFrame();
})();
