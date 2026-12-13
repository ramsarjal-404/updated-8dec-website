/* Lepide Trust, Identify, Protect and AI pages: small working copies of the product.
   Each block runs only when its panel is on the page. All data is illustrative. */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const root = document.documentElement;
  const motionOn = () => (window.lpMotion ? window.lpMotion.on() : !matchMedia('(prefers-reduced-motion: reduce)').matches);
  const syncMotion = () => root.classList.toggle('motion-on', motionOn());
  syncMotion(); addEventListener('lp-motion-change', syncMotion);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const ic = n => `<svg class="ic" aria-hidden="true"><use href="#i-${n}"/></svg>`;
  const toastBox = () => `<div class="cx-toast" role="status">${ic('check')}<span></span></div>`;
  const toast = (el, msg) => { if (!el) return; $('span', el).textContent = msg; el.classList.add('show'); clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove('show'), 3200); };
  const pad = n => String(n).padStart(2, '0');
  const stamp = d => `${pad(d.getDate())}-${pad(d.getMonth() + 1)}-${d.getFullYear()} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
  const plural = (n, w, p = w + 's') => `${n.toLocaleString('en-GB')} ${n === 1 ? w : p}`;
  const later = (fn, ms) => setTimeout(fn, motionOn() ? ms : 0);
  const star = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.6l2.6 5.3 5.8.8-4.2 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.2-4.1 5.8-.8z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>';

  // ---------- scroll reveals ----------
  const rv = $$('.au-rv');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) return; e.target.classList.remove('rv-wait'); e.target.classList.add('is-in'); io.unobserve(e.target); }), { threshold: .08, rootMargin: '0px 0px -6% 0px' });
    // after load (when a refresh has restored the scroll), hide only what is still off screen, ready to fade in
    const arm = () => rv.forEach(el => { const r = el.getBoundingClientRect(); if (r.top < innerHeight && r.bottom > 0) { el.classList.add('is-in'); return; } el.classList.add('rv-wait'); io.observe(el); });
    if (document.readyState === 'complete') arm(); else addEventListener('load', arm, { once: true });
  } else rv.forEach(el => el.classList.add('is-in'));

  // ---------- platform list: the row you're on lights up; at rest, this page's product does ----------
  const plList = $('#plList');
  if (plList) {
    const rows = $$('.pb-row', plList), home = $('.pb-row.here', plList);
    const light = (row, active) => { rows.forEach(r => r.classList.toggle('is-on', r === row)); plList.classList.toggle('is-active', active); };
    rows.forEach(r => { r.addEventListener('pointerenter', () => light(r, true)); r.addEventListener('focus', () => light(r, true)); });
    plList.addEventListener('pointerleave', () => { if (!plList.contains(document.activeElement)) light(home, false); });
    plList.addEventListener('focusout', e => { if (!plList.contains(e.relatedTarget)) light(home, false); });
  }

  // ---------- hero art: depth on the pointer, and the bars answer hover ----------
  const art = $('#heroArt');
  if (art) {
    const hero = art.closest('section');
    if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
      hero.addEventListener('pointermove', e => {
        if (!motionOn()) return;
        const r = hero.getBoundingClientRect();
        art.style.setProperty('--px', ((e.clientX - r.left) / r.width - .5).toFixed(3));
        art.style.setProperty('--py', ((e.clientY - r.top) / r.height - .5).toFixed(3));
      });
      hero.addEventListener('pointerleave', () => { art.style.setProperty('--px', 0); art.style.setProperty('--py', 0); });
    }
    const tip = $('#haTip'), bars = $$('#haLogons .ha-bars i');
    if (tip) bars.forEach(b => b.addEventListener('pointerenter', () => {
      bars.forEach(x => x.classList.toggle('on', x === b));
      b.append(tip); tip.textContent = `${b.dataset.v} ${b.dataset.u} · ${b.dataset.d}`;
    }));
  }

  // A list-and-drawer report, shared by the Trust hub, the Identify feed and the Protect policy list.
  function drawerKit(drawer, onClose) {
    const open = (html, focus) => { drawer.innerHTML = html; drawer.classList.add('open'); if (focus) { const x = $('.cx-x', drawer); if (x) x.focus(); } };
    const close = () => { drawer.classList.remove('open'); onClose(); };
    drawer.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); close(); } });
    return { open, close };
  }
  const rowKeys = (tbody, fn) => {
    tbody.addEventListener('click', e => { if (e.target.closest('button, .sw')) return; const tr = e.target.closest('tr[data-id]'); if (tr) fn(tr.dataset.id, false); });
    tbody.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('tr[data-id]')) { e.preventDefault(); fn(e.target.dataset.id, true); } });
  };

  /* =====================================================================================
     LEPIDE TRUST
     ===================================================================================== */
  // ---------- 1 · report hub (folders and report names follow the console's Trust reports screen) ----------
  const tr = $('#trApp');
  if (tr) {
    const F = { ad: ['Active Directory', 'users'], exs: ['Exchange Server', 'mail'], exo: ['Exchange Server Online', 'cloud'], fs: ['File Server', 'folder'], spo: ['SharePoint Online', 'globe'], cpa: ['Current Permission Analysis', 'key'], risk: ['Risk Analysis', 'alert'], anom: ['Anomaly Analysis', 'detect'], cop: ['Copilot', 'ai'] };
    const R = [
      ['ad', 'Admin Group Changes (Active Directory)', 'Shows all Admin Group Changes', 'chg'],
      ['ad', 'Security Group Changes (Active Directory)', 'Shows all Security Group Changes', 'chg'],
      ['ad', 'Permission Changes (Active Directory)', 'Shows all the permission changes across Active Directory objects', 'chg'],
      ['ad', 'Privileged Users (Active Directory)', 'Lists your privileged users and where they get their permissions from', 'priv'],
      ['exs', 'All Exchange Server Permission Changes (Exchange Server)', 'Shows all the permission changes in Exchange Server', 'chg'],
      ['exo', 'All Exchange Server Permission Changes Online', 'Shows all the permission changes in Exchange Online', 'chg'],
      ['exo', 'Exchange Group Changes (Exchange Server Online)', 'Shows all exchange server group changes', 'chg'],
      ['fs', 'All Permission Changes (File Server)', 'Shows all files and folders permission changes', 'chg'],
      ['fs', 'File Permission Changes (File Server)', 'Shows all files permission changes', 'chg'],
      ['fs', 'Open Shares (File Server)', 'Shares that give every user access', 'open'],
      ['spo', 'Site Permission Changes (SharePoint Online)', 'Shows all site and library permission changes', 'chg'],
      ['spo', 'Sharing Links Created (SharePoint Online)', 'Shows every sharing link created, and who it reaches', 'chg'],
      ['cpa', 'Effective Permissions by Object', 'Who can reach a file, folder or site, and how', 'perm'],
      ['cpa', 'Effective Permissions by User', 'Everything one user can reach, and how', 'perm'],
      ['cpa', 'Effective Permissions by Mailbox', 'Who can open, read or send as each mailbox', 'perm'],
      ['risk', 'Users with Excessive Permissions', 'Access to sensitive data that has not been used in 180 days', 'exc'],
      ['risk', 'Inactive Users with Access to Sensitive Data', 'Stale accounts that can still reach sensitive data', 'exc'],
      ['risk', 'Open Shares with Sensitive Data', 'Open shares that hold classified files', 'open'],
      ['anom', 'Permission Anomaly Analysis', 'Permission changes that are unusual for who made them', 'chg'],
      ['cop', 'Sensitive Files Copilot Can Reach', 'Classified files that Microsoft 365 Copilot can surface', 'open'],
      ['cop', 'Copilot Users with Excessive Access', 'Copilot users who can reach more than their role needs', 'exc']
    ].map(([f, n, d, k], i) => ({ id: 'r' + i, f, n, d, k, pin: i === 7 || i === 15 }));
    const P = {
      chg: [['Object', 'Who', 'Change', 'When'], [['\\\\FS01\\Finance', 'Paul.Allen', '<span class="hi">Everyone: Full control</span>', 'Today 02:14'], ['Domain Admins', 'Lou.Bloom', 'Ash.Williams added', 'Yesterday'], ['\\\\FS01\\HR', 'Kelly.Maxwell', 'Inheritance broken', 'Mon 10:40'], ['Board site', 'svc-sp', 'Sharing link created', 'Mon 09:12']]],
      priv: [['User', 'Privilege', 'Granted via', 'Since'], [['Paul.Allen', '<span class="hi">Domain Admin</span>', 'IT Admins → Domain Admins', '2023'], ['Ash.Williams', 'Domain Admin', 'Direct', 'Yesterday'], ['svc-backup', 'Backup Operators', 'Direct', '2021'], ['Lou.Bloom', 'Account Operators', 'Helpdesk', '2024']]],
      perm: [['Who', 'Access', 'Granted via', 'Type'], [['Paul.Allen', '<span class="hi">Full control</span>', 'Domain Admins', 'Inherited'], ['Kelly.Maxwell', 'Modify', 'Finance Team', 'Inherited'], ['Neal.Gamby', 'Modify', 'Direct', 'Explicit'], ['Lee.Russell', 'Read', 'Everyone', 'Inherited']]],
      exc: [['User', 'Can reach', 'Last used', 'Access'], [['Lee.Russell', '\\\\FS01\\Finance', '<span class="hi">Never</span>', 'Modify'], ['Marty.Byrde', '\\\\FS01\\HR', '214 days', 'Full control'], ['Neal.Gamby', 'Board site', '190 days', 'Edit'], ['Justin.Hammer', '\\\\FS02\\Legal', 'Never', 'Read']]],
      open: [['Share', 'Opened to', 'Sensitive files', 'Found'], [['\\\\FS02\\Payroll$', '<span class="hi">Everyone</span>', '1,204', 'Today'], ['\\\\FS01\\Scans', 'Domain Users', '86', 'Mon'], ['\\\\FS03\\Temp', 'Everyone', '12', 'Last week'], ['\\\\FS01\\Archive', 'Authenticated Users', '340', 'Last week']]]
    };
    let folder = 'all', q = '', sel = null;
    const tree = $('#trTree'), rowsEl = $('#trRows'), drawer = $('#trDrawer'), toastEl = $('#trToast');
    const count = k => k === 'all' ? R.length : R.filter(r => r.f === k).length;
    tree.innerHTML = `<button type="button" data-f="all" aria-pressed="true"><span class="tile">${ic('folder')}</span>All reports <em>${count('all')}</em></button>` + Object.entries(F).map(([k, [n, i]]) => `<button type="button" data-f="${k}" aria-pressed="false"><span class="tile">${ic(i)}</span>${n} <em>${count(k)}</em></button>`).join('');
    const vis = () => R.filter(r => (folder === 'all' || r.f === folder) && (!q || `${r.n} ${r.d}`.toLowerCase().includes(q)));
    const pinBtn = r => `<button type="button" class="su-pin" data-pin="${r.id}" aria-pressed="${r.pin}" aria-label="${r.pin ? 'Unpin' : 'Pin'} ${esc(r.n)} ${r.pin ? 'from' : 'to'} My Lepide">${star}</button>`;
    function draw(anim) {
      const v = vis(), lim = tr.clientWidth < 600 ? 5 : 8;
      rowsEl.innerHTML = v.slice(0, lim).map((r, i) => `<tr tabindex="0" data-id="${r.id}" aria-label="${esc(r.n)}. Open preview." class="${r.id === sel ? 'sel ' : ''}${anim ? 'in' : ''}" style="--r:${i}"><td data-l="Report" title="${esc(r.n)}">${esc(r.n)}</td><td data-l="Description" title="${esc(r.d)}">${esc(r.d)}</td><td data-l="My Lepide" class="cx-hide-sm">${pinBtn(r)}</td></tr>`).join('');
      $('#trEmpty').hidden = !!v.length; $('#trEmpty').textContent = v.length ? '' : `No reports match "${q}".`;
      $('#trCount').textContent = plural(v.length, 'report');
      $('#trFoot').textContent = v.length > lim ? `Showing ${lim} of ${v.length}` : `Total records - ${v.length}`;
      const p = R.filter(r => r.pin).length; $('#trPinned').textContent = `${p} pinned to My Lepide`;
    }
    const kit = drawerKit(drawer, () => { const id = sel; sel = null; draw(); const row = $(`tr[data-id="${id}"]`, rowsEl); if (row) row.focus({ preventScroll: true }); });
    function openR(id, focus) {
      const r = R.find(x => x.id === id); if (!r) return; sel = id; draw();
      const [h, rows] = P[r.k];
      kit.open(`<div class="cx-dh"><h4>${esc(r.n)}</h4><button type="button" class="cx-x" data-close aria-label="Close preview">${ic('x')}</button></div>
        <div class="cx-db"><div class="cx-w4"><div><small>${ic('folder')}Folder</small><b>${esc(F[r.f][0])}</b></div><div><small>${ic('clock')}Last run</small><b>Today 06:00</b><span>Scheduled daily</span></div></div>
          <p style="font-size:13px">${esc(r.d)}.</p>
          <div><div class="su-sec">Preview</div><div class="su-prev"><table><tr>${h.map(x => `<th>${x}</th>`).join('')}</tr>${rows.map(rw => `<tr>${rw.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</table></div></div></div>
        <div class="cx-df"><button type="button" class="cx-btn" data-pinx="${r.id}">${star.replace('<svg', '<svg class="ic"')}${r.pin ? 'Unpin' : 'Pin to My Lepide'}</button><button type="button" class="cx-btn pri" data-run="${r.id}">${ic('refresh')}Run report</button></div>`, focus);
    }
    const togglePin = id => { const r = R.find(x => x.id === id); r.pin = !r.pin; toast(toastEl, r.pin ? `${r.n} pinned to My Lepide.` : `${r.n} removed from My Lepide.`); return r; };
    rowKeys(rowsEl, openR);
    rowsEl.addEventListener('click', e => {
      const b = e.target.closest('[data-pin]'); if (!b) return;
      togglePin(b.dataset.pin); draw(); if (sel === b.dataset.pin) openR(sel);
      const nb = $(`[data-pin="${b.dataset.pin}"]`, rowsEl); if (nb) { nb.focus({ preventScroll: true }); nb.classList.add('pop'); }
    });
    drawer.addEventListener('click', e => {
      if (e.target.closest('[data-close]')) return kit.close();
      const p = e.target.closest('[data-pinx]'); if (p) { togglePin(p.dataset.pinx); openR(p.dataset.pinx); $('[data-pinx]', drawer).focus(); return; }
      const run = e.target.closest('[data-run]'); if (run) toast(toastEl, `Report ready: ${R.find(x => x.id === run.dataset.run).n}.`);
    });
    tree.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      folder = b.dataset.f; $$('button', tree).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      $('#trName').textContent = folder === 'all' ? 'All reports' : F[folder][0];
      if (sel) { sel = null; drawer.classList.remove('open'); }
      draw(true);
    });
    $('#trQ').addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); draw(); });
    draw(true);
  }

  // ---------- 2 · effective permissions by object, user or mailbox ----------
  const ep = $('#epPanel');
  if (ep) {
    const M = {
      obj: { label: 'By object', head: ['User', 'Access', 'Granted via'], items: {
        '\\\\FS01\\Finance': [
          { w: 'Paul.Allen', a: 'Full control', via: ['Paul.Allen', 'IT Admins', 'Domain Admins'], priv: true, chg: { t: 'Paul.Allen was added to Domain Admins by Lou.Bloom', when: '2 days ago', to: 'Read' } },
          { w: 'Kelly.Maxwell', a: 'Modify', via: ['Kelly.Maxwell', 'Finance Team'] },
          { w: 'Neal.Gamby', a: 'Modify', via: ['Neal.Gamby'], chg: { t: 'Neal.Gamby was given Modify directly by svc-deploy', when: 'Yesterday 23:52', to: 'No access' } },
          { w: 'Lee.Russell', a: 'Read', via: ['Lee.Russell', 'Domain Users', 'Everyone'] }],
        '\\\\FS01\\HR': [
          { w: 'Marty.Byrde', a: 'Full control', via: ['Marty.Byrde', 'HR Admins'], priv: true },
          { w: 'Ash.Williams', a: 'Modify', via: ['Ash.Williams', 'HR Team'] },
          { w: 'svc-backup', a: 'Read', via: ['svc-backup', 'Backup Operators'], priv: true }],
        'Board site (SharePoint)': [
          { w: 'Justin.Hammer', a: 'Full control', via: ['Justin.Hammer', 'Site Owners'], priv: true },
          { w: 'Neal.Gamby', a: 'Edit', via: ['Neal.Gamby', 'Sharing link: Anyone in the company'], chg: { t: 'A sharing link for everyone in the company was created by Neal.Gamby', when: 'Mon 09:12', to: 'No access' } },
          { w: 'Kelly.Maxwell', a: 'Read', via: ['Kelly.Maxwell', 'Board Members'] }] } },
      user: { label: 'By user', head: ['Object', 'Access', 'Granted via'], items: {
        'Paul.Allen': [
          { w: 'Domain', a: 'Domain Admin', via: ['Paul.Allen', 'IT Admins', 'Domain Admins'], priv: true, chg: { t: 'IT Admins was nested in Domain Admins by Lou.Bloom', when: '2 days ago', to: 'Standard user' } },
          { w: '\\\\FS01\\Finance', a: 'Full control', via: ['Paul.Allen', 'IT Admins', 'Domain Admins'] },
          { w: 'CEO mailbox', a: 'Full access', via: ['Paul.Allen', 'Exchange Admins'], priv: true }],
        'Kelly.Maxwell': [
          { w: '\\\\FS01\\Finance', a: 'Modify', via: ['Kelly.Maxwell', 'Finance Team'] },
          { w: 'Board site (SharePoint)', a: 'Read', via: ['Kelly.Maxwell', 'Board Members'] }],
        'svc-backup': [
          { w: 'Every file server', a: 'Read', via: ['svc-backup', 'Backup Operators'], priv: true },
          { w: 'Domain', a: 'Password never expires', via: ['svc-backup'], chg: { t: 'Password never expires was set by Paul.Allen', when: 'Last week', to: 'Expires in 90 days' } }] } },
      mbx: { label: 'By mailbox', head: ['User', 'Access', 'Granted via'], items: {
        'CEO mailbox': [
          { w: 'Paul.Allen', a: 'Full access', via: ['Paul.Allen', 'Exchange Admins'], priv: true },
          { w: 'Ash.Williams', a: 'Send as', via: ['Ash.Williams'], chg: { t: 'Send as was granted to Ash.Williams by Paul.Allen', when: 'Today 08:31', to: 'No access' } },
          { w: 'Kelly.Maxwell', a: 'Read', via: ['Kelly.Maxwell', 'Executive Assistants'] }],
        'Finance shared mailbox': [
          { w: 'Kelly.Maxwell', a: 'Full access', via: ['Kelly.Maxwell', 'Finance Team'] },
          { w: 'Lee.Russell', a: 'Full access', via: ['Lee.Russell', 'Finance Team'] }] } }
    };
    let mode = 'obj', item = Object.keys(M.obj.items)[0], row = 0;
    const draw = focusSel => {
      const m = M[mode], rows = m.items[item], r = rows[row];
      ep.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>Effective permissions</h4><div class="cx-seg sp" role="group" aria-label="View">${Object.entries(M).map(([k, v]) => `<button type="button" data-m="${k}" aria-pressed="${k === mode}">${v.label}</button>`).join('')}</div></div>
        <div class="su-pick" role="group" aria-label="${mode === 'user' ? 'User' : mode === 'mbx' ? 'Mailbox' : 'Object'}">${Object.keys(m.items).map(k => `<button type="button" data-i="${esc(k)}" aria-pressed="${k === item}">${ic(mode === 'user' ? 'user' : mode === 'mbx' ? 'mail' : 'folder')}${esc(k)}</button>`).join('')}</div>
        <table class="cx-t ep-t"><thead><tr><th style="width:36%">${m.head[0]}</th><th style="width:30%">${m.head[1]}</th><th>${m.head[2]}</th></tr></thead><tbody>${rows.map((x, i) => `<tr tabindex="0" data-r="${i}" class="${i === row ? 'sel' : ''}" aria-label="${esc(x.w)}, ${esc(x.a)}. Show how."><td data-l="${m.head[0]}">${esc(x.w)}</td><td data-l="${m.head[1]}"><span class="cx-chip ${x.rev ? 'ok' : x.priv ? 'hi' : ''}">${esc(x.rev ? x.chg.to : x.a)}</span></td><td data-l="${m.head[2]}">${esc(x.via.length > 1 ? x.via[x.via.length - 1] : 'Direct')}</td></tr>`).join('')}</tbody></table>
        <div class="ep-path"><div class="su-sec">How ${esc(mode === 'user' ? item : r.w)} gets ${esc(r.a.toLowerCase())}${mode === 'user' ? ` on ${esc(r.w)}` : ''}</div>
          <div class="ep-flow">${r.via.map((v, i) => `<span style="--n:${i}">${ic(i ? 'users' : 'user')}${esc(v)}</span><i>→</i>`).join('')}<span class="end" style="--n:${r.via.length}">${ic(mode === 'user' ? 'folder' : mode === 'mbx' ? 'mail' : 'folder')}${esc(mode === 'user' ? r.w : item)}</span></div>
          ${r.chg ? `<div class="ep-chg"><span>${r.rev ? ic('check') + ' Reversed. Access is now <b>' + esc(r.chg.to) + '</b>.' : `<b>${esc(r.chg.t)}</b> · ${esc(r.chg.when)}`}</span>${r.rev ? '' : `<button type="button" class="cx-btn sm danger" data-rev>${ic('restore')}Reverse change</button>`}</div>` : `<div class="ep-chg"><span>No recent changes to this access.</span></div>`}
        </div></div>`;
      if (focusSel) { const t = $(focusSel, ep); if (t) t.focus(); }
    };
    ep.addEventListener('click', e => {
      const m = e.target.closest('[data-m]'); if (m) { mode = m.dataset.m; item = Object.keys(M[mode].items)[0]; row = 0; return draw(`[data-m="${mode}"]`); }
      const it = e.target.closest('[data-i]'); if (it) { item = it.dataset.i; row = 0; return draw(`[data-i="${CSS.escape(item)}"]`); }
      if (e.target.closest('[data-rev]')) { const r = M[mode].items[item][row]; r.rev = true; return draw(`tr[data-r="${row}"]`); }
      const tr = e.target.closest('tr[data-r]'); if (tr) { row = +tr.dataset.r; draw(`tr[data-r="${row}"]`); }
    });
    ep.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('tr[data-r]')) { e.preventDefault(); row = +e.target.dataset.r; draw(`tr[data-r="${row}"]`); } });
    draw();
  }

  // ---------- 3 · excessive permissions: access held but not used ----------
  const ex = $('#exPanel');
  if (ex) {
    const X = [
      ['Lee.Russell', '\\\\FS01\\Finance', 'Modify', 'Never used'],
      ['Marty.Byrde', '\\\\FS01\\HR\\Payroll', 'Full control', '214 days ago'],
      ['Neal.Gamby', 'Board site (SharePoint)', 'Edit', '190 days ago'],
      ['Justin.Hammer', '\\\\FS02\\Legal\\Contracts', 'Read', 'Never used'],
      ['Ash.Williams', '\\\\FS01\\Finance\\Budgets', 'Modify', '201 days ago'],
      ['Kelly.Maxwell', '\\\\FS02\\Projects\\M&A', 'Read', 'Never used']
    ].map(([u, f, a, l], i) => ({ i, u, f, a, l, on: i < 3, gone: false }));
    const draw = keep => {
      const left = X.filter(x => !x.gone), selN = left.filter(x => x.on).length;
      ex.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>Users with excessive permissions</h4><span class="cx-chip hi sp">${plural(left.length, 'permission')}</span></div>
        <div class="su-note">${ic('ai')}<span>Compared with 180 days of each user's activity. These users can reach sensitive data but have not used that access.</span></div>
        <div role="group" aria-label="Excessive permissions">${X.map(x => `<label class="ex-row${x.gone ? ' gone' : ''}"><input type="checkbox" data-x="${x.i}" ${x.on && !x.gone ? 'checked' : ''} ${x.gone ? 'disabled' : ''} aria-label="${esc(x.u)} on ${esc(x.f)}"><span><b>${esc(x.u)} · ${esc(x.a)}</b><small>${esc(x.f)}</small></span><em>${x.gone ? '<b>Revoked</b>' : `Last used<br><b>${esc(x.l)}</b>`}</em></label>`).join('')}</div>
        <div class="ex-act"><label><input type="checkbox" id="exAll" ${left.length && selN === left.length ? 'checked' : ''} ${left.length ? '' : 'disabled'}> Select all</label><span style="display:flex;gap:8px">${X.some(x => x.gone) ? `<button type="button" class="cx-btn sm" id="exUndo">${ic('restore')}Undo</button>` : ''}<button type="button" class="cx-btn sm danger" id="exGo" ${selN ? '' : 'disabled'}>${ic('lock')}Revoke ${selN ? plural(selN, 'permission') : 'selected'}</button></span></div></div>`;
      $('#exCount').innerHTML = left.length ? `<b>${left.length}</b> excessive permissions left to revoke` : '<b>0</b> excessive permissions. Zero trust, one step closer.';
      if (keep) { const t = $(keep, ex); if (t) t.focus(); }
    };
    ex.addEventListener('change', e => {
      if (e.target.id === 'exAll') { X.forEach(x => { if (!x.gone) x.on = e.target.checked; }); return draw('#exAll'); }
      const c = e.target.closest('[data-x]'); if (c) { X[+c.dataset.x].on = c.checked; draw(`[data-x="${c.dataset.x}"]`); }
    });
    ex.addEventListener('click', e => {
      if (e.target.closest('#exGo')) { X.forEach(x => { if (x.on && !x.gone) x.gone = true; }); draw('#exUndo'); }
      if (e.target.closest('#exUndo')) { X.forEach(x => { x.gone = false; x.on = false; }); X.slice(0, 3).forEach(x => x.on = true); draw('#exGo'); }
    });
    draw();
  }

  // ---------- 4 · auto share discovery ----------
  const sh = $('#shPanel');
  if (sh) {
    const S = [
      { p: '\\\\FS01\\Projects', who: 'Projects Team', open: false, files: 0 },
      { p: '\\\\FS01\\Scans', who: 'Domain Users', open: true, files: 86 },
      { p: '\\\\FS01\\IT Tools', who: 'IT Team', open: false, files: 0 }
    ];
    const BASE = S.length;
    const NEW = [
      { p: '\\\\FS02\\Payroll$', who: 'Everyone', open: true, files: 1204 },
      { p: '\\\\FS03\\Marketing', who: 'Marketing Team', open: false, files: 0 },
      { p: '\\\\FS04\\Temp', who: 'Everyone', open: true, files: 12 }
    ];
    let scanning = false, found = 0, timers = [];
    const row = (s, i) => `<div class="sh-row ${s.fixed ? 'fixed' : s.open ? 'open' : ''}${s.isNew ? ' new' : ''}" data-s="${i}"><i>${ic(s.fixed ? 'check' : s.open ? 'alert' : 'folder')}</i><span><b>${esc(s.p)}</b><small>${s.fixed ? `Closed: access limited to ${esc(s.limit)}` : `Shared with ${esc(s.who)}${s.files ? ` · ${plural(s.files, 'sensitive file')}` : ''}`}</small></span><span class="acts">${s.fixed ? '<span class="cx-chip ok">Closed</span>' : s.open ? `<span class="cx-chip hi">Open</span><button type="button" class="cx-btn sm" data-close-share="${i}">${ic('lock')}Close share</button>` : '<span class="cx-chip">Restricted</span>'}</span></div>`;
    const draw = (prog, msg, keep) => {
      const openN = S.filter(s => s.open && !s.fixed).length;
      sh.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>Share discovery</h4><span class="cx-chip ${openN ? 'hi' : 'ok'}">${openN ? plural(openN, 'open share') : 'No open shares'}</span><button type="button" class="cx-btn sm pri sp" id="shRun" ${scanning ? 'disabled' : ''}>${ic('search')}${scanning ? 'Discovering…' : found >= NEW.length ? 'Run again' : 'Run discovery'}</button></div>
        <div class="sh-scan"><div class="su-bar"><i style="--w:${prog || 0}%"></i></div><small>${esc(msg || `${S.length} shares known`)}</small></div>
        <div>${S.map(row).join('')}</div></div>${toastBox()}`;
      S.forEach(s => s.isNew = false);
      if (keep) { const t = $(keep, sh); if (t) t.focus(); }
    };
    const run = () => {
      if (scanning) return;
      if (found >= NEW.length) { S.splice(BASE); found = 0; }
      scanning = true; timers.forEach(clearTimeout); timers = [];
      const servers = ['FS01', 'FS02', 'FS03', 'FS04'];
      servers.forEach((sv, k) => timers.push(later(() => {
        if (k > 0 && NEW[k - 1]) { S.push({ ...NEW[k - 1], isNew: true, fixed: false }); found++; }
        draw(((k + 1) / servers.length) * 100, `Checking ${sv}…`);
      }, k * 700)));
      timers.push(later(() => { scanning = false; draw(100, `${plural(found, 'new share')} found`, '#shRun'); toast($('.cx-toast', sh), `${plural(S.filter(s => s.open && !s.fixed).length, 'open share')} need attention.`); }, servers.length * 700));
    };
    sh.addEventListener('click', e => {
      if (e.target.closest('#shRun')) return run();
      const c = e.target.closest('[data-close-share]');
      if (c) { const s = S[+c.dataset.closeShare]; s.fixed = true; s.limit = s.p.includes('Payroll') ? 'Payroll Team' : s.p.includes('Scans') ? 'Scanner Operators' : 'IT Team'; draw(100, `${s.p} closed`, '#shRun'); toast($('.cx-toast', sh), `${s.p} is no longer open to ${s.who}.`); }
    });
    draw();
  }

  /* =====================================================================================
     LEPIDE IDENTIFY
     ===================================================================================== */
  const TAGC = { PII: 'hi', PCI: 'med', HIPAA: 'ok', GDPR: 'info', Legal: 'info', Financial: 'med' };
  const tagChip = t => `<span class="cx-chip ${TAGC[t] || ''}">${t}</span>`;

  // ---------- 1 · classified files, with new files classified as they are created ----------
  const id = $('#idApp');
  if (id) {
    const TAGS = { PII: 'user', PCI: 'key', HIPAA: 'shield', GDPR: 'globe', Legal: 'clipboard', Financial: 'dashboards' };
    const FILES = [
      { n: 'Payroll March.xlsx', p: '\\\\FS01\\Finance\\Payroll', t: ['PII', 'Financial'], r: 'High', m: [['National insurance number', 412], ['Bank account (IBAN)', 398], ['Full name', 394]], who: ['Finance Team', 'Payroll Team', 'Domain Admins'] },
      { n: 'Card refunds.csv', p: '\\\\FS02\\Shared\\Customer Service', t: ['PCI'], r: 'High', m: [['Card number', 388], ['Expiry date', 388]], who: ['Everyone'] },
      { n: 'Patient list.docx', p: 'SharePoint › Occupational Health', t: ['HIPAA', 'PII'], r: 'High', m: [['NHS number', 96], ['Health terms', 41], ['Date of birth', 96]], who: ['OH Nurses', 'HR Admins'] },
      { n: 'Supplier NDA.pdf', p: '\\\\FS02\\Legal\\Contracts', t: ['Legal'], r: 'Medium', m: [['Non-disclosure terms', 12]], who: ['Legal Team'] },
      { n: 'EU customers.xlsx', p: 'OneDrive › Kelly.Maxwell', t: ['GDPR', 'PII'], r: 'High', m: [['Email address', 2210], ['Phone number', 1902]], who: ['Kelly.Maxwell', 'Sharing link: anyone with the link'] },
      { n: 'Board pack Q3.pptx', p: 'SharePoint › Board', t: ['Financial', 'Legal'], r: 'Medium', m: [['Unpublished results', 8], ['Confidential marking', 3]], who: ['Board Members'] },
      { n: 'Offer letter – J Hammer.docx', p: '\\\\FS01\\HR\\Recruitment', t: ['PII'], r: 'Medium', m: [['Full name', 4], ['Salary', 2]], who: ['HR Team'] }
    ];
    const NEWF = [
      { n: 'New starters.xlsx', p: '\\\\FS01\\HR', t: ['PII'], r: 'High', m: [['National insurance number', 42], ['Home address', 42]], who: ['HR Team'] },
      { n: 'Expenses April.csv', p: '\\\\FS01\\Finance', t: ['PCI', 'Financial'], r: 'High', m: [['Card number', 64]], who: ['Finance Team'] },
      { n: 'Settlement agreement.docx', p: '\\\\FS02\\Legal', t: ['Legal', 'PII'], r: 'Medium', m: [['Privileged marking', 2], ['Full name', 6]], who: ['Legal Team'] },
      { n: 'Clinic referrals.pdf', p: 'SharePoint › Occupational Health', t: ['HIPAA'], r: 'High', m: [['Health terms', 18]], who: ['OH Nurses'] }
    ];
    const RC = { High: 'hi', Medium: 'med', Low: 'ok' };
    let uid = 0, nextI = 0; const now = Date.now();
    let log = FILES.map((f, i) => ({ ...f, id: 'f' + ++uid, at: new Date(now - (i + 1) * 3.1e6) }));
    let tag = 'all', q = '', sel = null, liveOn = true, inView = false, hover = false, liveT = 0;
    const tree = $('#idTree'), rowsEl = $('#idRows'), drawer = $('#idDrawer'), toastEl = $('#idToast');
    tree.innerHTML = `<button type="button" data-t="all" aria-pressed="true"><span class="tile">${ic('identify')}</span>All sensitive data <em></em></button>` + Object.entries(TAGS).map(([k, i]) => `<button type="button" data-t="${k}" aria-pressed="false"><span class="tile">${ic(i)}</span>${k} <em></em></button>`).join('');
    const vis = () => log.filter(f => (tag === 'all' || f.t.includes(tag)) && (!q || `${f.n} ${f.p} ${f.t.join(' ')}`.toLowerCase().includes(q)));
    function draw(mode) {
      const v = vis().slice(0, id.clientWidth < 600 ? 4 : 7);
      $$('button', tree).forEach(b => { $('em', b).textContent = b.dataset.t === 'all' ? log.length : log.filter(f => f.t.includes(b.dataset.t)).length; });
      rowsEl.innerHTML = v.map((f, i) => `<tr tabindex="0" data-id="${f.id}" aria-label="${esc(f.n)}, ${f.t.join(' and ')}, ${f.r} risk. Open details." class="${f.id === sel ? 'sel ' : ''}${mode === 'all' ? 'in ' : ''}${mode === f.id ? 'in fresh' : ''}" style="--r:${i}">
        <td data-l="File" title="${esc(f.n)}"><span>${esc(f.n)}</span></td><td data-l="Location" title="${esc(f.p)}">${esc(f.p)}</td><td data-l="Tags"><span class="cx-tags-s">${f.t.map(tagChip).join('')}</span></td><td data-l="Risk"><span class="cx-chip ${f.rev ? 'ok' : RC[f.r]}">${f.rev ? 'Reviewed' : f.r}</span></td></tr>`).join('');
      const tot = vis().length;
      $('#idEmpty').hidden = !!tot; $('#idEmpty').textContent = tot ? '' : `No files match "${q}".`;
      $('#idCount').textContent = plural(tot, 'file');
      $('#idFoot').textContent = `Total files: ${tot}`;
    }
    const kit = drawerKit(drawer, () => { const k = sel; sel = null; draw(); const row = $(`tr[data-id="${k}"]`, rowsEl); if (row) row.focus({ preventScroll: true }); });
    function openF(k, focus) {
      const f = log.find(x => x.id === k); if (!f) return; sel = k; draw();
      kit.open(`<div class="cx-dh"><h4>${esc(f.n)}</h4><button type="button" class="cx-x" data-close aria-label="Close details">${ic('x')}</button></div>
        <div class="cx-db"><div class="cx-w4"><div><small>${ic('folder')}Where</small><b>${esc(f.p)}</b></div><div><small>${ic('alert')}Risk</small><b>${f.r}</b><span>${f.t.join(', ')}</span></div><div><small>${ic('clock')}Classified</small><b>${stamp(f.at)}</b><span>${f.live ? 'At the point of creation' : 'On the last change'}</span></div><div><small>${ic('identify')}Tags</small><span class="cx-tags-s" style="margin-top:4px">${f.t.map(tagChip).join('')}</span></div></div>
          <div><div class="su-sec">What was found</div><div class="pc-m">${f.m.map(([a, n]) => `<div><b>${esc(a)}</b><span>${n.toLocaleString('en-GB')} matches</span></div>`).join('')}</div></div>
          <div><div class="su-sec">Who can open it</div><div class="dt-resp">${f.who.map(w => `<div style="background:var(--surface-2);color:var(--ink)">${ic(/Everyone|anyone/i.test(w) ? 'alert' : 'users')}${esc(w)}</div>`).join('')}</div></div></div>
        <div class="cx-df"><a class="cx-btn" href="lepide-trust.html#analyze">${ic('trust')}Check access in Trust</a>${f.rev ? '' : `<button type="button" class="cx-btn pri" data-rev="${f.id}">${ic('check')}Mark reviewed</button>`}</div>`, focus);
    }
    rowKeys(rowsEl, openF);
    drawer.addEventListener('click', e => {
      if (e.target.closest('[data-close]')) return kit.close();
      const r = e.target.closest('[data-rev]'); if (r) { const f = log.find(x => x.id === r.dataset.rev); f.rev = true; openF(f.id); toast(toastEl, `${f.n} marked as reviewed.`); }
    });
    tree.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      tag = b.dataset.t; $$('button', tree).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      $('#idName').textContent = tag === 'all' ? 'All sensitive data' : `${tag} data`;
      $('#idDesc').textContent = tag === 'all' ? 'Files classified across your file servers and cloud platforms, newest first.' : `Files tagged ${tag}, newest first.`;
      if (sel) { sel = null; drawer.classList.remove('open'); }
      draw('all');
    });
    $('#idQ').addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); draw(); });
    const liveBtn = $('#idLive');
    const push = () => { const b = NEWF[nextI++ % NEWF.length]; const f = { ...b, id: 'f' + ++uid, at: new Date(), live: true }; log.unshift(f); if (log.length > 30) log.pop(); draw(f.id); };
    const syncLive = () => {
      const go = liveOn && inView && !hover && !sel && motionOn();
      if (go && !liveT) liveT = setInterval(push, 5200);
      else if (!go && liveT) { clearInterval(liveT); liveT = 0; }
    };
    const res = $('.cx-res', id), hold = v => () => { hover = v; syncLive(); };
    res.addEventListener('pointerenter', hold(true)); res.addEventListener('pointerleave', hold(false));
    res.addEventListener('focusin', hold(true)); res.addEventListener('focusout', hold(false));
    liveBtn.addEventListener('click', () => { liveOn = !liveOn; liveBtn.setAttribute('aria-pressed', String(liveOn)); $('span', liveBtn).textContent = liveOn ? 'Classifying' : 'Paused'; syncLive(); });
    if (!motionOn()) { liveOn = false; liveBtn.setAttribute('aria-pressed', 'false'); $('span', liveBtn).textContent = 'Paused'; }
    addEventListener('lp-motion-change', syncLive);
    new MutationObserver(syncLive).observe(drawer, { attributes: true, attributeFilter: ['class'] });
    if ('IntersectionObserver' in window) new IntersectionObserver(es => { inView = es[0].isIntersecting; syncLive(); }, { threshold: .35 }).observe(id);
    draw('all');
  }

  // ---------- 2 · classify at the point of creation: type, and it tags ----------
  const pc = $('#pcPanel');
  if (pc) {
    const luhn = s => { const d = s.replace(/\D/g, ''); let sum = 0; for (let i = 0; i < d.length; i++) { let n = +d[d.length - 1 - i]; if (i % 2) { n *= 2; if (n > 9) n -= 9; } sum += n; } return d.length >= 13 && sum % 10 === 0; };
    const PAT = [
      { k: 'Email address', t: 'PII', c: '', re: /[\w.+-]+@[\w-]+\.[\w.]+/g },
      { k: 'National insurance number', t: 'PII', c: '', re: /\b[A-Z]{2} ?\d{2} ?\d{2} ?\d{2} ?[A-D]\b/gi },
      { k: 'Social security number', t: 'PII', c: '', re: /\b\d{3}-\d{2}-\d{4}\b/g },
      { k: 'Card number', t: 'PCI', c: 'pci', re: /\b(?:\d[ -]?){12,15}\d\b/g, ok: luhn },
      { k: 'Bank account (IBAN)', t: 'Financial', c: 'pci', re: /\b[A-Z]{2}\d{2} ?[A-Z]{4}(?: ?\d{4}){3} ?\d{2}\b/g },
      { k: 'NHS number', t: 'HIPAA', c: 'hip', re: /\b\d{3} \d{3} \d{4}\b/g },
      { k: 'Health terms', t: 'HIPAA', c: 'hip', re: /\b(?:diagnosis|patient|prescription|medical)\b/gi },
      { k: 'Confidential marking', t: 'Legal', c: 'leg', re: /\b(?:confidential|privileged|non-disclosure)\b/gi }
    ];
    const SAMPLE = 'New starter: Maria Lopez\nEmail: maria.lopez@example.com\nNational insurance: QQ 12 34 56 C\nSalary paid to GB29 NWBK 6016 1331 9268 19\nCorporate card: 4111 1111 1111 1111\nConfidential: do not share outside HR.';
    pc.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>New document</h4><span class="cx-chip info sp">On the fly classification</span></div>
      <div class="pc-doc"><div class="pc-bar">${ic('file-search')}<b>New starter form.docx</b><span>\\\\FS01\\HR</span><span id="pcTime"></span></div>
        <div class="pc-ed"><div class="pc-hl" id="pcHl" aria-hidden="true"></div><textarea id="pcTx" spellcheck="false" aria-label="Document text. Lepide Identify classifies it as you type." aria-describedby="pcTags">${esc(SAMPLE)}</textarea></div></div>
      <div class="pc-out"><div><div class="su-sec">Classification</div><div class="pc-tags" id="pcTags" aria-live="polite"></div></div><div class="pc-risk"><small>Risk</small><b id="pcRisk"></b></div><div class="pc-m" id="pcM"></div></div>
      <div style="display:flex;gap:8px;padding:0 18px 18px"><button type="button" class="cx-btn sm" id="pcClear">${ic('x')}Clear</button><button type="button" class="cx-btn sm" id="pcSample">${ic('restore')}Sample text</button></div></div>`;
    const tx = $('#pcTx'), hl = $('#pcHl');
    let prev = new Set();
    const run = () => {
      const s = tx.value, hits = [];
      PAT.forEach(p => { p.re.lastIndex = 0; let m; while ((m = p.re.exec(s))) { if (p.ok && !p.ok(m[0])) continue; hits.push({ a: m.index, b: m.index + m[0].length, p }); } });
      hits.sort((x, y) => x.a - y.a || y.b - x.b);
      const keep = []; let end = -1; hits.forEach(h => { if (h.a >= end) { keep.push(h); end = h.b; } });
      let out = '', at = 0; keep.forEach(h => { out += esc(s.slice(at, h.a)) + `<mark class="${h.p.c}">${esc(s.slice(h.a, h.b))}</mark>`; at = h.b; });
      hl.innerHTML = out + esc(s.slice(at)) + '\n';
      const by = {}; keep.forEach(h => { by[h.p.k] = by[h.p.k] || { n: 0, t: h.p.t }; by[h.p.k].n++; });
      const tags = [...new Set(keep.map(h => h.p.t))];
      $('#pcTags').innerHTML = tags.length ? tags.map(t => `<span class="cx-chip ${TAGC[t]}${prev.has(t) ? '' : ' new'}">${t}</span>`).join('') : '<span class="none">Not sensitive. No tags applied.</span>';
      prev = new Set(tags);
      const sc = keep.reduce((a, h) => a + ({ PCI: 3, PII: 2, Financial: 2, HIPAA: 3, Legal: 1 }[h.p.t] || 1), 0);
      const r = sc >= 6 ? ['High', 'hi'] : sc >= 2 ? ['Medium', 'med'] : sc ? ['Low', 'ok'] : ['None', 'ok'];
      $('#pcRisk').textContent = r[0]; $('#pcRisk').className = r[1];
      $('#pcM').innerHTML = Object.entries(by).map(([k, v]) => `<div><b>${esc(k)}</b><span>${v.t} · ${v.n} ${v.n === 1 ? 'match' : 'matches'}</span></div>`).join('');
      $('#pcTime').textContent = tags.length ? 'Classified in 0.2 s' : '';
    };
    tx.addEventListener('input', run);
    tx.addEventListener('scroll', () => { hl.scrollTop = tx.scrollTop; });
    $('#pcClear').addEventListener('click', () => { tx.value = ''; run(); tx.focus(); });
    $('#pcSample').addEventListener('click', () => { tx.value = SAMPLE; run(); tx.focus(); });
    run();
  }

  // ---------- 3 · DSAR: combine values to cut false positives ----------
  const ds = $('#dsPanel');
  if (ds) {
    const V = { name: ['Name', 'Maria Lopez'], email: ['Email', 'maria.lopez@example.com'], ni: ['NI number', 'QQ 12 34 56 C'], phone: ['Phone', '07700 900123'] };
    const D = [
      ['New starter form.docx', '\\\\FS01\\HR', 'doc', ['name', 'email', 'ni', 'phone']],
      ['Payroll March.xlsx', '\\\\FS01\\Finance', 'doc', ['name', 'ni']],
      ['Maria Lopez – appraisal.pdf', '\\\\FS01\\HR\\Reviews', 'pdf', ['name', 'email']],
      ['Expenses Q1.xlsx', '\\\\FS01\\Finance', 'doc', ['name', 'email']],
      ['Team contacts.csv', '\\\\FS02\\Shared', 'csv', ['name', 'email', 'phone']],
      ['Interview notes – M Lopez.docx', '\\\\FS01\\HR\\Recruitment', 'doc', ['name']],
      ['Lopez Holdings invoice.pdf', '\\\\FS02\\Finance\\AP', 'pdf', ['name']],
      ['Marketing list.csv', '\\\\FS02\\Marketing', 'csv', ['email']],
      ['Visitor log.xlsx', '\\\\FS02\\Facilities', 'doc', ['name', 'phone']]
    ].map(([n, p, k, has]) => ({ n, p, k, has }));
    const st = { on: new Set(['name', 'email']), all: true, type: 'all', when: 'now', ran: false, busy: false };
    const draw = keep => {
      const sel = [...st.on];
      const pool = D.filter(f => st.type === 'all' || f.k === st.type);
      const rows = pool.filter(f => sel.some(k => f.has.includes(k))).map(f => ({ ...f, hit: sel.filter(k => f.has.includes(k)).length }));
      rows.forEach(f => { f.fp = st.all && f.hit < sel.length; });
      rows.sort((a, b) => a.fp - b.fp || b.hit - a.hit);
      const real = rows.filter(f => !f.fp).length;
      ds.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>eDiscovery search</h4><span class="cx-chip info sp">Windows File Servers</span></div>
        <div class="ds-form"><div class="su-sec" style="margin:0">Search for any of these values</div>
          <div class="su-pick" style="padding:0" role="group" aria-label="Values to search for">${Object.entries(V).map(([k, [l, v]]) => `<button type="button" data-v="${k}" aria-pressed="${st.on.has(k)}">${ic(st.on.has(k) ? 'check' : 'user')}${l}: ${esc(v)}</button>`).join('')}</div>
          <div class="ds-opts"><label><input type="checkbox" id="dsAll" ${st.all ? 'checked' : ''}> Match all values</label>
            <select id="dsType" aria-label="File types"><option value="all"${st.type === 'all' ? ' selected' : ''}>All file types</option><option value="doc"${st.type === 'doc' ? ' selected' : ''}>Office documents</option><option value="pdf"${st.type === 'pdf' ? ' selected' : ''}>PDF</option><option value="csv"${st.type === 'csv' ? ' selected' : ''}>CSV</option></select>
            <select id="dsWhen" aria-label="When to run"><option value="now"${st.when === 'now' ? ' selected' : ''}>Run now</option><option value="daily"${st.when === 'daily' ? ' selected' : ''}>Every day at 02:00</option><option value="weekly"${st.when === 'weekly' ? ' selected' : ''}>Every Monday at 02:00</option></select>
            <button type="button" class="cx-btn sm pri" id="dsRun" ${sel.length && !st.busy ? '' : 'disabled'}>${ic(st.when === 'now' ? 'search' : 'calendar')}${st.busy ? 'Searching…' : st.when === 'now' ? 'Run search' : 'Schedule search'}</button></div></div>
        <div class="ds-res">${!st.ran ? `<div class="sh-empty">${st.busy ? 'Scanning 4 file servers…' : 'Pick the values, then run the search.'}</div>` : rows.length ? `<table class="cx-t"><thead><tr><th style="width:44%">File</th><th>Location</th><th style="width:110px">Matches</th></tr></thead><tbody>${rows.map((f, i) => `<tr class="in${f.fp ? ' fp' : ''}" style="--r:${i}"><td data-l="File" title="${esc(f.n)}">${esc(f.n)}</td><td data-l="Location">${esc(f.p)}</td><td data-l="Matches">${f.fp ? `<span class="cx-chip">${f.hit} of ${sel.length}: skipped</span>` : `<span class="cx-chip ok">${f.hit} of ${sel.length}</span>`}</td></tr>`).join('')}</tbody></table>` : '<div class="sh-empty">No files hold these values.</div>'}</div>${toastBox()}</div>`;
      $('#dsCount').innerHTML = st.ran ? `<b>${real}</b> files to include in the response${st.all && rows.length > real ? ` · <b>${rows.length - real}</b> false positives skipped` : ''}` : '<b>4</b> file servers ready to search';
      if (keep) { const t = $(keep, ds); if (t) t.focus(); }
    };
    ds.addEventListener('click', e => {
      const v = e.target.closest('[data-v]');
      if (v) { const k = v.dataset.v; st.on.has(k) ? st.on.delete(k) : st.on.add(k); return draw(`[data-v="${k}"]`); }
      if (e.target.closest('#dsRun')) {
        if (st.when !== 'now') { toast($('.cx-toast', ds), `Search scheduled ${st.when === 'daily' ? 'every day' : 'every Monday'} at 02:00.`); return; }
        st.busy = true; st.ran = false; draw();
        later(() => { st.busy = false; st.ran = true; draw('#dsRun'); }, 900);
      }
    });
    ds.addEventListener('change', e => {
      if (e.target.id === 'dsAll') { st.all = e.target.checked; draw('#dsAll'); }
      if (e.target.id === 'dsType') { st.type = e.target.value; draw('#dsType'); }
      if (e.target.id === 'dsWhen') { st.when = e.target.value; draw('#dsWhen'); }
    });
    draw();
  }

  /* =====================================================================================
     LEPIDE PROTECT
     ===================================================================================== */
  // ---------- 1 · policy management (tabs and columns follow the console's Policy Management screen) ----------
  const pm = $('#pmApp');
  if (pm) {
    const PO = {
      ad: [
        ['Disable inactive users', 'Disables user accounts with no logon in 90 days', true, 'Today 02:00', 'Every day', 'All domains', '14 accounts disabled'],
        ['Delete disabled users', 'Deletes accounts that have been disabled for 30 days', false, '12 days ago', 'Every week', 'All domains', '6 accounts deleted'],
        ['Move stale users to quarantine', 'Moves inactive accounts to the Quarantine OU', true, 'Yesterday', 'Every day', 'LPDE4.local', '9 accounts moved'],
        ['Remove inactive computers', 'Disables computer accounts with no logon in 120 days', true, 'Today 03:00', 'Every week', 'All domains', '22 computers disabled'],
        ['Remove disabled users from groups', 'Takes disabled accounts out of every group', false, '3 weeks ago', 'On demand', 'All domains', '31 memberships removed'],
        ['Reset passwords that never expire', 'Clears password-never-expires on user accounts', true, 'Mon 02:00', 'Every month', 'LPDE4.local', '4 accounts updated']],
      perm: [
        ['Revoke unused permissions', 'Revokes access not used in 180 days on sensitive folders', true, 'Today 01:00', 'Every week', 'All file servers', '86 permissions revoked'],
        ['Remove Everyone from shares', 'Replaces Everyone with the folder owner group', true, 'Yesterday', 'Every day', 'All file servers', '3 shares closed'],
        ['Revoke direct user permissions', 'Moves direct permissions onto groups', false, '2 weeks ago', 'On demand', '\\\\FS01', '17 permissions moved'],
        ['Remove access for leavers', 'Revokes every permission held by leavers', true, 'Today 06:00', 'Every day', 'All data sources', '2 leavers cleaned up'],
        ['Revoke stale group access', 'Removes groups that no member has used in 180 days', false, 'Last month', 'Every month', 'SharePoint Online', '12 groups removed'],
        ['Remove external sharing', 'Removes sharing links to people outside the company', true, 'Mon 04:00', 'Every week', 'SharePoint Online', '41 links removed']]
    };
    const L = {}; Object.entries(PO).forEach(([k, rows]) => { L[k] = rows.map(([n, d, on, last, sch, sc, res], i) => ({ id: `${k}${i}`, n, d, on, last, sch, sc, res })); });
    let tab = 'ad', q = '', sel = null;
    const rowsEl = $('#pmRows'), drawer = $('#pmDrawer'), toastEl = $('#pmToast');
    const all = () => [...L.ad, ...L.perm];
    const vis = () => L[tab].filter(p => !q || `${p.n} ${p.d}`.toLowerCase().includes(q));
    function draw(anim) {
      const v = vis();
      rowsEl.innerHTML = v.map((p, i) => `<tr tabindex="0" data-id="${p.id}" class="pm-row ${p.id === sel ? 'sel ' : ''}${anim ? 'in' : ''}" style="--r:${i}" aria-label="${esc(p.n)}, ${p.on ? 'active' : 'inactive'}. Open details."><td data-l="Policy" title="${esc(p.n)}">${esc(p.n)}</td><td data-l="Description" title="${esc(p.d)}">${esc(p.d)}</td><td data-l="Last run" class="cx-hide-sm">${esc(p.last)}</td><td data-l="Active"><button class="sw" type="button" role="switch" aria-checked="${p.on}" aria-label="${esc(p.n)} active" data-sw="${p.id}"></button></td></tr>`).join('');
      $('#pmEmpty').hidden = !!v.length; $('#pmEmpty').textContent = v.length ? '' : `No policies match "${q}".`;
      $('#pmCount').textContent = plural(v.length, 'policy', 'policies');
      $('#pmFoot').textContent = `${L[tab].filter(p => p.on).length} of ${L[tab].length} active`;
      $$('#pmSeg button').forEach(b => { b.textContent = `${b.dataset.k === 'ad' ? 'AD Cleaner' : 'Permission'} ${L[b.dataset.k].length}`; });
    }
    const kit = drawerKit(drawer, () => { const k = sel; sel = null; draw(); const row = $(`tr[data-id="${k}"]`, rowsEl); if (row) row.focus({ preventScroll: true }); });
    function openP(k, focus) {
      const p = all().find(x => x.id === k); if (!p) return; sel = k; draw();
      kit.open(`<div class="cx-dh"><h4>${esc(p.n)}</h4><button type="button" class="cx-x" data-close aria-label="Close details">${ic('x')}</button></div>
        <div class="cx-db"><p style="font-size:13px">${esc(p.d)}.</p><div class="cx-w4"><div><small>${ic('check')}Status</small><b>${p.on ? 'Active' : 'Inactive'}</b></div><div><small>${ic('calendar')}Schedule</small><b>${esc(p.sch)}</b></div><div><small>${ic('server')}Scope</small><b>${esc(p.sc)}</b></div><div><small>${ic('clock')}Last run</small><b>${esc(p.last)}</b></div></div>
          <div><div class="su-sec">Last result</div><div class="dt-resp"><div>${ic('check')}${esc(p.res)}</div></div></div>
          <div class="su-note" style="margin:0">${ic('restore')}<span>Every change a policy makes is audited, so you can see and reverse it in Lepide Auditor.</span></div></div>
        <div class="cx-df"><button type="button" class="cx-btn" data-close>Close</button><button type="button" class="cx-btn pri" data-run="${p.id}">${ic('refresh')}Run now</button></div>`, focus);
    }
    rowKeys(rowsEl, openP);
    rowsEl.addEventListener('click', e => {
      const s = e.target.closest('[data-sw]'); if (!s) return;
      const p = all().find(x => x.id === s.dataset.sw); p.on = !p.on; draw(); if (sel === p.id) openP(p.id);
      $(`[data-sw="${p.id}"]`, rowsEl).focus(); toast(toastEl, `${p.n} is now ${p.on ? 'active' : 'inactive'}.`);
    });
    drawer.addEventListener('click', e => {
      if (e.target.closest('[data-close]')) return kit.close();
      const r = e.target.closest('[data-run]'); if (r) { const p = all().find(x => x.id === r.dataset.run); p.last = 'Just now'; openP(p.id); $('[data-run]', drawer).focus(); toast(toastEl, `${p.n} ran: ${p.res}.`); }
    });
    $('#pmSeg').addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      tab = b.dataset.k; $$('#pmSeg button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      $('#pmName').textContent = tab === 'ad' ? 'AD Cleaner policies' : 'Permission policies';
      if (sel) { sel = null; drawer.classList.remove('open'); }
      draw(true);
    });
    $('#pmQ').addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); draw(); });
    draw(true);
  }

  // ---------- 2 · granted against used, then revoke the difference ----------
  const rr = $('#rrPanel');
  if (rr) {
    const FO = [['\\\\FS01\\Finance', 214, 18], ['\\\\FS01\\HR', 96, 11], ['\\\\FS02\\Projects', 142, 63], ['\\\\FS02\\Legal', 58, 9]].map(([n, g, u]) => ({ n, g, u, done: false }));
    let cur = 0;
    const draw = keep => {
      const f = FO[cur], have = f.done ? f.u : f.g, ex = have - f.u, max = 214;
      rr.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>Least privileges by shared folder</h4><span class="cx-chip ${FO.every(x => x.done) ? 'ok' : 'info'} sp">${FO.filter(x => x.done).length} of ${FO.length} cleaned up</span></div>
        <div class="su-pick" role="group" aria-label="Shared folder">${FO.map((x, i) => `<button type="button" data-f="${i}" aria-pressed="${i === cur}">${ic(x.done ? 'check' : 'folder')}${esc(x.n)}</button>`).join('')}</div>
        <div class="rr-sum"><div><small>Have access</small><b>${have}</b></div><div><small>Use it</small><b>${f.u}</b></div><div><small>Excessive</small><b class="${ex ? 'hi' : 'ok'}">${ex}</b></div></div>
        ${FO.map((x, i) => { const h = x.done ? x.u : x.g; return `<div class="rr-row"${i === cur ? ' style="background:var(--brand-50)"' : ''}><b>${esc(x.n)}</b><em>${x.u} of ${h} use it</em><div class="su-bar" role="img" aria-label="${h} users have access, ${x.u} use it"><i class="g" style="--w:${h / max * 100}%"></i><i class="u" style="--w:${x.u / max * 100}%"></i></div></div>`; }).join('')}
        <div class="rr-key"><span><i></i>Users who use their access</span><span><i class="g"></i>Access granted but never used</span></div>
        <div class="rr-go">${f.done ? `<button type="button" class="cx-btn sm" id="rrUndo">${ic('restore')}Undo</button><span class="cx-chip ok">${ic('check')}Revoked from ${f.g - f.u} users</span>` : `<button type="button" class="cx-btn sm danger" id="rrGo">${ic('lock')}Revoke unused access (${ex} users)</button>`}</div></div>${toastBox()}`;
      if (keep) { const t = $(keep, rr); if (t) t.focus(); }
    };
    rr.addEventListener('click', e => {
      const b = e.target.closest('[data-f]'); if (b) { cur = +b.dataset.f; return draw(`[data-f="${cur}"]`); }
      if (e.target.closest('#rrGo')) { const f = FO[cur]; f.done = true; draw('#rrUndo'); toast($('.cx-toast', rr), `Access to ${f.n} revoked from ${f.g - f.u} users who never used it.`); }
      if (e.target.closest('#rrUndo')) { FO[cur].done = false; draw('#rrGo'); }
    });
    draw();
  }

  // ---------- 3 · inactive users: pick a threshold ----------
  const inP = $('#inPanel');
  if (inP) {
    const STEPS = [30, 60, 90, 180, 365];
    const U = [['svc-legacy', 'Service account', 412], ['Dana.Scully', 'Left in March', 241], ['Lou.Bloom', 'Contractor', 188], ['test.user01', 'Test account', 167], ['Jim.Halpert', 'On leave', 96], ['Marty.Byrde', 'Finance', 74], ['Ash.Williams', 'IT', 41], ['Kelly.Maxwell', 'Finance', 3]].map(([u, d, days]) => ({ u, d, days, done: false }));
    let si = 2;
    // the slider is drawn once, so a drag is never interrupted; only what it controls is redrawn
    inP.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>Stale users across file servers</h4><span class="cx-chip sp" id="inChip"></span></div>
      <div class="in-th"><label for="inR">Inactive for more than <b id="inLbl"></b></label><input class="su-range" id="inR" type="range" min="0" max="${STEPS.length - 1}" step="1" value="${si}"><div class="in-ticks">${STEPS.map(s => `<span>${s}d</span>`).join('')}</div></div>
      <div id="inBody"></div></div>`;
    const range = $('#inR');
    const draw = keep => {
      const th = STEPS[si], hit = U.filter(x => x.days > th && !x.done), done = U.filter(x => x.done).length;
      const chip = $('#inChip'); chip.className = `cx-chip ${hit.length ? 'hi' : 'ok'} sp`; chip.textContent = hit.length ? plural(hit.length, 'stale account') : 'None left';
      $('#inLbl').textContent = `${th} days`; range.style.setProperty('--p', `${si / (STEPS.length - 1) * 100}%`); range.setAttribute('aria-valuetext', `${th} days`);
      $('#inBody').innerHTML = `<table class="cx-t in-t"><thead><tr><th style="width:36%">User</th><th>Account</th><th style="width:110px">Last logon</th></tr></thead><tbody>${U.map(x => `<tr class="${x.done ? 'done' : x.days > th ? '' : 'out'}"><td data-l="User">${esc(x.u)}</td><td data-l="Account">${x.done ? '<span class="cx-chip ok">Disabled and removed</span>' : esc(x.d)}</td><td data-l="Last logon">${x.days} days ago</td></tr>`).join('')}</tbody></table>
        <div class="rr-go">${done ? `<button type="button" class="cx-btn sm" id="inUndo">${ic('restore')}Undo</button>` : ''}<button type="button" class="cx-btn sm danger" id="inGo" ${hit.length ? '' : 'disabled'}>${ic('user')}Disable and remove ${hit.length ? plural(hit.length, 'account') : ''}</button></div>`;
      $('#inCount').innerHTML = `<b>${hit.length}</b> stale accounts at ${th} days${done ? ` · <b>${done}</b> removed` : ''}`;
      if (keep) { const t = $(keep, inP); if (t) t.focus(); }
    };
    range.addEventListener('input', () => { si = +range.value; draw(); });
    inP.addEventListener('click', e => {
      if (e.target.closest('#inGo')) { U.forEach(x => { if (x.days > STEPS[si]) x.done = true; }); draw('#inUndo'); }
      if (e.target.closest('#inUndo')) { U.forEach(x => x.done = false); draw('#inGo'); }
    });
    draw();
  }

  // ---------- 4 · delegation: only the team's manager can change its access ----------
  const dg = $('#dgPanel');
  if (dg) {
    const AS = [['Lou.Bloom', 'Finance manager', 'mgr'], ['Kelly.Maxwell', 'Finance team member', 'mem'], ['Paul.Allen', 'HR manager', 'other']];
    const FOL = ['Finance', 'Budgets', 'Payroll'];
    const TEAM = [['Kelly.Maxwell', 'Accountant', [1, 1, 0]], ['Lee.Russell', 'Analyst', [1, 0, 0]], ['Neal.Gamby', 'Payroll clerk', [1, 0, 1]]];
    let as = 0, msg = null;
    const draw = keep => {
      const can = AS[as][2] === 'mgr';
      dg.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>Team management</h4><span class="cx-chip info sp">Finance team</span></div>
        <div class="dg-as"><span>Signed in as</span><div class="cx-seg" role="group" aria-label="Signed in as">${AS.map(([n], i) => `<button type="button" data-as="${i}" aria-pressed="${i === as}">${n}</button>`).join('')}</div></div>
        <div class="dg-tree"><b>Finance</b> · managed by <b>Lou.Bloom</b><ul>${TEAM.map(([n, r]) => `<li>${ic('user')}${n} <span style="color:var(--ink-3)">· ${r}</span></li>`).join('')}</ul></div>
        <table class="dg-grid"><thead><tr><th>Team member</th>${FOL.map(f => `<th>${f}</th>`).join('')}</tr></thead><tbody>${TEAM.map(([n, r, p], i) => `<tr><td>${n}<small>${r}</small></td>${p.map((v, j) => `<td><button type="button" class="dg-c" role="checkbox" aria-checked="${!!v}" aria-disabled="${!can}" aria-label="${n} can open ${FOL[j]}" data-c="${i}-${j}">${v ? ic('check') : ''}</button></td>`).join('')}</tr>`).join('')}</tbody></table>
        <div class="su-note ${msg ? msg[0] : can ? 'good' : 'warn'}" style="margin-top:14px" aria-live="polite">${ic(msg ? (msg[0] === 'good' ? 'check' : 'lock') : can ? 'check' : 'lock')}<span>${msg ? msg[1] : can ? 'You manage this team, so you can set its permissions. Changes apply straight away.' : AS[as][2] === 'mem' ? 'Team members can see their access, but only the team manager, Lou.Bloom, can change it.' : 'Paul.Allen manages HR, not Finance, so he cannot change this team’s permissions.'}</span></div></div>`;
      msg = null;
      if (keep) { const t = $(keep, dg); if (t) t.focus(); }
    };
    dg.addEventListener('click', e => {
      const a = e.target.closest('[data-as]'); if (a) { as = +a.dataset.as; return draw(`[data-as="${as}"]`); }
      const c = e.target.closest('[data-c]'); if (!c) return;
      const [i, j] = c.dataset.c.split('-').map(Number);
      if (AS[as][2] !== 'mgr') { c.classList.remove('no'); void c.offsetWidth; c.classList.add('no'); return; }
      const t = TEAM[i]; t[2][j] = t[2][j] ? 0 : 1;
      msg = ['good', `${t[0]} ${t[2][j] ? 'can now open' : 'can no longer open'} ${FOL[j]}. Set by Lou.Bloom.`];
      draw(`[data-c="${i}-${j}"]`);
    });
    draw();
  }

  // ---------- 5 · policy builder: conditions in, impact out ----------
  const po = $('#poPanel');
  if (po) {
    const st = { unused: true, ud: 90, inact: true, id: 90, scope: 'all' };
    const SC = { all: [1, 'All file servers'], fs01: [.42, '\\\\FS01 only'], spo: [.31, 'SharePoint Online'] };
    const calc = () => {
      const k = SC[st.scope][0];
      const perms = st.unused ? Math.round(({ 30: 610, 60: 402, 90: 286, 180: 141 })[st.ud] * k) : 0;
      const users = st.inact ? Math.round(({ 60: 31, 90: 19, 180: 8 })[st.id] * k) : 0;
      const folders = st.unused ? Math.max(1, Math.round(perms / 7)) : 0;
      return [perms, users, folders];
    };
    let last = calc();
    const sel = (id, vals, cur, sfx) => `<select id="${id}" aria-label="${sfx}">${vals.map(v => `<option value="${v}"${String(v) === String(cur) ? ' selected' : ''}>${typeof v === 'number' ? v + ' days' : SC[v][1]}</option>`).join('')}</select>`;
    const draw = keep => {
      const r = calc();
      po.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>Create permissions policy</h4><span class="cx-chip info sp">Preview</span></div>
        <div class="po-f">
          <div class="po-c${st.unused ? '' : ' off'}"><i>${ic('lock')}</i><span><b>Revoke permissions</b> not used for</span><span style="display:flex;gap:8px;align-items:center">${sel('poUd', [30, 60, 90, 180], st.ud, 'Not used for')}<button class="sw" type="button" role="switch" aria-checked="${st.unused}" aria-label="Revoke unused permissions" data-t="unused"></button></span></div>
          <div class="po-c${st.inact ? '' : ' off'}"><i>${ic('user')}</i><span><b>Remove users</b> inactive for</span><span style="display:flex;gap:8px;align-items:center">${sel('poId', [60, 90, 180], st.id, 'Inactive for')}<button class="sw" type="button" role="switch" aria-checked="${st.inact}" aria-label="Remove inactive users" data-t="inact"></button></span></div>
          <div class="po-c"><i>${ic('server')}</i><span><b>Scope</b></span>${sel('poSc', ['all', 'fs01', 'spo'], st.scope, 'Scope')}</div>
        </div>
        <div class="po-res" aria-live="polite"><div><small>Permissions to revoke</small><b class="${r[0] !== last[0] ? 'bump' : ''}">${r[0]}</b></div><div><small>Users to remove</small><b class="${r[1] !== last[1] ? 'bump' : ''}">${r[1]}</b></div><div><small>Folders affected</small><b class="${r[2] !== last[2] ? 'bump' : ''}">${r[2]}</b></div></div>
        <div class="po-go"><small>Runs every Sunday at 01:00. Every change is audited and can be reversed.</small><button type="button" class="cx-btn pri" id="poSave" ${r[0] + r[1] ? '' : 'disabled'}>${ic('check')}Save policy</button></div></div>${toastBox()}`;
      last = r;
      if (keep) { const t = $(keep, po); if (t) t.focus(); }
    };
    po.addEventListener('change', e => {
      if (e.target.id === 'poUd') { st.ud = +e.target.value; draw('#poUd'); }
      if (e.target.id === 'poId') { st.id = +e.target.value; draw('#poId'); }
      if (e.target.id === 'poSc') { st.scope = e.target.value; draw('#poSc'); }
    });
    po.addEventListener('click', e => {
      const t = e.target.closest('[data-t]'); if (t) { st[t.dataset.t] = !st[t.dataset.t]; return draw(`[data-t="${t.dataset.t}"]`); }
      if (e.target.closest('#poSave')) { const r = calc(); toast($('.cx-toast', po), `Policy saved: ${r[0]} permissions and ${r[1]} users on Sunday's run.`); }
    });
    draw();
  }

  /* =====================================================================================
     LEPIDE AI
     ===================================================================================== */
  const tbl = (h, rows) => `<div class="su-prev"><table><tr>${h.map(x => `<th>${x}</th>`).join('')}</tr>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</table></div>`;
  // Canned answers for the console demo, matched on keywords in the question.
  const ANS = [
    { k: /schema|golden|dc ?sync|ticket/i, a: () => `<p>The schema change came from <b>svc-deploy on DMD01 at 01:52</b>. Two minutes later the same account asked DMD02 to replicate directory secrets, which is how a <b>DC Sync</b> attack starts.</p>${tbl(['Time', 'Event', 'Account'], [['01:52', 'Schema object modified', 'svc-deploy'], ['01:54', '<span class="hi">Directory replication requested</span>', 'svc-deploy'], ['01:55', 'Logon from a new machine', 'svc-deploy']])}<div class="ai-acts"><a class="cx-btn sm" href="lepide-detect.html#alerts">${ic('detect')}Open the alert in Detect</a></div>` },
    { k: /copilot|credit/i, a: () => `<p><b>3 users</b> asked Copilot about "Credit Card" today. Copilot can reach <b>388 card numbers</b> in Card refunds.csv because the file is shared with Everyone.</p>${tbl(['User', 'Prompts', 'Can reach'], [['Lee.Russell', '4', '<span class="hi">Card refunds.csv</span>'], ['Neal.Gamby', '2', 'Card refunds.csv'], ['Ash.Williams', '1', 'Card refunds.csv']])}<div class="ai-acts"><a class="cx-btn sm" href="lepide-identify.html#classify">${ic('identify')}See the classified file</a></div>` },
    { k: /inactive|stale|unused|haven.t used|finance/i, a: () => `<p><b>12 users</b> have not used their access to \\\\FS01\\Finance in 180 days.</p>${tbl(['User', 'Access', 'Last used'], [['Lee.Russell', 'Modify', '<span class="hi">Never</span>'], ['Ash.Williams', 'Modify', '201 days ago'], ['Justin.Hammer', 'Read', 'Never']])}<div class="ai-acts"><a class="cx-btn sm" href="lepide-protect.html#excessive">${ic('protect')}Revoke in Protect</a></div>` },
    { k: /ransom|threat|attack|malware|brute/i, a: () => `<p>No ransomware-like activity in the last 7 days. One threat is still open: a <b>brute force attack</b> against Paul.Allen, already contained by an automated response.</p>${tbl(['When', 'Threat', 'Status'], [['Today 07:42', '<span class="hi">Brute force: 42 failed logons</span>', 'Account locked'], ['Last month', 'Mass file rename on \\\\FS01\\Projects', 'Session stopped'], ['Last week', 'Logon from a new country', 'Session revoked']])}<div class="ai-acts"><a class="cx-btn sm" href="lepide-detect.html#alerts">${ic('detect')}Open Detect</a></div>` },
    { k: /posture|risk score|exposure|assess/i, a: () => `<p>Your risk score is <b>62 out of 100</b>, down 8 points this month. Three things are driving it:</p>${tbl(['Exposure', 'Count', 'Trend'], [['<span class="hi">Open shares with sensitive data</span>', '4', '+1'], ['Users with excessive permissions', '128', '−22'], ['Stale accounts', '19', '−5']])}<div class="ai-acts"><a class="cx-btn sm" href="lepide-trust.html#shares">${ic('trust')}Review open shares</a><a class="cx-btn sm" href="lepide-protect.html#excessive">${ic('protect')}Revoke excessive access</a></div>` },
    { k: /access|who can|sensitive|reach/i, a: () => `<p><b>212 users</b> can open sensitive files, but only <b>41</b> have done so in the last 90 days. The biggest gaps:</p>${tbl(['Folder', 'Have access', 'Use it'], [['\\\\FS01\\Finance', '<span class="hi">214</span>', '18'], ['\\\\FS02\\Projects\\M&amp;A', '142', '9'], ['Board site', '58', '11']])}<div class="ai-acts"><a class="cx-btn sm" href="lepide-trust.html#analyze">${ic('trust')}Trace the access</a></div>` },
    { k: /change|drift|configur|modif/i, a: () => `<p><b>37 changes</b> in the last 24 hours. Two stand out because they are unusual for who made them:</p>${tbl(['When', 'Who', 'Change'], [['02:14', 'Paul.Allen', '<span class="hi">Everyone given Full control on Finance</span>'], ['Yesterday', 'Lou.Bloom', 'Ash.Williams added to Domain Admins'], ['Mon 10:40', 'Kelly.Maxwell', 'Inheritance broken on HR']])}<div class="ai-acts"><a class="cx-btn sm" href="lepide-auditor.html">${ic('auditor')}Open in Auditor</a></div>` },
    { k: /capab|what can|help|audit for/i, a: () => `<p>I can answer questions about your directory and data, in plain language. For example:</p>${tbl(['Ask about', 'Example'], [['Permissions', 'Who can open the Payroll share?'], ['Changes', 'What changed on DMD01 last night?'], ['Threats', 'Any signs of ransomware this week?'], ['Compliance', 'Which files hold card numbers?']])}` }
  ];
  const answer = q => (ANS.find(x => x.k.test(q)) || { a: () => `<p>I looked across your audit data but could not match that to a report yet. Try asking about <b>access</b>, <b>changes</b>, <b>risk</b> or <b>stale accounts</b>.</p>` }).a();

  // The design system's AI orb (lepide-art.js). Its themed mount reads --brand, --ai-glow and --brand-700 from <html>
  // when it mounts, so set the design system's values for the background it sits on, mount, then put the page back.
  const ORB_LIGHT = ['#1c4599', '#2f6bf0', '#122f6c'], ORB_DARK = ['#3a5fb8', '#5d8df5', '#2b4785'];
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
  var sampleUntil = 0, sample = function (now) { if (window.lpFlat || now > sampleUntil) return; checkPace(now); requestAnimationFrame(sample); };
  var startSampling = function () { sampleUntil = performance.now() + 31500; requestAnimationFrame(sample); };
  if (document.readyState === 'complete') startSampling(); else addEventListener('load', startSampling);
  var guardOrb = function (orb, onLost) {
    if (!orb || !orb.canvas) return;
    orb.canvas.addEventListener('webglcontextlost', function () { try { orb.destroy(); } catch (e) {} if (onLost) onLost(); flatNow('graphics context lost'); });
    addEventListener('lp-gl-off', function () { if (orb.pause) orb.pause(); });
    if (window.lpFlat && orb.pause) orb.pause();
  };
  const mountOrb = (el, pal) => {
    if (!el || !window.Lepide || !Lepide.mountOrb) return;
    if (window.lpFlat === 'graphics context lost') { el.classList.add('orb--fallback'); return; }
    const st = document.documentElement.style, names = ['--brand', '--ai-glow', '--brand-700'], prev = names.map(n => st.getPropertyValue(n));
    names.forEach((n, i) => st.setProperty(n, pal[i]));
    try { guardOrb(Lepide.mountOrb(el), () => el.classList.add('orb--fallback')); } finally { names.forEach((n, i) => prev[i] ? st.setProperty(n, prev[i]) : st.removeProperty(n)); }
  };
  const heroOrb = $('#aiHeroOrb'); if (heroOrb) mountOrb(heroOrb, heroOrb.closest('.dark-band') ? ORB_DARK : ORB_LIGHT);   // the AI hero is white, so the orb takes its light colours

  // ---------- 1 · the console: inbox and conversation ----------
  const ai = $('#aiApp');
  if (ai) {
    const INB = [
      { c: '', i: 'shield', t: 'Schema change', b: 'I just noticed a change in your schema configuration. These kinds of changes can sometimes hint at something serious, like a Golden Ticket or DC Sync attack. Want to dig into it and see what’s going on?', q: 'What happened with the schema change?' },
      { c: 'q', i: 'search', t: 'Copilot prompts', b: 'Just to let you know 3 Users are currently asking co-pilot “Credit Card”. This is something you noted as potentially high risk. Do you want to take an action here?', q: 'Which users asked Copilot about credit cards?' },
      { c: 'c', i: 'user', t: 'Unused access', b: '12 users haven’t used their access to the Finance share in 180 days. Want me to list them?', q: 'Which users haven’t used their Finance access?' }
    ].map(x => ({ ...x, unread: true }));
    const SUG = [['shield', 'Assess Security Posture', 'Review your risk score and exposures', 'Assess my security posture'], ['users', 'Audit Data Access', 'See who can access sensitive data', 'Who can access sensitive data?'], ['file-search', 'Audit Recent Changes', 'Track configuration drift in your environment', 'What changed in the last 24 hours?'], ['ai', 'Explore Capabilities', 'See what Lepide AI can audit for you', 'What can you audit for me?']];
    const logEl = $('#aiLog'), inbox = $('#aiInbox'), form = $('#aiForm'), input = $('#aiQ');
    let busy = false, active = -1;
    const welcome = () => { logEl.innerHTML = `<div class="ai-wel"><div class="ai-orb" aria-hidden="true"></div><h4>Welcome back! I've got your environment covered — what's on your mind?</h4><p>Signed in as <b>Console Admin</b> · Scoped product user</p></div><div class="ai-sug">${SUG.map(([i, t, d, q]) => `<button type="button" data-q="${esc(q)}"><i>${ic(i)}</i><span><b>${t}</b>${d}</span></button>`).join('')}</div>`; mountOrb($('.ai-wel .ai-orb', logEl), ORB_LIGHT); };
    const drawInbox = () => {
      inbox.innerHTML = INB.map((x, i) => `<button type="button" class="ai-al ${x.c}${x.unread ? ' unread' : ''}" data-a="${i}" aria-pressed="${i === active}"><i>${ic(x.i)}</i><span><b>${x.t}</b><span>${esc(x.b)}</span></span></button>`).join('');
      const n = INB.filter(x => x.unread).length; $('#aiUnread').textContent = n ? `${n} unread` : 'All read';
    };
    const ask = q => {
      if (busy || !q.trim()) return; busy = true;
      if ($('.ai-wel', logEl)) logEl.innerHTML = '';
      logEl.insertAdjacentHTML('beforeend', `<div class="ai-me">${esc(q)}</div><div class="ai-bot"><i>${ic('ai')}</i><div><span class="ai-dots" aria-label="Lepide AI is thinking"><i style="--n:0"></i><i style="--n:1"></i><i style="--n:2"></i></span></div></div>`);
      logEl.scrollTop = logEl.scrollHeight;
      later(() => { const b = logEl.lastElementChild.lastElementChild; b.innerHTML = answer(q); logEl.scrollTop = logEl.scrollHeight; busy = false; }, 1100);
    };
    logEl.addEventListener('click', e => { const s = e.target.closest('[data-q]'); if (s) ask(s.dataset.q); });
    inbox.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (!b || busy) return; active = +b.dataset.a; INB[active].unread = false; drawInbox(); $(`[data-a="${active}"]`, inbox).focus(); ask(INB[active].q); });
    form.addEventListener('submit', e => { e.preventDefault(); const q = input.value; input.value = ''; ask(q); });
    $('#aiNew').addEventListener('click', () => { if (busy) return; active = -1; drawInbox(); welcome(); input.focus(); });
    welcome(); drawInbox();
  }

  // ---------- 2 · alert fatigue: raw alerts, then the same morning grouped by Lepide AI ----------
  const af = $('#afPanel');
  if (af) {
    const RAW = ['File read · Budget forecast.xlsx · Lee.Russell', 'Failed logon · Paul.Allen · ROGSTRIX-SCAR', 'Permission changed · \\\\FS01\\Finance', 'Failed logon · Paul.Allen · ROGSTRIX-SCAR', 'File renamed · Q3 plan.docx.lock', 'Group membership changed · Domain Admins', 'File renamed · Contracts.pdf.lock', 'Failed logon · Paul.Allen · ROGSTRIX-SCAR', 'File read · Payroll March.xlsx · Neal.Gamby', 'Logon successful · svc-backup · DMD01', 'File renamed · Board pack.pptx.lock', 'Failed logon · Paul.Allen · ROGSTRIX-SCAR', 'Password reset · Ash.Williams', 'File deleted · Old minutes.docx', 'File renamed · Budget.xlsx.lock', 'Failed logon · Paul.Allen · ROGSTRIX-SCAR', 'Mailbox permission added · CEO mailbox', 'File read · Card refunds.csv · Lee.Russell'];
    const SEV = ['Low', 'Medium', 'Medium', 'Medium', 'High', 'High', 'High', 'Medium', 'Low', 'Low', 'High', 'Medium', 'Low', 'Low', 'High', 'Medium', 'Medium', 'Low'];
    const INS = [
      ['hi', 'alert', 'Ransomware-like renames on \\\\FS01\\Projects', '1,204 files renamed with a .lock extension in 3 minutes by one session. This is the pattern that matters this morning.', 'Grouped from 1,204 alerts', 'Critical'],
      ['med', 'lock', 'Brute force against Paul.Allen', '42 failed logons from ROGSTRIX-SCAR, then a success. The account was locked by an automated response.', 'Grouped from 43 alerts', 'High'],
      ['low', 'key', 'Over-privileged access added', 'Ash.Williams joined Domain Admins and was given Send as on the CEO mailbox, with no change ticket.', 'Grouped from 2 alerts', 'Medium']
    ];
    let on = false;
    const draw = (collapse, keep) => {
      af.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>This morning's alerts</h4><span class="cx-chip ${on ? 'ok' : 'hi'} sp">${on ? 'Prioritized' : 'Unsorted'}</span></div>
        <div class="af-top"><label><button class="sw" type="button" role="switch" aria-checked="${on}" id="afSw" aria-label="Lepide AI"></button>Lepide AI</label><span class="af-stat" aria-live="polite"><b>${on ? 3 : '1,249'}</b>${on ? 'insights to act on' : 'alerts since 06:00'}</span></div>
        <div class="af-list${collapse ? ' collapse' : ''}">${on && !collapse ? INS.map(([c, i, t, p, s, sev], n) => `<div class="af-ins ${c === 'hi' ? '' : c}" style="--n:${n}"><i>${ic(i)}</i><span><b>${t}</b><p>${p}</p><small>${s}</small></span><span class="cx-chip ${c === 'low' ? 'info' : c}">${sev}</span></div>`).join('') : RAW.map((r, n) => `<div class="af-raw" style="--n:${n}"><span>${pad(6 + Math.floor(n / 3))}:${pad((n * 7) % 60)}</span><span title="${esc(r)}">${esc(r)}</span><span class="cx-chip ${SEV[n] === 'High' ? 'hi' : SEV[n] === 'Medium' ? 'med' : ''}">${SEV[n]}</span></div>`).join('')}</div></div>`;
      if (keep) { const t = $(keep, af); if (t) t.focus(); }
    };
    af.addEventListener('click', e => {
      if (!e.target.closest('#afSw')) return;
      on = !on;
      if (on && motionOn()) { draw(true, '#afSw'); setTimeout(() => draw(false, '#afSw'), 420); }
      else draw(false, '#afSw');
    });
    draw();
  }

  // ---------- 3 · natural language: one question in place of a report build ----------
  const nl = $('#nlPanel');
  if (nl) {
    const Q = [
      { q: 'Who accessed payroll files out of hours this week?', s: '<b>3 users</b> opened files in \\\\FS01\\Finance\\Payroll between 20:00 and 06:00.', h: ['User', 'Files', 'When'], r: [['Neal.Gamby', '<span class="hi">412</span>', 'Tue 02:14'], ['Lee.Russell', '6', 'Wed 21:30'], ['svc-backup', '1,204', 'Every night 01:00']], was: '3 reports · 7 filters · 2 exports' },
      { q: 'Which admin accounts were created in the last 30 days?', s: '<b>2 admin accounts</b> were created. One was created outside the IT team.', h: ['Account', 'Created by', 'Group'], r: [['adm-ash', '<span class="hi">Lou.Bloom</span>', 'Domain Admins'], ['adm-paul', 'Paul.Allen', 'Server Operators']], was: '2 reports · 5 filters' },
      { q: 'Show permission changes on the Finance share since Monday', s: '<b>5 permission changes</b> on \\\\FS01\\Finance since Monday 00:00.', h: ['When', 'Who', 'Change'], r: [['Tue 02:14', 'Paul.Allen', '<span class="hi">Everyone: Full control</span>'], ['Mon 16:05', 'Kelly.Maxwell', 'Finance Team: Modify'], ['Mon 10:40', 'svc-deploy', 'Inheritance enabled']], was: '1 report · 4 filters · a date range' },
      { q: "Which users have access to sensitive data but haven't used it?", s: '<b>128 users</b> can open classified files they have not touched in 180 days.', h: ['User', 'Can reach', 'Last used'], r: [['Lee.Russell', '\\\\FS01\\Finance', '<span class="hi">Never</span>'], ['Marty.Byrde', '\\\\FS01\\HR\\Payroll', '214 days'], ['Neal.Gamby', 'Board site', '190 days']], was: '4 reports · 9 filters · a spreadsheet' }
    ];
    let cur = -1, asked = 0, timers = [];
    const shell = () => { nl.innerHTML = `<div class="cx-card"><div class="cx-rhead"><h4>Ask your audit data</h4><span class="cx-chip info sp">${ic('ai')}Lepide AI</span></div><div class="nl-q" role="group" aria-label="Example questions">${Q.map((x, i) => `<button type="button" data-n="${i}" aria-pressed="${i === cur}">${esc(x.q)}</button>`).join('')}</div><div class="nl-ask" id="nlAsk">${ic('search')}<span id="nlTxt">Pick a question above</span></div><div id="nlOut" aria-live="polite"></div></div>`; };
    const pick = i => {
      timers.forEach(clearTimeout); timers = []; cur = i; asked++;
      $$('[data-n]', nl).forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.n === i)));
      const x = Q[i], txt = $('#nlTxt'), out = $('#nlOut'); out.innerHTML = '';
      const show = () => { txt.textContent = x.q; out.innerHTML = `<div class="nl-a"><p>${x.s}</p>${tbl(x.h, x.r)}</div><div class="nl-was">${ic('check')}<span>Answered in 2 seconds</span><s>Without Lepide AI: ${x.was}</s></div>`; };
      if (motionOn()) {
        let k = 0; txt.innerHTML = '<span class="car"></span>';
        const step = () => { k += 2; txt.innerHTML = esc(x.q.slice(0, k)) + '<span class="car"></span>'; if (k < x.q.length) timers.push(setTimeout(step, 22)); else timers.push(setTimeout(show, 380)); };
        step();
      } else show();
      $('#nlCount').innerHTML = `<b>${asked}</b> ${asked === 1 ? 'question' : 'questions'} answered · <b>0</b> reports built`;
    };
    shell();
    nl.addEventListener('click', e => { const b = e.target.closest('[data-n]'); if (b) pick(+b.dataset.n); });
    $('#nlCount').innerHTML = '<b>0</b> reports to build. Just ask.';
  }
})();
