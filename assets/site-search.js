/* Site search. The index (assets/idx-site.js, every page: url, title, type, summary, date, opening words) comes from tools/build_index.py.
   - Header: the Search button (or "/") opens a panel under the menu bar with live results; Enter opens the
     highlighted one, or the full results page. nav.js loads this file the first time search is used.
   - search.html: all results for ?q=, filtered by type, 20 to a page.
   Every word must match the start of a word; titles count most. A few abbreviations also match their full words. */
(() => {
  'use strict';
  if (window.lpSearch) return;
  const SRC = 'assets/idx-site.js?v=3';
  const SYN = { ad: 'active directory', gpo: 'group policy', m365: 'microsoft 365', o365: 'office 365', dlp: 'data loss prevention',
    dspm: 'data security posture', pam: 'privileged access', iam: 'identity access', dsar: 'subject access', mfa: 'multi factor',
    ueba: 'user behavior', siem: 'security information', aad: 'azure ad', spo: 'sharepoint online', ntfs: 'ntfs permissions' };
  const GROUPS = [
    ['all', 'All'], ['prod', 'Products and solutions', ['Product', 'Solution', 'Compliance', 'Comparison', 'Solutions', 'Industry']],
    ['blog', 'Blog', ['Blog']], ['howto', 'How-to guides', ['How-to guide', 'Knowledgebase']],
    ['res', 'Resources', ['Whitepaper', 'eBook', 'Policy template', 'Case study', 'Research', 'Cyber Learning', 'News', 'Resources']],
    ['live', 'Live sessions', ['Live session']], ['free', 'Free tools', ['Free tool']], ['co', 'Company', ['Lepide', 'Careers']],
  ];
  // undated results (product, solution, knowledgebase pages...) show a type icon where dated ones show the day
  const IC = {
    shield: '<path d="M12 3l7 3v5.5c0 4.3-3 8-7 9.5-4-1.5-7-5.2-7-9.5V6z"/><path d="M9 12l2.2 2.2L15.5 10"/>',
    layers: '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    check: '<rect x="5" y="4" width="14" height="17" rx="2.5"/><path d="M9 4.5h6M9 12.5l2 2 4-4"/>',
    scale: '<path d="M12 4v16M7 20h10M5 8h14"/><path d="M5 8l-2.5 6a2.5 2.5 0 005 0zM19 8l-2.5 6a2.5 2.5 0 005 0z"/>',
    building: '<rect x="4" y="3" width="10" height="18" rx="1.5"/><path d="M14 9h5.5a.5.5 0 01.5.5V21M8 7h2M8 11h2M8 15h2M17 13h1M17 17h1"/>',
    book: '<path d="M4 5.5A1.5 1.5 0 015.5 4H11v15H5.5A1.5 1.5 0 004 20.5zM20 5.5A1.5 1.5 0 0018.5 4H13v15h5.5a1.5 1.5 0 011.5 1.5z"/>',
    wrench: '<path d="M15 4a5 5 0 00-4.6 6.9L4 17.3V20h2.7l6.4-6.4A5 5 0 0020 9l-3 1-2-2 1-3z"/>',
    doc: '<path d="M7 3h7l5 5v12a1 1 0 01-1 1H7a1 1 0 01-1-1V4a1 1 0 011-1z"/><path d="M14 3v5h5M9 13h7M9 17h5"/>',
    quote: '<path d="M7 11h4v6H5v-4a6 6 0 013-5M15 11h4v6h-6v-4a6 6 0 013-5"/>',
    play: '<circle cx="12" cy="12" r="9"/><path d="M10 8.5l5 3.5-5 3.5z"/>',
    tool: '<path d="M12 4v10M8 10l4 4 4-4"/><path d="M5 16v3a1 1 0 001 1h12a1 1 0 001-1v-3"/>',
    brief: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5h6v2M3 12.5h18"/>',
    tag: '<path d="M3 12V4a1 1 0 011-1h8l9 9-9 9z"/><circle cx="8" cy="8" r="1.5"/>',
    help: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3.5"/><path d="M5.6 5.6l3.9 3.9M14.5 14.5l3.9 3.9M18.4 5.6l-3.9 3.9M9.5 14.5l-3.9 3.9"/>',
    calendar: '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    folder: '<path d="M3 7a2 2 0 012-2h4l2 2h8a2 2 0 012 2v8a2 2 0 01-2 2H5a2 2 0 01-2-2z"/>',
  };
  const KIND_IC = { Solution: 'shield', Solutions: 'shield', Product: 'layers', Compliance: 'check', Comparison: 'scale', Industry: 'building',
    Knowledgebase: 'book', 'How-to guide': 'wrench', Whitepaper: 'doc', eBook: 'doc', Research: 'doc', 'Policy template': 'doc',
    'Case study': 'quote', 'Live session': 'play', 'Free tool': 'tool', Careers: 'brief', Lepide: 'info', Resources: 'folder' };
  const kindIcon = (k, ic) => `<span class="pi-ic" aria-hidden="true"><svg viewBox="0 0 24 24">${IC[ic || KIND_IC[k] || 'folder']}</svg></span>`;
  const groupOf = k => (GROUPS.find(g => g[2] && g[2].includes(k)) || ['co'])[0];
  const norm = s => s.toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/[’']/g, '');
  const words = s => norm(s).split(/[^a-z0-9#]+/).filter(Boolean);
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const nice = d => { const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(d || ''); return m ? `${+m[3]} ${MON[m[2] - 1]} ${m[1]}` : ''; };

  let DATA = null, loading = null;
  const load = () => {
    if (DATA) return Promise.resolve(DATA);
    if (window.LP_SITE) return Promise.resolve(prep(window.LP_SITE));
    return loading || (loading = new Promise((ok, no) => {
      const s = document.createElement('script'); s.src = SRC; s.async = true;
      s.onload = () => ok(prep(window.LP_SITE || [])); s.onerror = no; document.head.append(s);
    }));
  };
  const prep = rows => (DATA = rows.map(([u, t, k, d, dt, x]) => ({ u, t, k, d, dt, g: groupOf(k), tw: words(t), w: words(t + ' ' + k + ' ' + d), xw: words(x || '') })));

  const hit = (ws, term) => ws.some(w => w.startsWith(term));
  const phrase = (ws, p) => { const ps = words(p); return ws.some((w, i) => ps.every((x, j) => (ws[i + j] || '').startsWith(x))); };
  function search(q) {
    const terms = words(q); if (!terms.length || !DATA) return [];
    const whole = norm(q.trim());
    const out = [];
    for (const r of DATA) {
      let s = 0, ok = true;
      for (const term of terms) {
        const alt = SYN[term];
        if (hit(r.tw, term) || (alt && phrase(r.tw, alt))) s += r.tw.includes(term) ? 6 : 4;
        else if (hit(r.w, term) || (alt && phrase(r.w, alt))) s += 1;
        else if (hit(r.xw, term) || (alt && phrase(r.xw, alt))) s += 0.5;   // the page's opening words
        else { ok = false; break; }
      }
      if (!ok) continue;
      if (terms.length > 1 && norm(r.t).includes(whole)) s += 8;
      if (r.g === 'prod') s += 1.5;          // product and solution pages answer most searches best
      out.push({ r, s });
    }
    return out.sort((a, b) => b.s - a.s || (b.r.dt || '').localeCompare(a.r.dt || '') || a.r.t.length - b.r.t.length).map(x => x.r);
  }
  const mark = (text, q) => {
    const terms = words(q); if (!terms.length) return esc(text);
    const rx = new RegExp('(^|[^a-z0-9])(' + terms.map(t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'gi');
    return esc(text).replace(rx, '$1<mark>$2</mark>');
  };
  const ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>';
  const ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
  const POPULAR = [['lepide-platform.html', 'Platform overview', 'Product'], ['lepide-pricing.html', 'Pricing', 'Lepide', 'tag'],
    ['freeware.html', 'Free tools', 'Free tool'], ['how-to.html', 'How-to guides', 'Resources', 'wrench'], ['support.html', 'Support', 'Lepide', 'help'],
    ['lepide-demo.html', 'Book a demo', 'Lepide', 'calendar']];

  const TRY = ['Ransomware', 'Permissions', 'Active Directory', 'Microsoft 365', 'GDPR', 'Copilot'];
  const BROWSE = [['blog.html', 'Blog', 'Resources'], ['how-to.html', 'How-to guides', 'How-to guide'], ['knowledgebase.html', 'Knowledgebase', 'Knowledgebase'],
    ['live-sessions.html', 'Live sessions', 'Live session'], ['whitepapers.html', 'Whitepapers', 'Whitepaper'], ['case-studies.html', 'Case studies', 'Case study']];

  /* ---------------------------------------------------------------- header panel */
  let panel = null, input, list, foot, opener = null, active = -1, results = [];
  function build() {
    const nv = document.getElementById('nv') || document.body;
    panel = document.createElement('div');
    panel.className = 'ss'; panel.id = 'ssPanel'; panel.hidden = true;
    panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-label', 'Search Lepide');
    panel.innerHTML = `<form class="ss-form" action="search.html" role="search">${ICON}
        <input id="ssQ" name="q" type="search" placeholder="Search guides, products, posts and resources" autocomplete="off" spellcheck="false"
          role="combobox" aria-expanded="false" aria-controls="ssList" aria-autocomplete="list" aria-label="Search Lepide">
        <button type="button" class="ss-x" aria-label="Close search"><kbd>Esc</kbd><span>Close</span></button></form>
      <div class="ss-body">
        <div class="ss-main"><p class="ss-h" id="ssH">Popular</p><ul class="ss-list" id="ssList" role="listbox" aria-labelledby="ssH"></ul></div>
        <div class="ss-side">
          <p class="ss-h">Try searching</p>
          <div class="ss-try">${TRY.map(t => `<button type="button" data-q="${esc(t)}">${esc(t)}</button>`).join('')}</div>
          <p class="ss-h">Browse</p>
          <nav class="ss-browse" aria-label="Browse">${BROWSE.map(([u, t, k]) => `<a href="${u}">${kindIcon(k)}<span>${esc(t)}</span></a>`).join('')}</nav>
        </div>
      </div>
      <div class="ss-foot"><span class="ss-keys" aria-hidden="true"><kbd>↑</kbd><kbd>↓</kbd> move <kbd>↵</kbd> open <kbd>Esc</kbd> close</span>
        <a class="ss-all" href="search.html" hidden></a></div>`;
    nv.append(panel);
    input = panel.querySelector('input'); list = panel.querySelector('.ss-list'); foot = panel.querySelector('.ss-all');
    panel.querySelector('.ss-x').addEventListener('click', () => close(true));
    panel.querySelectorAll('.ss-try button').forEach(b => b.addEventListener('click', () => { input.value = b.dataset.q; update(); input.focus(); }));
    let t = 0;
    input.addEventListener('input', () => { clearTimeout(t); t = setTimeout(update, 80); });
    input.addEventListener('keydown', key);
    panel.querySelector('form').addEventListener('submit', ev => {
      if (active >= 0 && results[active]) { ev.preventDefault(); location.href = results[active].u; }
      else if (!input.value.trim()) ev.preventDefault();
    });
    document.addEventListener('pointerdown', ev => { if (!panel.hidden && !panel.contains(ev.target) && !(opener && opener.contains(ev.target))) close(false); });
    panel.addEventListener('keydown', ev => {
      if (ev.key === 'Escape') { ev.preventDefault(); close(true); }
      if (ev.key === 'Tab') {   // keep Tab inside the panel while it is open
        const f = [...panel.querySelectorAll('input, button, a[href]:not([hidden])')].filter(n => n.getClientRects().length);
        if (!f.length) return;
        if (ev.shiftKey && document.activeElement === f[0]) { ev.preventDefault(); f[f.length - 1].focus(); }
        else if (!ev.shiftKey && document.activeElement === f[f.length - 1]) { ev.preventDefault(); f[0].focus(); }
      }
    });
  }
  function row(r, i, q) {
    const date = r.dt && (r.k === 'Blog' || r.k === 'How-to guide' || r.k === 'News') ? ` · <time>${nice(r.dt)}</time>` : '';
    return `<li role="option" id="ssO${i}" aria-selected="false"><a href="${r.u}" tabindex="-1">${kindIcon(r.k, r.ic)}`
      + `<span class="ss-tx"><span class="ss-t">${mark(r.t, q)}</span>${r.d ? `<span class="ss-d">${mark(r.d, q)}</span>` : ''}</span>`
      + `<span class="ss-k">${esc(r.k)}${date}</span></a></li>`;
  }
  function update() {
    const q = input.value; active = -1; input.removeAttribute('aria-activedescendant');
    const h = panel.querySelector('.ss-h');
    if (!q.trim()) {
      results = POPULAR.map(([u, t, k, ic]) => ({ u, t, k, ic, d: ((DATA || []).find(r => r.u === u) || {}).d || '' }));
      h.textContent = 'Popular'; list.innerHTML = results.map((r, i) => row(r, i, '')).join('');
      panel.classList.remove('is-q'); foot.hidden = true; input.setAttribute('aria-expanded', 'true'); return;
    }
    panel.classList.add('is-q');
    const all = search(q); results = all.slice(0, 7);
    h.textContent = all.length ? `${all.length} result${all.length === 1 ? '' : 's'}` : 'No results';
    list.innerHTML = results.length ? results.map((r, i) => row(r, i, q)).join('')
      : `<li class="ss-none">Nothing matches “${esc(q.trim())}”. Try fewer or shorter words, or ask <a href="support.html">Support</a>.</li>`;
    foot.hidden = !all.length; foot.href = 'search.html?q=' + encodeURIComponent(q.trim());
    foot.innerHTML = `See all ${all.length} result${all.length === 1 ? '' : 's'} ${ARROW}`;
    input.setAttribute('aria-expanded', String(!!results.length));
  }
  function key(ev) {
    const n = results.length; if (!n) return;
    if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
      ev.preventDefault();
      active = ev.key === 'ArrowDown' ? (active + 1) % n : (active <= 0 ? n - 1 : active - 1);
      [...list.children].forEach((li, i) => li.setAttribute('aria-selected', String(i === active)));
      input.setAttribute('aria-activedescendant', 'ssO' + active);
      list.children[active].scrollIntoView({ block: 'nearest' });
    }
  }
  function open(from) {
    if (!panel) build();
    opener = from || document.activeElement;
    panel.hidden = false; document.documentElement.classList.add('ss-open');
    if (opener && opener.setAttribute) opener.setAttribute('aria-expanded', 'true');
    input.focus(); update();
    load().then(() => update()).catch(() => {
      panel.querySelector('.ss-h').textContent = 'Search could not load. Press Enter to search on the results page.';
    });
  }
  function close(restore) {
    if (!panel || panel.hidden) return;
    panel.hidden = true; document.documentElement.classList.remove('ss-open');
    if (opener && opener.setAttribute) opener.setAttribute('aria-expanded', 'false');
    if (restore && opener && opener.focus) opener.focus();
  }
  window.lpSearch = { open, close, load, search };

  /* ---------------------------------------------------------------- search.html */
  const page = document.getElementById('srPage');
  if (page) {
    const pq = document.getElementById('srQ'), plist = document.getElementById('srList'), pc = page.querySelector('.sr-count'),
      ptabs = page.querySelector('.sr-tabs'), pempty = page.querySelector('.sr-empty'), ppages = page.querySelector('.sr-pages'), PER = 20;
    const P = new URLSearchParams(location.search);
    const st = { q: P.get('q') || '', g: P.get('type') || 'all', page: Math.max(1, +P.get('page') || 1) };
    pq.value = st.q;
    const draw = focus => {
      const all = search(st.q), counts = {};
      all.forEach(r => { counts[r.g] = (counts[r.g] || 0) + 1; });
      ptabs.innerHTML = st.q.trim() && all.length ? GROUPS.filter(g => g[0] === 'all' || counts[g[0]]).map(g =>
        `<button type="button" data-g="${g[0]}" aria-pressed="${g[0] === st.g}">${g[1]} <em>${g[0] === 'all' ? all.length : counts[g[0]]}</em></button>`).join('') : '';
      ptabs.querySelectorAll('button').forEach(b => b.addEventListener('click', () => { st.g = b.dataset.g; st.page = 1; draw(); }));
      if (!counts[st.g] && st.g !== 'all') st.g = 'all';
      const shown = st.g === 'all' ? all : all.filter(r => r.g === st.g);
      const last = Math.max(1, Math.ceil(shown.length / PER)); st.page = Math.min(st.page, last);
      const from = (st.page - 1) * PER;
      plist.innerHTML = shown.slice(from, from + PER).map(r => `<li class="pi-row"><a href="${r.u}"><span class="pi-meta"><span class="pi-tp">${esc(r.k)}</span>`
        + `${r.dt ? `<time datetime="${r.dt}"><b>${nice(r.dt).split(' ')[0].padStart(2, '0')}</b> ${nice(r.dt).split(' ').slice(1).join(' ')}</time>` : kindIcon(r.k)}</span><span class="pi-t">${mark(r.t, st.q)}</span>`
        + `<span class="pi-d">${mark(r.d || '', st.q)}</span>${ARROW}</a></li>`).join('');
      pc.textContent = !st.q.trim() ? 'Type what you are looking for: a product, a platform, a compliance standard or a question.'
        : shown.length ? `${shown.length > PER ? `Showing ${from + 1} to ${Math.min(from + PER, shown.length)} of ` : ''}${shown.length} result${shown.length === 1 ? '' : 's'} for “${st.q.trim()}”` : '';
      pempty.hidden = !st.q.trim() || all.length > 0;
      pempty.innerHTML = `<p class="pi-empty-t">Nothing matches “${esc(st.q.trim())}”.</p><p>Try fewer or shorter words, browse <a href="blog.html#all-posts">all blog posts</a> and <a href="how-to.html">how-to guides</a>, or <a href="contact-us.html">ask us</a>.</p>`;
      ppages.hidden = last < 2; ppages.textContent = '';
      if (last > 1) for (let n = 1; n <= last; n++) {
        const b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.setAttribute('aria-label', 'Page ' + n);
        if (n === st.page) b.setAttribute('aria-current', 'page');
        b.addEventListener('click', () => { st.page = n; draw(true); }); ppages.append(b);
      }
      try {
        const Q = new URLSearchParams(); if (st.q.trim()) Q.set('q', st.q.trim()); if (st.g !== 'all') Q.set('type', st.g); if (st.page > 1) Q.set('page', st.page);
        history.replaceState(null, '', location.pathname + (Q.toString() ? '?' + Q : ''));
        document.title = (st.q.trim() ? `“${st.q.trim()}” · ` : '') + 'Search · Lepide';
      } catch (err) {}
      if (focus) { page.scrollIntoView({ block: 'start' }); pc.focus({ preventScroll: true }); }
    };
    let t = 0;
    pq.addEventListener('input', () => { clearTimeout(t); t = setTimeout(() => { st.q = pq.value; st.page = 1; draw(); }, 120); });
    page.querySelector('.sr-form').addEventListener('submit', ev => { ev.preventDefault(); st.q = pq.value; st.page = 1; draw(true); });
    load().then(() => { draw(); if (!st.q) pq.focus(); });
  }
})();
