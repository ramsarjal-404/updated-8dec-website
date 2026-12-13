/* Compliance and industry page template.
   - Dot crest (#cpCrest): one fixed set of dots forms a word (data-word), cycles through several words (data-words)
     or through line symbols (data-icons: lists of 24-unit SVG paths). It morphs the way the home hero does: the dots
     are spread evenly over each shape, every dot travels on a slight curve with its own small delay and eased timing,
     then the shape breathes and turns a little. Words are measured and fitted, so they are never cropped.
     Dots on blue bands are white, with a few red ones.
   - Evidence board: the sticky report follows the step being read and streams rows. */
(function(){
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches || !!window.lpFlat;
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

  /* ---------- dot crest ---------- */
  var cv = document.getElementById('cpCrest');
  if (cv) {
    var ctx = cv.getContext('2d');
    var attr = function(n){ var v = cv.getAttribute(n); return v ? JSON.parse(v) : null; };
    var icons = attr('data-icons'), words = attr('data-words');
    var SHAPES = icons ? icons.map(function(i){ return {icon:i}; }) : (words || [cv.getAttribute('data-word') || 'GDPR']).map(function(w){ return {word:w}; });
    var MORPH = 1500, HOLD = 2600, FONT = '"Open Sans", sans-serif';
    var W = 0, H = 0, N = 0, P = [], T = [], cur = 0, t0 = 0, formed = false, mx = -1e4, my = -1e4, hover = false, live = true, R = 1.5;
    var ease = function(t){ return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };

    /* draw one shape into an offscreen canvas, centred and fitted to the box */
    var mask = function(sh){
      var o = document.createElement('canvas'); o.width = W; o.height = H;
      var c = o.getContext('2d', {willReadFrequently:true}); c.fillStyle = c.strokeStyle = '#000';
      if (sh.icon) {
        var s = Math.min(W * .78, H * .84);
        c.translate(W / 2 - s / 2, H / 2 - s / 2); c.scale(s / 24, s / 24);
        c.lineWidth = 2.6; c.lineCap = 'round'; c.lineJoin = 'round';
        sh.icon.forEach(function(d){ c.stroke(new Path2D(d)); });
      } else {
        c.font = '800 100px ' + FONT;
        var fs = Math.min(100 * W * .9 / c.measureText(sh.word).width, H * .46);   /* measured, so even CMMC or ISO 27001 fits */
        c.font = '800 ' + fs + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(sh.word, W / 2, H / 2 + fs * .04);
      }
      var d = c.getImageData(0, 0, W, H).data, area = 0;
      for (var i = 3; i < d.length; i += 4) if (d[i] > 110) area++;
      return {d:d, area:area};
    };
    /* spread exactly N dots evenly over a shape; spare dots double up on its points */
    var sample = function(m){
      var step = Math.max(1, Math.sqrt(m.area / N)), pts = [];
      for (var y = step / 2; y < H; y += step) for (var x = step / 2; x < W; x += step) if (m.d[((y | 0) * W + (x | 0)) * 4 + 3] > 110) pts.push([x, y]);
      for (var i = pts.length - 1; i > 0; i--) { var j = Math.random() * (i + 1) | 0, t = pts[i]; pts[i] = pts[j]; pts[j] = t; }
      var out = [];
      for (var k = 0; k < N; k++) { var p = pts[k % pts.length], x2 = k >= pts.length; out.push([p[0] + (x2 ? (Math.random() - .5) * step * .3 : 0), p[1] + (x2 ? (Math.random() - .5) * step * .3 : 0)]); }
      return out;
    };
    var morphTo = function(t, now){ P.forEach(function(p, i){ p.fx = p.bx; p.fy = p.by; p.tx = t[i][0]; p.ty = t[i][1]; }); t0 = now; };
    var build = function(){
      var dpr = Math.min(window.devicePixelRatio || 1, 2), first = !W;
      W = cv.clientWidth; H = cv.clientHeight; if (!W || !H) return;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var masks = SHAPES.map(mask);
      /* enough dots that the largest shape reads clearly at about one dot every 6px */
      var gap = W < 500 ? 5.2 : 6.2, big = Math.max.apply(null, masks.map(function(m){ return m.area; }));
      N = Math.max(500, Math.min(2600, Math.round(big / (gap * gap))));
      R = Math.max(1.15, Math.min(1.75, gap * .26));
      while (P.length < N) { var x = Math.random() * W, y = Math.random() * H;
        P.push({bx:x, by:y, fx:x, fy:y, tx:x, ty:y, x:x, y:y, ox:0, oy:0, vx:0, vy:0, red:Math.random() < .07, seed:Math.random() * 1000,
                delay:Math.random() * 420, bend:(Math.random() - .5) * 130, z:Math.random()}); }
      P.length = N;
      T = masks.map(sample);
      var now = performance.now();
      if (first && !reduce) { setTimeout(function(){ formed = true; morphTo(T[cur], performance.now()); }, 350); }
      else { formed = true; morphTo(T[cur], now); t0 = now - MORPH * 2; }
    };
    var paint = function(now){
      if (SHAPES.length > 1 && formed && !reduce && !hover && now - t0 > MORPH + HOLD + 420) { cur = (cur + 1) % SHAPES.length; morphTo(T[cur], now); }
      var cx = W / 2, cy = H / 2, sec = now / 1000;
      var yaw = reduce ? 0 : .1 * Math.sin(sec * .42), cosY = Math.cos(yaw), sinY = Math.sin(yaw), breath = reduce ? 1 : 1 + .014 * Math.sin(sec * 1.3);
      var white = new Path2D(), red = new Path2D();
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < N; i++) {
        var p = P[i];
        var k = reduce ? 1 : Math.min(1, Math.max(0, (now - t0 - p.delay) / MORPH)), e = ease(k);
        var ddx = p.tx - p.fx, ddy = p.ty - p.fy, len = Math.hypot(ddx, ddy) || 1, arc = Math.sin(Math.PI * e) * p.bend * Math.min(1, len / 240);
        var bx = p.fx + ddx * e - ddy / len * arc, by = p.fy + ddy * e + ddx / len * arc;
        p.bx = bx; p.by = by;   /* the path position without the idle motion, so the next morph starts where the dot is */
        if (!reduce) {
          if (formed) { var rx = (bx - cx) * breath, depth = (p.z - .5) * W * .03; bx = cx + rx * cosY + depth * sinY; by = cy + (by - cy) * breath; }
          var wob = formed ? .3 : 6; bx += Math.sin(now * .0009 + p.seed) * wob; by += Math.cos(now * .0011 + p.seed * 1.3) * wob;
          if (hover) { var dx = bx + p.ox - mx, dy = by + p.oy - my, d = Math.hypot(dx, dy); if (d < 80 && d > .01) { var f = Math.pow(1 - d / 80, 2) * 2.2; p.vx += dx / d * f; p.vy += dy / d * f; } }
          p.vx = (p.vx - p.ox * .055) * .86; p.vy = (p.vy - p.oy * .055) * .86; p.ox += p.vx; p.oy += p.vy;
        }
        p.x = bx + p.ox; p.y = by + p.oy;
        var path = p.red ? red : white; path.moveTo(p.x + R, p.y); path.arc(p.x, p.y, R, 0, 6.2832);
      }
      ctx.globalAlpha = .95; ctx.fillStyle = '#fff'; ctx.fill(white);
      ctx.globalAlpha = 1; ctx.fillStyle = '#F72B2B'; ctx.fill(red);
    };
    /* still version: the crest settles into its current shape and is drawn once; a lost canvas is simply hidden */
    var stillDrawn = false;
    addEventListener('lp-gl-off', function(){ reduce = true; stillDrawn = false; });
    cv.addEventListener('contextlost', function(){ cv.style.visibility = 'hidden'; flatNow('graphics context lost'); });
    var loop = function(now){
      if (live && W && !(reduce && window.lpFlat && stillDrawn)) { if (!reduce) checkPace(now); paint(now); stillDrawn = true; }
      requestAnimationFrame(loop);
    };
    cv.addEventListener('pointermove', function(e){ var b = cv.getBoundingClientRect(); mx = e.clientX - b.left; my = e.clientY - b.top; hover = true; });
    cv.addEventListener('pointerleave', function(){ hover = false; mx = my = -1e4; });
    new IntersectionObserver(function(es){ live = es[0].isIntersecting; }).observe(cv);
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(function(){ build(); requestAnimationFrame(loop); });
    new ResizeObserver(function(){ if (W && W !== cv.clientWidth) { build(); stillDrawn = false; } }).observe(cv);
  }

  /* ---------- evidence board ---------- */
  var rep = document.getElementById('cpRep');
  /* real screenshots: show the one for the step in view */
  if (rep && rep.classList.contains('cp-shots')) {
    var shots = [].slice.call(rep.querySelectorAll('.cp-shot')), ssteps = [].slice.call(document.querySelectorAll('.cp-step'));
    var pick = function(i){ shots.forEach(function(f, j){ f.classList.toggle('on', j === i); }); ssteps.forEach(function(s, j){ s.classList.toggle('on', j === i); }); };
    pick(0);
    var sio = new IntersectionObserver(function(es){
      es.forEach(function(e){ if (e.isIntersecting) pick(ssteps.indexOf(e.target)); });
    }, {rootMargin:'-42% 0px -42% 0px'});
    ssteps.forEach(function(s){ sio.observe(s); });
    rep = null;
  }
  if (rep) {
    var VIEWS = JSON.parse(document.getElementById('cpViews').textContent);
    var tb = rep.querySelector('tbody'), title = rep.querySelector('.ttl'), tag = rep.querySelector('.tag'), foot = rep.querySelector('.ft span');
    var steps = [].slice.call(document.querySelectorAll('.cp-step')), cur = -1, li = 0, timer;
    var row = function(r, fresh){
      var tr = document.createElement('tr'); if (fresh) tr.className = 'new';
      tr.innerHTML = '<td><b></b></td><td></td><td></td><td></td>';
      tr.children[0].firstChild.textContent = r[0];
      tr.children[1].textContent = r[1]; if (r[3]) tr.children[1].className = r[3];
      tr.children[2].textContent = r[2];
      tr.children[3].textContent = 'just now';
      return tr;
    };
    var age = function(){ [].forEach.call(tb.children, function(t, i){ if (i) t.lastChild.textContent = (i * 2) + ' min ago'; }); };
    var add = function(){
      var v = VIEWS[cur]; tb.insertBefore(row(v.rows[li++ % v.rows.length], true), tb.firstChild);
      if (tb.children.length > 5) tb.removeChild(tb.lastChild); age();
    };
    var show = function(i){
      if (i === cur) return; cur = i; li = 0;
      steps.forEach(function(s, j){ s.classList.toggle('on', j === i); });
      var v = VIEWS[i]; title.textContent = v.title; tag.textContent = v.tag; foot.textContent = v.foot;
      tb.innerHTML = '';
      for (var k = 0; k < Math.min(5, v.rows.length); k++) tb.appendChild(row(v.rows[(v.rows.length - 1 - k) % v.rows.length], false));
      li = 0; age();
      clearInterval(timer); if (!reduce) timer = setInterval(add, 2600);
    };
    show(0);
    var io = new IntersectionObserver(function(es){
      es.forEach(function(e){ if (e.isIntersecting) show(steps.indexOf(e.target)); });
    }, {rootMargin:'-42% 0px -42% 0px'});
    steps.forEach(function(s){ io.observe(s); });
  }
})();
