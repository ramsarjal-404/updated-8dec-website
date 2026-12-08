"""Blog, Cyber Learning and News cover art, drawn in code (styles in assets/covers.css, scenes in tools/cover_art.py).

The live site's title-card covers (a title on a blue banner with a "Read blog" button) are redrawn in the look of the rendered
covers in assets/covers/ (tools/cover_iso.py): a dark lit stage, one object on a pedestal, glass tiles linked to it.
tools/cover-plan.json gives each post a scene that fits its title, spread so the scenes vary; the scene picks the object, and
the tiles carry a real term from the post (an acronym, an event ID) or icons for its topic. The older Radar and Blueprint
drawings (tools/cover_art.py) still provide the scene list. tools/cover-sources.json lists the live cover images that were
title cards; photo covers stay as they are, and the posts in RENDERS keep their rendered cover everywhere.

Covers are art only: the post's title is always printed next to them.

    python3 tools/covers.py plan <project dir>    plans a scene for every post that has a drawn cover
    python3 tools/covers.py patch <project dir>   adds the covers to blog.html, cyber-learning.html and news.html
    python3 tools/covers.py redraw <project dir>  draws every cover already on the site again with the current drawing
"""
import hashlib, html, json, math, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cover_art as A
import cover_iso as ISO

HERE = Path(__file__).resolve().parent
SOURCES = set(json.loads((HERE / 'cover-sources.json').read_text()))
PLAN_F = HERE / 'cover-plan.json'
PLAN = json.loads(PLAN_F.read_text()) if PLAN_F.exists() else {}
SCENES = {name: (fam, rx, fn) for name, fam, rx, fn in A.SCENES}
e = lambda s: html.escape(str(s or ''), quote=True)

def is_title_card(src):
    return src in SOURCES

def sprite(root=HERE.parent):
    s = (root / 'about-us.html').read_text(encoding='utf-8')
    m = re.search(r'<a class="logo"[^>]*><svg viewBox="0 0 830 830"[^>]*>(.*?)</svg>', s, re.S)
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><symbol id="lcv-mark" viewBox="0 0 830 830">'
            + m.group(1) + '</symbol></svg>')

RADAR = re.compile(r'attack|ransom|malware|breach|phish|threat|insider|ddos|hack|exploit|vulnerab|incident|worm|trojan|keylog|zero-day|brute|'
                   r'credential (stuffing|harvesting)|spoof|kill chain|dcsync|dcshadow|red team|detect|suspicious|false positive|anomal|'
                   r'alert|siem|\bmdr\b|ueba|monitor|shadow ai|penetration|warning sign|spyware|botnet|lateral|privilege escalation|mitre', re.I)

TOPICS = [  # first match wins
    ('Copilot & AI', r'copilot|\bai\b|artificial intelligence'),
    ('Ransomware', r'ransom'),
    ('Threats', r'attack|malware|phish|worm|trojan|keylog|zero-day|brute|threat|breach|ddos|exploit|spoof|kill chain|harvesting|red team|spyware|mitre'),
    ('Compliance', r'hipaa|gdpr|pci|cjis|sox\b|complian|nist|iso 27001|ccpa|privacy|sled|soc audit|soc 2|framework|regulat'),
    ('Active Directory', r'active directory|\bad\b|ldap|domain|group policy|\bgpo|kerberos|event id|fsmo|dcsync|dcshadow|service account'),
    ('Microsoft 365', r'365|sharepoint|onedrive|teams|exchange|azure|entra|office'),
    ('Permissions', r'permission|privilege|least privilege|\bpam\b|\bpim\b|rbac|access|identity|\biam\b|ciam|saml|authentication|password'),
    ('Auditing', r'audit|log|monitor|event'),
    ('Data Security', r'.'),
]
def topic(title):
    return next(t for t, rx in TOPICS if re.search(rx, title, re.I))

ICONS = {  # identities on one side, what they reach on the other
    'Active Directory': (['user', 'users', 'laptop'], ['server', 'hierarchy']),
    'Microsoft 365':    (['user', 'users', 'user'], ['cloud', 'mail']),
    'Copilot & AI':     (['user', 'users', 'ai'], ['file', 'database']),
    'Compliance':       (['user', 'users', 'user'], ['report', 'checklist']),
    'Permissions':      (['user', 'admin', 'users'], ['key', 'folder']),
    'Auditing':         (['user', 'users', 'laptop'], ['report', 'database']),
    'Data Security':    (['user', 'user', 'users'], ['folder', 'database']),
    'Ransomware':       (['user', 'laptop', 'server'], ['lock', 'folder']),
    'Threats':          (['user', 'laptop', 'server'], ['alert', 'shield']),
}
DEFAULT_ANN = {'Active Directory': 'DIRECTORY', 'Microsoft 365': 'TENANT', 'Copilot & AI': 'GROUNDING', 'Compliance': 'EVIDENCE',
               'Permissions': 'EFFECTIVE ACCESS', 'Auditing': 'AUDIT TRAIL', 'Data Security': 'SENSITIVE DATA', 'Ransomware': 'ENCRYPTED',
               'Threats': 'THREAT'}
