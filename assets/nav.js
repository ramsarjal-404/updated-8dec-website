/* The site menu. Desktop: one panel that reshapes between menus, with hover intent, a highlight that follows the pointer and full keyboard support.
   1120px and below: a drawer with accordions. The bar is always white. */
(() => {
  'use strict';
  const root = document.getElementById('nv');
  if (!root) return;
  const $$ = (s, r = root) => Array.from(r.querySelectorAll(s));
  const html = document.documentElement;
  const items = root.querySelector('.nv-items'), ink = root.querySelector('.nv-ink'), panel = root.querySelector('.nv-panel'), burger = root.querySelector('.nv-burger');
  const its = $$('.nv-it'), triggers = its.filter(b => b.matches('button')), pages = $$('.nv-pg');
  const drawerMQ = matchMedia('(max-width: 1120px)');
  const isDrawer = () => drawerMQ.matches;
  // Book a demo: a round arrow that slides in on hover (styles in nav.css)
  const cta = root.querySelector('.nv-cta');
  if (cta && !cta.querySelector('.nv-cta-ar')) cta.insertAdjacentHTML('beforeend', '<span class="nv-cta-ar" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 8h10M9 4l4 4-4 4"/></svg></span>');
  let cur = -1, tOpen = 0, tClose = 0;

  // ---------- desktop panel ----------
  const inkTo = el => {
    const a = el.getBoundingClientRect(), b = items.getBoundingClientRect();
    ink.style.setProperty('--ix', a.left - b.left + 'px'); ink.style.setProperty('--iw', a.width + 'px'); items.classList.add('on');
    its.forEach(x => x.classList.toggle('ink-on', x === el));   // the pill under the highlight takes the contrasting text colour
  };
  function open(i) {
    const pg = pages[i], it = triggers[i], rw = root.clientWidth, w = Math.min(pg.offsetWidth, rw), h = pg.offsetHeight;
    const a = it.getBoundingClientRect(), r = root.getBoundingClientRect(), mid = a.left - r.left + a.width / 2;
    const x = Math.max(0, Math.min(rw - w, mid - w / 2)), wasOpen = cur >= 0;
    if (!wasOpen) panel.style.transition = 'opacity 180ms, visibility 180ms, transform 380ms var(--nv-out)';   // the first open fades in; only later ones reshape
    panel.style.setProperty('--w', w + 'px'); panel.style.setProperty('--h', h + 'px'); panel.style.setProperty('--x', x + 'px'); panel.style.setProperty('--ox', mid - x + 'px');
    if (!wasOpen) { void panel.offsetWidth; panel.style.transition = ''; }
    pages.forEach((p, k) => { p.style.setProperty('--from', (k < i ? -36 : 36) + 'px'); p.classList.toggle('on', k === i); });
    triggers.forEach((b, k) => b.setAttribute('aria-expanded', String(k === i)));
    panel.classList.add('open'); cur = i; inkTo(it);
  }
  function close() {
    panel.classList.remove('open'); cur = -1; items.classList.remove('on'); its.forEach(x => x.classList.remove('ink-on'));
    pages.forEach(p => p.classList.remove('on'));
    triggers.forEach(b => b.setAttribute('aria-expanded', 'false'));
  }
  const nextItem = (from, d) => its[(its.indexOf(from) + d + its.length) % its.length];

  its.forEach(it => {
    const i = triggers.indexOf(it);
    it.addEventListener('pointerenter', e => {
      if (isDrawer() || e.pointerType !== 'mouse') return;
      clearTimeout(tClose); clearTimeout(tOpen);
      if (i >= 0) tOpen = setTimeout(() => open(i), cur >= 0 ? 50 : 110);
      else { close(); inkTo(it); }
    });
    it.addEventListener('keydown', e => {
      if (isDrawer()) return;
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        const n = nextItem(it, e.key === 'ArrowRight' ? 1 : -1), k = triggers.indexOf(n);
        n.focus(); if (cur >= 0) { if (k >= 0) open(k); else close(); }
      }
      if (i < 0) return;
      if (e.key === 'ArrowDown') { e.preventDefault(); open(i); pages[i].querySelector('a').focus(); }
      if (e.key === 'Tab' && !e.shiftKey && cur === i) { e.preventDefault(); pages[i].querySelector('a').focus(); }   // the panel sits later in the page: step straight into it
    });
    if (i >= 0) it.addEventListener('click', () => {
      if (isDrawer()) {
        const li = it.closest('li'), on = !li.classList.contains('is-open');
        $$('.nv-li.is-open').forEach(x => { x.classList.remove('is-open'); x.querySelector('.nv-it').setAttribute('aria-expanded', 'false'); });
        li.classList.toggle('is-open', on); it.setAttribute('aria-expanded', String(on));
        return;
      }
      clearTimeout(tOpen);
      if (cur === i) close(); else open(i);
    });
  });
  // inside the panel: Tab off either end goes back to the bar
  pages.forEach((pg, i) => pg.addEventListener('keydown', e => {
    if (isDrawer() || e.key !== 'Tab') return;
    const links = $$('a', pg);
    if (e.shiftKey && document.activeElement === links[0]) { e.preventDefault(); triggers[i].focus(); }
    else if (!e.shiftKey && document.activeElement === links[links.length - 1]) { e.preventDefault(); close(); nextItem(triggers[i], 1).focus(); }
  }));
  root.addEventListener('pointerleave', e => {
    if (isDrawer() || e.pointerType !== 'mouse') return;
    clearTimeout(tOpen); clearTimeout(tClose);
    tClose = setTimeout(() => { close(); }, 240);
  });
  root.addEventListener('pointerenter', () => clearTimeout(tClose));
  document.addEventListener('click', e => { if (cur >= 0 && !root.contains(e.target)) close(); });

  // ---------- drawer ----------
  // Open, it works like a dialog: the page behind is inert, focus moves to the first link, Tab cycles through
  // the header only, and closing with the button or Escape puts focus back on the button.
  const behind = () => {
    const out = [];
    for (let n = root; n && n !== document.body; n = n.parentElement)
      for (const sib of n.parentElement.children) if (sib !== n && sib.tagName !== 'SCRIPT') out.push(sib);
    return out;
  };
  function drawer(on, restore) {
    const was = html.classList.contains('nv-open');
    html.classList.toggle('nv-open', on);
    burger.setAttribute('aria-expanded', String(on)); burger.textContent = on ? 'Close' : 'Menu';
    behind().forEach(n => { n.inert = on; });
    if (on && !was) { const first = root.querySelector('.nv-menu a[href], .nv-menu button'); if (first) setTimeout(() => first.focus({ preventScroll: true }), 60); }
    if (!on && was && restore) burger.focus();
  }
  burger.addEventListener('click', () => drawer(!html.classList.contains('nv-open'), true));
  root.addEventListener('keydown', e => {
    if (e.key !== 'Tab' || !html.classList.contains('nv-open')) return;
    const f = $$('a[href], button:not([disabled])').filter(n => n.getClientRects().length && getComputedStyle(n).visibility !== 'hidden');
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });
  $$('.nv-menu a').forEach(a => a.addEventListener('click', () => { if (isDrawer()) drawer(false); }));

  // pages live in the shared panel on desktop and under their own item in the drawer
  function place() {
    close(); drawer(false);
    $$('.nv-li.is-open').forEach(x => x.classList.remove('is-open'));
    pages.forEach((p, i) => (isDrawer() ? triggers[i].closest('li') : panel).append(p));
  }
  drawerMQ.addEventListener('change', place);
  place();
  addEventListener('resize', () => { if (!isDrawer() && cur >= 0) close(); });

  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    if (cur >= 0) { const t = triggers[cur]; close(); t.focus(); }
    else if (html.classList.contains('nv-open')) drawer(false, true);
  });

  // ---------- the bar stays white everywhere ----------
  // It used to turn blue over the blue bands and blended into them, so it keeps its white theme on every section.
  root.dataset.t = 'l';

  // ---------- the Lepide AI item: the design system's animated AiOrb in place of an icon ----------
  // lepide-art.js mounts it. The themed mount reads --brand, --ai-glow and --brand-700 from <html>, so set the
  // design system's light values (the tile is light) just while it mounts, then put the page back.
  const orbBox = document.querySelector('[data-nv-orb]');
  if (orbBox) {
    const ART = 'https://lepide-new-ds.vercel.app/ds/lepide-art.js';
    const mount = () => {
      if (!window.Lepide || !Lepide.mountOrb || orbBox.dataset.on || window.lpFlat === 'graphics context lost') return;
      orbBox.dataset.on = '1';
      const st = document.documentElement.style, names = ['--brand', '--ai-glow', '--brand-700'], pal = ['#1c4599', '#2f6bf0', '#122f6c'], prev = names.map(n => st.getPropertyValue(n));
      names.forEach((n, i) => st.setProperty(n, pal[i]));
      try {
        // still version: paused when the page goes still; removed if its graphics are lost
        const orb = Lepide.mountOrb(orbBox, { size: .6, dpr: 2 });
        if (orb && orb.canvas) {
          orb.canvas.addEventListener('webglcontextlost', () => { try { orb.destroy(); } catch (e) {} });
          addEventListener('lp-gl-off', () => orb.pause && orb.pause());
          if (window.lpFlat && orb.pause) orb.pause();
        } /* a smaller ring inside its canvas so the glow never meets the edge, always drawn at 2x so its edge stays smooth */ } finally { names.forEach((n, i) => prev[i] ? st.setProperty(n, prev[i]) : st.removeProperty(n)); }
    };
    const load = () => {
      if (window.Lepide && Lepide.mountOrb) return mount();
      const tag = document.querySelector(`script[src="${ART}"]`);   // the Lepide AI page loads it already
      if (tag) { tag.addEventListener('load', mount); addEventListener('load', mount); return; }
      const sc = document.createElement('script'); sc.src = ART; sc.async = true; sc.onload = mount; document.head.append(sc);
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', load); else load();
  }
})();

