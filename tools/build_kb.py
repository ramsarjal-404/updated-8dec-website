# Builds the knowledgebase articles (kb-<slug>.html) from saved copies of the live Lepide knowledgebase
# (lepide.com/knowledgebase/?page_id=...&slug=...), in the site's article layout: a contents bar, scrolling tables,
# notes for Confluence's info boxes, and the how-to screenshots as they are (hosted on Lepide's Confluence).
# usage: <venv>/bin/python -I tools/build_kb.py <site root> <folder of saved articles>
# The article list, order and sections come from tools/kb-tree.json (the live knowledgebase's navigation tree).
import re, sys, html, pathlib
from bs4 import BeautifulSoup, NavigableString, Tag
root, src = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
import json
TREE = json.loads((root / 'tools/kb-tree.json').read_text(encoding='utf-8'))
e = lambda s: html.escape(s, quote=True)
LIVE = 'https://www.lepide.com/knowledgebase/'

PAGES = [(n['pid'], n['slug']) for n in TREE]
NODE = {n['slug']: n for n in TREE}
SLUGS = {slug for _, slug in PAGES}
local = lambda slug: f'kb-{slug}.html'

# a section is the article's place in the tree, without the product name the live titles repeat
tidy_sec = lambda t: re.sub(r'\s*-\s*(Lepide Data Security Platform|Lepide Auditor|Lepide Active Directory Self Service)$', '', t).strip()
sec_id = lambda path: 'kb-' + re.sub(r'[^a-z0-9]+', '-', ' '.join(tidy_sec(x) for x in path[1:]).lower()).strip('-')
def group_of(slug):
    path = NODE[slug]['path']
    return tidy_sec(path[-1]) if len(path) > 1 else 'Knowledgebase'

# ---------------------------------------------------------------- shell
s = (root / 'about-us.html').read_text(encoding='utf-8')
head_top = s[:s.index('<title>')]
links = s[s.index('<link rel="preconnect"'):s.index('</head>')]
links = re.sub(r'<link rel="stylesheet" href="assets/(about|library)\.css[^"]*">\n?', '', links)
body_top = re.sub(r'(<a [^>]*?) aria-current="page"', r'\1', s[s.index('</head>'):s.index('<main id="main">')])
footer = re.sub(r'(<a [^>]*?) aria-current="page"', r'\1', s[s.index('</main>') + 7:s.index('<script src="assets/site.js')])
scripts = s[s.index('<script src="assets/site.js'):]
scripts = re.sub(r'<script src="assets/(about|fx-glyph-sonar|fx-mark)\.js[^"]*"></script>\n?', '', scripts)
scripts = scripts.replace('<script src="https://cdn.jsdelivr.net/npm/lenis', '<script src="assets/company.js?v=6"></script>\n<script src="assets/detail.js?v=2"></script>\n<script src="https://cdn.jsdelivr.net/npm/lenis', 1)
I = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true">{d}</svg>'
CAL = I('<rect x="4" y="5" width="16" height="15" rx="2.5"/><path d="M8 3v4M16 3v4M4 10h16"/>')
CLOCK = I('<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>')
INFO = I('<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>')

KEEP = {'a': ['href'], 'img': ['src', 'alt', 'width', 'height'], 'td': ['colspan', 'rowspan'], 'th': ['colspan', 'rowspan'], 'ol': ['start']}
slugify = lambda t: re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')[:60] or 'section'

def kb_href(h):
    h = html.unescape(h or '').strip()
    m = re.search(r'slug=([a-z0-9-]+)', h)
    if 'knowledgebase' in h and m:
        return local(m.group(1)) if m.group(1) in SLUGS else (h if h.startswith('http') else LIVE + h.lstrip('./'))
    if h.startswith('#') or h.startswith('mailto:'): return h
    if h.startswith('/'): return 'https://www.lepide.com' + h
    return h