STOP = {'A', 'I', 'AN', 'THE', 'TO', 'OF', 'AND', 'IN', 'IS', 'IT', 'VS', 'OR', 'FOR', 'ON', 'WHAT', 'HOW', 'WHY'}
WORDS = [('ransom', 'RANSOMWARE'), ('phish', 'PHISHING'), ('ddos', 'DDOS'), ('insider', 'INSIDER'), ('brute', 'BRUTE FORCE'),
         ('keylog', 'KEYSTROKES'), ('worm', 'WORM'), ('trojan', 'TROJAN'), ('zero-day', 'ZERO-DAY'), ('breach', 'BREACH'),
         ('credential', 'CREDENTIALS'), ('privileg', 'PRIVILEGED'), ('admin', 'ADMIN'), ('shadow ai', 'SHADOW AI'), ('copilot', 'COPILOT'),
         ('dcsync', 'DCSYNC'), ('dcshadow', 'DCSHADOW'), ('spear', 'SPEAR PHISH'), ('malware', 'MALWARE'), ('stale', 'STALE'),
         ('inactive', 'INACTIVE'), ('password', 'PASSWORDS'), ('permission', 'PERMISSIONS'), ('sensitive', 'SENSITIVE'),
         ('encrypt', 'ENCRYPTION'), ('log', 'LOGS'), ('anomal', 'ANOMALY'), ('false positive', 'FALSE POSITIVE'), ('detect', 'DETECTED'),
         ('monitor', 'MONITORED'), ('red team', 'RED TEAM'), ('kill chain', 'KILL CHAIN'), ('lateral', 'LATERAL'), ('spoof', 'SPOOFED'),
         ('group', 'GROUPS'), ('share', 'SHARES'), ('account', 'ACCOUNTS'), ('audit', 'AUDIT'), ('classif', 'CLASSIFIED'),
         ('governance', 'GOVERNANCE'), ('policy', 'POLICY'), ('risk', 'RISK'), ('visib', 'VISIBILITY'), ('access', 'ACCESS')]

LISTNUM = (r'^(?:top\s+)?(\d{1,2})\b|\b(\d{1,2})\s+(?:best|ways|tips|steps|common|things|reasons|tools|risks|signs|mistakes|practices|'
           r'questions|types|alternatives|key|essential|critical|forgotten|affordable|sneaky|warning|vulnerabilities|security|cybersecurity)')

class Ctx:
    def __init__(self, title, key, scene, family, v=0):
        self.title = title; self.t = title.lower(); self.key = key; self.v = v
        seed = int(hashlib.md5((key + scene).encode()).hexdigest()[:8], 16)
        self.rnd = random.Random(seed)
        self.topic = topic(title)
        self.icons = ICONS.get(self.topic, ICONS['Data Security'])
        self.nums = re.findall(r'\b\d{1,4}\b', title)
        lm = re.search(LISTNUM, title, re.I)
        self.listnum = (lm.group(1) or lm.group(2)) if lm else None
        acr = [w for w in re.findall(r'\b[A-Z][A-Z0-9&]+\b', title) if w not in STOP and not w.isdigit()]
        self.acr = list(dict.fromkeys(acr))
        self.words = [lab for k, lab in WORDS if k in self.t]
        self.tags = [a for a in self.acr if a not in ('AD', 'AI')][:3]
        self.ann = (self.acr + self.words + [DEFAULT_ANN.get(self.topic, 'DATA'), 'LEPIDE'])[:2]
        if len(self.ann) < 2: self.ann.append('DATA')
        self.fig = f'FIG. {seed % 89 + 10:02d}'
        self.pair = self._pair(title)

    def _pair(self, title):
        m = re.search(r'(?:between\s+)?([A-Za-z0-9 \-]+?)\s+(?:vs\.?|versus|and)\s+([A-Za-z0-9 \-]+)', title)
        if m and re.search(r'\bvs\b|versus|difference', title, re.I):
            a, b = m.group(1).split()[-2:], m.group(2).split()[:2]
            return ' '.join(a).upper(), ' '.join(b).upper()
        if len(self.acr) >= 2: return self.acr[0], self.acr[1]
        return (self.words + ['CURRENT', 'TARGET'])[0], 'LEPIDE'

    def label(self, k):
        pool = self.acr + self.words + ['ALERT', 'THREAT', 'RISK']
        return pool[k % len(pool)]

    def term_title(self):
        w = (self.words or ['security'])[0].lower().replace(' ', '-')
        return f'{w}.log'

