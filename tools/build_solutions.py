"""Build the solutions pages from the content team's docs (tools/solutions/<slug>.docx) on the
data-access-governance.html template, as set out in "Solutions Page Template Updates (Ram) - 04.12.26".

    python -I tools/build_solutions.py .            # build every page in PAGES
    python -I tools/build_solutions.py . dspm       # build one

Each page keeps the template's head, nav, footer and scripts; the <main> is generated:
hero -> problem (3 boxes) -> functionality (scroll steps with a console screenshot per panel) -> audiences ->
Gartner review -> featured resource -> FAQ -> final CTA. Copy comes from the doc word for word; this file only
adds what the docs leave to design: the <em>/<strong> accents, icons, screenshots, the hero and the resource.
A panel with no accurate screenshot yet (AI Shield has none in the console library) gets a labelled placeholder.
"""
import html, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from solutions_content import parse  # noqa: E402

root = Path(sys.argv[1]).resolve()
only = sys.argv[2:]
sys.stdout.reconfigure(encoding='utf8')
V = '20261203w'
TEMPLATE = root / 'data-access-governance.html'

CTA = {'Book a demo': 'lepide-demo.html', 'Try the live demo': 'in-browser-demo.html',
       'Explore the platform': 'lepide-platform.html', 'Assess AI readiness': 'ai-readiness-assessment.html'}
SHIELD = None  # placeholder marker for an AI Shield panel

