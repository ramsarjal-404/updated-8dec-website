/* "All posts" / "All guides" index on the blog and how-to listings (rows written by tools/build_index.py).
   Search covers every row (title, summary, topic, author); every word must match the start of a word.
   Topic tabs, sort and numbered pages; the state lives in the address (?q=&topic=&sort=&page=) so a search can be linked.
   Without JavaScript every row is simply listed. */
(() => {
  'use strict';
  const box = document.querySelector('.pi'); if (!box) return;
  const $ = (s, r = box) => r.querySelector(s), $$ = (s, r = box) => [...r.querySelectorAll(s)];
  const list = $('.pi-list'), count = $('.pi-count'), pages = $('.pi-pages'), empty = $('.pi-empty'), q = $('.pi-q'), sortSel = $('.pi-sort');
  const tabs = $$('.pi-tabs button'), PER = +box.dataset.per || 20, noun = box.dataset.noun, nouns = box.dataset.nouns;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const motionOn = () => (window.lpMotion ? window.lpMotion.on() : !reduce.matches);
  const norm = s => s.toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/[’']/g, '');
  const words = s => norm(s).split(/[^a-z0-9#]+/).filter(Boolean);
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const rows = $$('.pi-row').map((el, i) => {
    const t = el.querySelector('.pi-t'), d = el.querySelector('.pi-d');
    // search text: what the row shows, plus data-x for the words it doesn't (author, the end of a long summary).
    // Older pages carry the whole text in data-t instead.
    const all = el.dataset.t || [t.textContent, d ? d.textContent : '', el.dataset.topic || '', el.dataset.x || ''].join(' ');
    return { el, i, t, title: t.textContent, tw: words(t.textContent), w: words(all), topic: el.dataset.topic, date: el.dataset.date || '' };
  });
  let placed = rows.slice();   // the order the rows are in on the page
  const st = { q: '', topic: 'all', sort: 'new', page: 1 };
  try {
    const P = new URLSearchParams(location.search);
    st.q = P.get('q') || ''; st.topic = P.get('topic') || 'all'; st.sort = P.get('sort') || 'new'; st.page = Math.max(1, +P.get('page') || 1);
    if (!tabs.some(b => b.dataset.f === st.topic)) st.topic = 'all';
  } catch (err) {}
  q.value = st.q; sortSel.value = st.sort;

  const hit = (ws, term) => ws.some(w => w.startsWith(term));
  const score = (r, terms) => {
    let s = 0;
    for (const term of terms) {
      if (hit(r.tw, term)) s += r.tw.includes(term) ? 4 : 3;
      else if (hit(r.w, term)) s += 1;
      else return -1;
    }
    return s;
  };
  const mark = (text, terms) => {
    if (!terms.length) return esc(text);
    const rx = new RegExp('(^|[^a-z0-9])(' + terms.map(t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')', 'gi');
    return esc(text).replace(rx, '$1<mark>$2</mark>');
  };

  function render(focus) {
    const terms = words(st.q);
    let shown = rows.filter(r => st.topic === 'all' || r.topic === st.topic);
    if (terms.length) shown = shown.map(r => ((r.s = score(r, terms)), r)).filter(r => r.s >= 0);
    const by = {
      new: (a, b) => (b.date || '').localeCompare(a.date || '') || a.i - b.i,
      old: (a, b) => (a.date || '9999').localeCompare(b.date || '9999') || a.i - b.i,
      az: (a, b) => a.title.localeCompare(b.title),
    };
    shown.sort((a, b) => (terms.length && st.sort === 'new' ? b.s - a.s : 0) || by[st.sort](a, b));
    const total = shown.length, last = Math.max(1, Math.ceil(total / PER));
    st.page = Math.min(st.page, last);
    const from = (st.page - 1) * PER, slice = new Set(shown.slice(from, from + PER));
    // order the rows in the list as sorted (moving them only when the order changed), then show only this page
    const inShown = new Set(shown), order = shown.concat(rows.filter(r => !inShown.has(r)));
    if (order.some((r, k) => r !== placed[k])) { list.append(...order.map(r => r.el)); placed = order; }
    rows.forEach(r => { const hide = !slice.has(r); if (r.el.hidden !== hide) r.el.hidden = hide; if (!hide) r.t.innerHTML = mark(r.title, terms); });

    const where = st.topic === 'all' ? '' : ` in ${st.topic}`;
    const orderTxt = terms.length && st.sort === 'new' ? 'best match first' : { new: 'newest first', old: 'oldest first', az: 'A to Z' }[st.sort];
    const range = total > PER ? `Showing ${from + 1} to ${Math.min(from + PER, total)} of ` : '';
    count.textContent = terms.length
      ? (total ? `${range}${total} ${total === 1 ? noun : nouns} match “${st.q.trim()}”${where}, ${orderTxt}` : '')
      : `${range}${total} ${total === 1 ? noun : nouns}${where}, ${orderTxt}`;
    empty.hidden = total > 0;
    if (!total) {
      $('.pi-empty-t').textContent = `No ${nouns} match “${st.q.trim()}”${where}. Try fewer or shorter words.`;
      $('.pi-site').href = 'search.html?q=' + encodeURIComponent(st.q.trim());
    }
    tabs.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.f === st.topic)));

    // numbered pages: first, last, and two either side of the current one
    pages.hidden = last < 2; pages.textContent = '';
    if (last > 1) {
      const btn = (label, n, cls, aria) => {
        const b = document.createElement('button'); b.type = 'button'; b.textContent = label; if (cls) b.className = cls;
        if (aria) b.setAttribute('aria-label', aria);
        if (n === st.page && !cls) b.setAttribute('aria-current', 'page');
        b.disabled = n < 1 || n > last; b.addEventListener('click', () => go(n)); pages.append(b);
      };
      btn('Previous', st.page - 1, 'pv', `Previous page`);
      let gap = false;
      for (let n = 1; n <= last; n++) {
        if (n === 1 || n === last || Math.abs(n - st.page) <= 2) { btn(String(n), n, '', `Page ${n}`); gap = false; }
        else if (!gap) { const s = document.createElement('span'); s.textContent = '…'; s.setAttribute('aria-hidden', 'true'); pages.append(s); gap = true; }
      }
      btn('Next', st.page + 1, 'nx', 'Next page');
    }

    // keep the state in the address, so a search or page can be linked and comes back after Back
    try {
      const P = new URLSearchParams();
      if (st.q.trim()) P.set('q', st.q.trim()); if (st.topic !== 'all') P.set('topic', st.topic);
      if (st.sort !== 'new') P.set('sort', st.sort); if (st.page > 1) P.set('page', st.page);
      const qs = P.toString();
      history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + location.hash);
    } catch (err) {}
    if (focus) {
      box.scrollIntoView({ block: 'start', behavior: motionOn() ? 'smooth' : 'auto' });
      count.focus({ preventScroll: true });
    }
  }
  const go = n => { st.page = n; render(true); };

  tabs.forEach(b => b.addEventListener('click', () => { st.topic = b.dataset.f; st.page = 1; render(); }));
  let t = 0;
  q.addEventListener('input', () => { clearTimeout(t); t = setTimeout(() => { st.q = q.value; st.page = 1; render(); }, 120); });
  q.addEventListener('keydown', ev => { if (ev.key === 'Escape' && q.value) { q.value = ''; st.q = ''; st.page = 1; render(); } });
  sortSel.addEventListener('change', () => { st.sort = sortSel.value; st.page = 1; render(); });
  $('.pi-clear').addEventListener('click', () => { st.q = ''; st.topic = 'all'; st.page = 1; q.value = ''; render(); q.focus(); });
  render(false);
  if (/[?&](q|topic|page)=/.test(location.search)) requestAnimationFrame(() => box.scrollIntoView({ block: 'start' }));
})();
