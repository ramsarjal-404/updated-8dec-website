/* Platform Overview page: the capability tabs (O3). Arrow keys move between tabs. */
(function () {
  var list = document.querySelector('.ov3-tabs');
  if (!list) return;
  var tabs = [].slice.call(list.querySelectorAll('[role="tab"]'));
  var show = function (i, focus) {
    tabs.forEach(function (t, k) {
      var on = k === i, pane = document.getElementById(t.getAttribute('aria-controls'));
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      pane.hidden = !on;
      if (on) { pane.classList.remove('in'); void pane.offsetWidth; pane.classList.add('in'); }
    });
    if (focus) tabs[i].focus();
    tabs[i].scrollIntoView({ block: 'nearest', inline: 'nearest' });
  };
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { show(i, false); });
    t.addEventListener('keydown', function (ev) {
      var n = ev.key === 'ArrowRight' ? i + 1 : ev.key === 'ArrowLeft' ? i - 1 : ev.key === 'Home' ? 0 : ev.key === 'End' ? tabs.length - 1 : null;
      if (n === null) return;
      ev.preventDefault(); show((n + tabs.length) % tabs.length, true);
    });
  });
})();

/* the two questions: each illustration plays once it scrolls into view */
(function () {
  var qs = [].slice.call(document.querySelectorAll('.ov1-q'));
  if (!qs.length) return;
  if (!('IntersectionObserver' in window)) { qs.forEach(function (q) { q.classList.add('is-in'); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
  }, { threshold: .35 });
  qs.forEach(function (q) { io.observe(q); });
})();

/* the Lepide AI orb, from the design system (lepide-art.js), as on the Lepide AI page. Its themed mount reads --brand,
   --ai-glow and --brand-700 from <html>, so those take the orb's light-background colours just while it mounts.
   Mounted once the tile nears the screen; if the library or WebGL is missing, the tile keeps its icon. */
(function () {
  var el = document.querySelector('.bn-orb');
  if (!el) return;
  var PAL = ['#1c4599', '#2f6bf0', '#122f6c'];
  /* still-version watchdog (as in fx-mark / fx-glyph-sonar / fx-letter-glitch): graphics that crash or run too slowly
     hand the whole page over to its still form; the first script to notice tells the others */
  var flatNow = function (why) { if (window.lpFlat) return; window.lpFlat = why; console.info('[fx] switched to the still version:', why); dispatchEvent(new CustomEvent('lp-gl-off', { detail: why })); };
  var pace = { from: 0, gaps: [], bad: 0, prev: 0 };
  if (document.readyState === 'complete') pace.from = performance.now() + 1500; else addEventListener('load', function () { pace.from = performance.now() + 1500; });
  var checkPace = function (now) {
    if (window.lpFlat || !pace.from || now < pace.from || document.hidden) { pace.prev = 0; return; }
    var g = pace.prev ? now - pace.prev : 0; pace.prev = now;
    if (!g || g > 250) return;
    pace.gaps.push(g); if (pace.gaps.length < 60) return;
    var med = pace.gaps.sort(function (a, b) { return a - b; })[30]; pace.gaps = [];
    pace.bad = med > 42 ? pace.bad + 1 : 0;
    if (pace.bad >= 2) flatNow('too slow (' + Math.round(1000 / med) + ' frames a second)');
  };
  var sampleUntil = 0, sample = function (now) { if (window.lpFlat || now > sampleUntil) return; checkPace(now); requestAnimationFrame(sample); };
  var startSampling = function () { sampleUntil = performance.now() + 31500; requestAnimationFrame(sample); };
  if (document.readyState === 'complete') startSampling(); else addEventListener('load', startSampling);
  var guardOrb = function (orb, onLost) {
    if (!orb || !orb.canvas) return;
    orb.canvas.addEventListener('webglcontextlost', function () { try { orb.destroy(); } catch (e) {} if (onLost) onLost(); flatNow('graphics context lost'); });
    addEventListener('lp-gl-off', function () { if (orb.pause) orb.pause(); });
    if (window.lpFlat && orb.pause) orb.pause();
  };
  var mount = function () {
    if (!window.Lepide || !Lepide.mountOrb || window.lpFlat === 'graphics context lost') return;
    var st = document.documentElement.style, names = ['--brand', '--ai-glow', '--brand-700'];
    var prev = names.map(function (n) { return st.getPropertyValue(n); });
    names.forEach(function (n, i) { st.setProperty(n, PAL[i]); });
    try { var orb = Lepide.mountOrb(el); if (orb) { el.classList.add('is-live'); guardOrb(orb, function () { el.classList.remove('is-live'); }); } }
    finally { names.forEach(function (n, i) { if (prev[i]) st.setProperty(n, prev[i]); else st.removeProperty(n); }); }
  };
  if (!('IntersectionObserver' in window)) { mount(); return; }
  var io = new IntersectionObserver(function (es) {
    if (!es[0].isIntersecting) return;
    io.disconnect(); mount();
  }, { rootMargin: '200px 0px' });
  io.observe(el);
})();

/* hero field: AI and data security icons drifting at three depths behind the copy. Decorative (aria-hidden).
   Each icon floats on two slow loops; the mouse shifts each depth by a different amount. Paused off screen,
   and still for anyone who prefers reduced motion. */
(function () {
  var field = document.querySelector('.ov1-head .hd');
  if (!field) return;
  var head = field.parentElement, calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  var seed = 7, rnd = function (a, b) { seed = (seed * 16807) % 2147483647; return a + (seed - 1) / 2147483646 * (b - a); };
  var layer = function (cls) { var d = document.createElement('div'); d.className = cls; field.appendChild(d); return d; };
  var L = { f: layer('hd-l hd-f'), m: layer('hd-l hd-m') };
  layer('hd-wash');
  L.n = layer('hd-l hd-n');
  // [icon, x %, y %, depth (f far, m in focus, n near), size px, hidden below 1100px (lg) or on phones (md)]
  [
    ['ai', 2, 84, 'n', 130], ['lock', 98, 26, 'n', 118], ['shield-check', 96, 98, 'n', 150], ['cloud', 64, 106, 'n', 120, 'md'], ['database', 34, 108, 'n', 96, 'lg'],
    ['shield', 9, 22, 'm', 60], ['key', 15, 50, 'm', 52, 'lg'], ['bot', 5, 74, 'm', 56], ['folder', 13, 84, 'm', 50, 'lg'],
    ['sparkles', 91, 20, 'm', 60], ['file', 85, 50, 'm', 54, 'lg'], ['users', 95, 76, 'm', 52], ['database', 87, 84, 'm', 56, 'lg'],
    ['lock', 24, 4, 'm', 40, 'lg'], ['detect', 76, 5, 'm', 42, 'lg'],
    ['globe', 17, 9, 'f', 30, 'md'], ['cpu', 83, 9, 'f', 30, 'md'], ['message', 24, 97, 'f', 30], ['server', 76, 97, 'f', 30], ['clipboard', 2, 42, 'f', 28],
    ['alert', 98, 46, 'f', 28], ['user', 10, 97, 'f', 30, 'md'], ['trust', 92, 4, 'f', 30], ['search', 40, 2, 'f', 26, 'md'], ['identify', 60, 2, 'f', 28, 'md'], ['protect', 50, 100, 'f', 28]
  ].forEach(function (it) {
    var p = document.createElement('div'), y = document.createElement('div'), t = document.createElement('div');
    var amp = it[3] === 'n' ? 26 : it[3] === 'm' ? 15 : 9;
    p.className = 'hd-p' + (it[5] ? ' ' + it[5] : ''); p.style.left = it[1] + '%'; p.style.top = it[2] + '%';
    y.className = 'hd-y';
    y.style.cssText = '--ay:' + amp + 'px;animation-duration:' + rnd(7, 12).toFixed(1) + 's;animation-delay:-' + rnd(0, 12).toFixed(1) + 's';
    t.className = 'hd-t';
    t.style.cssText = '--s:' + it[4] + 'px;--ax:' + (amp * .8) + 'px;--r:' + rnd(-7, 7).toFixed(1) + 'deg;animation-duration:' + rnd(9, 15).toFixed(1) + 's;animation-delay:-' + rnd(0, 15).toFixed(1) + 's';
    t.innerHTML = '<svg><use href="#i-' + it[0] + '"/></svg>';
    y.appendChild(t); p.appendChild(y); L[it[3]].appendChild(p);
  });
  requestAnimationFrame(function () { field.classList.add('is-on'); });

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { field.classList.toggle('is-still', !!window.lpFlat || !es[0].isIntersecting); }).observe(head);
  }
  // still version (graphics too slow or lost): the icons stop where they are and the mouse no longer moves them
  var freeze = function () { field.classList.add('is-still'); };
  addEventListener('lp-gl-off', freeze); if (window.lpFlat) freeze();

  var tx = 0, ty = 0, cx = 0, cy = 0, raf = 0;
  var move = function (el, kx, ky) { el.style.transform = 'translate3d(' + (-cx * kx).toFixed(2) + 'px,' + (-cy * ky).toFixed(2) + 'px,0)'; };
  var step = function () {
    cx += (tx - cx) * .08; cy += (ty - cy) * .08;
    move(L.f, 12, 8); move(L.m, 28, 18); move(L.n, 64, 40);
    raf = Math.abs(tx - cx) + Math.abs(ty - cy) > .002 ? requestAnimationFrame(step) : 0;
  };
  var aim = function (x, y) { tx = x; ty = y; if (!raf && !calm.matches && !window.lpFlat) raf = requestAnimationFrame(step); };
  head.addEventListener('pointermove', function (e) {
    if (e.pointerType !== 'mouse') return;
    var r = head.getBoundingClientRect();
    aim((e.clientX - r.left) / r.width - .5, (e.clientY - r.top) / r.height - .5);
  });
  head.addEventListener('pointerleave', function () { aim(0, 0); });
})();

