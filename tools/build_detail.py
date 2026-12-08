"""Builds the detail pages (articles, resource downloads, case studies, product pages) from the live HTML saved in
<detail dir>/html, using the site's own shells. Run with the scratch venv's python:
    venv/bin/python -I build_detail.py <project dir> <detail dir> [only-prefix]"""
import html, json, math, os, re, sys
from pathlib import Path
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup, Comment, NavigableString, Tag
sys.path.insert(0, str(Path(__file__).resolve().parent))
import visuals as V  # noqa: E402  designed product visuals
import news_art as NA  # noqa: E402  news illustrations
import infographics as IG  # noqa: E402  redesigned infographics, promos and videos
import product_screens as PS  # noqa: E402  screenshots of the new Lepide console
import covers as CV  # noqa: E402  Radar and Blueprint covers
import ctas as CT  # noqa: E402  one set of call-to-action labels, and the free trial path
import tidy as TD  # noqa: E402  small clean-ups to copied article text
import facts as FX  # noqa: E402  company facts kept in one place
import topics as TP  # noqa: E402  the one topic system and its hub pages
import svg_ids as SI  # noqa: E402  unique ids inside repeated inline SVGs
import title_breaks as TB  # noqa: E402  break points in very long title words

ROOT = Path(sys.argv[1]); D = Path(sys.argv[2]); ONLY = sys.argv[3] if len(sys.argv) > 3 else ''
HT = D / 'html'
LV = 'https://www.lepide.com/'
e = html.escape

# ====================================================================== naming and links
def norm(path):
    p = urlparse(path).path if path.startswith('http') else path
    return p.strip('/')

def local_name(path):
    p = norm(path)
    sec, _, rest = p.partition('/')
    slug = re.sub(r'\.html?$', '', rest.strip('/')).lower()
    if sec == 'how-to': return 'how-to-' + re.sub(r'^how-to-', '', slug) + '.html'
    if sec in ('cyber-learning', 'blog', 'news', 'whitepaper', 'ebook', 'research', 'freeware', 'industry'):
        return f'{sec}-{slug}.html'
    if sec == 'policytemplates': return f'policy-template-{slug}.html'
    if sec == 'casestudy': return f'case-study-{slug}.html'
    if sec in ('data-security-platform', 'lepideauditor', 'lepide-identify'): return slug + '.html'
    if sec == 'careers' and slug: return f'careers-{slug}.html'
    if sec == 'active-directory-self-service' and slug: return f'active-directory-self-service-{slug}.html'
    if not rest: return re.sub(r'\.html?$', '', sec).lower() + '.html'   # a top-level page
    return None

TODO = [l.strip() for l in (D / 'todo.txt').read_text().split() if l.strip()]
for extra in sorted(D.glob('todo[0-9]*.txt')):   # later batches of pages the imported content linked to
    for l in extra.read_text().split():
        f = D / 'html' / (l.strip().replace('/', '_') + '.htm')
        if l.strip() and f.exists() and f.stat().st_size > 8000 and l.strip() not in TODO:
            TODO.append(l.strip())
def _importable(p):
    f = D / 'html' / (p.replace('/', '_') + '.htm')
    return f.exists() and '<h1' in f.read_text(encoding='utf-8', errors='ignore')
SKIPPED = [p for p in TODO if not _importable(p)]   # live pages with no article in their HTML stay live links
TODO = [p for p in TODO if p not in SKIPPED]
BUILD = {norm(p): local_name(p) for p in TODO}
EXISTING = {p.name for p in ROOT.glob('*.html')}
LOCAL = EXISTING | set(BUILD.values())

FIXED = {  # live section pages and other pages with a local version under another name
    '': 'index.html', 'contactus.html': 'contact-us.html', 'use-cases': 'use-cases.html', 'careers': 'careers.html',
    'partners': 'partners.html', 'demorequest.html': 'lepide-demo.html', 'quoterequest.html': 'lepide-pricing.html',
    'data-security-platform': 'lepide-platform.html', 'lepideauditor': 'lepide-auditor.html', 'lepide-detect': 'lepide-detect.html',
    'lepide-trust': 'lepide-trust.html', 'lepide-identify': 'lepide-identify.html', 'lepide-protect': 'lepide-protect.html',
    'lepide-ai': 'lepide-ai.html', 'blog': 'blog.html', 'how-to': 'how-to.html', 'cyber-learning': 'cyber-learning.html',
    'news': 'news.html', 'whitepapers': 'whitepapers.html', 'ebooks': 'ebooks.html', 'casestudy': 'case-studies.html',
    'case-studies': 'case-studies.html', 'freeware': 'freeware.html', 'industry': 'industries.html', 'compliance': 'compliance.html',
    'live-sessions': 'live-sessions.html', 'research': 'research.html', 'policytemplates': 'policy-templates.html',
    'knowledgebase': 'knowledgebase.html', 'about-us.html': 'about-us.html', 'pricing': 'lepide-pricing.html',
    'lepideauditor/dell-emc-storage-auditing.html': 'dell-powerscale-auditing.html',   # the live page redirects there
}

def to_local(url):
    """Local page for a lepide.com URL, else None."""
    pu = urlparse(url)
    if pu.netloc and not pu.netloc.endswith('lepide.com'):
        return None
    p = pu.path.strip('/')
    frag = ('#' + pu.fragment) if pu.fragment else ''
    if p in BUILD: return BUILD[p] + frag
    if p + '.html' in BUILD: return BUILD[p + '.html'] + frag
    if p in FIXED: return FIXED[p] + frag
    if p.startswith('research/state-of-identity-data-security-2026/'):
        return BUILD.get('research/state-of-identity-data-security-2026')
    if p == 'freeservices/active-directory-self-assessment.html': return 'ad-self-assessment.html' + frag
    base = os.path.basename(p)
    sec = p.split('/')[0] if '/' in p else ''
    cand = []
    if base:
        b = base if base.endswith('.html') else base + '.html'
        if sec == 'freeware': cand.append('freeware-' + b)
        if sec == 'live-sessions': cand.append('live-session-' + b.lower())
        if sec == 'industry': cand.append('industry-' + b)
        cand.append(b)
    for c in cand:
        if c in LOCAL: return c + frag
    return None

def relink(href, base):
    href = (href or '').strip()   # some live links carry a trailing space
    if not href or href.startswith(('#', 'mailto:', 'tel:', 'javascript:')):
        return href
    if 'careers/careers-form.html' in href:   # each job page has its own application form
        return '#apply'
    if href.startswith('http://utm_source='):   # a live blog post links "schedule a demo" to bare tracking parameters
        return 'lepide-demo.html'
    absu = urljoin(base, href)
    loc = to_local(absu)
    return loc or absu

# ====================================================================== shells
def shell(src):
    s = (ROOT / src).read_text(encoding='utf-8')
    head_top = s[:s.index('<title>')]
    links = s[s.index('<link rel="preconnect"'):s.index('</head>')]
    links = re.sub(r'<link rel="stylesheet" href="assets/(about|team)\.css[^"]*">\n?', '', links)
    body_top = s[s.index('</head>'):s.index('<main id="main">')]
    footer = s[s.index('</main>') + 7:s.index('<script src="assets/site.js')]
    scripts = s[s.index('<script src="assets/site.js'):]
    scripts = re.sub(r'<script src="assets/(about|team|coverage)\.js[^"]*"></script>\n?', '', scripts)
    # the shell page marks its own menu link as the current page; write() marks the built page's link instead
    body_top = re.sub(r'(<a [^>]*?) aria-current="page"', r'\1', body_top)
    footer = re.sub(r'(<a [^>]*?) aria-current="page"', r'\1', footer)
    return head_top, links, body_top, footer, scripts

LIB = shell('about-us.html')
PRO = shell('nasuni-auditing.html')

# ---------------------------------------------------------------- redesigned graphics
# The live site's infographics, promo boxes, video thumbnails and banners are never reused: clean() swaps each one for a
# text marker, and write() fills the marker with the graphic drawn by tools/infographics.py.
SLOTS = []
def slot(markup):
    SLOTS.append(markup)
    return f'@@IG{len(SLOTS) - 1}@@'

def fill_slots(s):
    s = re.sub(r'<(p|figure)>\s*@@IG(\d+)@@\s*</\1>', lambda m: SLOTS[int(m.group(2))], s)
    return re.sub(r'@@IG(\d+)@@', lambda m: SLOTS[int(m.group(1))], s)

VIDEOS = {  # thumbnail -> (title, video); titles from YouTube
    'https://www.lepide.com/blog/wp-content/uploads/2026/03/excessive-permissions-thumb-video.jpg':
        ('How to Identify Folders with Excessive Permissions on Windows File Servers', 'https://www.youtube.com/watch?v=VIDd_jxyXqk'),
    'https://www.lepide.com/blog/wp-content/uploads/2025/03/thumb-video-ad.jpg':
        ('Top 10 Active Directory Audit Reports for SysAdmins', 'https://www.youtube.com/watch?v=9s-AzQFz_6g'),
}
BANNERS = {  # banner image -> (title, text, button); the words are the banner's own
    'https://www.lepide.com/blog/wp-content/uploads/2020/12/classification-banner-blog.jpg':
        ('See How Lepide Classifies Your Sensitive Data', '', 'Launch in-browser demo'),
    'https://www.lepide.com/imagesrd/UPCOMINGWEBINAR_02.png':
        ('Meet the Lepide Data Security Platform', 'Data classification, access governance, behavior analytics and more.', 'Watch recorded demo'),
}

def promo_slot(box, base):
    a = box.find('a', href=True)
    strong = box.find('strong')
    title = tidy(strong.get_text(' ', strip=True)) if strong else ''
    left = box.select_one('.leftsection') or box
    link_txt = tidy(a.get_text(' ', strip=True)) if a else ''
    text = tidy(left.get_text(' ', strip=True)).replace(title, '', 1).replace(link_txt, '', 1).strip()
    live = urljoin(base, a['href']) if a else ''
    href = relink(a['href'], base) if a else 'whitepapers.html'
    kind = re.sub(r'^(download|get|read)\s+(the\s+|free\s+)?', '', link_txt, flags=re.I).strip() or 'Whitepaper'
    p = norm(live)
    it = IDX.get(p) or next((v for v in IDX.values() if v.get('local') and v.get('local') == href), {})
    sec = p.split('/')[0]
    cover = it.get('cover') or (make_cover(sec, it.get('title') or title) if sec in ('whitepaper', 'ebook') else '')
    return slot(IG.promo(kind, title, text, href, cover))

def graphic_for(img):
    """Marker for the redesigned version of an image, or None to keep the image (screenshots, photos, logos)."""
    src = img['src']
    if src.endswith('imagesrd/yes-mark.png'):
        return slot(IG.tick())
    g = IG.for_src(src)
    if g: return slot(g)
    if src in BANNERS:
        a = img.find_parent('a')
        return slot(IG.banner(*BANNERS[src][:2], BANNERS[src][2], a['href'] if a and a.get('href') else 'in-browser-demo.html'))
    return None

