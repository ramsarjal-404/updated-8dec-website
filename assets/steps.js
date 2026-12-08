/* Scroll steps: on wide screens the screenshot beside the steps follows the step in view; below 1000px each step
   shows its own screenshot under it. Same behaviour as the solutions pages (assets/solutions.js), without their
   live consoles. Used by "What we audit" on the auditing pages (tools/audit_steps.py). */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const wide = matchMedia('(min-width: 1001px)');
  $$('.st').forEach(st => {
    const items = $$('.st-i', st), view = $('.st-view', st), count = $('.st-count b', st), list = $('.st-items', st);
    let cur = -1;
    const show = i => {
      if (i === cur) return; cur = i;
      items.forEach((it, k) => it.classList.toggle('on', k === i));
      view.innerHTML = $('.st-scene .cx', items[i]).innerHTML;
      view.classList.remove('in'); void view.offsetWidth; view.classList.add('in');
      count.textContent = String(i + 1).padStart(2, '0');
      list.style.setProperty('--fill', `${(i + 1) / items.length * 100}%`);
    };
    const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => {
      if (!wide.matches) return;
      const hit = es.filter(e => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
      if (hit) show(items.indexOf(hit.target));
    }, { rootMargin: '-42% 0px -48% 0px' }) : null;
    items.forEach((it, i) => it.addEventListener('click', e => { if (wide.matches && !e.target.closest('a')) show(i); }));
    document.documentElement.classList.add('st-js');
    if (io) items.forEach(it => io.observe(it));
    show(0);
  });
})();