# page: em (end of H1 to accent), strong phrases for the problem / functionality / audiences H2s,
# problem icons, step icons, audience icons, screenshots per panel, hero image, featured resource
PAGES = {
 'active-directory-cleanup': dict(
   em='Cleanup Software', s=('business exposed', 'clean and under control', 'Active Directory cleanup'),
   pi=('key', 'clipboard', 'alert'), si=('search', 'users', 'refresh', 'history'), li=('server', 'shield', 'clipboard'),
   shots=('lepide-protect-2', 'lepide-protect-4', 'lepide-protect-1', 'active-directory-security-tool-story-1'),
   hero='active-directory-cleanup', res='live-session-inactive-users-how-to-eliminate-a-hidden-threat'),
 'active-directory-security-tool': dict(
   em='Security Software', s=('at risk', 'one platform', 'Active Directory security'),
   pi=('key', 'user', 'alert'), si=('search', 'lock', 'history', 'detect', 'restore'), li=('server', 'shield', 'clipboard'),
   shots=('lepide-protect-2', 'active-directory-auditing-2', 'active-directory-security-tool-story-1', 'lepide-detect-2', 'lepide-auditor-2b'),
   hero='active-directory-security-tool', res='research-state-of-identity-data-security-2026'),
 'ai-data-loss-prevention': dict(
   em='Loss Prevention Software', s=('expose sensitive information', 'from access to submission', 'safer employee AI use'),
   pi=('file-search', 'key', 'alert'), si=('identify', 'trust', 'ai', 'auditor'), li=('shield', 'folder', 'clipboard'),
   shots=('lepide-identify-1', 'lepide-trust-2', 'microsoft-365-copilot-security-story-1', 'microsoft-365-copilot-security-story-3'),
   hero='data-loss-prevention', res='live-session-generative-ai-security-risks-and-how-to-overcome-them'),
 'ai-security-readiness': dict(
   em='Readiness Software', s=('access risks you already have', 'secure data and access', 'secure AI adoption'),
   pi=('file-search', 'key', 'ai'), si=('identify', 'trust', 'users', 'ai', 'refresh'), li=('ai', 'shield', 'clipboard'),
   shots=('lepide-identify-1', 'lepide-trust-1', 'active-directory-auditing-2', 'microsoft-365-copilot-security-story-3', 'microsoft-365-copilot-security-1'),
   hero='data-access-governance', res='live-session-getting-ready-for-ai-fix-your-data-security-before-you-switch-ai-on'),
 'compliance': dict(
   em='Compliance Software', s=('evidence is scattered', 'Simplify compliance reporting', 'clearer evidence'),
   pi=('clipboard', 'key', 'alert'), si=('dashboards', 'file-search', 'trust', 'history', 'detect'), li=('clipboard', 'server', 'shield'),
   shots=('detect-and-prevent-insider-threats-story-5', 'lepide-identify-1', 'lepide-trust-2', 'lepide-auditor-1a', 'lepide-detect-2'),
   hero='data-subject-access-request', res='live-session-how-to-enable-lepide-for-compliance'),
 'data-classification': dict(
   em='Classification Software', s=('understanding it', 'Understand what needs protection', 'classifying sensitive data'),
   pi=('search', 'folder', 'alert'), si=('file-search', 'identify', 'search', 'refresh', 'shield'), li=('shield', 'server', 'clipboard'),
   shots=('lepide-identify-1', 'lepide-identify-2', 'ransomware-protection-solution-story-8', 'file-server-auditing-4', 'file-server-auditing-3'),
   hero='data-classification', res='blog-how-to-build-a-data-classification-policy'),
 'detect-and-prevent-insider-threats': dict(
   em='Detection Software', s=('sensitive data at risk', 'Reduce sensitive data exposure', 'insider risk challenges'),
   pi=('key', 'alert', 'folder'), si=('detect', 'trust', 'search', 'alert', 'ai'), li=('shield', 'users', 'clipboard'),
   shots=('lepide-detect-1', 'ransomware-protection-solution-story-2', 'detect-and-prevent-insider-threats-story-3', 'detect-and-prevent-insider-threats-story-4', 'microsoft-365-copilot-security-story-3'),
   hero='detect-and-prevent-insider-threats', res='live-session-how-to-improve-your-data-security-by-addressing-the-insider-threat'),
 'dspm': dict(
   em='Posture Management', s=('faster than security can follow', 'easier to manage', 'data security challenges'),
   pi=('file-search', 'key', 'alert'), si=('identify', 'users', 'dashboards', 'protect', 'detect'), li=('shield', 'folder', 'clipboard'),
   shots=('lepide-identify-1', 'lepide-trust-1', 'file-server-auditing-4', 'lepide-protect-4', 'ransomware-protection-solution-story-9'),
   hero='dspm', res='blog-data-security-posture-management-dspm-guide-and-best-practices'),
 'file-access-auditing-and-monitoring': dict(
   em='Auditing Software', s=('next security incident', 'the answers you need', 'visibility into file activity'),
   pi=('search', 'alert', 'folder'), si=('users', 'history', 'key', 'detect', 'clipboard'), li=('server', 'shield', 'clipboard'),
   shots=('file-server-auditing-1', 'ransomware-protection-solution-story-5', 'data-access-governance-story-4', 'ransomware-protection-solution-story-7', 'sharepoint-auditing-7'),
   hero='file-access-auditing-and-monitoring', res='live-session-how-to-effectively-audit-file-server-for-data-protection-and-compliance'),
 'microsoft-365-copilot-security': dict(
   em='Copilot Security', s=('easier to discover', 'from readiness to daily use', 'Copilot adoption grows'),
   pi=('folder', 'search', 'refresh'), si=('trust', 'ai', 'file-search', 'history', 'alert'), li=('ai', 'shield', 'clipboard'),
   shots=('sharepoint-auditing-4', 'microsoft-365-copilot-security-story-2', 'microsoft-365-copilot-security-story-1', 'microsoft-365-copilot-security-1', 'microsoft-365-copilot-security-story-3'),
   hero='microsoft-365-copilot-security', res='live-session-microsoft365-copilot-security-what-are-the-risks-and-how-do-you-overcome-them'),
 'microsoft-365-security': dict(
   em='Security Software', s=('further than you intend', 'from access to Copilot', 'across Microsoft 365'),
   pi=('key', 'search', 'ai'), si=('file-search', 'globe', 'auditor', 'detect', 'ai'), li=('cloud', 'shield', 'clipboard'),
   shots=('microsoft-365-auditing-5', 'microsoft-365-auditing-2', 'microsoft-365-auditing-1', 'lepide-detect-2', 'microsoft-365-copilot-security-story-3'),
   hero='microsoft-365-security', res='live-session-top-security-events-to-monitor-in-microsoft-365'),
 'password-expiration-notification': dict(
   em='Notifications', s=('interrupt everyday work', 'easier to manage', 'password expiration challenges'),
   pi=('clock', 'mail', 'alert'), si=('mail', 'check', 'dashboards', 'key'), li=('server', 'users', 'user'),
   shots=('screens/pwd-policy', 'lepide-detect-2', 'lepide-auditor-2c', 'screens/lockout'),
   hero='password-expiration-notification', res='blog-active-directory-password-policy-guide'),
 'privileged-access-management': dict(
   em='Management', s=('sensitive systems and data at risk', 'privileged access management', 'privileged access management challenges'),
   pi=('key', 'folder', 'users'), si=('search', 'trust', 'history', 'detect'), li=('users', 'shield', 'clipboard'),
   shots=('active-directory-auditing-2', 'ransomware-protection-solution-story-2', 'detect-and-prevent-insider-threats-story-3', 'lepide-detect-3'),
   hero='privileged-access-management', res='live-session-how-to-enable-lepide-for-privileged-access-management'),
 'shadow-ai-detection': dict(
   em='Detection Software', s=('faster than security oversight', 'the data at risk', 'safer AI adoption'),
   pi=('search', 'clipboard', 'alert'), si=('ai', 'shield', 'identify', 'search'), li=('shield', 'ai', 'clipboard'),
   shots=('microsoft-365-copilot-security-1', 'microsoft-365-copilot-security-story-3', 'lepide-identify-1', 'lepide-auditor-1a'),
   hero='lepide-detect', res='live-session-introducing-lepide-ai-shield'),
}