# scenes that only make sense when the post is about their subject (a numeral needs a number, a ticket needs Kerberos)
STRICT = {'numeral', 'ticket', 'compare', 'spark', 'cloud', 'forest', 'chain', 'phish', 'spread', 'ddos', 'keys', 'exfil', 'scale',
          'rack', 'doc', 'folders', 'terminal', 'timeline', 'lock', 'idcard', 'org'}

def _plan_pick(title, key, usage, pairs):
    """The scene and layout for a post: one that fits its title, preferring scenes and layouts used least so far."""
    fam = 'radar' if RADAR.search(title) else 'bp'
    h = int(hashlib.md5(key.encode()).hexdigest()[:6], 16) / 0xFFFFFF
    best = None
    for name, (sf, rx, fn) in SCENES.items():
        if sf != fam: continue
        hit = bool(re.search(rx, title, re.I))
        if name in STRICT and not hit: continue
        for v in range(3):
            score = (6 if hit and name in STRICT else 3 if hit else 0) - .9 * usage.get(name, 0) - 4 * pairs.get((name, v), 0) + ((h * 97 + len(name) * 13 + v * 7) % 1) * .8
            if best is None or score > best[0]: best = (score, name, v)
    return best[1], fam, best[2]

def plan(root):
    """Give every post with a drawn cover a scene that fits it, spreading the scenes."""
    root = Path(root); posts = []
    for f in sorted(root.glob('*.html')):
        if not f.name.startswith(('blog-', 'cyber-learning-', 'news-')): continue
        s = f.read_text(encoding='utf-8')
        if 'dx-lead-img dx-cover' not in s: continue
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        posts.append((f.name, html.unescape(re.sub('<[^>]+>', '', h1.group(1))).strip()))
    # posts that match few scenes choose first, so specific posts get the scene that fits them
    def n_hits(t):
        fam = 'radar' if RADAR.search(t) else 'bp'
        return sum(1 for _, (sf, rx, _f) in SCENES.items() if sf == fam and re.search(rx, t, re.I))
    posts.sort(key=lambda p: (n_hits(p[1]), p[0]))
    usage = {}; pairs = {}; out = {}
    for key, title in posts:
        name, fam, v = _plan_pick(title, key, usage, pairs)
        m = pairs.get((name, v), 0)   # a layout drawn again is seen from another angle
        usage[name] = usage.get(name, 0) + 1; pairs[(name, v)] = m + 1
        out[key] = {'scene': name, 'v': v, 'm': m, 'title': title}
    PLAN_F.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(len(out), 'posts,', len(pairs), 'scene layouts;', ', '.join(f'{k} {v}' for k, v in sorted(usage.items(), key=lambda x: -x[1])))
    print('layouts used more than once:', sum(1 for n in pairs.values() if n > 1))

def _size(title):
    n = len(title)
    return 'xl' if n <= 34 else 'l' if n <= 64 else 'm' if n <= 95 else 's'

def _copy(title, tp, meta, with_title):
    mark = '<span class="lcv-logo"><svg class="lcv-mk" viewBox="0 0 830 830" aria-hidden="true"><use href="#lcv-mark"/></svg><b>Lepide</b></span>'
    chip = f'<span class="lcv-chip"><i></i>{e(tp)}</span>'
    t = f'<p class="lcv-t {_size(title)}">{e(title)}</p>' if with_title else ''
    m = f'<p class="lcv-m">{e(meta)}</p>' if with_title and meta else ''
    return f'<div class="lcv-copy">{mark}{chip}{t}{m}</div>'

# posts with a rendered cover keep it everywhere they appear
RENDERS = {'blog-what-is-shadow-ai.html': 'assets/covers/what-is-shadow-ai.webp',
           'blog-how-to-detect-shadow-ai-across-your-organization.html': 'assets/covers/shadow-ai.webp',
           'blog-monitor-what-users-are-accessing-through-copilot.html': 'assets/covers/monitor-copilot-access.webp'}

def cover(title, key, meta='', with_title=True):
    """Cover markup for a post. key: the post's file name. Art only: the post's title is always printed next to it."""
    if key in RENDERS:
        return f'<img src="{RENDERS[key]}" alt="" loading="lazy" decoding="async">'
    p = PLAN.get(key)
    if p and p['scene'] in SCENES: name, v, m = p['scene'], p.get('v', 0), p.get('m', 0)
    else: (name, _fam, v), m = _plan_pick(title, key, {}, {}), 0
    fam, _rx, _fn = SCENES[name]
    art = ISO.art(Ctx(title, key, name, fam, v), name, v, m)
    return f'<div class="lcv lcv--iso" data-scene="{name}-{v}" aria-hidden="true">{art}</div>'