/* Next live session. The menu card (Resources) and the footer line advertise the next session that hasn't ended yet,
   so neither goes stale between site builds. Add a session here when it's announced; past ones drop off by themselves.
   The page HTML carries the first one, which is what shows without JavaScript. With none left, both point to the recordings. */
(() => {
  'use strict';
  const SESSIONS = [
    { at: '2026-12-03T19:00:00Z', mins: 60, href: 'live-session-from-cybersecurity-priority-to-funded-project.html',
      title: 'From priority to funded project', sub: 'Build the business case that gets security projects approved.' },
    { at: '2026-12-17T19:00:00Z', mins: 45, href: 'live-session-taking-control-of-ai-in-2027-7-practical-steps-to-secure-employee-ai-usage.html',
      title: 'Taking control of AI in 2027', sub: '7 practical steps to secure employee AI usage.' },
    { at: '2027-01-28T19:00:00Z', mins: 60, href: 'live-session-introducing-lepide-ai-shield.html',
      title: 'Introducing Lepide AI Shield', sub: 'Take control of shadow AI and sensitive data sharing.' },
  ];
  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const run = () => {
    const now = Date.now();
    const next = SESSIONS.find(s => Date.parse(s.at) + s.mins * 60000 > now);
    const card = document.querySelector('.nv-art-live')?.closest('a');
    const foot = document.querySelector('.ft-vitals a[href^="live-session"]');
    if (next) {
      const d = new Date(next.at), mon = MON[d.getUTCMonth()], day = d.getUTCDate();
      if (card) {
        card.href = 'live-sessions.html';   // the Live Sessions page, where the ticket tears off on Register now
        const cal = card.querySelector('.nv-cal');
        if (cal) { cal.querySelector('small').textContent = mon; cal.querySelector('b').textContent = day; }
        card.querySelector(':scope > b').textContent = next.title;
        card.querySelector(':scope > span:not(.nv-art)').textContent = next.sub;
      }
      if (foot) { foot.href = 'live-sessions.html'; foot.lastChild.textContent = `${day} ${mon} · ${next.title}`; }
    } else {
      if (card) {
        card.href = 'live-sessions.html';
        const cal = card.querySelector('.nv-cal'); if (cal) cal.hidden = true;
        card.querySelector(':scope > small').textContent = 'Live sessions';
        card.querySelector(':scope > b').textContent = 'Watch the recordings';
        card.querySelector(':scope > span:not(.nv-art)').textContent = 'Every past session, on demand.';
        const u = card.querySelector('u'); if (u) u.firstChild.textContent = 'Browse recordings ';
      }
      if (foot) {
        foot.href = 'live-sessions.html'; foot.lastChild.textContent = 'Recordings on demand';
        const label = foot.parentElement.querySelector('small'); if (label) label.textContent = 'Live sessions';
      }
    }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();

/* Search: the header button (or "/" anywhere outside a field) loads assets/site-search.js the first time, then opens its panel.
   On phones the drawer has a plain search field that goes to search.html. */
(() => {
  'use strict';
  const btn = document.querySelector('.nv-search');
  const SRC = 'assets/site-search.js?v=10';
  let req = null;
  const get = () => window.lpSearch ? Promise.resolve(window.lpSearch) : (req || (req = new Promise((ok, no) => {
    const s = document.createElement('script'); s.src = SRC; s.async = true;
    s.onload = () => ok(window.lpSearch); s.onerror = no; document.head.append(s);
  })));
  const open = from => get().then(api => api && api.open(from)).catch(() => { location.href = 'search.html'; });
  if (btn) {
    btn.addEventListener('click', () => open(btn));
    btn.addEventListener('pointerenter', () => { get(); }, { once: true });   // warm it up before the click
  }
  document.addEventListener('keydown', e => {
    if (e.key !== '/' || e.metaKey || e.ctrlKey || e.altKey) return;
    const t = e.target, tag = t && t.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (t && t.isContentEditable)) return;
    if (document.documentElement.classList.contains('nv-open')) return;
    if (!btn || !btn.getClientRects().length) { location.href = 'search.html'; return; }
    e.preventDefault(); open(btn);
  });
})();

/* Platform menu: pointing at (or tabbing to) a product shows its preview beside the list (tools/nav_platform.py). */
(() => {
  document.querySelectorAll('.nv-pm').forEach(pm => {
    const items = pm.querySelectorAll('.nv-pmi'), panes = pm.querySelectorAll('.nv-pmp');
    const show = i => {
      items.forEach(x => x.classList.toggle('is-on', x.dataset.pm === i));
      panes.forEach(p => p.classList.toggle('is-on', p.dataset.pm === i));
    };
    items.forEach(x => { x.addEventListener('mouseenter', () => show(x.dataset.pm)); x.addEventListener('focus', () => show(x.dataset.pm)); });
  });
})();

/* the header's top row (Customer Portal | Support | Contact Us) folds away once the page scrolls (tools/nav_minimal.py) */
(() => {
  const nv = document.getElementById('nv'), top = nv && nv.querySelector('.nv-top');
  // is the section behind the top row dark? (a .dark-band, or a dark background colour on the way up)
  const dark = () => {
    if (!top) return false;
    const r = top.getBoundingClientRect(), x = r.right - 120, y = r.top + r.height / 2;
    if (r.height < 4 || y < 0) return null;   // folded away or off screen: nothing to read, keep the current colour
    const el = document.elementsFromPoint(x, y).find(n => !nv.contains(n) && n !== document.documentElement);
    if (!el) return null;
    for (let n = el; n && n !== document.documentElement; n = n.parentElement) {
      if (n.classList.contains('dark-band')) return true;
      const m = getComputedStyle(n).backgroundColor.match(/[\d.]+/g);
      if (m && (m[3] === undefined || +m[3] > .5)) return (.2126 * m[0] + .7152 * m[1] + .0722 * m[2]) / 255 < .45;
    }
    return false;
  };
  let q = 0;
  const on = () => { document.documentElement.classList.toggle('nv-scrolled', scrollY > 40);
    cancelAnimationFrame(q); q = requestAnimationFrame(() => { const d = nv && dark(); if (d !== null && nv) nv.classList.toggle('nv-top-d', d); }); };
  // read again whenever the row may have moved without a scroll: it unfolds, the announcement bar closes, or the page comes back from the back button
  addEventListener('scroll', on, { passive: true }); addEventListener('resize', on); addEventListener('pageshow', on); addEventListener('lp-ab-closed', on);
  if (top) top.addEventListener('transitionend', on); addEventListener('load', () => { on(); setTimeout(on, 400); setTimeout(on, 1500); }); on();
})();

/* ---------- announcement bar: the next live session above the header (styles in nav.css). Add sessions to AB_LIST in date order;
   each hides itself once it's over and the next one takes over. A visitor who closes one isn't shown it again, and a session
   isn't advertised on its own page. ---------- */
(() => {
  const AB_LIST = [
    { id: 'ai2027-1217', ends: '2026-12-17T19:45:00Z',            // 2PM ET + 45 minutes
      day: '17', mon: 'DEC', wday: 'Thursday', time: '2PM ET', len: '45 minutes', when: '17 December 2026',
      title: 'Taking control of AI in 2027: 7 practical steps to secure employee AI usage',
      href: 'live-session-taking-control-of-ai-in-2027-7-practical-steps-to-secure-employee-ai-usage.html' },
    { id: 'aishield-0128', ends: '2027-01-28T20:00:00Z',          // 2PM ET + 60 minutes
      day: '28', mon: 'JAN', wday: 'Thursday', time: '2PM ET', len: '60 minutes', when: '28 January 2027',
      title: 'Introducing Lepide AI Shield: take control of shadow AI and sensitive data sharing',
      href: 'live-session-introducing-lepide-ai-shield.html' },
  ];
  let closed = ''; try { closed = localStorage.getItem('lp-ab') || ''; } catch (e) {}
  const AB = AB_LIST.find(s => Date.now() < Date.parse(s.ends) && s.id !== closed && !location.pathname.endsWith('/' + s.href));
  const html = document.documentElement, nv = document.getElementById('nv');
  if (!nv || !AB) return;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ar = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
  const bar = document.createElement('aside');
  bar.className = 'ab'; bar.setAttribute('aria-label', 'Upcoming live session');
  // first page of a visit: the bar slides down from the top and eases the menu down with it (closing in reverse); later pages show it in place
  let seen = ''; try { seen = sessionStorage.getItem('lp-ab-in') || ''; sessionStorage.setItem('lp-ab-in', AB.id); } catch (e) { seen = AB.id; }
  const intro = seen !== AB.id && !calm;
  if (intro) { bar.classList.add('ab-in'); html.classList.add('ab-opening'); }
  bar.innerHTML = `<span class="ab-w"><a class="ab-tk" href="${AB.href}" tabindex="-1" aria-hidden="true"><span class="ab-d"><b>${AB.day}</b><small>${AB.mon}</small></span><span class="ab-hl"></span><span class="ab-tx"><span class="ab-k">Live session <span>· ${AB.wday}, ${AB.time}</span></span><span class="ab-t">${AB.title}</span></span></a><span class="ab-pf" aria-hidden="true"></span><a class="ab-st" href="${AB.href}" aria-label="Register for the live session on ${AB.when}: ${AB.title}"><span class="ab-r"><span>Register</span>${ar}</span><small>Online · ${AB.len}</small></a></span>`
    + `<span class="ab-ok" role="status"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>Opening registration…</span>`
    + `<button class="ab-x" type="button" aria-label="Close the live session announcement"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>`;
  const skip = document.querySelector('body > a.skip');
  skip ? skip.after(bar) : document.body.prepend(bar);
  html.classList.add('has-ab');

  // the header sits just under the bar, and slides up with it as the page scrolls
  // the first section of the page slides up behind the bar and gets the bar's height as extra top padding, so its background shows through
  const main = document.querySelector('main');   // first visible block, skipping icon sprites and anything taken out of the flow
  const first = main && [...main.children].find(el => el.offsetHeight > 0 && !/^(absolute|fixed)$/.test(getComputedStyle(el).position));
  const pad = () => { if (!first || html.classList.contains('ab-opening')) return; first.style.paddingTop = ''; const base = parseFloat(getComputedStyle(first).paddingTop) || 0; first.style.paddingTop = base + bar.offsetHeight + 'px'; };
  const sync = () => { if (html.classList.contains('ab-closing') || html.classList.contains('ab-opening')) return; const h = bar.isConnected ? bar.offsetHeight : 0;
    html.style.setProperty('--ab-h', h + 'px'); html.style.setProperty('--ab-off', Math.max(0, h - scrollY) + 'px'); };
  addEventListener('scroll', sync, { passive: true }); addEventListener('resize', () => { sync(); pad(); }); sync(); pad();
  // the slide only moves layers on the graphics card: the page is laid out once in its final place, pulled back up
  // by exactly how far each part moved, then eased down to rest. Animating the layout itself dropped frames on heavy pages.
  if (intro) setTimeout(() => {
    const before = nv.getBoundingClientRect().top;
    html.classList.remove('ab-opening'); sync(); pad();
    html.style.setProperty('--ab-nv', before - nv.getBoundingClientRect().top + 'px');
    html.style.setProperty('--ab-mn', -bar.offsetHeight + 'px');
    html.classList.add('ab-flip'); void bar.offsetWidth;
    // one frame to paint the page in its new layout (it looks exactly as before), then the slide starts from the next frame,
    // so the cost of that repaint never eats into the motion
    requestAnimationFrame(() => requestAnimationFrame(() => {
      html.classList.add('ab-sliding'); html.classList.remove('ab-flip');
      // tidy up only once every part has come to rest, so nothing snaps the last few pixels
      let left = 3, done = false;
      const end = () => { if (done) return; done = true; html.classList.remove('ab-sliding'); html.style.removeProperty('--ab-nv'); html.style.removeProperty('--ab-mn'); dispatchEvent(new Event('lp-ab-settled')); };
      [bar, nv, main].forEach(el => el && el.addEventListener('transitionend', function te(e) {
        if (e.target !== el || e.propertyName !== 'translate') return; el.removeEventListener('transitionend', te); if (--left <= 0) end(); }));
      if (!main) left--; setTimeout(end, 1500);   // in case a transitionend never comes
    }));
  }, 400);

  // Register: the stub tears off along the perforation and falls, then registration opens
  const stub = bar.querySelector('.ab-st');
  stub.addEventListener('click', e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;   // new tab etc.: no theatre
    e.preventDefault();
    if (bar.classList.contains('is-torn')) return;
    stub.classList.add('torn');
    setTimeout(() => bar.classList.add('is-torn'), calm ? 0 : 450);
    setTimeout(() => { location.href = stub.href; }, calm ? 150 : 1000);
  });
  addEventListener('pageshow', () => { stub.classList.remove('torn'); bar.classList.remove('is-torn'); });   // back button: the stub is back on

  // close: remembered for this visitor, and the bar folds up out of the way
  bar.querySelector('.ab-x').addEventListener('click', () => {
    try { localStorage.setItem('lp-ab', AB.id); } catch (e) {}
    html.classList.add('ab-closing'); html.style.setProperty('--ab-h', '0px'); html.style.setProperty('--ab-off', '0px');
    if (first) { const base = parseFloat(first.style.paddingTop) - bar.offsetHeight; first.style.transition = 'padding-top .35s cubic-bezier(.2,0,0,1)'; first.style.paddingTop = base + 'px'; }
    const done = () => { if (first) { first.style.transition = ''; first.style.paddingTop = ''; } bar.remove(); html.classList.remove('has-ab', 'ab-closing'); html.style.removeProperty('--ab-h'); html.style.removeProperty('--ab-off'); dispatchEvent(new Event('lp-ab-closed')); };
    calm ? done() : setTimeout(done, 350);
    (nv.querySelector('.nv-cta') || document.getElementById('main') || document.body).focus?.();
  });
})();