# what the placeholder says when a panel has no accurate screenshot yet
GAP = {
 'password-expiration-notification': {0: 'Lepide password expiration notification settings',
                                      1: 'a password expiration reminder email',
                                      3: 'the Lepide AD Self Service password reset page'},
}

e = lambda s: html.escape(s, quote=False)
ea = lambda s: html.escape(s, quote=True)


def icon(name):
    return f'<svg class="ic" aria-hidden="true"><use href="#i-{name}"/></svg>'


def accent(text, phrase, tag):
    """Wrap the last occurrence of phrase in text with <tag>."""
    i = text.rfind(phrase)
    if not phrase or i < 0:
        raise SystemExit(f'accent "{phrase}" not found in "{text}"')
    return e(text[:i]) + f'<{tag}>' + e(phrase) + f'</{tag}>' + e(text[i + len(phrase):])


SHOT_ALT = {}


def shot_alt(stem):
    """Reuse the alt text a page already gives this screenshot."""
    if not SHOT_ALT:
        for f in root.glob('*.html'):
            for m in re.finditer(r'src="assets/shots/([\w-]+)\.webp[^"]*"[^>]*?alt="([^"]+)"[^>]*?width="(\d+)" height="(\d+)"', f.read_text(encoding='utf8')):
                SHOT_ALT.setdefault(m.group(1), (m.group(2), m.group(3), m.group(4)))
    if stem in SHOT_ALT:
        return SHOT_ALT[stem]
    from PIL import Image
    w, h = Image.open(root / 'assets' / 'shots' / f'{stem}.webp').size
    return f'Screenshot of the Lepide Data Security Platform', '880', str(round(880 * h / w))


# console views kept in assets/screens/ (used by the blog), with the alt text those pages give them
SCREENS = {'screens/pwd-policy': 'Screenshot of Lepide Auditor: the Password Policy Changes (Group Policy) report',
           'screens/lockout': 'Screenshot of Lepide Trust: the Account Lockout Report (Active Directory)'}


