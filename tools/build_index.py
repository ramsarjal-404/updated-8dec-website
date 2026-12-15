# Makes the site's content findable.
#  1. assets/idx-site.js: every page (title, type, summary, date) for the header search and search.html.
#  2. The blog and how-to listings get an "All posts" / "All guides" index: every post as a compact row, with search
#     over all of them, topic filters with true counts, sorting and numbered pages (assets/post-index.js).
#     The live site gives a topic only to the posts on its listing page; the rest get one of the same topics from
#     their titles (RULES below).
#  3. search.html, the full results page, built from the About page's header and footer.
# usage: python3 -I tools/build_index.py <site root>              add new pages to the search index, drop deleted ones
#        python3 -I tools/build_index.py <site root> --refresh    rebuild every search row from the pages as they are now
#        python3 -I tools/build_index.py <site root> --pages      also rewrite parts 2-5 (listings, search.html, author pages, topic hubs)
# By default only assets/idx-site.js changes, and rows already in it are kept as they are: many titles and summaries
# there were tuned by hand. Parts 2-5 are opt-in because their templates predate later hand edits to those pages
# (author and topic pages, the listing headers): running them overwrites that work, so check the diff after --pages.
import re, sys, html, json, glob, datetime, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import topics as TP  # noqa: E402  the one topic system
from pi_words import extra as pi_extra  # noqa: E402  only the search words a row doesn't show

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
root = pathlib.Path(ARGS[0] if ARGS else '.')
SKIP = {'index.backup-before-ai-era.html', '404.html', 'search.html'}
e = lambda s: html.escape(s, quote=True)
txt = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()

def clip(s, n):
    s = s.strip()
    if len(s) <= n: return s
    cut = s[:n].rsplit(' ', 1)[0].rstrip(',;:–-')
    return cut + '…'

# ---------------------------------------------------------------- what kind of page is it
COMPANY = {'about-us.html', 'careers.html', 'partners.html', 'become-a-partner.html', 'find-a-partner.html', 'register-a-deal.html',
           'deal-register-terms-and-conditions.html', 'contact-us.html', 'support.html', 'privacy-policy.html', 'meet-the-team.html',
           'knowledgebase.html', 'lepide-demo.html', 'lepide-pricing.html', 'in-browser-demo.html', 'roi-calculator.html', 'index.html',
           'ai-readiness-assessment.html', 'ad-self-assessment.html', 'data-risk-assessment.html', 'free-trial.html', 'customer-portal.html', 'portal-sign-in.html', 'portal-request-access.html', 'portal-reset-password.html', 'partner-portal.html', 'partner-reset-password.html'}
HUBS = {'blog.html', 'how-to.html', 'cyber-learning.html', 'news.html', 'research.html', 'whitepapers.html', 'ebooks.html',
        'policy-templates.html', 'case-studies.html', 'datasheets.html', 'live-sessions.html', 'ciso-talks.html', 'freeware.html',
        'platforms.html', 'use-cases.html', 'industries.html', 'compliance.html', 'compare.html'}
PREFIX = [('blog-', 'Blog'), ('how-to-', 'How-to guide'), ('cyber-learning-', 'Cyber Learning'), ('news-', 'News'),
          ('research-', 'Research'), ('whitepaper-', 'Whitepaper'), ('ebook-', 'eBook'), ('policy-template-', 'Policy template'),
          ('case-study-', 'Case study'), ('live-session-', 'Live session'), ('careers-', 'Careers'), ('freeware', 'Free tool'),
          ('industry-', 'Industry'), ('lepide-vs-', 'Comparison'), ('active-directory-self-service', 'Product'), ('author-', 'Author'), ('topic-', 'Topic'), ('kb-', 'Knowledgebase')]
def kind(f):
    for p, k in PREFIX:
        if f.startswith(p): return k
    if f in HUBS: return 'Resources' if f not in ('platforms.html', 'use-cases.html', 'industries.html', 'compliance.html', 'compare.html') else 'Solutions'
    if f in COMPANY: return 'Lepide'
    if f.startswith('lepide-') or f == 'mobile-app.html': return 'Product'
    if '-compliance' in f: return 'Compliance'
    return 'Solution'