# Outside links that moved (old -> new) or are gone for good (the link is removed, its text kept). Checked 2026-11-29.
MOVED = {
    'https://www.ftc.gov/tips-advice/business-center/guidance/how-comply-privacy-consumer-financial-information-rule-gramm':
        'https://www.ftc.gov/business-guidance/resources/how-comply-privacy-consumer-financial-information-rule-gramm-leach-bliley-act',
    'https://www.ftc.gov/news-events/press-releases/2012/12/ftc-strengthens-kids-privacy-gives-parents-greater-control-over':
        'https://www.ftc.gov/news-events/news/press-releases/2012/12/ftc-strengthens-kids-privacy-gives-parents-greater-control-over-their-information-amending-childrens',
    'https://www.ftc.gov/news-events/blogs/business-blog/2019/07/ftcs-5-billion-facebook-settlement-record-breaking-history':
        'https://www.ftc.gov/business-guidance/blog/2019/07/ftcs-5-billion-facebook-settlement-record-breaking-history-making',
    'https://www.ftc.gov/enforcement/rules/rulemaking-regulatory-reform-proceedings/financial-privacy-rule':
        'https://www.ftc.gov/legal-library/browse/rules/financial-privacy-rule',
    'https://www.ftc.gov/tips-advice/business-center/guidance/financial-institutions-customer-information-complying':
        'https://www.ftc.gov/business-guidance/resources/ftc-safeguards-rule-what-your-business-needs-know',
    'https://www.ftccomplaintassistant.gov/#crnt&amp;panel1-1': 'https://reportfraud.ftc.gov/',
    'https://www.google.com/webmasters/tools/legal-removal-request?complaint_type=rtbf&amp;hl=en&amp;rd=1': 'https://reportcontent.google.com/forms/rtbf',
    'https://ec.europa.eu/info/aid-development-cooperation-fundamental-rights/your-rights-eu/eu-charter-fundamental-rights_en':
        'https://commission.europa.eu/aid-development-cooperation-fundamental-rights/your-fundamental-rights-eu/eu-charter-fundamental-rights/why-do-we-need-charter_en',
    'https://www.varonis.com/products/datadvantage': 'https://www.varonis.com/platform',
    'https://www.varonis.com/products/data-security-platform': 'https://www.varonis.com/platform',
    'https://portal.EntraID.com': 'https://entra.microsoft.com',
    'https://console.developer.google.com/start/api?id=appactivity': 'https://console.cloud.google.com/apis/library',
    'https://twitter.com/Lepide': 'https://x.com/lepideSW',
    'https://learn.microsoft.com/en-us/purview/audit-log-export-records rel=': 'https://learn.microsoft.com/en-us/purview/audit-log-export-records',
    'http://detect%20threats/': 'lepide-detect.html',
}
DEAD = {
    'https://www2.deloitte.com/content/dam/Deloitte/sg/Documents/risk/sg-ra-data-governance-framework.pdf',
    'http://branden.biz/wp-content/uploads/2017/06/IBM-X-Force-Threat-Intelligence-Index-20.pdf',
    'https://crowdresearchpartners.com/portfolio/insider-threat-report/',
    'https://cyberstartupobservatory.com/the-breach-attack-simulation-bas-technology-revolution/',
    'https://ico.org.uk/media/for-organisations/documents/1152/public_authorities_under_the_foia.pdf',
    'https://resources.malwarebytes.com/files/2019/01/Malwarebytes-Labs-2019-State-of-Malware-Report-2.pdf',
    'https://www.crownrms.com/en-us/article/probability-of-data-breaches-increases-',
    'https://www.dell.com/learn/us/en/84/learn_docs/dell-end-user-security-survey-2017.pdf',
    'https://www.fortifiedhealthsecurity.com/wp-content/uploads/2017/12/Fortified-Healthcare-Cybersecurity-Horizon-Report-2018.pdf',
    'https://www.symantec.com/content/dam/symantec/docs/reports/gistr22-government-report.pdf',
    'https://www.teiss.co.uk/worldwide-cyber-security-spending-2020/',
    'https://www.observeit.com/2020costofinsiderthreat/',
    'https://www.skyhighnetworks.com/cloud-security-blog/12-must-know-statistics-on-cloud-usage-in-the-enterprise/',
    'https://www.verizondigitalmedia.com/blog/2017/07/2017-verizon-data-breach-investigations-report/',
    'https://www.phe.gov/Preparedness/planning/CyberTF/Documents/report2017.pdf',
    'http://www2.fireeye.com/rs/fireye/images/rpt-m-trends-2015.pdf',
}
def fix_outside(main):
    for old, new in MOVED.items():
        main = main.replace(f'href="{old}"', f'href="{new}"').replace(f'>{old}<', f'>{new}<')
    return re.sub(r'<a href="([^"]+)"[^>]*>(.*?)</a>', lambda m: m.group(2) if m.group(1) in DEAD else m.group(0), main, flags=re.S)

def fix_anchors(main):
    """In-page links whose target the live markup lost: FAQ toggles become question headings, "jump to tool" letter
    links (#a, #b...) point at the numbered tool headings, text-highlight fragments are dropped, the rest are unlinked."""
    main = re.sub(r'<strong>\s*<a href="#collapse[^"]*">(.*?)</a>\s*</strong>', r'<h3>\1</h3>', main, flags=re.S)
    main = re.sub(r'(href="[^"#]+)#:~:[^"]*"', r'\1"', main)
    ids = set(re.findall(r'\bid="([^"]+)"', main))
    letters = [m for m in re.finditer(r'<a href="#([a-z])">', main) if m.group(1) not in ids]
    if letters:
        off = letters[-1].end()
        heads = list(re.finditer(r'<h3>(\d+)\.\s', main[off:]))[:len(letters)]
        # give the headings their ids first (from the end, so the offsets stay valid), then point the letters at them
        for h in reversed(heads):
            a = off + h.start(); main = main[:a] + f'<h3 id="tool-{h.group(1)}">' + main[a + 4:]
        for m, h in zip(letters, heads):
            hid = f'tool-{h.group(1)}'
            main = main.replace(f'href="#{m.group(1)}"', f'href="#{hid}"', 1)
            ids.add(hid)
    def unlink(m):
        return m.group(0) if m.group(1) in ids else m.group(2)
    return re.sub(r'<a href="#([^"]+)">(.*?)</a>', unlink, main, flags=re.S)

# browser-tab and search titles that would otherwise repeat another page's
TITLES = {'whitepaper-generative-ai-security-risks.html': 'Generative AI Security Risks (Free Whitepaper) | Lepide'}

def write(fname, title, desc, main, kind='lib', css=(), js=(), extra_body=''):
    title = TITLES.get(fname, title)
    head_top, links, body_top, footer, scripts = LIB if kind == 'lib' else PRO
    main = fix_anchors(fix_outside(main))
    main = re.sub(r'<p[^>]*><a href="#">More Features\s*</a></p>', '', main)   # the live page's "load more" button; every feature is already shown
    body_top = re.sub(r'(<a (?:class="nv-[^"]*" )?href="' + re.escape(fname) + '")(?=>)', r'\1 aria-current="page"', body_top)
    footer = re.sub(r'(<a href="' + re.escape(fname) + '")(?=>)', r'\1 aria-current="page"', footer)
    main = fill_slots(main)
    if re.search(r'class="(ig |dx-promo|dx-vid|dx-cta dx-cta-in|ig-ck|dx-shot)', main):
        css = list(css) + ['assets/infographics.css?v=5']
    if 'class="lcv lcv--' in main:
        css = list(css) + ['assets/covers.css?v=7']
        if 'id="lcv-mark"' not in main: main = CV.sprite(ROOT) + main
    if 'class="dx-promo-cv"' in main and not any('books3.css' in c for c in css):
        css = list(css) + ['assets/books3.css?v=4']
    add = ''.join(f'<link rel="stylesheet" href="{c}">\n' for c in css)
    jsadd = ''.join(f'<script src="{j}"></script>\n' for j in js)
    scripts = scripts.replace('<script src="https://cdn.jsdelivr.net/npm/lenis', jsadd + '<script src="https://cdn.jsdelivr.net/npm/lenis', 1)
    doc = (head_top + f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc)}">\n' + links + add
           + body_top + '<main id="main">\n' + main + '\n' + extra_body + '</main>' + footer + scripts)
    (ROOT / fname).write_text(TB.fix(SI.fix(FX.normalize(TD.tidy(CT.normalize(doc, fname), fname), fname))), encoding='utf-8')

LIB_CSS = ['assets/demo.css?v=3', 'assets/company.css?v=11', 'assets/detail.css?v=13']
LIB_JS = ['assets/countries.js', 'assets/company.js?v=6', 'assets/detail.js?v=2']

FINAL = '''
  <section class="section final" id="demo" style="padding-top:clamp(48px,7vh,80px)">
    <div class="glyph-sonar" id="ctaSonar" aria-hidden="true"><canvas></canvas></div>
    <div class="wrap">
      <div class="mark-zone" id="markZone" aria-hidden="true"></div>
      <div class="head center">
        <h2>{h}</h2>
        <div class="ctas-2">{b}</div>
      </div>
    </div>
  </section>'''
DEMO_BTNS = '<a class="btn btn-primary" href="lepide-demo.html">Book a demo</a><a class="btn btn-outline" href="in-browser-demo.html">Try the live demo</a>'
def final(h='Ready to simplify <strong>your data security</strong>?', b=DEMO_BTNS):
    return FINAL.format(h=h, b=b)

def crumb(*parts):
    out = ['<a href="index.html">Home</a>']
    for label, href in parts:
        out.append('<span aria-hidden="true">/</span>')
        out.append(f'<a href="{href}">{e(label)}</a>' if href else f'<span aria-current="page">{e(label)}</span>')
    return '<nav class="lib-crumb" aria-label="Breadcrumb">' + ''.join(out) + '</nav>'

# ====================================================================== listing index
LISTINGS = {'how-to': 'how-to.html', 'cyber-learning': 'cyber-learning.html', 'blog': 'blog.html', 'news': 'news.html',
            'whitepaper': 'whitepapers.html', 'ebook': 'ebooks.html', 'policytemplates': 'policy-templates.html',
            'research': 'research.html', 'casestudy': 'case-studies.html'}