def shot(stem, what):
    if stem:
        if stem in SCREENS:
            src, (alt, w, h) = f'assets/{stem}.webp', (SCREENS[stem], '880', '660')
        else:
            src, (alt, w, h) = f'assets/shots/{stem}.webp', shot_alt(stem)
        return (f'<div class="st-scene au-stage"><div class="cx"><figure class="au-shot st-shot"><img src="{src}?v={V}" '
                f'decoding="async" alt="{alt}" width="{w}" height="{h}" style="--sw:1;--sl:0;--st:0;--sb:0"></figure></div></div>')
    return (f'<div class="st-scene au-stage"><div class="cx"><figure class="au-shot st-shot st-ph" role="img" aria-label="Screenshot to come: {ea(what)}">'
            f'<span class="st-ph-in"><svg class="ic" aria-hidden="true"><use href="#i-dashboards"/></svg><b>Screenshot to come</b><small>{e(what)}</small></span></figure></div></div>')


def hero(name, alt):
    from PIL import Image
    w, h = Image.open(root / 'assets' / 'heroes' / f'{name}-hero.webp').size
    if h / w < .66:   # wide art (790x469)
        return (f'<figure class="ha-svg sp-art" style="--bw:733.5;--bh:412.6;--l:28;--t:28;--W:790;--H:469"><img src="assets/heroes/{name}-hero.webp?v={V}" '
                f'alt="{ea(alt)}" width="790" height="469" decoding="async" fetchpriority="high"></figure>')
    return (f'<figure class="ha-svg" style="--bw:733.5;--bh:538.6;--l:28;--t:28;--W:790;--H:595"><img src="assets/heroes/{name}-hero.webp?v={V}" '
            f'alt="{ea(alt)}" width="790" height="595" decoding="async" fetchpriority="high"></figure>')


def hero_alt(slug, name):
    """Keep the alt the page's current hero has, else describe the console view."""
    f = root / f'{slug}.html'
    if f.exists():
        m = re.search(rf'src="assets/heroes/{name}-hero\.webp[^"]*" alt="([^"]*)"', f.read_text(encoding='utf8'))
        if m:
            return html.unescape(m.group(1))
    for f in root.glob('*.html'):
        m = re.search(rf'src="assets/heroes/{name}-hero\.webp[^"]*" alt="([^"]*)"', f.read_text(encoding='utf8'))
        if m:
            return html.unescape(m.group(1))
    return 'Illustration of the Lepide Data Security Platform console.'


RES_ICON = {
 'video': '<rect x="6" y="10" width="36" height="24" rx="3" fill="#EEF5FC" stroke="#1C4599"/><path d="M21 17v10l8-5z" fill="#2E98D4" stroke="#2E98D4"/><path d="M16 40h16M24 34v6" stroke="#1C4599"/>',
 'blog': '<path d="M12 6h17l7 7v29H12z" fill="#EEF5FC" stroke="#1C4599"/><path d="M29 6v7h7" stroke="#1C4599"/><path d="M17 21h14M17 27h14M17 33h9" stroke="#2E98D4"/>',
 'report': '<path d="M10 8h28v32H10z" fill="#EEF5FC" stroke="#1C4599"/><path d="M16 34V26M22 34V20M28 34V23M34 34V16" stroke="#2E98D4" stroke-width="3"/><path d="M15 14h12" stroke="#1C4599"/>',
}
RES_KIND = {'live-session': ('video', 'Watch our recorded session.', 'Watch recording'),
            'blog': ('blog', 'Read our guide.', 'Read the guide'),
            'research': ('report', 'Lepide research.', 'Access report')}