def clean(pc, title):
    for t in pc.select('[data-macro-name="toc"], [data-macro-name="anchor"], .confluence-anchor-link, script, style'): t.decompose()
    for box in pc.select('[data-macro-name="info"], [data-macro-name="note"], [data-macro-name="tip"], [data-macro-name="warning"]'):
        kind = box.get('data-macro-name')
        new = BeautifulSoup(f'<aside class="kb-note {kind}">{INFO}<div></div></aside>', 'html.parser').aside
        body = box.select_one('.confluence-information-macro-body') or box
        for c in list(body.contents): new.div.append(c.extract() if isinstance(c, Tag) else NavigableString(str(c)))
        box.replace_with(new)
    # headings move down a level: the page title is the only h1
    for lvl in (4, 3, 2, 1):
        for h in pc.find_all(f'h{lvl}'): h.name = f'h{lvl + 1}'
    seen = set(); last = title
    for el in pc.find_all(True):
        if el.name in ('h2', 'h3', 'h4', 'h5'):
            t = el.get_text(' ', strip=True); last = t
            i = slugify(t); n = 2
            while i in seen: i = f'{slugify(t)}-{n}'; n += 1
            seen.add(i); el.attrs = {'id': i}; continue
        if el.name == 'img':
            src = el.get('src') or el.get('data-image-src') or ''
            full = el.get('data-image-src') or src
            w, h = el.get('width') or el.get('data-width'), el.get('data-height')
            fig = BeautifulSoup(f'<figure class="kb-shot"><a href="{e(full)}"><img src="{e(src)}" alt="{e("Screenshot: " + last)}" loading="lazy" decoding="async"'
                                + (f' width="{w}"' if w else '') + '></a></figure>', 'html.parser').figure
            (el.parent if el.parent and el.parent.name == 'span' else el).replace_with(fig) if True else None
            continue
        if el.name in ('svg', 'path', 'circle', 'rect'):   # the note icon keeps its drawing attributes
            continue
        if el.name == 'aside' and 'kb-note' in (el.get('class') or []): continue
        keep = KEEP.get(el.name, [])
        el.attrs = {k: v for k, v in el.attrs.items() if k in keep}
        if el.name == 'a': el['href'] = kb_href(el.get('href'))
    for el in pc.find_all(['span', 'div', 'colgroup', 'col']):
        if el.parent is None: continue   # already removed with its parent
        if el.name in ('colgroup', 'col'): el.decompose()
        elif not (el.parent and el.parent.name == 'aside'): el.unwrap()
    for li in pc.find_all('li'):   # a list item holding one paragraph reads cleaner without it
        ps = li.find_all('p', recursive=False)
        if len(ps) == 1 and len([c for c in li.contents if isinstance(c, Tag)]) <= 2: ps[0].unwrap()
    for t in pc.find_all('table'):
        wrap = BeautifulSoup('<div class="dx-tw"></div>', 'html.parser').div
        t.replace_with(wrap); wrap.append(t)
    for p in pc.find_all('p'):
        if not p.get_text(strip=True) and not p.find(['img', 'figure']): p.decompose()
    for fig in pc.select('p > figure.kb-shot'): fig.parent.unwrap()
    body = ''.join(str(c) for c in pc.contents)
    return re.sub(r'\s+local-id="[^"]*"', '', body)

articles = []
for pid, slug in PAGES:
    f = src / f'{slug}.htm'
    if not f.exists(): print('skip, not downloaded:', slug); continue
    soup = BeautifulSoup(f.read_text(encoding='utf-8', errors='ignore'), 'html.parser')
    pc = soup.select_one('.kb-page-content')
    if not pc: print('skip, no content:', slug); continue
    title = soup.select_one('h1.page-title').get_text(' ', strip=True)
    meta = soup.select_one('.article-meta').get_text(' ', strip=True) if soup.select_one('.article-meta') else ''
    by = re.search(r'By (.+?) \d+ min read', meta); mins = re.search(r'(\d+) min read', meta); upd = re.search(r'Updated ([A-Z][a-z]{2} \d{1,2}, \d{4})', meta)
    body = clean(pc, title)
    toc = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    desc = re.sub(r'\s+', ' ', BeautifulSoup(body, 'html.parser').get_text(' ', strip=True))[:155].rsplit(' ', 1)[0] + '…'
    articles.append(dict(slug=slug, pid=pid, title=title, by=by.group(1) if by else '', mins=mins.group(1) if mins else '',
                         upd=upd.group(1) if upd else '', body=body, toc=toc, group=group_of(slug), desc=desc))

