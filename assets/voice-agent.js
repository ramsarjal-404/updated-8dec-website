/* Lepide voice assistant (ElevenLabs Agents). Shows the talk-to-us widget on every page once an agent id is set.
   The agent only knows Lepide: its knowledge is agent/knowledge/*.md, its rules agent/system-prompt.md.
   tools/elevenlabs_setup.py creates the agent and fills in AGENT_ID below. Empty id = no widget, nothing loads. */
(() => {
  const ENABLED = false;           // hidden for now (review asks for HubSpot chat). true = show the assistant again
  const AGENT_ID = 'agent_5001m8k3n9cffjxsvrqkyhm6bah0';
  if (!ENABLED || !AGENT_ID ||document.querySelector('elevenlabs-convai')) return;
  if (window.lpHubSpot && window.lpHubSpot.chat) return;   // HubSpot chat is on (assets/hubspot.js): it replaces this assistant
  const el = document.createElement('elevenlabs-convai');
  const attrs = {
    'agent-id': AGENT_ID,
    'action-text': 'Questions about Lepide?', 'start-call-text': 'Talk to Lepide', 'end-call-text': 'End call',
    'expand-text': 'Open assistant', 'listening-text': 'Listening…', 'speaking-text': 'Lepide is speaking'
  };
  for (const k in attrs) el.setAttribute(k, attrs[k]);
  // speak the visitor's language when it is one the assistant supports (agent/languages.json); ?lang=de forces one for testing
  const LANGS = ["de", "fr", "es", "it", "nl", "pt", "ja"];
  const wanted = [new URLSearchParams(location.search).get('lang'), ...(navigator.languages || [navigator.language])]
    .filter(Boolean).map(l => l.toLowerCase().slice(0, 2));
  const lang = wanted.find(l => l === 'en' || LANGS.includes(l));
  if (lang && lang !== 'en') el.setAttribute('override-language', lang);
  // the visitor's time zone, so meeting times are offered in their local time
  try { el.setAttribute('dynamic-variables', JSON.stringify({ visitor_timezone: Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC', visitor_source: 'website' })); } catch (e) {}
  // actions the assistant can take (agent/tools.json): open_page takes the visitor to a page on this site
  const PAGES = { book_demo: 'lepide-demo.html', live_demo: 'in-browser-demo.html', free_trial: 'in-browser-demo.html',   // no free trial: the live demo is the hands-on option
                  contact: 'contact-us.html', support: 'support.html', pricing: 'lepide-pricing.html' };
  const NEXT = {
    book_demo: ['Book a demo', 'Pick a time with the Lepide team for a personalised demo.', 'Go to Book a demo'],
    live_demo: ['Try the live demo', 'Explore Lepide in your browser, no installation needed.', 'Open the live demo'],
    free_trial: ['Try the live demo', 'Explore Lepide in your browser, no installation needed.', 'Open the live demo'],
    contact: ['Contact Lepide', 'Send a question to the Lepide team.', 'Go to Contact us'],
    support: ['Lepide Support', 'Help for existing customers.', 'Go to Support'],
    pricing: ['Request a quote', 'Get pricing for your environment from the Lepide team.', 'Go to pricing']
  };
  el.addEventListener('elevenlabs-convai:call', e => {
    e.detail.config.clientTools = {
      open_page: ({ page } = {}) => {
        const href = PAGES[page]; if (!href) return 'Unknown page';
        if (location.pathname.endsWith('/' + href)) {            // already there: bring the form or page top into view
          const f = document.querySelector('main form, main'); if (f) f.scrollIntoView({ behavior: 'smooth', block: 'start' });
          return 'The visitor is already on that page';
        }
        // no automatic jump: leaving the page would end a voice call mid-sentence. A button lets the visitor go when ready.
        const next = NEXT[page];
        showCard(href, next[0], next[1], { label: 'Next step', button: next[2], sameTab: true });
        return 'A button to ' + next[0] + ' is now beside the chat; the visitor clicks it when ready';
      },
      // show_page: a card beside the chat with a page's title and summary; the conversation carries on
      show_page: async ({ page } = {}) => {
        if (!/^[a-z0-9-]+\.html$/.test(page || '')) return 'Unknown page';
        try {
          const html = await (await fetch(page, { credentials: 'same-origin' })).text();
          const doc = new DOMParser().parseFromString(html, 'text/html');
          const main = doc.querySelector('main') || doc.body, h1 = main.querySelector('h1');
          const title = (h1 ? h1.textContent : doc.title).replace(/\s+/g, ' ').trim();
          // the page's intro: the first real paragraph after the heading (not a breadcrumb or label)
          const ps = [...main.querySelectorAll('p')];
          const lede = ps.find(p => (!h1 || (h1.compareDocumentPosition(p) & Node.DOCUMENT_POSITION_FOLLOWING)) && p.textContent.trim().length >= 60 && !p.closest('nav'));
          showCard(page, title, lede ? lede.textContent.replace(/\s+/g, ' ').trim() : '');
          return 'Showing ' + title;
        } catch (e) { return 'Could not show that page'; }
      }
    };
  });
  // cards live INSIDE the chat, in the widget's message list, like a message. If the chat panel is closed,
  // they wait and appear when it opens. (The widget is ElevenLabs' own component, version-pinned below.)
  const cards = [];
  const CARD_CSS = `.lva-card{position:relative;margin:2px 32px 0 0;padding:14px 16px 14px;border:1px solid #E3E9F4;border-radius:16px;background:#F7F9FE;color:#0A1959;font:14px/1.5 "Open Sans",system-ui,sans-serif}
.lva-card small{display:block;font:700 10.5px/1 ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:#1C4599;margin-bottom:7px}
.lva-card b{display:block;font-weight:800;font-size:15.5px;line-height:1.3;margin:0 26px 4px 0}
.lva-card p{margin:0 0 11px;color:#364765;font-size:13.5px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.lva-card a{display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border-radius:50px;background:#1C4599;color:#fff;font-weight:700;font-size:13.5px;text-decoration:none}
.lva-card a:hover{background:#163A85} .lva-card a:focus-visible,.lva-card button:focus-visible{outline:2px solid #1C4599;outline-offset:2px}
.lva-card button{position:absolute;top:8px;right:8px;width:26px;height:26px;border:0;border-radius:50%;background:#E9EFFB;color:#0A1959;font-size:16px;line-height:1;cursor:pointer}
/* the plan's 'Powered by' line, hidden at the owner's request */
p:has(> a[href*="elevenlabs.io"]){display:none!important}`;
  const chatList = () => { const r = el.shadowRoot; return r && r.querySelector('div.overflow-y-auto > div.flex.flex-col'); };
  function flushCards() {
    const root = el.shadowRoot; if (!root) return;
    if (!root.getElementById('lvaCss')) { const st = document.createElement('style'); st.id = 'lvaCss'; st.textContent = CARD_CSS; root.appendChild(st); }
    const list = chatList(); if (!list) return;
    for (const c of cards) {
      if (c.dataset.closed) continue;
      // a new card goes after the message that introduces it, so keep it last for a few seconds
      if (!c.isConnected || (Date.now() - +c.dataset.t < 10000 && c.nextElementSibling)) list.appendChild(c);
    }
    const scroller = list.parentElement; if (scroller) scroller.scrollTop = scroller.scrollHeight;
  }
  let watching = false;
  function watchChat() {
    if (watching || !el.shadowRoot) return; watching = true;
    let q; new MutationObserver(() => { clearTimeout(q); q = setTimeout(flushCards, 60); }).observe(el.shadowRoot, { childList: true, subtree: true });
  }
  function showCard(href, title, text, opt = {}) {
    const card = document.createElement('div'); card.className = 'lva-card'; card.dataset.t = Date.now();
    card.setAttribute('role', 'group'); card.setAttribute('aria-label', (opt.label || 'Suggested page') + ': ' + title);
    card.innerHTML = '<small></small><b></b><p></p><a></a><button type="button" aria-label="Dismiss">×</button>';
    card.querySelector('small').textContent = opt.label || 'Suggested page';
    card.querySelector('b').textContent = title;
    if (text) card.querySelector('p').textContent = text; else card.querySelector('p').remove();
    const go = card.querySelector('a'); go.href = href;
    go.textContent = (opt.button || 'Open page') + ' ';
    const arrow = document.createElement('span'); arrow.setAttribute('aria-hidden', 'true'); arrow.textContent = opt.sameTab ? '→' : '↗'; go.appendChild(arrow);
    if (!opt.sameTab) { go.target = '_blank'; go.rel = 'noopener'; }
    card.querySelector('button').onclick = () => { card.dataset.closed = '1'; card.remove(); };
    cards.push(card); watchChat(); flushCards();
  }
  document.body.appendChild(el);
  // style the widget as soon as it draws itself (this also hides the 'Powered by' line)
  const ready = setInterval(() => { if (el.shadowRoot) { clearInterval(ready); watchChat(); flushCards(); } }, 200);
  const s = document.createElement('script');
  s.src = 'https://unpkg.com/@elevenlabs/convai-widget-embed@0.26.0'; s.async = true;
  document.body.appendChild(s);
})();
