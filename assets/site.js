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

  // ---------- motion preference changes ----------
  const syncMotion = () => root.classList.toggle('motion-off', !motionOn());
  reduceMQ.addEventListener?.('change', () => { syncMotion(); motionChanged(); });
  syncMotion();
})();