for a in articles:
    same = [b for b in articles if NODE[b['slug']]['path'] == NODE[a['slug']]['path'] and b is not a][:8]
    toc_html = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in a['toc'])
    aside = (f'<aside class="co-toc" aria-labelledby="tocT"><h2 id="tocT">On this page</h2><ol>{toc_html}</ol>'
             '<div class="co-progress" aria-hidden="true"><i></i></div></aside>') if len(a['toc']) > 1 else ''
    meta = ''.join(x for x in (f'<span class="by">{e(a["by"])}</span>' if a['by'] else '',
                               f'<span>{CAL}Updated {e(a["upd"])}</span>' if a['upd'] else '',
                               f'<span>{CLOCK}{a["mins"]} min read</span>' if a['mins'] else ''))
    rel = ''.join(f'<li><a href="{local(b["slug"])}">{e(b["title"])}</a></li>' for b in same)
    MAIN = f'''<section class="co-hero kb-hero" id="top">
    <div class="wrap">
      <nav class="lib-crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><a href="knowledgebase.html">Knowledgebase</a><span aria-hidden="true">/</span><span aria-current="page">{e(a["title"] if len(a["title"]) < 60 else a["title"][:57].rsplit(" ", 1)[0] + "…")}</span></nav>
      <div class="dx-chips"><span class="dx-chip">Knowledgebase</span><a class="dx-chip" href="knowledgebase-library.html#{sec_id(NODE[a["slug"]]["path"])}">{e(a["group"])}</a></div>
      <h1 class="co-h1" style="max-width:22em">{e(a["title"])}</h1>
      <div class="dx-meta">{meta}</div>
    </div>
  </section>

  <section class="co-sec tight last">
    <div class="wrap co-doc{'' if aside else ' solo'}">
      {aside}
      <article class="co-prose kb-prose">
{a["body"]}
        <aside class="kb-help"><b>Still stuck?</b><span>Our support engineers can help. For an urgent issue, call and choose option 2.</span><a class="btn btn-primary" href="support.html#triage">Get help</a></aside>
        {f'<nav class="kb-rel" aria-label="More in {e(a["group"])}"><h2>More in {e(a["group"])}</h2><ul>{rel}</ul></nav>' if rel else ''}
      </article>
    </div>
  </section>
'''
    doc = (head_top + f'<title>{e(a["title"])} · Lepide Knowledgebase</title>\n<meta name="description" content="{e(a["desc"])}">\n'
           + links + '<link rel="stylesheet" href="assets/library.css?v=4">\n<link rel="stylesheet" href="assets/company.css?v=11">\n<link rel="stylesheet" href="assets/detail.css?v=13">\n<link rel="stylesheet" href="assets/kb.css?v=5">\n'
           + body_top + '<main id="main">\n' + MAIN + '</main>' + footer + scripts)
    # links whose text is a bare knowledgebase address read as the article's title
    doc = re.sub(r'>\s*https?://www\.lepide\.com/knowledgebase/\?page_id=\d+&(?:amp;)?slug=([a-z0-9-]+)\s*</a>',
                 lambda m: '>' + e(NODE[m.group(1)]['title']) + '</a>' if m.group(1) in NODE else m.group(0), doc)
    (root / local(a['slug'])).write_text(doc.replace('<pre>', '<pre tabindex="0">'), encoding='utf-8')
print('knowledgebase articles', len(articles))
(root / 'tools/kb-articles.json').write_text(__import__('json').dumps([{k: a[k] for k in ('slug', 'pid', 'title', 'group', 'upd', 'desc')} for a in articles], indent=1), encoding='utf-8')