IDX = {}
for sec, lf in LISTINGS.items():
    src = (ROOT / lf).read_text(encoding='utf-8')
    saved = ROOT / f'tools/listing-cards-{sec}.html'   # blog and how-to now show an index; their original cards are kept here
    if saved.exists(): src = saved.read_text(encoding='utf-8') + src
    soup = BeautifulSoup(src, 'html.parser')
    for a in soup.select('a.lib-it, a.ar-lead, a.lib-feat'):
        href = a.get('href', '')
        p = norm(href)
        loc = to_local(href) or (href if not href.startswith('http') else None)
        key = p if p in BUILD else next((k for k, v in BUILD.items() if v == loc), p)
        it = IDX.setdefault(key, {'sec': sec})
        it['topic'] = it.get('topic') or (a.get('data-topic') if a.get('data-topic') not in (None, 'all') else '')
        t = a.select_one('h3, h2, .lib-bt, .cs-n, b')
        it['title'] = it.get('title') or (t.get_text(' ', strip=True) if t else '')
        img = a.select_one('.ar-img img') or a.select_one('.ar-img [data-src]')
        if img and not it.get('img'): it['img'] = img.get('src') or img.get('data-src')
        x = a.select_one('.ar-cx, .ar-x, .cs-s')
        if x and not it.get('excerpt'): it['excerpt'] = x.get_text(' ', strip=True)
        cov = a.select_one('span.b3')
        if cov and not it.get('cover'): it['cover'] = str(cov)
        by = a.select_one('.ar-by')
        if by:
            it['author'] = by.select_one('b').get_text(strip=True) if by.select_one('b') else ''
            it['date'] = by.select_one('small').get_text(strip=True) if by.select_one('small') else ''
            ai = by.select_one('img'); it['author_img'] = ai.get('src') if ai else ''
        if 'card' not in it and 'ar-lead' not in (a.get('class') or []) and 'lib-feat' not in (a.get('class') or []):
            c = BeautifulSoup(str(a), 'html.parser').a
            c['href'] = BUILD.get(key, loc or href)
            for k in ('data-topic', 'data-t'):
                if k in c.attrs: del c[k]
            it['card'] = str(c)
        it['local'] = BUILD.get(key, loc)

def related(path, sec, n=3):
    me = IDX.get(path, {})
    pool = [(k, v) for k, v in IDX.items() if v['sec'] == sec and k != path and v.get('card') and k in BUILD]
    same = [x for x in pool if me.get('topic') and x[1].get('topic') == me.get('topic')]
    rest = [x for x in pool if x not in same]
    # stable but varied: rotate by the page's position so neighbours differ
    k = sum(map(ord, path)) % max(1, len(rest))
    pick = (same + rest[k:] + rest[:k])[:n]
    return [v['card'] for _, v in pick]

# ====================================================================== cleaning
DROP = ['script', 'style', 'noscript', 'form', 'button', 'select', 'input', 'textarea', 'iframe', 'svg', 'link', 'meta']
DROP_CLS = ['icon-bar-social', 'social-icon-bar', 'newrightsectionadded', 'rightsidebarnew', 'modal', 'relatedss', 'morearticles',
            'banner_imgs', 'abouttheauthers', 'page-socialshare', 'sticksection', 'inthis', 'Marquee', 'publishtime', 'postdetailall',
            'blog-post-by', 'postinfo', 'bannerbtnsnew', 'sitepageform', 'showhidepopform', 'crosbutton']
KEEP_ATTR = {'a': ['href'], 'img': ['src', 'alt', 'width', 'height'], 'td': ['colspan', 'rowspan'], 'th': ['colspan', 'rowspan'], 'ol': ['start']}
UNWRAP = ['div', 'span', 'section', 'article', 'font', 'center', 'main', 'header', 'picture', 'u', 'small', 'label', 'aside', 'nav', 'sup', 'sub']

def clean(el, base, soup):
    for c in el.find_all(string=lambda t: isinstance(t, Comment)): c.extract()
    for t in el.find_all(DROP): t.decompose()
    for cls in DROP_CLS:
        for t in el.select('.' + cls): t.decompose()
    for box in el.select('.whitepapersection'):
        box.replace_with(NavigableString(promo_slot(box, base)))
    for box in el.select('.pagevideo'):
        im = box.find('img')
        src = urljoin(base, im['src']) if im and im.get('src') else ''
        if src in VIDEOS: box.replace_with(NavigableString(slot(IG.video(*VIDEOS[src]))))
    # Yoast FAQ blocks become an accordion
    for fq in el.select('.schema-faq'):
        box = soup.new_tag('div', attrs={'class': 'dx-faq'})
        for sec in fq.select('.schema-faq-section'):
            q = sec.select_one('.schema-faq-question'); a = sec.select_one('.schema-faq-answer')
            if not q: continue
            d = soup.new_tag('details'); s = soup.new_tag('summary'); s.string = q.get_text(' ', strip=True); d.append(s)
            ad = soup.new_tag('div', attrs={'class': 'a'})
            if a:
                a.name = 'p'; a.attrs = {}; ad.append(a)
            d.append(ad); box.append(d)
        fq.replace_with(box)
    for p in el.find_all('picture'):
        im = p.find('img')
        p.replace_with(im) if im else p.decompose()
    for h in el.find_all('h1'): h.name = 'h2'
    for h in el.find_all(['h5', 'h6']): h.name = 'h4'
    # tables get a scroll wrapper
    for t in el.find_all('table'):
        w = soup.new_tag('div', attrs={'class': 'dx-tw'}); t.wrap(w)
    for t in list(el.find_all(True)):
        if t.name in UNWRAP and not (t.name == 'div' and t.get('class') and set(t['class']) & {'dx-faq', 'a', 'dx-tw'}):
            t.unwrap()
    for t in el.find_all(True):
        if t.name in ('details', 'summary'):
            continue
        if t.name == 'div' and t.get('class'):
            t.attrs = {'class': t['class']}; continue
        keep = KEEP_ATTR.get(t.name, [])
        t.attrs = {k: v for k, v in t.attrs.items() if k in keep}
        if t.name == 'a' and t.get('href'):
            t['href'] = relink(t['href'], base)
            if t['href'].startswith('http') and 'lepide.com' not in t['href']:
                t['rel'] = 'noopener'
        if t.name == 'img':
            if not t.get('src'): t.decompose(); continue
            t['src'] = urljoin(base, t['src']); t['loading'] = 'lazy'; t['decoding'] = 'async'
            t['alt'] = t.get('alt', '')
            shot = PS.for_src(t['src'])
            if shot:
                t['src'], t['alt'], t['width'], t['height'] = shot[0], shot[1], str(shot[2]), str(shot[3])
                t['class'] = 'dx-shot'
                par = t.parent
                if par is not None and par.name == 'a' and re.search(r'\.(jpe?g|png|webp|gif)$', par.get('href', ''), re.I):
                    par.unwrap()  # it linked to the old full-size picture; the zoom opens the new one
                continue
            mark = graphic_for(t)
            if mark:
                par = t.parent
                only = par is not None and par.name == 'a' and len([c for c in par.contents if str(c).strip()]) == 1
                (par if only else t).replace_with(NavigableString(mark))
    # code: a paragraph that is only code, or long inline code, becomes a block with a copy button
    for c in el.find_all('code'):
        par = c.parent
        txt = c.get_text()
        if par and par.name in ('p', 'li') and (par.get_text(strip=True) == txt.strip() or len(txt) > 90):
            box = soup.new_tag('div', attrs={'class': 'dx-code'})
            pre = soup.new_tag('pre'); code = soup.new_tag('code'); code.string = txt.strip(); pre.append(code); box.append(pre)
            btn = soup.new_tag('button', attrs={'class': 'dx-copy', 'type': 'button'}); btn.string = 'Copy'; box.append(btn)
            if par.get_text(strip=True) == txt.strip() and par.name == 'p':
                par.replace_with(box)
            else:
                c.replace_with(box)
    for pre in el.find_all('pre'):
        if pre.parent and 'dx-code' in (pre.parent.get('class') or []): continue
        box = soup.new_tag('div', attrs={'class': 'dx-code'}); pre.wrap(box)
        btn = soup.new_tag('button', attrs={'class': 'dx-copy', 'type': 'button'}); btn.string = 'Copy'; box.append(btn)
    # paragraphs that hold only an image become figures
    for p in el.find_all('p'):
        kids = [k for k in p.contents if not (isinstance(k, NavigableString) and not k.strip()) and getattr(k, 'name', None) != 'br']
        if len(kids) == 1 and getattr(kids[0], 'name', None) == 'img':
            p.name = 'figure'
    for t in el.find_all(['p', 'li', 'h2', 'h3', 'h4', 'strong', 'em', 'b']):
        if not t.get_text(strip=True) and not t.find(['img', 'button']):
            t.decompose()
    return el

def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:56] or 'section'

def tidy(s):
    s = re.sub(r'\s+', ' ', s).strip()
    return re.sub(r'\s+([.,:;?!])', r'\1', s)

def add_toc(el):
    toc, seen = [], set()
    for h in el.find_all('h2'):
        txt = tidy(h.get_text(' ', strip=True))
        if not txt: continue
        i = slug(txt); j = i; n = 2
        while j in seen: j = f'{i}-{n}'; n += 1
        seen.add(j); h['id'] = j; toc.append((j, txt))
    return toc

def inner(el):
    out = ''.join(str(c) for c in el.contents)
    out = re.sub(r'\n\s*\n+', '\n', out)
    return out.strip()

def soup_of(path):
    f = HT / (path.replace('/', '_') + '.htm')
    if not f.exists():
        f = HT / (path.replace('/', '_') + '/.htm')
    return BeautifulSoup(f.read_text(encoding='utf-8', errors='ignore'), 'html.parser')

def page_url(path):
    return LV + path + ('' if path.endswith('.html') else '/')

def meta_desc(soup):
    m = soup.find('meta', attrs={'name': 'description'})
    return tidy(m['content']) if m and m.get('content') else ''

def title_of(soup):
    t = soup.find('title')
    return tidy(t.get_text()) if t else 'Lepide'

def words(s):
    return len(re.findall(r'\w+', BeautifulSoup(s, 'html.parser').get_text(' ')))

ICON = {
    'clock': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>',
    'cal': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
}

TOC_TPL = '''<aside class="co-toc" aria-labelledby="tocT">
        <h2 id="tocT">On this page</h2>
        <ol>{items}</ol>
        <div class="co-progress" aria-hidden="true"><i></i></div>
      </aside>'''

import datetime as _dt
THIS_YEAR = _dt.date.today().year
AGE_NOTE = ('<p class="dx-age"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'
            'This {kind} was first published in {year}. Product names, screens and steps may have changed since; '
            'for current steps see the <a href="how-to.html">how-to guides</a> or ask <a href="support.html#triage">support</a>.</p>')

CTA = '''<aside class="dx-cta" aria-label="See Lepide in action">
          <h2>See how Lepide can help.</h2>
          <p>Lepide gives you visibility into who has access to your sensitive data, what they are doing with it, and alerts you to threats in real time.</p>
          <div class="btns"><a class="btn btn-primary" href="lepide-demo.html">Book a demo</a><a class="btn btn-outline" href="free-trial.html">Start a free trial</a></div>
        </aside>'''

# ====================================================================== ARTICLES
ART = {'how-to': ('How-to guide', 'How-to guides', 'how-to.html', 'More how-to guides', 'ar-grid'),
       'cyber-learning': ('Cyber learning', 'Cyber learning', 'cyber-learning.html', 'Keep learning', 'ar-grid'),
       'blog': ('Blog', 'Blog', 'blog.html', 'More from the blog', 'ar-grid'),
       'news': ('News', 'News', 'news.html', 'More news', 'ar-grid')}