def resource(slug):
    s = (root / f'{slug}.html').read_text(encoding='utf8')
    title = html.unescape(re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1))).strip()
    desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1)).strip()
    kind, label, btn = next(v for k, v in RES_KIND.items() if slug.startswith(k))
    if kind == 'report':  # the research page's h1 is the report series; keep the report's own question as the title
        title, desc = 'Who Really Has Administrative Access?', ('Explore benchmark findings on inherited administrative privileges, excessive access, privileged '
                      'service accounts, and identity governance challenges affecting enterprise Active Directory environments.')
    return f'''  <section class="section" id="research" aria-labelledby="reTitle">
    <div class="wrap">
      <article class="rs su-rs-light au-rv" style="margin-top:0">
        <a class="pl-cover pl-ico" href="{slug}.html" aria-label="{ea(btn)}: {ea(title)}"><span class="rs-ico" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{RES_ICON[kind]}</svg></span></a>
        <div><small>{e(label)}</small><h3 id="reTitle">{e(title)}</h3><p>{e(desc)}</p></div>
        <a class="btn btn-primary" href="{slug}.html">{e(btn)}</a>
      </article>
    </div>
  </section>'''


def faq_html(faq):
    out = []
    for n, (q, a) in enumerate(faq):
        on = n == 0
        out.append(f'<div class="fq-i{" open" if on else ""}"><h3 style="margin:0"><button class="fq-q" type="button" aria-expanded="{"true" if on else "false"}" '
                   f'aria-controls="cfA{n}" id="cfQ{n}">{e(q)}<span class="fq-pm" aria-hidden="true"></span></button></h3>'
                   f'<div class="fq-a" id="cfA{n}" role="region" aria-labelledby="cfQ{n}"><div><p>{e(a)}</p></div></div></div>')
    return ''.join(out)