# ---------------------------------------------------------------- the whole library on one page
built = {a['slug'] for a in articles}
CHEV = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>'
def tree_html(level_path):
    # sections directly under level_path, then the articles in it
    kids = []
    for n in TREE:
        if len(n['path']) > len(level_path) and n['path'][:len(level_path)] == level_path:
            nxt = n['path'][len(level_path)]
            if nxt not in kids: kids.append(nxt)
    here = [n for n in TREE if n['path'] == level_path and n['slug'] in built]
    out = ''
    if here:
        out += '<ul class="kl-list">' + ''.join(f'<li data-t="{e(n["title"].lower())}"><a href="{local(n["slug"])}">{e(n["title"])}</a></li>' for n in here) + '</ul>'
    for k in kids:
        sub = level_path + [k]
        count = sum(1 for n in TREE if n['path'][:len(sub)] == sub and n['slug'] in built)
        if not count: continue
        out += (f'<details class="kl-sec" id="{sec_id(sub)}"{" open" if len(sub) <= 2 else ""}><summary>{CHEV}<span>{e(tidy_sec(k))}</span><em>{count}</em></summary>'
                + tree_html(sub) + '</details>')
    return out
root_path = TREE[0]['path'][:1]
MAINL = f'''<section class="co-hero kl-hero" id="top">
    <div class="wrap">
      <nav class="lib-crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><a href="knowledgebase.html">Knowledgebase</a><span aria-hidden="true">/</span><span aria-current="page">Full library</span></nav>
      <h1 class="co-h1">The full <em>library.</em></h1>
      <p class="co-lede">All {len(articles)} knowledgebase articles, in the order Lepide's technical library keeps them. Filter by title, or open a section.</p>
      <label class="lib-srch kl-q"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg><input id="klQ" type="search" placeholder="Filter {len(articles)} articles by title" aria-label="Filter articles by title"></label>
      <p class="kl-count" id="klCount" aria-live="polite"></p>
    </div>
  </section>
  <section class="co-sec tight last">
    <div class="wrap kl-tree">{tree_html(root_path)}</div>
  </section>
'''
KLJS = """<script>
(() => {
  const q = document.getElementById('klQ'), count = document.getElementById('klCount');
  const items = [...document.querySelectorAll('.kl-list li')], secs = [...document.querySelectorAll('.kl-sec')];
  const open0 = new Map(secs.map(d => [d, d.open]));
  const run = () => {
    const v = q.value.trim().toLowerCase(); let n = 0;
    items.forEach(li => { const hit = !v || li.dataset.t.includes(v); li.hidden = !hit; if (hit) n++; });
    secs.forEach(d => { const k = d.querySelectorAll('.kl-list li:not([hidden])').length, em = d.querySelector(':scope > summary em'); em.dataset.n = em.dataset.n || em.textContent; em.textContent = v ? k : em.dataset.n; d.hidden = !k; d.open = v ? !!k : open0.get(d); });
    count.textContent = v ? (n ? n + ' article' + (n === 1 ? '' : 's') + ' match' : 'No article titles match. Try site search.') : '';
  };
  q.addEventListener('input', run);
  if (location.hash) { const d = document.getElementById(location.hash.slice(1)); if (d) { let x = d; while (x && x.tagName === 'DETAILS') { x.open = true; x = x.parentElement.closest('details'); } } }
})();
</script>
"""
docl = (head_top + '<title>Knowledgebase library · Lepide</title>\n<meta name="description" content="Every Lepide knowledgebase article, by section.">\n'
        + links + '<link rel="stylesheet" href="assets/library.css?v=4">\n<link rel="stylesheet" href="assets/company.css?v=11">\n<link rel="stylesheet" href="assets/kb.css?v=5">\n'
        + body_top + '<main id="main">\n' + MAINL + '</main>' + footer + scripts.replace('</body>', KLJS + '</body>'))
(root / 'knowledgebase-library.html').write_text(docl, encoding='utf-8')
print('library page with', len(articles), 'articles')