def build_article(path):
    sec = path.split('/')[0]
    label, lname, lfile, more, grid = ART[sec]
    soup = soup_of(path); base = page_url(path)
    h1 = soup.find('h1'); title = tidy(h1.get_text(' ', strip=True))
    it = IDX.get(path, {})
    # meta
    author = soup.select_one('.authname'); author = tidy(author.get_text()) if author else it.get('author', '')
    aimg = soup.select_one('.authimg img'); aimg = aimg.get('src') if aimg else it.get('author_img', '')
    pt = soup.select_one('.publishtime')
    date = tidy(re.sub(r'^(Published|Updated)\s+On\s*-\s*', '', pt.get_text(' ', strip=True))) if pt else it.get('date', '')
    date_label = 'Updated' if pt and 'Updated' in pt.get_text() else 'Published'
    if sec == 'news':
        pi = soup.select_one('.postinfo')
        if pi:
            m = re.search(r'([A-Z][a-z]+ \d{1,2}, \d{4})', pi.get_text(' '))
            if m: date = m.group(1)
    # author bio
    bio = soup.select_one('.abouttheauthers')
    bio_html = ''
    if bio and bio.select_one('p'):
        bi = bio.select_one('img'); bn = bio.select_one('strong')
        bio_html = (f'<aside class="dx-author" aria-label="About the author"><img src="{e(urljoin(base, bi["src"]))}" alt="" loading="lazy" width="64" height="64">'
                    f'<div><small>About the author</small><b>{e(tidy(bn.get_text()) if bn else author)}</b><p>{e(tidy(bio.select_one("p").get_text()))}</p></div></aside>') if bi else ''
    root = soup.select_one('.howto-main-content-section') or soup.select_one('.newspagecont')
    if root is None:
        raise RuntimeError('no content root: ' + path)
    root = clean(root, base, soup)
    if sec == 'news':  # the first paragraph repeats the date
        fp = root.find('p')
        if fp and re.fullmatch(r'[A-Z][a-z]+ \d{1,2}, \d{4}', fp.get_text(strip=True)): fp.decompose()
    toc = add_toc(root)
    body = inner(root)
    mins = max(1, math.ceil(words(body) / 225))
    # the byline opens the author's page (tools/build_index.py writes one for everyone with articles)
    aurl = 'author-' + re.sub(r'[^a-z0-9]+', '-', author.lower()).strip('-') + '.html' if author else ''
    by = (f'<a class="by" href="{aurl}"><img src="{e(aimg)}" alt="" width="36" height="36" loading="lazy">{e(author)}</a>' if author and aimg
          else (f'<a class="by" href="{aurl}">{e(author)}</a>' if author else ''))
    meta = (by + (f'<span>{ICON["cal"]}{date_label} {e(date)}</span>' if date else '') + f'<span>{ICON["clock"]}{mins} min read</span>')
    # older articles say so, so nobody follows years-old steps unaware
    ym = re.search(r'(\d{4})$', date or '')
    age = AGE_NOTE.format(kind={'Blog': 'post', 'How-to guide': 'guide', 'News': 'story'}.get(label, 'article'), year=ym.group(1)) if ym and int(ym.group(1)) <= THIS_YEAR - 3 else ''
    chips = f'<span class="dx-chip"><i></i>{e(label)}</span>' + (f'<a class="dx-chip" href="{lfile}">{e(it["topic"])}</a>' if it.get('topic') else '')
    # links to the topic hubs this article belongs to (tools/topics.py)
    chips += ''.join(f'<a class="dx-chip tp" href="{TP.hub(t)}">{e(TP.NAME[t])}</a>' for t in TP.topics_for(title, BUILD[path])[:2] if TP.NAME[t] != it.get('topic'))
    lede = f'<p class="co-lede">{e(it["excerpt"])}</p>' if it.get('excerpt') and sec in ('cyber-learning', 'news') else ''
    lead = f'<figure class="dx-lead-img"><img src="{e(it["img"])}" alt="" loading="eager" decoding="async"></figure>' if it.get('img') else ''
    if not lead and sec in ('blog', 'cyber-learning'):
        og = soup.find('meta', property='og:image')
        if og and og.get('content'):
            lead = f'<figure class="dx-lead-img"><img src="{e(urljoin(base, og["content"]))}" alt="" loading="eager" decoding="async"></figure>'
    # an og:image that is one of the redesigned infographics would show the old picture; the body has the new one
    m = re.search(r'<img src="([^"]+)"', lead)
    # the live site's title-card covers, and covers that were one of the redesigned infographics, are drawn in code
    # blog posts always get a drawn cover, so old stock photos never mix with the redesigned ones
    if m and (sec == 'blog' or CV.is_title_card(html.unescape(m.group(1))) or IG.for_src(html.unescape(m.group(1)))):
        cmeta = ' · '.join(x for x in (date and date_label + ' ' + date, f'{mins} min read') if x)
        lead = f'<figure class="dx-lead-img dx-cover">{CV.cover(title, BUILD[path], cmeta)}</figure>'
    if not lead and NA.art_for(BUILD[path]):
        lead = f'<figure class="dx-lead-img ar-img ar-fb">{NA.art_for(BUILD[path], "H")}</figure>'
    tocitems = ''.join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc)
    aside = TOC_TPL.format(items=tocitems) if len(toc) >= 2 else ''
    rel = related(path, sec)
    relsec = (f'''
  <section class="dx-related" aria-labelledby="relT">
    <div class="wrap">
      <div class="dx-head"><h2 class="dx-h2" id="relT">{e(more)}</h2><a class="dx-more" href="{lfile}">All {e(lname.lower() if sec != 'blog' else 'posts')} →</a></div>
      <div class="{grid}">{''.join(rel)}</div>
    </div>
  </section>''') if rel else ''
    main = f'''  <section class="co-hero" id="top">
    <div class="wrap">
      {crumb((lname, lfile), (title if len(title) < 60 else title[:57].rsplit(' ', 1)[0] + '…', None))}
      <div class="dx-chips">{chips}</div>
      <h1 class="co-h1" style="max-width:20em">{e(title)}</h1>
      {lede}
      <div class="dx-meta">{meta}</div>
      {age}
      {lead}
    </div>
  </section>

  <section class="co-sec tight last">
    <div class="wrap co-doc{'' if aside else ' solo'}">
      {aside}
      <article class="co-prose">
{body}
        {CTA}
        {bio_html}
      </article>
    </div>
  </section>{relsec}'''
    desc = meta_desc(soup) or it.get('excerpt', '') or title
    write(BUILD[path], title_of(soup), desc, main, css=['assets/library.css?v=4', 'assets/articles.css?v=6'] + LIB_CSS, js=LIB_JS)

# ====================================================================== RESEARCH (chapters on one page)
def build_research(path):
    soup = soup_of(path); base = page_url(path)
    title = tidy(soup.find('h1').get_text(' ', strip=True))
    chapters = []
    files = [(path, soup)] + [(c, BeautifulSoup((HT / f'research-ch_{c}.htm').read_text(encoding='utf-8', errors='ignore'), 'html.parser'))
                              for c in ['about-this-research', 'identity-data-security-by-the-numbers', 'key-10-findings',
                                        'conclusion-the-identity-data-disconnect', 'about-lepide', 'references']]
    toc = []
    for i, (name, sp) in enumerate(files):
        root = sp.select_one('.sectioncontainer')
        if not root: continue
        cb = base if i == 0 else base + name + '/'
        root = clean(root, cb, sp)
        h2 = root.find('h2')
        t = tidy(h2.get_text(' ', strip=True)) if h2 else name.replace('-', ' ').title()
        cid = slug(t)
        if h2: h2['id'] = cid
        for h in root.find_all('h2')[1:]: h.name = 'h3'
        toc.append((cid, t))
        chapters.append(f'<section class="dx-chapter" aria-labelledby="{cid}"><span class="dx-k">Chapter {i + 1}</span>{inner(root)}</section>')
    it = IDX.get(path, {})
    cover = f'<div class="dx-stage sm" aria-hidden="true"><div class="dx-book">{it["cover"]}</div></div>' if it.get('cover') else ''
    body = '\n'.join(chapters)
    mins = max(1, math.ceil(words(body) / 225))
    tocitems = ''.join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc)
    main = f'''  <section class="co-hero" id="top">
    <div class="wrap dx-rhero" style="align-items:center">
      <div>
        {crumb(('Research', 'research.html'), (title, None))}
        <div class="dx-chips"><span class="dx-chip"><i></i>Research report</span></div>
        <h1 class="co-h1">{e(title)}</h1>
        <p class="co-lede">{e(meta_desc(soup))}</p>
        <div class="dx-meta"><span>{ICON["clock"]}{mins} min read</span><span>{len(toc)} chapters</span></div>
      </div>
      {cover}
    </div>
  </section>

  <section class="co-sec tight last">
    <div class="wrap co-doc">
      {TOC_TPL.format(items=tocitems)}
      <article class="co-prose">
{body}
        {CTA}
      </article>
    </div>
  </section>'''
    write(BUILD[path], title_of(soup), meta_desc(soup) or title, main, css=['assets/library.css?v=4', 'assets/books3.css?v=4'] + LIB_CSS, js=LIB_JS)

# ====================================================================== RESOURCES
RES = {'whitepaper': ('Whitepaper', 'Whitepapers', 'whitepapers.html', 'More whitepapers'),
       'ebook': ('eBook', 'eBooks', 'ebooks.html', 'More eBooks'),
       'policytemplates': ('Policy template', 'Policy templates', 'policy-templates.html', 'More policy templates')}

def build_fulltext(path, soup, entry, label, lname, lfile, more):
    base = page_url(path)
    it = IDX.get(path, {})
    h1 = soup.find('h1')
    title = it.get('title') or tidy(h1.get_text(' ', strip=True)).title()
    byp = h1.find_next('p'); byline = tidy(byp.get_text(' ', strip=True)) if byp and 'By' in byp.get_text() else ''
    if byline:
        byline = re.sub(r'^A\s+Whitepaper\s+By\s*-?\s*', '', byline)
        if re.search(r'\bof$', byline): byline = byline.rsplit(',', 1)[0]
        byline = 'By ' + byline.strip(' ,-')
    for t in entry.select('.onpagenewform, .showdihecontent form'): t.decompose()
    root = clean(entry, base, soup)
    toc = add_toc(root)
    body = inner(root)
    mins = max(1, math.ceil(words(body) / 225))
    cover = f'<div class="dx-stage sm" aria-hidden="true"><div class="dx-book">{it["cover"]}</div></div>' if it.get('cover') else ''
    tocitems = ''.join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc)
    rel = related(path, path.split('/')[0])
    relsec = (f'''
  <section class="dx-related" aria-labelledby="relT">
    <div class="wrap">
      <div class="dx-head"><h2 class="dx-h2" id="relT">{e(more)}</h2><a class="dx-more" href="{lfile}">All {e(lname.lower())} →</a></div>
      <div class="lib-grid">{''.join(rel)}</div>
    </div>
  </section>''') if rel else ''
    main = f'''  <section class="co-hero" id="top">
    <div class="wrap dx-rhero" style="align-items:center">
      <div>
        {crumb((lname, lfile), (title if len(title) < 60 else title[:57].rsplit(' ', 1)[0] + '…', None))}
        <div class="dx-chips"><span class="dx-chip"><i></i>{e(label)}</span>{f'<a class="dx-chip" href="{lfile}">{e(it["topic"])}</a>' if it.get('topic') else ''}</div>
        <h1 class="co-h1">{e(title)}</h1>
        <div class="dx-meta">{f'<span class="by">{e(byline)}</span>' if byline else ''}<span>{ICON["clock"]}{mins} min read</span></div>
      </div>
      {cover}
    </div>
  </section>

  <section class="co-sec tight last">
    <div class="wrap co-doc{'' if len(toc) >= 2 else ' solo'}">
      {TOC_TPL.format(items=tocitems) if len(toc) >= 2 else ''}
      <article class="co-prose">
{body}
        {CTA}
      </article>
    </div>
  </section>{relsec}'''
    write(BUILD[path], title_of(soup), meta_desc(soup) or title, main, css=['assets/library.css?v=4', 'assets/books3.css?v=4'] + LIB_CSS, js=LIB_JS)