LCV_OPEN = re.compile(r'<div (?=[^>]*class="lcv lcv--)[^>]*>')
def blocks(s):
    """(start, end, data-src) of every drawn cover in a page."""
    out = []; i = 0
    while True:
        m = LCV_OPEN.search(s, i)
        if not m: return out
        depth, j = 1, m.end()
        while depth:
            a, b = s.find('<div', j), s.find('</div>', j)
            if a != -1 and a < b: depth += 1; j = a + 4
            else: depth -= 1; j = b + 6
        src = re.search(r'data-src="([^"]+)"', m.group(0))
        out.append((m.start(), j, src.group(1) if src else None)); i = j

def redraw(root):
    """Draw every cover on every page again with the current drawing (article leads, listings and related-post cards)."""
    root = Path(root); titles = {}
    for f in root.glob('*.html'):
        if f.name.startswith(('blog-', 'cyber-learning-', 'news-')):
            h1 = re.search(r'<h1[^>]*>(.*?)</h1>', f.read_text(encoding='utf-8'), re.S)
            if h1: titles[f.name] = html.unescape(re.sub('<[^>]+>', '', h1.group(1))).strip()
    pages = n = 0
    for f in sorted(root.glob('*.html')):
        s = f.read_text(encoding='utf-8')
        bl = blocks(s)
        if not bl: continue
        parts, last = [], 0
        for a, b, src in bl:
            before = s[max(0, a - 1500):a]
            if before.rstrip().endswith('dx-lead-img dx-cover">'):
                key = f.name
            else:
                hrefs = re.findall(r'<a [^>]*href="([^"#]+)"', before)
                key = hrefs[-1] if hrefs else f.name
            title = titles.get(key)
            if not title:
                h = re.search(r'<h[23][^>]*>(.*?)</h[23]>', s[b:b + 3000], re.S)
                title = html.unescape(re.sub('<[^>]+>', '', h.group(1))).strip() if h else key
            new = cover(title, key)
            if src and new.startswith('<div'):
                new = new.replace(' aria-hidden="true">', f' aria-hidden="true" data-src="{e(src)}">', 1)
            parts += [s[last:a], new]; last = b; n += 1
        parts.append(s[last:])
        out = ''.join(parts)
        out = re.sub(r'assets/covers\.css\?v=\d+', 'assets/covers.css?v=7', out)
        if out != s:
            tmp = f.with_suffix('.html.tmp'); tmp.write_text(out, encoding='utf-8'); tmp.replace(f); pages += 1
    print(pages, 'pages,', n, 'covers')

# ---------------------------------------------------------------- listing pages
def patch(root):
    """Draw the covers on the listing pages. The old image URL stays in data-src, so the builder can still match the post."""
    from bs4 import BeautifulSoup
    root = Path(root); spr = sprite(root)
    for lf in ('blog.html', 'cyber-learning.html', 'news.html'):
        f = root / lf; s = f.read_text(encoding='utf-8')
        # covers drawn by an earlier run go back to their source image first, then are drawn again
        for a, b, src in reversed(blocks(s)):
            if src: s = s[:a] + f'<img src="{src}" alt="" loading="lazy" decoding="async">' + s[b:]
        soup = BeautifulSoup(s, 'html.parser'); n = 0
        for a in soup.select('a'):
            img = a.select_one('.ar-img img')
            if not img or not is_title_card(img.get('src', '')): continue
            h = a.select_one('h3, h2')
            title = h.get_text(' ', strip=True) if h else ''
            if not title: continue
            src = img['src']
            new = cover(title, a.get('href', title), with_title=False).replace(' aria-hidden="true">', f' aria-hidden="true" data-src="{e(src)}">', 1)
            s, k = re.subn(r'<img src="' + re.escape(src) + r'"[^>]*>', lambda m: new, s, count=1)
            n += k
        if 'assets/covers.css' not in s:
            s = s.replace('</head>', '<link rel="stylesheet" href="assets/covers.css?v=7">\n</head>', 1)
        s = re.sub(r'assets/covers\.css\?v=\d+', 'assets/covers.css?v=7', s)
        if 'id="lcv-mark"' not in s:
            s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + spr, s, count=1)
        f.write_text(s, encoding='utf-8')
        print(lf, n, 'covers')

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'patch': patch(sys.argv[2])
    elif len(sys.argv) > 2 and sys.argv[1] == 'plan': plan(sys.argv[2])
    elif len(sys.argv) > 2 and sys.argv[1] == 'redraw': redraw(sys.argv[2])
