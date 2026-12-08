/* Detail pages (assets/detail.css): a copy button on code blocks, and screenshots that open larger when clicked.
   The table of contents, reveals and forms come from company.js; product pages use suite.js and coverage.js. */
(() => {
  'use strict';
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

  // ---------- copy code ----------
  $$('.dx-code').forEach(box => {
    const pre = box.querySelector('pre'), btn = box.querySelector('.dx-copy');
    if (!pre || !btn) return;
    btn.addEventListener('click', async () => {
      const text = pre.innerText;
      let ok = false;
      try { await navigator.clipboard.writeText(text); ok = true; } catch (e) {
        const r = document.createRange(); r.selectNodeContents(pre);
        const s = getSelection(); s.removeAllRanges(); s.addRange(r);
        try { ok = document.execCommand('copy'); } catch (e2) {}
        s.removeAllRanges();
      }
      btn.textContent = ok ? 'Copied' : 'Press Ctrl+C';
      setTimeout(() => { btn.textContent = 'Copy'; }, 1800);
    });
  });

  // ---------- open screenshots larger ----------
  const shots = $$('.co-prose img, .dx-row .dx-shot img').filter(img => !img.closest('a, .dx-author, .dx-cta'));
  if (shots.length && 'HTMLDialogElement' in window) {
    const dlg = document.createElement('dialog');
    dlg.className = 'dx-zoom';
    dlg.innerHTML = '<button type="button" aria-label="Close">×</button><img alt="">';
    document.body.appendChild(dlg);
    const big = dlg.querySelector('img');
    dlg.querySelector('button').addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
    shots.forEach(img => {
      img.tabIndex = 0;
      img.setAttribute('role', 'button');
      img.setAttribute('aria-label', (img.alt ? img.alt + '. ' : '') + 'Open larger');
      const open = () => { big.src = img.currentSrc || img.src; big.alt = img.alt || ''; dlg.showModal(); };
      img.addEventListener('click', open);
      img.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
    });
  }
})();

/* Code scrolls sideways instead of wrapping mid-word; wide tables show a shadow on the side that has more to see.
   Both can be scrolled with the keyboard once focused. */
(() => {
  'use strict';
  const wide = el => el.scrollWidth > el.clientWidth + 2;
  document.querySelectorAll('.dx-code pre').forEach(pre => {
    const set = () => { if (wide(pre)) { pre.tabIndex = 0; pre.setAttribute('aria-label', 'Code, scrolls sideways'); } };
    set(); addEventListener('resize', set);
  });
  document.querySelectorAll('.dx-tw, .ig-tw, .dx-cmp').forEach(tw => {
    if (tw.parentElement.classList.contains('tw-shell')) return;
    const shell = document.createElement('div'); shell.className = 'tw-shell';
    tw.parentNode.insertBefore(shell, tw); shell.append(tw);
    const edge = () => {
      const w = wide(tw);
      shell.classList.toggle('more-l', w && tw.scrollLeft > 4);
      shell.classList.toggle('more-r', w && tw.scrollLeft + tw.clientWidth < tw.scrollWidth - 4);
      if (w) { tw.tabIndex = 0; tw.setAttribute('role', 'region'); tw.setAttribute('aria-label', 'Table, scrolls sideways'); }
    };
    tw.addEventListener('scroll', edge, { passive: true }); addEventListener('resize', edge); edge();
  });
})();

/* self-assessment: each Yes = 1 point (tools/restore_assessments.py) */
document.querySelectorAll('[data-assess]').forEach(box => {
  const qs = box.querySelectorAll('.dx-as-list > li'), out = box.querySelector('.dx-as-score');
  box.addEventListener('change', () => {
    let score = 0, answered = 0;
    qs.forEach(li => { const v = li.querySelector('input:checked'); if (v) { answered++; if (v.value === '1') score++; } });
    out.innerHTML = `Your score <strong>${score}/${qs.length}</strong> <span>${answered} of ${qs.length} answered</span>`;
  });
});

// ---------- infographic hubs (assets/infographics.css .ig-hub): a curved line runs from every card to the ring,
// whatever the card's height, and a small pulse travels along it toward the centre ----------
document.querySelectorAll('.ig-hub').forEach(hub => {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('class', 'ig-wires'); svg.setAttribute('aria-hidden', 'true'); hub.prepend(svg);
  const ring = hub.querySelector('.ig-orbit'), sats = [...hub.querySelectorAll('.ig-sat')];
  const f = n => n.toFixed(1);
  const draw = () => {
    const wide = getComputedStyle(hub).gridTemplateColumns.split(' ').length > 1;
    hub.classList.toggle('ig-wired', wide); svg.innerHTML = '';
    if (!wide || !ring) return;
    const h = hub.getBoundingClientRect(), o = ring.getBoundingClientRect();
    svg.setAttribute('viewBox', `0 0 ${f(h.width)} ${f(h.height)}`);
    const cx = o.left + o.width / 2 - h.left, cy = o.top + o.height / 2 - h.top, r = o.width / 2;
    let base = '', flow = '', dots = '';
    sats.forEach((s, i) => {
      const b = s.getBoundingClientRect(), left = b.left + b.width / 2 - h.left < cx;
      const x1 = (left ? b.right : b.left) - h.left, y1 = b.top + b.height / 2 - h.top;
      const dx = cx - x1, dy = cy - y1, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L;
      const x2 = cx - ux * r, y2 = cy - uy * r, k = Math.abs(x2 - x1) * .55;
      const d = `M${f(x1)} ${f(y1)}C${f(x1 + (left ? k : -k))} ${f(y1)} ${f(x2 - ux * k)} ${f(y2 - uy * k)} ${f(x2)} ${f(y2)}`;
      base += d;
      flow += `<path class="fl" pathLength="100" style="animation-delay:${(-i * .7).toFixed(1)}s" d="${d}"/>`;
      dots += `<circle cx="${f(x2)}" cy="${f(y2)}" r="3"/><circle class="end" cx="${f(x1)}" cy="${f(y1)}" r="2.5"/>`;
    });
    svg.innerHTML = `<path d="${base}"/>${flow}${dots}`;
  };
  draw(); new ResizeObserver(draw).observe(hub); document.fonts?.ready?.then(draw);
});
