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