def build_resource(path):
    sec = path.split('/')[0]
    label, lname, lfile, more = RES[sec]
    soup = soup_of(path); base = page_url(path)
    entry = soup.select_one('.entry.wp-dtls')
    if entry is not None:
        return build_fulltext(path, soup, entry, label, lname, lfile, more)
    title = tidy(soup.find('h1').get_text(' ', strip=True))
    it = IDX.get(path, {})
    form_h = soup.select_one('.pageform .heading'); form_h = tidy(form_h.get_text()) if form_h else f'Download the {label}'
    form_s = soup.select_one('.pageform .subhead'); form_s = tidy(form_s.get_text()) if form_s else 'Complete the form to get your copy.'
    left = soup.select_one('.page-left') or soup.select_one('.wp-left')
    if left is not None:
        for h in left.find_all(['h2', 'h3']):
            if tidy(h.get_text(' ', strip=True)).rstrip('.').lower() == title.rstrip('.').lower(): h.decompose()
    lede_txt = ''
    # policy templates put their lede right under the title
    h1 = soup.find('h1'); nxt = h1.find_next_sibling('p')
    if nxt and nxt.get_text(strip=True) and not nxt.get_text(strip=True).lower().startswith('scroll down'): lede_txt = tidy(nxt.get_text(' ', strip=True))
    body = ''
    if left:
        left = clean(left, base, soup)
        ps = left.find_all('p')
        if not lede_txt and ps:
            lede_txt = tidy(ps[0].get_text(' ', strip=True)); ps[0].decompose()
        body = inner(left)
    if not lede_txt:
        dp = soup.select_one('.demopoints span')
        lede_txt = tidy(dp.get_text(' ', strip=True)) if dp else meta_desc(soup)
    cover = it.get('cover', '') or make_cover(sec, title)
    fid = 'rsForm'
    form = f'''<div class="dm-card">
          <form class="co-form" id="{fid}" data-done="rsDone" novalidate aria-labelledby="rsT">
            <h2 id="rsT">{e(form_h)}</h2>
            <p class="co-req">{e(form_s)}</p>
            <div class="dm-grid">
              <div class="dm-f"><input id="rFirst" name="firstname" type="text" autocomplete="given-name" placeholder=" " required data-name><label for="rFirst">First Name*</label><em></em></div>
              <div class="dm-f"><input id="rLast" name="lastname" type="text" autocomplete="family-name" placeholder=" " required><label for="rLast">Last Name*</label><em></em></div>
              <div class="dm-f full"><input id="rEmail" name="email" type="email" autocomplete="email" inputmode="email" placeholder=" " required data-business><label for="rEmail">Business Email*</label><em></em></div>
              <div class="dm-f"><input id="rCompany" name="company" type="text" autocomplete="organization" placeholder=" " required><label for="rCompany">Company Name*</label><em></em></div>
              <div class="dm-f sel"><select id="rCountry" name="country" data-countries required><option value="" disabled selected hidden></option></select><label for="rCountry">Country*</label><em></em></div>
            </div>
            <button class="dm-go" type="submit"><span>{e('Get the guide' if sec == 'policytemplates' else 'Download now')}</span><i aria-hidden="true">→</i></button>
            <p class="dm-legal">By submitting the form you agree to the terms in our <a href="privacy-policy.html">privacy policy</a>.</p>
          </form>
          <div class="dm-done" id="rsDone" tabindex="-1" hidden>
            <span class="dm-tick" aria-hidden="true"><svg viewBox="0 0 52 52"><circle cx="26" cy="26" r="24"/><path d="M15 27l7.5 7.5L37 19"/></svg></span>
            <h2>Thanks, <span data-name-out>there</span>. Your {e(label.lower())} is on its way.</h2>
            <p>We’ll email you a link to {e(title)}.</p>
            <a class="btn btn-outline dm-alt" href="{lfile}">Browse more {e(lname.lower() if sec != 'ebook' else 'eBooks')}</a>
            <p class="co-note">This is a concept page. Nothing was sent. <button type="button" class="co-linkbtn" data-reset="{fid}">Fill in the form again</button></p>
          </div>
        </div>'''
    rel = related(path, sec)
    relsec = (f'''
  <section class="dx-related" aria-labelledby="relT">
    <div class="wrap">
      <div class="dx-head"><h2 class="dx-h2" id="relT">{e(more)}</h2><a class="dx-more" href="{lfile}">All {e(lname if sec == 'ebook' else lname.lower())} →</a></div>
      <div class="lib-grid">{''.join(rel)}</div>
    </div>
  </section>''') if rel else ''
    chips = f'<span class="dx-chip"><i></i>{e(label)}</span>' + (f'<a class="dx-chip" href="{lfile}">{e(it["topic"])}</a>' if it.get('topic') and it['topic'] not in (label, 'eBook', 'Policy template') else '')
    free = 'Free eBook' if sec == 'ebook' else f'Free {label.lower()}'
    stage = (f'''<div class="dx-stage" aria-hidden="true">
        <div class="dx-book">{cover}</div>
      </div>''') if cover else ''
    main = f'''  <section class="co-hero" id="top">
    <div class="wrap dx-rh{'' if stage else ' nostage'}">
      <div class="dx-rh-copy">
        {crumb((lname, lfile), (title if len(title) < 60 else title[:57].rsplit(' ', 1)[0] + '…', None))}
        <div class="dx-chips">{chips}</div>
        <h1 class="co-h1">{e(title)}</h1>
        {f'<p class="co-lede">{e(lede_txt)}</p>' if lede_txt else ''}
        {f'<div class="co-prose dx-rh-body">{body}</div>' if body else ''}
      </div>
      {stage}
      <div class="dx-rh-form">
        {form}
      </div>
    </div>
  </section>{relsec}'''
    write(BUILD[path], title_of(soup), meta_desc(soup) or lede_txt or title, main, css=['assets/library.css?v=4', 'assets/books3.css?v=4'] + LIB_CSS, js=LIB_JS)

def make_cover(sec, title):
    """A book cover in the listing pages' style for a resource that is not on its listing page."""
    tpl = next((v['cover'] for v in IDX.values() if v.get('sec') == sec and v.get('cover') and 'class="b3-t"' in v['cover']), None)
    if not tpl: return ''
    words, lines, cur = title.rstrip('.').upper().split(), [], ''
    for w in words:
        if cur and len(cur) + 1 + len(w) > 14: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur)
    size = 10.2 if len(lines) <= 4 else (8.8 if len(lines) <= 5 else 7.6)
    spans = ''.join(f'<span>{e(l)}</span>' for l in lines)
    out = re.sub(r'(<span class="b3-t" style="font-size:)[\d.]+(cqw[^"]*">)(?:<span>.*?</span>)+(</span>)', lambda m: m.group(1) + str(size) + m.group(2) + spans + m.group(3), tpl, count=1, flags=re.S)
    out = re.sub(r'<b>.*?</b>', '<b>' + e(title) + '</b>', out, count=1, flags=re.S)
    return out

# ====================================================================== CAREERS (job details)
V_ARROW = '<svg class="ar" aria-hidden="true" viewBox="0 0 24 24"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>'
TZ = [('noida', 'Asia/Kolkata', 'Noida'), ('india', 'Asia/Kolkata', 'Noida'), ('london', 'Europe/London', 'London'), ('uk', 'Europe/London', 'London'),
      ('austin', 'America/Chicago', 'Austin'), ('texas', 'America/Chicago', 'Austin'), ('usa', 'America/Chicago', 'Austin')]

