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

/* platform flows: the diagram steps through its paths while in view. On the DSP column, pointing at or focusing a
   module shows its path and holds it; the AD Self Service tasks light in turn. Still under reduced motion. */
(function () {
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var each = function (root, sel, fn) { [].forEach.call(root.querySelectorAll(sel), fn); };
  var setOn = function (root, sel, k) { each(root, sel, function (el) { el.classList.toggle('on', +el.getAttribute('data-k') === k); }); };
  var run = function (el, steps, show, ms) {
    var i = 0, held = false, seen = false, t;
    var tick = function () { if (seen && !held) { i = (i + 1) % steps; show(i); } };
    show(0);
    if (still) return { hold: function (k) { show(k); } };
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; }, { threshold: .3 }).observe(el);
    else seen = true;
    t = setInterval(tick, ms);
    el.addEventListener('mouseenter', function () { held = true; });
    el.addEventListener('mouseleave', function () { held = false; });
    return { hold: function (k) { i = k; show(k); } };
  };
  var dsp = document.querySelector('[data-flow="dsp"]');
  if (dsp) {
    var srcN = dsp.querySelectorAll('.f-src').length;
    var showD = function (k) { setOn(dsp, '.f-out,.f-pill,.ov2-list li', k); setOn(dsp, '.f-in,.f-src', k % srcN); };
    var d = run(dsp, 5, showD, 2200);
    each(dsp, '.ov2-list li', function (li) {
      var k = +li.getAttribute('data-k');
      li.addEventListener('mouseenter', function () { d.hold(k); });
      li.addEventListener('focus', function () { d.hold(k); });
      li.addEventListener('click', function () { d.hold(k); });
    });
  }
  var sh = document.querySelector('[data-flow="shield"]');
  if (sh) {
    var OUT = [0, 1, 2, 1];   /* illustrative: each tool's prompt meets a different policy outcome */
    run(sh, 4, function (k) { setOn(sh, '.f-in,.f-src', k); setOn(sh, '.f-out,.f-pill', OUT[k]); }, 2200);
  }
  var ad = document.querySelector('.ov2-steps');
  if (ad) {
    [].forEach.call(ad.children, function (li, k) { li.setAttribute('data-k', k); });
    run(ad.parentNode, 3, function (k) { setOn(ad, 'li', k); }, 1600);
  }
})();
