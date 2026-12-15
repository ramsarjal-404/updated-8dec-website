/* ---------- announcement bar, part 1 of 2: which live session to show. Loaded in <head>, before the page is laid out,
   so the bar's space is in the very first layout and nothing moves when the bar appears (a layout-shift fix for
   Core Web Vitals). nav.js builds the bar itself from window.lpAB.
   Add sessions to AB_LIST in date order; each hides itself once it's over and the next one takes over. A visitor who
   closes one isn't shown it again, and a session isn't advertised on its own page. ---------- */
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
  if (!AB) return;
  // first page of a visit: the bar slides down from the top (nav.js runs the slide); later pages show it in place
  let seen = ''; try { seen = sessionStorage.getItem('lp-ab-in') || ''; sessionStorage.setItem('lp-ab-in', AB.id); } catch (e) { seen = AB.id; }
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  window.lpAB = AB; window.lpABintro = seen !== AB.id && !calm;
  // the bar's height is fixed in nav.css (76px, 78px at 760px and below); the first section of the page reserves it
  const html = document.documentElement, h = matchMedia('(max-width:760px)').matches ? 78 : 76;
  html.classList.add('has-ab');
  html.style.setProperty('--ab-h', h + 'px'); html.style.setProperty('--ab-off', Math.max(0, h - scrollY) + 'px');
  if (window.lpABintro) {   // until the slide, the bar, the header and the page are drawn pulled up by the bar's height
    html.style.setProperty('--ab-nv', -h + 'px'); html.style.setProperty('--ab-mn', -h + 'px');
    html.classList.add('ab-flip');
  }
  // if nav.js never builds the bar (it failed to load), don't leave the page pulled up or holding the bar's space
  addEventListener('load', () => setTimeout(() => { if (!document.querySelector('.ab')) html.classList.remove('has-ab', 'ab-flip'); }, 1000));
})();