def build_job(path):
    soup = soup_of(path); base = page_url(path)
    d = soup.select_one('.careers-detail-section')
    title = tidy(d.find('h2').get_text(' ', strip=True))
    meta = tidy(d.select_one('.joappply-sec p').get_text(' ', strip=True)) if d.select_one('.joappply-sec p') else ''
    parts = [x.strip() for x in re.split(r'\s*[|–]\s*', meta) if x.strip()]
    dept = next((x for x in parts if x.lower() in ('sales', 'development', 'marketing', 'support')), 'Sales' if 'sales' in path or 'account' in title.lower() else 'Development')
    salary = next((x for x in parts if 'salary' in x.lower()), '')
    loc = ', '.join(x for x in parts if x not in (dept, salary)) or 'Remote'
    loc = loc.replace('NOIDA', 'Noida')
    tz = next(((z, c) for k, z, c in TZ if k in loc.lower()), ('Europe/London', 'London'))
    body = d.select_one('.job-dec-new')
    body = clean(body, base, soup)
    for h in body.find_all('h4'): h.name = 'h2'
    toc = add_toc(body)
    html_body = inner(body)
    fid = 'jobForm'
    form = f"""<div class="dm-card" id="apply">
          <form class="co-form" id="{fid}" data-done="jobDone" novalidate aria-labelledby="jobT">
            <h2 id="jobT">Apply for this role</h2>
            <p class="co-req">All fields marked with an asterisk (*) are required.</p>
            <div class="dm-grid">
              <div class="dm-f"><input id="jFirst" name="firstname" type="text" autocomplete="given-name" placeholder=" " required data-name><label for="jFirst">First Name*</label><em></em></div>
              <div class="dm-f"><input id="jLast" name="lastname" type="text" autocomplete="family-name" placeholder=" " required><label for="jLast">Last Name*</label><em></em></div>
              <div class="dm-f full"><input id="jEmail" name="email" type="email" autocomplete="email" inputmode="email" placeholder=" " required><label for="jEmail">Email*</label><em></em></div>
              <div class="dm-f full"><input id="jPhone" name="phone" type="tel" autocomplete="tel" inputmode="tel" placeholder=" " required><label for="jPhone">Phone*</label><em></em></div>
              <div class="dm-f full"><input id="jLink" name="profile" type="url" inputmode="url" placeholder=" "><label for="jLink">LinkedIn or CV link</label><em></em></div>
              <div class="dm-f full area"><textarea id="jNote" name="note" placeholder=" " maxlength="1000" minlength="20" required></textarea><label for="jNote">Why this role?*</label><span class="co-count" aria-hidden="true"></span><em></em></div>
            </div>
            <button class="dm-go" type="submit"><span>Send application</span><i aria-hidden="true">→</i></button>
            <p class="dm-legal">By submitting the form you agree to the terms in our <a href="privacy-policy.html">privacy policy</a>.</p>
          </form>
          <div class="dm-done" id="jobDone" tabindex="-1" hidden>
            <span class="dm-tick" aria-hidden="true"><svg viewBox="0 0 52 52"><circle cx="26" cy="26" r="24"/><path d="M15 27l7.5 7.5L37 19"/></svg></span>
            <h2>Thanks, <span data-name-out>there</span>. Your application is in.</h2>
            <p>Our hiring team will review it and be in touch about the {e(title)} role.</p>
            <a class="btn btn-outline dm-alt" href="careers.html">See all open roles</a>
            <p class="co-note">This is a concept page. Nothing was sent. <button type="button" class="co-linkbtn" data-reset="{fid}">Fill in the form again</button></p>
          </div>
        </div>"""
    facts = (f'<dl><div><dt>Team</dt><dd>{e(dept)}</dd></div><div><dt>Location</dt><dd>{e(loc)}</dd></div>'
             + (f'<div><dt>Salary</dt><dd>{e(salary.replace("Salary ", ""))}</dd></div>' if salary else '')
             + f'<div><dt>Local time</dt><dd data-tz="{tz[0]}"><span class="t">--:--</span> in {e(tz[1])}</dd></div></dl>'
             + '<a class="btn btn-primary" href="#apply">Apply now</a>')
    others = [j for j in TODO if j.startswith('careers/') and j != path]
    more = ''.join(f'<li><a class="co-job" href="{BUILD[j]}"><div><h3>{e(tidy(soup_of(j).select_one(".careers-detail-section h2").get_text(" ", strip=True)))}</h3></div><span class="go">View Details {V_ARROW}</span></a></li>' for j in others)
    main = f"""  <section class="co-hero" id="top">
    <div class="wrap">
      {crumb(('Careers', 'careers.html'), (title, None))}
      <div class="dx-chips"><span class="dx-chip"><i></i>{e(dept)}</span><span class="dx-chip">{e(loc)}</span>{f'<span class="dx-chip">{e(salary)}</span>' if salary else ''}</div>
      <h1 class="co-h1" style="max-width:18em">{e(title)}</h1>
      <div class="co-actions"><a class="btn btn-primary" href="#apply">Apply now</a><a class="btn btn-outline" href="careers.html">All open roles</a></div>
    </div>
  </section>

  <section class="co-sec tight">
    <div class="wrap dx-case">
      <article class="co-prose">
{html_body}
      </article>
      <aside class="dx-facts" aria-label="About the role">{facts}</aside>
    </div>
  </section>

  <section class="co-sec co-band" aria-labelledby="jobT">
    <div class="wrap co-formhero narrow">
      <div>
        <h2 class="co-h2">Interested? Tell us about you.</h2>
        <p class="co-intro">Send your details and we’ll be in touch about the role.</p>
      </div>
      {form}
    </div>
  </section>

  <section class="co-sec last" aria-labelledby="moreJobsT">
    <div class="wrap">
      <div class="dx-head"><h2 class="dx-h2" id="moreJobsT">Other open roles</h2><a class="dx-more" href="careers.html">All open roles →</a></div>
      <ul class="co-jobs">{more}</ul>
    </div>
  </section>"""
    write(BUILD[path], title_of(soup), meta_desc(soup) or f'{title} at Lepide, {loc}.', main, css=LIB_CSS, js=LIB_JS)

# ====================================================================== LEGAL (deal registration terms)
def build_legal(path):
    soup = soup_of(path); base = page_url(path)
    h1 = soup.find('h1'); title = tidy(h1.get_text(' ', strip=True))
    lp = h1.find_next('p'); lede = tidy(lp.get_text(' ', strip=True)) if lp else ''
    root = soup.select_one('.privacypolicy .container') or soup.select_one('.privacypolicy')
    for sh in root.select('.smallheading'): sh.name = 'h2'; sh.attrs = {}
    root = clean(root, base, soup)
    toc = add_toc(root)
    tocitems = ''.join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc)
    main = f"""  <section class="co-hero" id="top">
    <div class="wrap">
      {crumb(('Partner', 'partners.html'), ('Deal registration terms', None))}
      <h1 class="co-h1">{e(title)}</h1>
      {f'<p class="co-lede">{e(lede)}</p>' if lede else ''}
      <div class="co-actions"><a class="btn btn-primary" href="register-a-deal.html">Register a deal</a><a class="btn btn-outline" href="become-a-partner.html">Become a partner</a></div>
    </div>
  </section>

  <section class="co-sec tight last">
    <div class="wrap co-doc">
      {TOC_TPL.format(items=tocitems)}
      <article class="co-prose">
{inner(root)}
      </article>
    </div>
  </section>"""
    write(BUILD[path], title_of(soup), meta_desc(soup) or lede or title, main, css=LIB_CSS, js=LIB_JS)

# ====================================================================== RELEASE NOTES AND FAQS
NOTES = {  # product sub-pages that are long documents: title, product name and page, intro
    'data-security-platform/release-history.html': ('Lepide Data Security Platform release history', 'Platform', 'lepide-platform.html',
        'What changed in each release of the Lepide Data Security Platform, newest first.'),
    'active-directory-self-service/release-history.html': ('Lepide Active Directory Self Service release history', 'Active Directory Self Service', 'active-directory-self-service.html',
        'What changed in each release of Lepide Active Directory Self Service, newest first.'),
    'active-directory-self-service/faq.html': ('Lepide Active Directory Self Service FAQs', 'Active Directory Self Service', 'active-directory-self-service.html',
        'Answers to common questions about Lepide Active Directory Self Service.'),
}
def build_notes(path):
    soup = soup_of(path); base = page_url(path)
    title, prod, prod_href, lede = NOTES[path]
    root = soup.select_one('.faqsection .container') or soup.select_one('div.search') or soup.find('h1').parent.parent
    first = root.find('h1')
    if first and 'faq' in path: first.decompose()          # the page title is the hero's h1
    for h in root.find_all('h1'): h.name = 'h2'; h.attrs = {}
    for f in root.select('form, input, select, button, .searchbox'): f.decompose()
    root = clean(root, base, soup)
    toc = add_toc(root)
    tocitems = ''.join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc)
    main = f"""  <section class="co-hero" id="top">
    <div class="wrap">
      {crumb((prod, prod_href), ('FAQs' if 'faq' in path else 'Release history', None))}
      <h1 class="co-h1" style="max-width:20em">{e(title)}</h1>
      <p class="co-lede">{e(lede)}</p>
      <div class="co-actions"><a class="btn btn-primary" href="free-trial.html">Start a free trial</a><a class="btn btn-outline" href="{prod_href}">About {e(prod)}</a></div>
    </div>
  </section>

  <section class="co-sec tight last">
    <div class="wrap co-doc{'' if tocitems else ' solo'}">
      {TOC_TPL.format(items=tocitems) if tocitems else ''}
      <article class="co-prose">
{inner(root)}
      </article>
    </div>
  </section>"""
    write(BUILD[path], title, lede, main, css=LIB_CSS, js=LIB_JS)

# ====================================================================== CASE STUDIES
def build_case(path):
    soup = soup_of(path); base = page_url(path)
    h1 = soup.find('h1'); title = tidy(h1.get_text(' ', strip=True))
    it = IDX.get(path, {})
    facts = []
    det = soup.select_one('.company-details .alldetails')
    if det:
        for st in det.find_all('strong'):
            sp = st.find_next_sibling('span')
            k = tidy(st.get_text())
            if not sp or k.lower().startswith('ready'): continue
            a = sp.find('a')
            if a and a.get('href', '').startswith('http') and 'lepide.com' not in a['href']:
                shown = re.sub(r"^https?://(www\.)?", "", a["href"]).rstrip("/")
                v = f'<a href="{e(a["href"])}" rel="noopener">{e(shown)}</a>'
            else:
                v = e(tidy(sp.get_text()))
            facts.append((k, v))
    customer = next((v for k, v in facts if k == 'Customer'), it.get('title', ''))
    industry = next((re.sub('<[^>]+>', '', v) for k, v in facts if k == 'Industry'), it.get('topic', ''))
    banner = h1.find_next('img')
    banner_src = urljoin(base, banner['src']) if banner and 'banner' in (banner.get('alt', '') + banner.get('src', '')).lower() else ''
    root = soup.select_one('.case-study-container') or h1.parent
    for t in root.select('.company-details'): t.decompose()
    logo_html = ''
    lg = next((im for im in root.find_all('img') if 'logo' in (im.get('src') or '').lower()), None)
    if lg is not None:
        logo_html = f'<img class="dx-logo" src="{e(urljoin(base, lg["src"]))}" alt="{e(re.sub("<[^>]+>", "", customer))} logo" loading="lazy">'
        lg.extract()
    quote = root.select_one('.customerquote'); quote_html = ''
    if quote:
        who = quote.find('strong'); who_t = tidy(who.get_text()) if who else ''
        if who: who.extract()
        qtxt = tidy(quote.get_text(" ")).strip('“”" ')
        cite = f"<cite>{e(who_t)}</cite>" if who_t else ""
        quote_html = f'<blockquote class="dx-quote"><p>{e(qtxt)}</p>{cite}</blockquote>'
        quote.replace_with(BeautifulSoup('<p>@@DXQ@@</p>', 'html.parser').p)
    out = root.select_one('.outcometable'); out_html = ''
    if out:
        rows = []
        for tr in out.find_all('tr'):
            tds = tr.find_all('td')
            if len(tds) >= 2: rows.append(f'<li><b>{e(tidy(tds[0].get_text(" ")))}</b><span>{e(tidy(tds[1].get_text(" ")))}</span></li>')
        out_html = f'<ul class="dx-outcomes">{"".join(rows)}</ul>'
        out.replace_with(BeautifulSoup('<p>@@DXO@@</p>', 'html.parser').p)
    if h1 in root.descendants: h1.extract()
    if banner and banner_src and banner in root.descendants: banner.extract()
    root = clean(root, base, soup)
    for h in root.find_all('h2'): h.string = tidy(h.get_text(' ', strip=True))
    body = inner(root).replace('<p>@@DXQ@@</p>', quote_html).replace('<p>@@DXO@@</p>', out_html)
    dl = ''.join(f'<div><dt>{e(k)}</dt><dd>{v}</dd></div>' for k, v in facts)
    rel = related(path, 'casestudy')
    relsec = (f'''
  <section class="dx-related" aria-labelledby="relT">
    <div class="wrap">
      <div class="dx-head"><h2 class="dx-h2" id="relT">More customer stories</h2><a class="dx-more" href="case-studies.html">All case studies →</a></div>
      <div class="cs-grid">{''.join(rel)}</div>
    </div>
  </section>''') if rel else ''
    main = f'''  <section class="co-hero" id="top">
    <div class="wrap">
      {crumb(('Case studies', 'case-studies.html'), (re.sub('<[^>]+>', '', customer) or 'Case study', None))}
      <div class="dx-chips"><span class="dx-chip"><i></i>Case study</span>{f'<a class="dx-chip" href="case-studies.html">{e(industry)}</a>' if industry else ''}</div>
      <h1 class="co-h1" style="max-width:20em">{e(title)}</h1>
      {f'<figure class="dx-banner"><img src="{e(banner_src)}" alt="" loading="eager"></figure>' if banner_src else ''}
    </div>
  </section>

  <section class="co-sec tight last">
    <div class="wrap dx-case">
      <article class="co-prose">
{body}
      </article>
      <aside class="dx-facts" aria-label="About the customer">
        {logo_html}<dl>{dl}</dl>
        <a class="btn btn-primary" href="contact-us.html">Talk to a Lepide expert</a>
      </aside>
    </div>
  </section>{relsec}
{final()}'''
    write(BUILD[path], title_of(soup), meta_desc(soup) or title, main, css=['assets/library.css?v=4', 'assets/cases.css?v=7'] + LIB_CSS, js=LIB_JS)

