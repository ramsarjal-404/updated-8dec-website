/* Shared by inner pages: motion preference, newsletter. The menu is in nav.js. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const root = document.documentElement;

  // ---------- motion preference ----------
  const reduceMQ = matchMedia('(prefers-reduced-motion: reduce)');
  const motionOn = () => !reduceMQ.matches;
  window.lpMotion = { on: motionOn };
  const motionChanged = () => window.dispatchEvent(new Event('lp-motion-change'));

  // ---------- newsletter (prototype only) ----------
  // the field must hold an email address; the error names the field and says how to fix it
  (() => {
    const form = $('#nlForm'); if (!form) return;
    const inp = $('#nlEmail'), err = $('#nlErr'), note = $('#nlNote'), EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
    const msgFor = v => (!v ? 'Enter your business email to sign up.' : !EMAIL.test(v) ? 'Enter your business email in the format name@company.com.' : '');
    form.addEventListener('submit', e => {
      e.preventDefault();
      const msg = msgFor(inp.value.trim());
      if (err) { err.textContent = msg; err.hidden = !msg; }
      inp.setAttribute('aria-invalid', msg ? 'true' : 'false');
      note.hidden = !!msg;
      if (msg) inp.focus();
    });
    inp.addEventListener('input', () => { if (err && !err.hidden && !msgFor(inp.value.trim())) { err.hidden = true; inp.setAttribute('aria-invalid', 'false'); } });
  })();

  // ---------- resource library cards: a soft light follows the pointer (assets/site.css .lib-sp) ----------
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) document.addEventListener('pointermove', e => {
    const c = e.target.closest && e.target.closest('.lib-sp'); if (!c) return;
    const r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }, { passive: true });

  // ---------- shared light: inside a [data-sl] group (compare cards, "at a glance" table) one light crosses every
  // card, so nearby edges glow as the pointer passes. On touch screens the line icons draw once as each card shows. ----------
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    let lit = null;
    const clear = g => g.querySelectorAll(g.dataset.sl).forEach(c => { c.style.removeProperty('--mx'); c.style.removeProperty('--my'); });
    document.addEventListener('pointermove', e => {
      const g = e.target.closest && e.target.closest('[data-sl]');
      if (lit && lit !== g) { clear(lit); lit = null; }
      if (!g) return; lit = g;
      g.querySelectorAll(g.dataset.sl).forEach(c => { const r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px'); });
    }, { passive: true });
  } else if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('sl-in'); io.unobserve(e.target); } }), { threshold: .6 });
    document.querySelectorAll('[data-sl]').forEach(g => g.querySelectorAll(g.dataset.sl).forEach(c => io.observe(c)));
  }

  // ---------- Lepide vs pages: "At a glance" / "Feature comparison" tabs (tools/compare_tabs.py) ----------
  document.querySelectorAll('.cmp-seg').forEach(seg => {
    const tabs = [...seg.querySelectorAll('[role="tab"]')], pill = seg.querySelector('.cmp-pill');
    const panes = tabs.map(t => document.getElementById(t.getAttribute('aria-controls')));
    let cur = 0;
    const place = () => { const t = tabs[cur]; pill.style.width = t.offsetWidth + 'px'; pill.style.transform = `translateX(${t.offsetLeft}px)`; };
    const show = (i, focus, swap) => {
      cur = i;
      tabs.forEach((t, k) => { t.setAttribute('aria-selected', String(k === i)); t.tabIndex = k === i ? 0 : -1; });
      panes.forEach((p, k) => { p.hidden = k !== i; });
      place();
      if (swap) {
        const p = panes[i]; p.querySelectorAll('tbody tr').forEach((r, k) => r.style.setProperty('--i', k));
        p.classList.remove('rv-wait'); p.classList.add('is-in'); // it was hidden when the scroll reveal was armed
        p.classList.remove('cmp-swap'); void p.offsetWidth; p.classList.add('cmp-swap');
        dispatchEvent(new Event('resize')); // redraws the + marks round the table now shown (assets/lines.js)
      }
      if (focus) tabs[i].focus();
    };
    tabs.forEach((t, i) => t.addEventListener('click', () => { if (i !== cur) show(i, false, true); }));
    seg.addEventListener('keydown', e => {
      const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return;
      e.preventDefault(); show((cur + d + tabs.length) % tabs.length, true, true);
    });
    show(0); addEventListener('resize', place); document.fonts?.ready?.then(place);
  });

  // ---------- motion preference changes ----------
  const syncMotion = () => root.classList.toggle('motion-off', !motionOn());
  reduceMQ.addEventListener?.('change', () => { syncMotion(); motionChanged(); });
  syncMotion();
})();