def build(slug, tpl):
    c, d = PAGES[slug], parse(root / 'tools' / 'solutions' / f'{slug}.docx')
    pre, rest = tpl.split('<main id="main">', 1)
    _, post = rest.split('</main>', 1)
    hero_block = re.search(r'  <!-- HERO -->.*?<figure class="ha-svg.*?</figure>\n(.*?)</section>', rest, re.S)
    logos = hero_block.group(1)
    n = len(d['st'])
    assert len(c['shots']) == n == len(c['si']), (slug, n, len(c['shots']), len(c['si']))
    assert len(d['pb']) == 3 and len(d['lu']) == 3

    ctas = ''.join(f'\n          <a class="btn {"btn-primary" if i == 0 else "btn-outline"}" href="{CTA[t]}">{e(t)}</a>' for i, t in enumerate(d['ctas']))
    pb = ''.join(f'''
        <article class="pb-c au-rv" style="--i:{i}">
          <div class="pb-top"><span class="pb-ic">{icon(c['pi'][i])}</span><span class="pb-n" aria-hidden="true">0{i + 1}</span></div>
          <h3>{e(t)}</h3><p>{e(b)}</p>
        </article>''' for i, (t, b) in enumerate(d['pb']))
    steps = ''.join(f'''
          <article class="st-i{" on" if i == 0 else ""}" data-i="{i}">
            <div class="st-h"><span class="st-ic">{icon(c['si'][i])}</span><span class="st-n">0{i + 1}<small>/0{n}</small></span></div>
            <h3>{e(t)}</h3>{''.join(f'<p>{e(p)}</p>' for p in ps)}
            {shot(c['shots'][i], GAP.get(slug, {}).get(i, 'Lepide AI Shield: ' + t[:-1].lower()))}
          </article>''' for i, (t, ps) in enumerate(d['st']))
    lu = ''.join(f'<article class="lu-c au-rv" style="--i:{i}"><i>{icon(c["li"][i])}</i><h3>{e(t)}</h3><p>{e(b)}</p></article>' for i, (t, b) in enumerate(d['lu']))
    review = re.search(r'  <!-- 3b · REVIEW -->.*?</section>', rest, re.S).group(0)
    final = re.search(r'  <!-- FINAL CTA -->.*?</section>', rest, re.S).group(0)
    h1 = accent(d['h1'], c['em'], 'em')

    main = f'''<main id="main">
  <!-- HERO -->
  <section class="au-hero dark-band sl-hero" id="top">
    <div class="letter-glitch" id="heroGlitch" aria-hidden="true"><canvas class="letter-glitch-canvas"></canvas></div>
    <div class="wrap">
      <div class="au-copy">
        <p class="au-tag cv-crumb"><a href="use-cases.html">Solutions</a><span aria-hidden="true">/</span><b>{e(d['crumb'])}</b></p>
        <h1>{h1}</h1>
        <p class="au-sub-lede">{e(d['lede'])}</p>
        <div class="ctas">{ctas}
        </div>
      </div>
      {hero(c['hero'], hero_alt(slug, c['hero']))}
{logos}</section>

  <!-- 1 · PROBLEM -->
  <section class="section" id="overview" aria-labelledby="pbTitle">
    <div class="wrap">
      <div class="head center au-rv"><h2 id="pbTitle">{accent(d['pb_h2'], c['s'][0], 'strong')}</h2><p>{e(d['pb_p'])}</p></div>
      <div class="pb">{pb}
      </div>
    </div>
  </section>

  <!-- 2 · HOW LEPIDE HELPS -->
  <section class="section st-sec" id="how-1" aria-labelledby="stTitle0">
    <div class="wrap">
      <div class="head center au-rv"><h2 id="stTitle0">{accent(d['st_h2'], c['s'][1], 'strong')}</h2><p>{e(d['st_p'])}</p></div>
      <div class="st">
        <div class="st-items">{steps}
        </div>
        <div class="st-stage au-stage" aria-hidden="true"><div class="st-count"><b>01</b> / 0{n}</div><div class="cx st-view"></div></div>
      </div>
    </div>
  </section>

  <!-- 3 · WHO IT HELPS -->
  <section class="section dark-band" id="who" aria-labelledby="luTitle">
    <div class="wrap">
      <div class="head center au-rv"><h2 id="luTitle">{accent(d['lu_h2'], c['s'][2], 'strong')}</h2></div>
      <div class="lu">{lu}</div>
    </div>
  </section>

{review}

  <!-- 5 · RESOURCE -->
{resource(c['res'])}

  <!-- 7 · FAQ -->
  <section class="section" id="faq" aria-labelledby="fqTitle" style="padding-top:0">
    <div class="wrap pl-faq">
      <div class="head au-rv"><h2 id="fqTitle">Frequently asked <strong>questions</strong>.</h2><p class="pl-faq-cta">Still have a question? <a class="pl-link" href="contact-us.html">Contact us <span aria-hidden="true">→</span></a></p></div>
      <div class="fq au-rv" style="--i:1" id="cvFaq">{faq_html(d['faq'])}</div>
    </div>
  </section>

{final}

<script type="application/json" id="slData">{json.dumps({"faq": [list(x) for x in d["faq"]]}, ensure_ascii=False)}</script>
</main>'''

    head = pre
    head = re.sub(r'<title>.*?</title>', f'<title>{e(d["title"])}</title>', head, count=1)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{ea(d["meta"])}">', head, count=1)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d['faq']]}
    head = re.sub(r'<script type="application/ld\+json" data-faq>.*?</script>', lambda m: f'<script type="application/ld+json" data-faq>{json.dumps(ld, ensure_ascii=False)}</script>', head, count=1, flags=re.S)
    head = head.replace(' aria-current="page"', '')
    head = re.sub(rf'(<a class="nvx-a nv-a" style="--n:\d+" href="{re.escape(slug)}\.html")', r'\1 aria-current="page"', head, count=1)
    page = head + main + post
    (root / f'{slug}.html').write_text(page, encoding='utf8', newline='')
    gaps = [i + 1 for i, s in enumerate(c['shots']) if not s]
    print(f'{slug}.html: {n} panels, {len(d["faq"])} FAQs{", placeholders in panel " + ",".join(map(str, gaps)) if gaps else ""}')


tpl = TEMPLATE.read_text(encoding='utf8')
for slug in (only or PAGES):
    build(slug, tpl)