# ====================================================================== PRODUCT PAGES
nas = (ROOT / 'nasuni-auditing.html').read_text(encoding='utf-8')
COVERAGE = nas[nas.index('<section class="section" id="coverage-list"'):]
COVERAGE = COVERAGE[:COVERAGE.index('</section>') + 10]
COVERAGE = re.sub(r'<a class="co-p here" href="#top" aria-current="page"><i><b class="co-l">N</b></i><b>Nasuni</b><em>You\'re here</em></a>',
                  '<a class="co-p" href="nasuni-auditing.html"><i><b class="co-l">N</b></i><b>Nasuni</b><span aria-hidden="true">→</span></a>', COVERAGE)
ai = (ROOT / 'lepide-ai.html').read_text(encoding='utf-8')
TRUSTED = ai[ai.index('<section class="trusted dark-band"'):]
TRUSTED = TRUSTED[:TRUSTED.index('</section>') + 10]
V.LOGO = re.search(r'<div class="ha-brand">(<svg.*?</svg>)', nas, re.S).group(1)
FREEWARE_DL = re.search(r'class="btn btn-primary ft-btn" href="([^"]+)"', (ROOT / 'freeware-lepide-change-reporter.html').read_text(encoding='utf-8')).group(1)

PARENT = {'active-directory-self-service': ('AD Self Service', 'active-directory-self-service.html'), 'lepideauditor': ('Lepide Auditor', 'lepide-auditor.html'), 'data-security-platform': ('Platform', 'lepide-platform.html'),
          'lepide-identify': ('Lepide Identify', 'lepide-identify.html'), 'freeware': ('Free tools', 'freeware.html'),
          'industry': ('Industries', 'industries.html')}

SKIP_CLS = {'Marquee', 'bottomdemosection', 'modal', 'bottombgpattern', 'showhidepopform', 'sitepageform', 'bannerbtnsnew', 'breadcrumb'}

def walk_blocks(soup):
    hero = soup.select_one('.bannernewlight')
    out = []
    state = {'on': False, 'stop': False}
    def walk(el):
        for ch in el.children:
            if state['stop']: return
            if not isinstance(ch, Tag): continue
            cls = set(ch.get('class') or [])
            if ch is hero:
                state['on'] = True; continue
            if 'bottomdemosection' in cls or 'newfooter' in cls or ch.name == 'footer':
                if state['on']:
                    out.append(('end', ch)); state['stop'] = True
                return
            if not state['on']:
                walk(ch); continue
            if cls & SKIP_CLS or ch.name in ('script', 'style', 'noscript', 'form'): continue
            if 'flexsection' in cls and ch.find(class_='boxthree'): out.append(('cards', ch)); continue
            if 'boxthree' in cls: out.append(('cards', ch)); continue
            if 'with_screenshots' in cls: out.append(('row', ch)); continue
            if 'faqsection' in cls:
                h = ch.find('h2')
                if ch.select_one('#accordionfaqs') or (h and 'question' in h.get_text().lower()):
                    out.append(('faq', ch)); continue
            if 'panel' in cls and ch.select_one('.panel-title') and ch.select_one('.panel-body'):
                out.append(('prow', ch)); continue
            if 'resoucessection' in cls: out.append(('resource', ch)); continue
            if 'successstories-section' in cls and ch.select_one('.clienr-review-box-new'): out.append(('reviews', ch)); continue
            if 'platforms' in cls: out.append(('coverage', ch)); continue
            if ch.name == 'h2': out.append(('h2', ch)); continue
            if ch.name in ('p', 'ul', 'ol') and ch.get_text(strip=True): out.append(('text', ch)); continue
            if ch.name == 'table': out.append(('table', ch)); continue
            if ch.name in ('h3', 'h4') and ch.get_text(strip=True): out.append(('h3', ch)); continue
            walk(ch)
    walk(soup.body)
    return hero, out

def inline(el, base):
    """Inner HTML of a short block, cleaned to inline tags."""
    soup = BeautifulSoup(str(el), 'html.parser')
    root = soup.find(True)
    clean(root, base, soup)
    for t in root.find_all(['img', 'figure']): t.decompose()
    return inner(root)

def h2_html(el):
    txt = tidy(el.get_text(' ', strip=True))
    strong = [tidy(s.get_text(' ', strip=True)) for s in el.find_all(['strong', 'b']) if s.get_text(strip=True)]
    # keep the live page's emphasis when only part of the heading is bold
    if strong and strong[0] != txt and strong[0] in txt:
        a, b = txt.split(strong[0], 1)
        return e(a) + '<strong>' + e(strong[0]) + '</strong>' + e(b)
    return e(txt)

def cell(td, base):
    t = tidy(td.get_text(' ', strip=True))
    img = td.find('img')
    src = (img.get('src') or '').lower() if img else ''
    if t in ('✓', '✔', '✅') or (not t and any(k in src for k in ('tick', 'check', 'yes', 'right')) ):
        return '<span class="dx-yes" role="img" aria-label="Yes">✓</span>'
    if t in ('✗', '✘', '×', '❌') or (not t and any(k in src for k in ('cross', 'close', 'no', 'wrong'))):
        return '<span class="dx-no" role="img" aria-label="No">✗</span>'
    if t.lower() in ('partial', 'limited') and len(t) < 10:
        return f'<span class="dx-part" role="img" aria-label="{e(t)}">~</span> {e(t)}'
    return inline(td, base)