MONTHS = {m: i for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'], 1)}
def iso(d):
    m = re.match(r'([A-Z][a-z]+) (\d{1,2}), (\d{4})', d or '')
    return f'{m.group(3)}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}' if m and m.group(1) in MONTHS else ''
def nice(isod):
    if not isod: return ''
    d = datetime.date.fromisoformat(isod); return f'{d.day} {d.strftime("%b")} {d.year}'

def nice_b(isod):
    # the list's date column: the day large, then month and year (reads as "03 Nov 2026")
    if not isod: return ''
    d = datetime.date.fromisoformat(isod); return f'<b>{d.day:02d}</b> {d.strftime("%b")} {d.year}'

def page_meta(f):
    s = (root / f).read_text(encoding='utf-8')
    main = s[s.find('<main'):s.find('</main>')] if '<main' in s else s
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', main, re.S)
    t = txt(h1.group(1)) if h1 else ''
    if not t or len(t) < 3:
        tt = re.search(r'<title>(.*?)</title>', s, re.S); t = txt(tt.group(1)).split(' | ')[0].split(' - ')[0] if tt else f
    d = re.search(r'<meta name="description" content="([^"]*)"', s)
    d = html.unescape(d.group(1)) if d else ''
    if not d:
        p = re.search(r'<p[^>]*>(.{40,}?)</p>', main, re.S); d = txt(p.group(1)) if p else ''
    hero = main[:main.find('co-sec')] if 'co-sec' in main else main[:4000]
    dt = re.search(r'(?:Published|Updated|Last updated) ([A-Z][a-z]+ \d{1,2}, \d{4})', hero)
    by = re.search(r'<(?:span|a) class="by"[^>]*>(?:<img[^>]*>)?([^<]*)</(?:span|a)>', hero)
    aimg = re.search(r'class="by"[^>]*><img src="([^"]+)"', hero)
    bio = re.search(r'<aside class="dx-author".*?<p>(.*?)</p>', main, re.S)
    mins = re.search(r'(\d+) min read', hero)
    chip = re.findall(r'<a class="dx-chip" href="[^"]*">([^<]*)</a>', hero)
    body = re.search(r'<article\b[^>]*>(.*?)</article>', main, re.S)
    body = body.group(1) if body else main[len(hero):]
    body = re.sub(r'<(script|svg|style|aside|nav|figure|template)\b.*?</\1>', ' ', body, flags=re.S)
    x = ' '.join(txt(body).split()[:60])
    return dict(u=f, t=t, d=d, k=kind(f), dt=iso(dt.group(1)) if dt else '', a=html.unescape(by.group(1).strip()) if by else '',
                ai=aimg.group(1) if aimg else '', bio=txt(bio.group(1)) if bio else '',
                m=mins.group(1) if mins else '', tp=html.unescape(chip[0]) if chip else '', x=x)

pages = sorted(p.name for p in root.glob('*.html') if p.name not in SKIP and not p.name.startswith(('author-', 'topic-', 'preview-'))
               and 'http-equiv="refresh"' not in p.read_text(encoding='utf-8')[:3000])   # pages that forward elsewhere (tools/kb_pointers.py) are not listed
META = {f: page_meta(f) for f in pages}

# ---------------------------------------------------------------- 1. the site search index
rows = [[m['u'], m['t'], m['k'], clip(m['d'], 150), m['dt'], m['x']] for m in META.values()]
old = root / 'assets/idx-site.js'
if '--refresh' not in sys.argv and old.exists():
    # keep the rows already there (hand-tuned titles and summaries); add pages that are new, drop ones that are gone
    have = {r[0]: r for r in json.loads(re.search(r'window\.LP_SITE = (.*);\s*$', old.read_text(encoding='utf-8'), re.S).group(1))}
    added = [r[0] for r in rows if r[0] not in have]
    rows = [have.get(r[0], r) for r in rows]
    print('idx-site.js kept', len(rows) - len(added), 'added', len(added), added[:10], 'dropped', len(set(have) - set(META)))
(root / 'assets/idx-site.js').write_text(
    '/* Every page of the site for the header search and search.html: [url, title, type, summary, date, first 60 words]. Generated by tools/build_index.py. */\n'
    'window.LP_SITE = ' + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
print('idx-site.js', len(rows), 'pages')
if '--pages' not in sys.argv: sys.exit(0)

# ---------------------------------------------------------------- 2. post indexes on the listings
RULES = {
    'blog': [('Ransomware', r'ransomware|malware|wiper|extortion'),
             ('Compliance', r'complian|gdpr|hipaa|\bsox\b|sarbanes|\bpci\b|cjis|\bnist\b|iso ?27001|ccpa|cpra|glba|fisma|cmmc|\bdora\b|nis ?2|regulat|soc ?2|ferpa|fedramp|nydfs|privacy law|data protection act|itar|lgpd|popia|pipeda'),
             ('Access Management', r'permission|access|privileg|password|identit|zero trust|kerberos|ntlm|\bmfa\b|authenticat|account|\bgroups?\b|admin|entitlement|rbac|role-based|\biam\b|\bpam\b|lockout|credential|sign-in|login|logon'),
             ('Audit & Visibility', r'audit|monitor|\blogs?\b|logging|event id|track|report|visibility|siem|change')],
    'how-to': [('PowerShell', r'powershell'), ('SharePoint', r'sharepoint|onedrive'),
               ('Microsoft 365', r'office 365|microsoft 365|entra|azure ad|exchange online|\bteams\b'),
               ('Exchange Server', r'exchange|mailbox'), ('File Server', r'file server|ntfs|files? and folders|folders?\b|\bfiles?\b'),
               ('Group Policy', r'group policy|\bgpo'), ('SQL', r'\bsql\b')],
}
DEFAULT = {'blog': 'Data Security', 'how-to': 'Active Directory'}
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
SEARCH_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>'

def listed_topics(listing):
    s = (root / listing).read_text(encoding='utf-8'); out = {}
    for href, tp in re.findall(r'<a class="lib-it ar-card" href="([^"]+)" data-topic="([^"]*)"', s): out[href] = html.unescape(tp)
    lead = re.search(r'<a class="ar-lead" href="([^"]+)".*?<p class="lib-tt">([^<]*)</p>', s, re.S)
    if lead: out[lead.group(1)] = html.unescape(lead.group(2))
    return out

def topic_for(sec, m, listed):
    if m['u'] in listed: return listed[m['u']]
    if m['tp'] and sec != 'news': return m['tp']   # news pages are tagged by year, not topic
    low = m['t'].lower()
    for name, rx in RULES[sec]:
        if re.search(rx, low): return name
    return DEFAULT[sec]

_IC = lambda d: f'<span class="pi-ic" aria-hidden="true"><svg viewBox="0 0 24 24">{d}</svg></span>'
NODATE = {'how-to': _IC('<path d="M15 4a5 5 0 00-4.6 6.9L4 17.3V20h2.7l6.4-6.4A5 5 0 0020 9l-3 1-2-2 1-3z"/>'),
          'blog': _IC('<path d="M7 3h7l5 5v12a1 1 0 01-1 1H7a1 1 0 01-1-1V4a1 1 0 011-1z"/><path d="M14 3v5h5M9 13h7M9 17h5"/>'),
          'news': _IC('<path d="M4 6h13v13H6a2 2 0 01-2-2zM17 9h3v8a2 2 0 01-2 2"/><path d="M8 10h5M8 14h5"/>')}

def build(sec, listing, noun, nouns, order):
    s = (root / listing).read_text(encoding='utf-8')
    # remember the topics the live listing gave, from the first run's cards or from an earlier index
    keep = root / f'tools/listing-topics-{sec}.json'
    listed = json.loads(keep.read_text(encoding='utf-8')) if keep.exists() else {}
    listed.update(listed_topics(listing))
    if sec == 'news': listed = {}   # the news cards are tagged by year, not topic: topics come from RULES
    else: keep.write_text(json.dumps(listed, indent=1, ensure_ascii=False, sort_keys=True), encoding='utf-8')
    posts = [META[f] for f in pages if f.startswith(sec + '-')]
    for m in posts: m['topic'] = topic_for(sec, m, listed)
    posts.sort(key=lambda m: (m['dt'] or '0000', m['t']), reverse=True)
    topics = {}
    for m in posts: topics[m['topic']] = topics.get(m['topic'], 0) + 1
    tabs = f'<button type="button" data-f="all" aria-pressed="true">All <em>{len(posts)}</em></button>' + ''.join(
        f'<button type="button" data-f="{e(t)}" aria-pressed="false">{e(t)} <em>{topics[t]}</em></button>' for t in order if t in topics)
    lis = []
    for m in posts:
        meta = f'<span class="pi-tp">{e(m["topic"])}</span>'
        if m['dt']: meta += f'<time datetime="{m["dt"]}">{nice_b(m["dt"])}</time>'
        else: meta += NODATE.get(sec, '')   # undated: a type icon where the day would be (same as site search)
        if m['m']: meta += f'<span>{m["m"]} min read</span>'
        x = pi_extra(' '.join([m['t'], m['d'], m['topic'], m['a']]), m['t'], clip(m['d'], 170), m['topic'])
        lis.append(f'<li class="pi-row" data-topic="{e(m["topic"])}" data-date="{m["dt"]}"' + (f' data-x="{e(x)}"' if x else '') + f'><a href="{m["u"]}">'
                   f'<span class="pi-meta">{meta}</span><span class="pi-t">{e(m["t"])}</span><span class="pi-d">{e(clip(m["d"], 170))}</span>{ARROW}</a></li>')
    N = len(posts)
    index = (f'<div class="pi" id="all-{nouns.replace(" ", "-")}" data-noun="{noun}" data-nouns="{nouns}" data-per="20">\n'
             f'        <div class="pi-head"><h2 class="pi-h" id="piT">All {nouns}</h2><p class="pi-sub">Every {noun} we have published, newest first. Search them all, or pick a topic.</p></div>\n'
             f'        <nav class="tp-row" aria-label="Topic hubs"><span>Topic hubs</span>' + ''.join(f'<a href="{TP.hub(sl)}">{e(nm)}</a>' for sl, nm, _, _ in TP.TOPICS) + '</nav>\n'
             f'        <div class="lib-bar pi-bar"><div class="lib-tabs pi-tabs" role="group" aria-label="Filter by topic">{tabs}</div>'
             f'<div class="pi-tools"><label class="lib-srch">{SEARCH_ICON}<input class="pi-q" type="search" placeholder="Search {N} {nouns}" aria-label="Search all {N} {nouns}" aria-controls="piList"></label>'
             f'<label class="pi-sortw"><span class="sr-only">Sort {nouns}</span><select class="pi-sort"><option value="new">Newest first</option><option value="old">Oldest first</option><option value="az">A to Z</option></select></label></div></div>\n'
             f'        <p class="pi-count" tabindex="-1" aria-live="polite">{N} {nouns}, newest first</p>\n'
             f'        <ol class="pi-list" id="piList" aria-labelledby="piT">{"".join(lis)}</ol>\n'
             f'        <div class="pi-empty" hidden><p class="pi-empty-t"></p><p><button type="button" class="pi-clear">Clear search and topic</button> <a class="pi-site" href="search.html">Search all of Lepide</a></p></div>\n'
             f'        <nav class="pi-pages" aria-label="Pages of {nouns}" hidden></nav>\n'
             f'      </div>')
    return s, index, N, topics

def ensure_assets(s):
    if 'assets/post-index.css' not in s:
        s = s.replace('</head>', '<link rel="stylesheet" href="assets/post-index.css?v=9">\n</head>', 1)
    if 'assets/post-index.js' not in s:
        s = re.sub(r'(<script src="assets/library\.js[^"]*"></script>\n)', r'\1<script src="assets/post-index.js?v=1"></script>\n', s, count=1)
    return s

START, END = '<!-- POST INDEX -->', '<!-- /POST INDEX -->'

# blog: lead post, the six latest as cards, then every post
s, index, N, topics = build('blog', 'blog.html', 'post', 'posts', ['Data Security', 'Access Management', 'Audit & Visibility', 'Compliance', 'Ransomware'])
if START in s:
    a = s.index(START); b = s.index(END) + len(END)
    latest = re.search(r'<div class="ar-grid pi-latest">(.*?)</div><!-- /latest -->', s[a:b], re.S).group(1)
else:
    a = s.index('<h2 class="ar-h">More Posts</h2>')
    b = s.index('<div class="ar-more">', a); b = s.index('</div>', b) + len('</div>')
    grid = s[a:b]; starts = [m.start() for m in re.finditer(r'<a class="lib-it ar-card"', grid)]
    latest = ''.join(grid[i:grid.index('</a>', i) + 4] for i in starts[:6])
latest = latest.replace('class="lib-it ar-card"', 'class="ar-card"')
block = (f'{START}<h2 class="ar-h">Latest posts</h2><div class="ar-grid pi-latest">{latest}</div><!-- /latest -->\n      '
         + index + END)
s = ensure_assets(s[:a] + block + s[b:])
(root / 'blog.html').write_text(s, encoding='utf-8'); print('blog.html index', N, topics)

# how-to: every guide (the cards had no pictures, so the index replaces them)
s, index, N, topics = build('how-to', 'how-to.html', 'guide', 'guides', ['Active Directory', 'File Server', 'Group Policy', 'SharePoint', 'Exchange Server', 'SQL', 'Microsoft 365', 'PowerShell'])
if START in s:
    a = s.index(START); b = s.index(END) + len(END); lead = ''
else:
    sec = s.index('<section class="lib ar" aria-label="How-to">'); a = s.index('<div class="wrap">', sec) + len('<div class="wrap">')
    b = s.index('\n    </div>\n  </section>', a); lead = '\n      '
s = ensure_assets(s[:a] + lead + START + index + END + s[b:])
(root / 'how-to.html').write_text(s, encoding='utf-8'); print('how-to.html index', N, topics)

# news: the illustrated cards stay on top, then every news item as an index
RULES['news'] = [('Product releases', r'releas|launch|version|update|new feature|introduc|unveil|announces? (the )?(new|availability)')]
DEFAULT['news'] = 'Company news'
s, index, N, topics = build('news', 'news.html', 'news item', 'news items', ['Product releases', 'Company news'])
index = index.replace('Every news item we have published', 'Every announcement we have published')
if START in s:
    a = s.index(START); b = s.index(END) + len(END); lead = ''
else:
    sec = s.index('<section class="lib ar" aria-label="News">'); end = s.index('\n  </section>', sec) + len('\n  </section>')
    a = b = end; lead = '\n\n  <section class="lib ar" aria-label="All news">\n    <div class="wrap">\n      '
s = ensure_assets(s[:a] + lead + START + index + END + ('\n    </div>\n  </section>' if lead else '') + s[b:])
(root / 'news.html').write_text(s, encoding='utf-8'); print('news.html index', N, topics)

# ---------------------------------------------------------------- 3. search.html
about = (root / 'about-us.html').read_text(encoding='utf-8')
head_top = about[:about.index('<title>')]
links = about[about.index('<link rel="preconnect"'):about.index('</head>')]
links = re.sub(r'<link rel="stylesheet" href="assets/(about|library)\.css[^"]*">\n?', '', links)
body_top = re.sub(r'(<a [^>]*?) aria-current="page"', r'\1', about[about.index('</head>'):about.index('<main id="main">')])
footer = re.sub(r'(<a [^>]*?) aria-current="page"', r'\1', about[about.index('</main>') + 7:about.index('<script src="assets/site.js')])
scripts = about[about.index('<script src="assets/site.js'):]
scripts = re.sub(r'<script src="assets/(about|fx-glyph-sonar|fx-mark)\.js[^"]*"></script>\n?', '', scripts)
scripts = scripts.replace('<script src="https://cdn.jsdelivr.net/npm/lenis', '<script src="assets/idx-site.js?v=2"></script>\n<script src="assets/site-search.js?v=8"></script>\n<script src="https://cdn.jsdelivr.net/npm/lenis', 1)
MAIN = f'''<section class="sr" id="srPage" aria-labelledby="srT">
  <div class="wrap">
    <nav class="lib-crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><span aria-current="page">Search</span></nav>
    <h1 id="srT">Search Lepide</h1>
    <form class="sr-form" action="search.html" role="search"><label class="lib-srch sr-box">{SEARCH_ICON}<input id="srQ" name="q" type="search" placeholder="Search guides, products, posts and resources" aria-label="Search Lepide" autocomplete="off"></label><button class="btn btn-primary" type="submit">Search</button></form>
    <div class="lib-tabs sr-tabs" role="group" aria-label="Filter results by type"></div>
    <p class="pi-count sr-count" tabindex="-1" aria-live="polite"></p>
    <ol class="pi-list sr-list" id="srList"></ol>
    <div class="sr-empty" hidden></div>
    <nav class="pi-pages sr-pages" aria-label="Pages of results" hidden></nav>
  </div>
</section>
'''
doc = (head_top + '<title>Search · Lepide</title>\n<meta name="description" content="Search every Lepide guide, blog post, product page and resource.">\n'
       + links + '<link rel="stylesheet" href="assets/library.css?v=4">\n<link rel="stylesheet" href="assets/post-index.css?v=9">\n'
       + body_top + '<main id="main">\n' + MAIN + '</main>' + footer + scripts)
(root / 'search.html').write_text(doc, encoding='utf-8'); print('search.html written')

# ---------------------------------------------------------------- 4. author pages
slug = lambda name: re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
WRITTEN = ('Blog', 'How-to guide', 'Cyber Learning', 'News')
by_author = {}
for m in META.values():
    if m['a'] and m['k'] in WRITTEN: by_author.setdefault(m['a'], []).append(m)
for name, posts in sorted(by_author.items()):
    posts.sort(key=lambda m: (m['dt'] or '0000', m['t']), reverse=True)
    img = next((m['ai'] for m in posts if m['ai']), ''); bio = next((m['bio'] for m in posts if m['bio']), '')
    kinds = {}
    for m in posts: kinds[m['k']] = kinds.get(m['k'], 0) + 1
    tabs = f'<button type="button" data-f="all" aria-pressed="true">All <em>{len(posts)}</em></button>' + ''.join(
        f'<button type="button" data-f="{e(k)}" aria-pressed="false">{e(k)} <em>{kinds[k]}</em></button>' for k in WRITTEN if k in kinds)
    rows = ''.join(
        f'<li class="pi-row" data-topic="{e(m["k"])}" data-date="{m["dt"]}"' + (f' data-x="{e(x)}"' if (x := pi_extra(m["t"] + " " + m["d"] + " " + m["k"], m["t"], clip(m["d"], 170), m["k"])) else '') + f'><a href="{m["u"]}">'
        f'<span class="pi-meta"><span class="pi-tp">{e(m["k"])}</span>' + (f'<time datetime="{m["dt"]}">{nice_b(m["dt"])}</time>' if m['dt'] else '') +
        (f'<span>{m["m"]} min read</span>' if m['m'] else '') + f'</span><span class="pi-t">{e(m["t"])}</span><span class="pi-d">{e(clip(m["d"], 170))}</span>{ARROW}</a></li>'
        for m in posts)
    first = min((m['dt'] for m in posts if m['dt']), default='')
    head = (f'<div class="au-who">' + (f'<img src="{e(img)}" alt="" width="96" height="96">' if img else '') +
            f'<div><p class="eyebrow">Author</p><h1>{e(name)}</h1><p class="au-n">{len(posts)} article{"s" if len(posts) != 1 else ""} on the Lepide site'
            + (f', writing since {datetime.date.fromisoformat(first).year}' if first else '') + '.</p></div></div>'
            + (f'<p class="au-bio">{e(bio)}</p>' if bio else ''))
    MAINA = f'''<section class="sr au-page" aria-labelledby="piT">
  <div class="wrap">
    <nav class="lib-crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><a href="blog.html">Blog</a><span aria-hidden="true">/</span><span aria-current="page">{e(name)}</span></nav>
    {head}
    <div class="pi" id="all-articles" data-noun="article" data-nouns="articles" data-per="20">
      <div class="pi-head"><h2 class="pi-h" id="piT">Articles by {e(name)}</h2></div>
      <div class="lib-bar pi-bar"><div class="lib-tabs pi-tabs" role="group" aria-label="Filter by type">{tabs}</div><div class="pi-tools"><label class="lib-srch">{SEARCH_ICON}<input class="pi-q" type="search" placeholder="Search {len(posts)} articles" aria-label="Search articles by {e(name)}" aria-controls="piList"></label><label class="pi-sortw"><span class="sr-only">Sort articles</span><select class="pi-sort"><option value="new">Newest first</option><option value="old">Oldest first</option><option value="az">A to Z</option></select></label></div></div>
      <p class="pi-count" tabindex="-1" aria-live="polite">{len(posts)} articles, newest first</p>
      <ol class="pi-list" id="piList" aria-labelledby="piT">{rows}</ol>
      <div class="pi-empty" hidden><p class="pi-empty-t"></p><p><button type="button" class="pi-clear">Clear search and type</button> <a class="pi-site" href="search.html">Search all of Lepide</a></p></div>
      <nav class="pi-pages" aria-label="Pages of articles" hidden></nav>
    </div>
  </div>
</section>
'''
    sc = scripts.replace('<script src="assets/idx-site.js?v=2"></script>\n<script src="assets/site-search.js?v=8"></script>\n', '<script src="assets/post-index.js?v=1"></script>\n', 1)
    doc = (head_top + f'<title>{e(name)} · Lepide</title>\n<meta name="description" content="Articles by {e(name)} on data security, identity and compliance.">\n'
           + links + '<link rel="stylesheet" href="assets/library.css?v=4">\n<link rel="stylesheet" href="assets/post-index.css?v=9">\n'
           + body_top + '<main id="main">\n' + MAINA + '</main>' + footer + sc)
    (root / f'author-{slug(name)}.html').write_text(doc, encoding='utf-8')
print('author pages', len(by_author))

# ---------------------------------------------------------------- 5. topic hubs
HUB_KINDS = ['Blog', 'How-to guide', 'Live session', 'Cyber Learning', 'Whitepaper', 'eBook', 'Policy template', 'Case study', 'Research', 'News']
START_KINDS = ('Product', 'Solution', 'Compliance', 'Industry')
for slug_t, name_t, blurb_t, _ in TP.TOPICS:
    mine = [m for m in META.values() if slug_t in TP.topics_for(m['t'], m['u'])]
    start = [m for m in mine if m['k'] in START_KINDS][:8]
    tools_ = [m for m in mine if m['k'] == 'Free tool'][:4]
    reads = sorted([m for m in mine if m['k'] in HUB_KINDS], key=lambda m: (m['dt'] or '0000', m['t']), reverse=True)
    kinds = {}
    for m in reads: kinds[m['k']] = kinds.get(m['k'], 0) + 1
    tabs = f'<button type="button" data-f="all" aria-pressed="true">All <em>{len(reads)}</em></button>' + ''.join(
        f'<button type="button" data-f="{e(k)}" aria-pressed="false">{e(k)} <em>{kinds[k]}</em></button>' for k in HUB_KINDS if k in kinds)
    rows = ''.join(
        f'<li class="pi-row" data-topic="{e(m["k"])}" data-date="{m["dt"]}"' + (f' data-x="{e(x)}"' if (x := pi_extra(m["t"] + " " + m["d"] + " " + m["k"], m["t"], clip(m["d"], 170), m["k"])) else '') + f'><a href="{m["u"]}">'
        f'<span class="pi-meta"><span class="pi-tp">{e(m["k"])}</span>' + (f'<time datetime="{m["dt"]}">{nice_b(m["dt"])}</time>' if m['dt'] else '') +
        f'</span><span class="pi-t">{e(m["t"])}</span><span class="pi-d">{e(clip(m["d"], 170))}</span>{ARROW}</a></li>' for m in reads)
    card = lambda m: f'<a class="tp-card" href="{m["u"]}"><small>{e(m["k"])}</small><b>{e(m["t"])}</b><span>{e(clip(m["d"], 110))}</span></a>'
    CUR = ' aria-current="page"'
    others = ''.join(f'<a href="{TP.hub(sl)}"{CUR if sl == slug_t else ""}>{e(nm)}</a>' for sl, nm, _, _ in TP.TOPICS)
    MAINT = f'''<section class="sr tp-page" aria-labelledby="tpT">
  <div class="wrap">
    <nav class="lib-crumb" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><span>Topics</span><span aria-hidden="true">/</span><span aria-current="page">{e(name_t)}</span></nav>
    <p class="eyebrow" style="margin-top:14px">Topic</p>
    <h1 id="tpT">{e(name_t)}</h1>
    <p class="tp-lede">{e(blurb_t)}</p>
    <nav class="tp-row" aria-label="Other topics">{others}</nav>
    {f'<h2 class="tp-h">Start here</h2><div class="tp-cards">' + ''.join(card(m) for m in start) + '</div>' if start else ''}
    {f'<h2 class="tp-h">Free tools</h2><div class="tp-cards">' + ''.join(card(m) for m in tools_) + '</div>' if tools_ else ''}
    <div class="pi" id="all-reading" data-noun="article" data-nouns="articles" data-per="20">
      <div class="pi-head"><h2 class="pi-h" id="piT">Everything on {e(name_t)}</h2><p class="pi-sub">Posts, guides, live sessions and resources, newest first.</p></div>
      <div class="lib-bar pi-bar"><div class="lib-tabs pi-tabs" role="group" aria-label="Filter by type">{tabs}</div><div class="pi-tools"><label class="lib-srch">{SEARCH_ICON}<input class="pi-q" type="search" placeholder="Search {len(reads)} articles" aria-label="Search {e(name_t)} articles" aria-controls="piList"></label><label class="pi-sortw"><span class="sr-only">Sort articles</span><select class="pi-sort"><option value="new">Newest first</option><option value="old">Oldest first</option><option value="az">A to Z</option></select></label></div></div>
      <p class="pi-count" tabindex="-1" aria-live="polite">{len(reads)} articles, newest first</p>
      <ol class="pi-list" id="piList" aria-labelledby="piT">{rows}</ol>
      <div class="pi-empty" hidden><p class="pi-empty-t"></p><p><button type="button" class="pi-clear">Clear search and type</button> <a class="pi-site" href="search.html">Search all of Lepide</a></p></div>
      <nav class="pi-pages" aria-label="Pages of articles" hidden></nav>
    </div>
  </div>
</section>
'''
    sc = scripts.replace('<script src="assets/idx-site.js?v=2"></script>\n<script src="assets/site-search.js?v=8"></script>\n', '<script src="assets/post-index.js?v=1"></script>\n', 1)
    doc = (head_top + f'<title>{e(name_t)} · Lepide</title>\n<meta name="description" content="{e(blurb_t)}">\n'
           + links + '<link rel="stylesheet" href="assets/library.css?v=4">\n<link rel="stylesheet" href="assets/post-index.css?v=9">\n'
           + body_top + '<main id="main">\n' + MAINT + '</main>' + footer + sc)
    (root / TP.hub(slug_t)).write_text(doc, encoding='utf-8')
print('topic hubs', len(TP.TOPICS))