def build_product(path):
    sec = path.split('/')[0]
    soup = soup_of(path); base = page_url(path)
    for t in soup(['script', 'style', 'noscript']): t.decompose()
    hero, blocks = walk_blocks(soup)
    if hero is None: raise RuntimeError('no hero: ' + path)
    h1t = tidy(hero.find('h1').get_text(' ', strip=True))
    ledes = [tidy(p.get_text(' ', strip=True)) for p in hero.select('.bannersmallcontainer p, p') if p.get_text(strip=True) and not p.find_parent(class_='Marquee')]
    ledes = list(dict.fromkeys(ledes))[:2]
    w = h1t.split()
    k = 2 if len(w) <= 4 else 3
    h1 = e(' '.join(w[:-k])) + ' <em>' + e(' '.join(w[-k:])) + '</em>' if len(w) >= 3 else e(h1t)
    pname, pfile = PARENT.get(sec, ('Platform', 'lepide-platform.html'))
    if path.startswith('data-security-platform/lepide-vs-'): pname, pfile = 'Compare', 'compare.html'
    crumb_last = re.sub(r'\s*\(.*?\)', '', h1t)
    lis = [tidy(li.get_text(' ', strip=True)) for li in soup.select('.breadcrumb li, ul.breadcrumb li, .breadcrumbs li')]
    lis = [x for x in lis if x and x != '|']
    if lis and lis[-1].lower() not in ('home',): crumb_last = lis[-1]
    if path.startswith('data-security-platform/lepide-vs-'):
        crumb_last = 'Lepide vs ' + {'bigid': 'BigID', 'manageengine': 'ManageEngine', 'solarwinds': 'SolarWinds'}.get(path.rsplit('-', 1)[-1], path.rsplit('-', 1)[-1].title())
    crumb_last = crumb_last if len(crumb_last) < 42 else crumb_last[:40].rsplit(' ', 1)[0] + '…'
    # sections
    sections, cur = [], None
    faq, resource, coverage, endh = None, None, False, None
    for kind, el in blocks:
        if kind == 'end':
            hh = el.find(['h2', 'h3']); endh = tidy(hh.get_text(' ', strip=True)) if hh else None; continue
        if kind == 'faq': faq = el; continue
        if kind == 'reviews':
            hh = el.find('h2')
            cards = []
            for k, rv in enumerate(el.select('.clienr-review-box-new')):
                st = rv.select_one('.details strong'); role = st.find('i') if st else None
                role_t = tidy(role.get_text()) if role else ''
                if role: role.extract()
                name = tidy(st.get_text()) if st else ''
                imgs = rv.select('.details img')
                face = urljoin(base, imgs[0]['src']) if imgs else ''
                logo = urljoin(base, imgs[1]['src']) if len(imgs) > 1 else ''
                q = rv.find('p'); qh = inline(q, base) if q else ''
                cards.append(f'<figure class="dx-rv au-rv" style="--i:{k % 4}"><blockquote>{qh}</blockquote><figcaption>'
                             + (f'<img class="f" src="{e(face)}" alt="" width="44" height="44" loading="lazy">' if face else '')
                             + f'<span><b>{e(name)}</b><small>{e(role_t)}</small></span>'
                             + (f'<img class="l" src="{e(logo)}" alt="" loading="lazy">' if logo else '') + '</figcaption></figure>')
            reviews_html = (f'''  <section class="section" id="reviews" aria-labelledby="rvT" style="padding-top:0">
    <div class="wrap">
      <div class="head center au-rv"><span class="eyebrow">Customer reviews</span><h2 id="rvT">{h2_html(hh) if hh else 'What our <strong>customers say</strong>.'}</h2></div>
      <div class="dx-rvs">{''.join(cards)}</div>
    </div>
  </section>''')
            sections.append({'h2': None, 'items': [], 'raw': reviews_html}); cur = None; continue
        if kind == 'resource': resource = el; continue
        if kind == 'coverage': coverage = True; continue
        if kind == 'h2':
            t = tidy(el.get_text(' ', strip=True)).lower()
            if t.startswith(('all coverage', 'featured resource')): cur = None; continue
            cur = {'h2': el, 'items': []}; sections.append(cur); continue
        if cur is None:
            cur = {'h2': None, 'items': []}; sections.append(cur)
        cur['items'].append((kind, el))
    first_shot = None
    ctx = V.context(path); used = set()
    body = []
    rown = 0
    for si, s in enumerate(sections):
        if s.get('raw'):
            body.append(s['raw']); continue
        parts = []
        items = s['items']
        i = 0
        while i < len(items):
            kind, el = items[i]
            if kind == 'text':
                txt = []
                while i < len(items) and items[i][0] == 'text':
                    x = items[i][1]
                    h = inline(x, base)
                    if h: txt.append(f'<{x.name} class="dx-intro">{h}</{x.name}>' if x.name == 'p' else f'<{x.name} class="dx-intro" style="text-align:left">{h}</{x.name}>')
                    i += 1
                parts.append('<div class="au-rv">' + ''.join(txt) + '</div>'); continue
            if kind == 'cards':
                cards = []
                while i < len(items) and items[i][0] == 'cards':
                    boxes = [items[i][1]] if 'boxthree' in (items[i][1].get('class') or []) else items[i][1].select('.boxthree')
                    for b in boxes:
                        img = b.find('img')
                        tt = b.select_one('strong.heading, h3, h4, strong')
                        title = tidy(tt.get_text(' ', strip=True)) if tt else ''
                        if tt: tt.extract()
                        if img: img.extract()
                        txt = inline(b, base)
                        ic = f'<span class="dx-ic"><svg aria-hidden="true"><use href="#{V.icon_for(title + " " + BeautifulSoup(txt, "html.parser").get_text(" "))}"/></svg></span>'
                        cards.append(f'<article class="cb-c au-rv" style="--i:{len(cards) % 4}">{ic}<div class="cb-t">{f"<h3>{e(title)}</h3>" if title else ""}{txt}</div></article>')
                    i += 1
                n = len(cards)
                cols = 'cb-2' if n in (2, 4) else ('cb-3' if n in (3, 5, 6, 9) else 'cb-3')
                parts.append(f'<div class="cb {cols}">{"".join(cards)}</div>'); continue
            if kind in ('row', 'prow'):
                rows = []
                while i < len(items) and items[i][0] in ('row', 'prow'):
                    r = items[i][1]
                    tt = None
                    if items[i][0] == 'prow':
                        tt = r.select_one('.panel-title'); tt.extract(); r = r.select_one('.panel-body')
                    img = r.find('img')
                    src = urljoin(base, img['src']) if img and img.get('src') else ''
                    if img: img.extract()
                    tt = tt or r.find(['h3', 'h2', 'h4'])
                    title = tidy(tt.get_text(' ', strip=True)) if tt else ''
                    if tt: tt.extract()
                    txt = inline(r, base)
                    rown += 1
                    if src and not first_shot: first_shot = src
                    kind = V.archetype(title, BeautifulSoup(txt, 'html.parser').get_text(' '), used); used.add(kind)
                    shot = f'<div class="au-rv" style="min-width:0">{V.visual(kind, ctx, title, V.seed(path, title))}</div>'
                    rows.append(f'<div class="dx-row"><div class="dx-rt au-rv"><span class="n">{len(rows) + 1}</span><h3>{e(title)}</h3>{txt}</div>{shot}</div>')
                    i += 1
                parts.append(f'<div class="dx-rows">{"".join(rows)}</div>'); continue
            if kind == 'table':
                t = el
                head = ''
                trs = t.find_all('tr')
                if trs and trs[0].find('th'):
                    head = '<thead><tr>' + ''.join(f'<th scope="col">{e(tidy(th.get_text(" ", strip=True)))}</th>' for th in trs[0].find_all(['th', 'td'])) + '</tr></thead>'
                    trs = trs[1:]
                bodyr = ''.join('<tr>' + ''.join(f'<td>{cell(td, base)}</td>' for td in tr.find_all(['td', 'th'])) + '</tr>' for tr in trs)
                parts.append(f'<div class="dx-cmp au-rv"><table>{head}<tbody>{bodyr}</tbody></table></div>'); i += 1; continue
            if kind == 'h3':
                parts.append(f'<h3 class="dx-h2 au-rv" style="margin-top:36px; font-size:1.35rem">{e(tidy(el.get_text(" ", strip=True)))}</h3>'); i += 1; continue
            i += 1
        if not parts and s['h2'] is None: continue
        head = f'<div class="head center au-rv"><h2 id="s{si}T">{h2_html(s["h2"])}</h2></div>' if s['h2'] is not None else ''
        pad = ' style="padding-top:0"' if si and not head else (' style="padding-top:clamp(40px,6vh,64px)"' if not head else '')
        if not head: parts = [x.replace('<div class="cb ', '<div style="margin-top:0" class="cb ', 1) if x.startswith('<div class="cb ') else x for x in parts]
        body.append(f'''  <section class="section" id="s{si}"{f' aria-labelledby="s{si}T"' if head else ''}{pad}>
    <div class="wrap">
      {head}
      {''.join(parts)}
    </div>
  </section>''')
    # featured resource
    if resource is not None:
        lo = resource.select_one('.leftone')
        a = lo.find('a', href=True) if lo else None
        if lo and a:
            hd = lo.select_one('strong.heading, h3'); hd = tidy(hd.get_text(' ', strip=True)) if hd else tidy(a.get_text())
            p = lo.find('p'); p = tidy(p.get_text(' ', strip=True)) if p else ''
            img = resource.select_one('.rightone img')
            src = urljoin(base, img['src']) if img and img.get('src') else ''
            body.append(f'''  <section class="section" aria-labelledby="frT" style="padding-top:0">
    <div class="wrap">
      <div class="head center au-rv"><span class="eyebrow">Featured resource</span><h2 id="frT">Go <strong>further</strong>.</h2></div>
      <a class="dx-res au-rv" href="{e(relink(a['href'], base))}"><span class="ic-res"><svg aria-hidden="true"><use href="#{V.icon_for(hd + ' ' + p)}"/></svg></span><span><small>Featured resource</small><b>{e(hd)}</b>{f'<span style="display:block;margin-top:6px;color:var(--fg)">{e(p)}</span>' if p else ''}</span><span class="go">{e(tidy(a.get_text()))} →</span></a>
    </div>
  </section>''')
    cv = {'tabs': [], 'faq': []}
    if faq is not None:
        for pnl in faq.select('.panel'):
            q = pnl.select_one('.panel-title'); a = pnl.select_one('.panel-body')
            if q and a: cv['faq'].append([tidy(q.get_text(' ', strip=True)), tidy(a.get_text(' ', strip=True))])
        if cv['faq']:
            body.append('''  <section class="section" id="faq" aria-labelledby="fqTitle" style="padding-top:0">
    <div class="wrap pl-faq">
      <div class="head au-rv"><span class="eyebrow">FAQ</span><h2 id="fqTitle">Frequently asked <strong>questions</strong>.</h2><p class="pl-faq-cta">Still have a question? <a class="pl-link" href="contact-us.html">Contact us <span aria-hidden="true">→</span></a></p></div>
      <div class="fq au-rv" style="--i:1" id="cvFaq"></div>
    </div>
  </section>''')
    if coverage or sec == 'lepideauditor':
        body.append('  ' + COVERAGE)
    if sec == 'freeware':
        btns = f'<a class="btn btn-primary" href="{FREEWARE_DL}">Download free</a><a class="btn btn-outline" href="freeware-lepide-change-reporter.html">About Change Reporter</a>'
        fin = final('Download the Lepide Change Reporter <strong>now!</strong>', btns)
        hero_btns = btns
    else:
        fin = final()
        hero_btns = '<a class="btn btn-primary" href="lepide-demo.html">Book a demo</a><a class="btn btn-outline" href="in-browser-demo.html">Try the live demo</a>'
    art = V.hero(ctx, h1t)
    ledes_html = ''.join(f'<p class="au-sub-lede">{e(l)}</p>' for l in ledes)
    main = f'''<!-- HERO -->
<section class="au-hero dark-band" id="top">
  <div class="letter-glitch" id="heroGlitch" aria-hidden="true"><canvas class="letter-glitch-canvas"></canvas></div>
  <div class="wrap"{'' if art else ' style="grid-template-columns:minmax(0,1fr); max-width:1040px"'}>
    <div class="au-copy">
      <p class="au-tag cv-crumb"><a href="{pfile}">{e(pname)}</a><span aria-hidden="true">/</span><b>{e(crumb_last)}</b></p>
      <h1>{h1}</h1>
      {ledes_html}
      <div class="ctas">{hero_btns}</div>
    </div>
    {art}
  </div>
</section>
{TRUSTED}
''' + '\n'.join(body) + fin
    cvjson = json.dumps(cv, ensure_ascii=False).replace('</', '<' + chr(92) + '/')
    extra = '<script type="application/json" id="cvData">' + cvjson + '</script>' + chr(10)
    write(BUILD[path], title_of(soup), meta_desc(soup) or (ledes[0] if ledes else h1t), main, kind='pro',
          css=['assets/detail.css?v=13'], js=['assets/coverage.js', 'assets/detail.js?v=2'], extra_body=extra)

# ====================================================================== site-wide relink
if ONLY == '--relink-site':
    pat = re.compile(r'href="(https?://(?:www\.)?lepide\.com/[^"]*)"')
    total, files, kinds = 0, 0, {}
    for f in sorted(ROOT.glob('*.html')):
        if f.name == 'index.backup-before-ai-era.html': continue
        txt = f.read_text(encoding='utf-8'); n = 0
        def rep(m):
            global n
            url = html.unescape(m.group(1))
            if urlparse(url).path.rstrip('/').endswith('.pdf'): return m.group(0)
            loc = to_local(url)
            if not loc or urlparse(url).query: return m.group(0)
            if loc.split('#')[0] not in LOCAL: return m.group(0)
            n += 1
            return f'href="{loc}"'
        new = pat.sub(rep, txt)
        if n:
            f.write_text(new, encoding='utf-8'); total += n; files += 1
    print('relinked', total, 'links in', files, 'files')
    sys.exit(0)

# ====================================================================== run
done, errs = [], []
# ONLY is a path prefix, or @file: build just the paths listed in that file (leaves every other page as it is)
PICK = {norm(l) for l in Path(ONLY[1:]).read_text().split() if l.strip()} if ONLY.startswith('@') else None
for path in TODO:
    p = norm(path)
    if PICK is not None:
        if p not in PICK: continue
    elif ONLY and not p.startswith(ONLY): continue
    sec = p.split('/')[0]
    try:
        if sec in ART: build_article(p)
        elif sec == 'research': build_research(p)
        elif sec in RES: build_resource(p)
        elif sec == 'casestudy': build_case(p)
        elif sec == 'careers': build_job(p)
        elif p == 'deal-register-terms-and-conditions.html': build_legal(p)
        elif p.endswith(('/release-history.html', '/faq.html')): build_notes(p)
        else: build_product(p)
        done.append(BUILD[p])
    except Exception as ex:
        errs.append((p, repr(ex)[:200]))
print('built', len(done))
for x in errs: print('ERR', *x)
json.dump(BUILD, open(D / 'build_map.json', 'w'), indent=0)
