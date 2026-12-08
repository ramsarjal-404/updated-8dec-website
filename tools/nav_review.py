"""The header menu from the menu review (Menu.docx, 03.12.26): five mock-ups, one per menu.
  bar    Platform  Solutions  Partners  Resources  Why Lepide  Pricing                       [Book a demo]
  Platform    three products. Lepide Data Security Platform is the big card, with its six components on a tinted
              panel inside it (quieter than the products, so people click the products first); Lepide AI Shield and
              Lepide AD Self Service sit to its right. A blue band: Overview, Coverage, Book a demo, Request a quote.
  Solutions   four columns (Identity security, Data security, AI security, Auditing and reporting) and a blue band
              with industries and regulations as pills.
  Partners    unchanged.
  Resources   three columns: Product resources, Free tools, Content.
  Why Lepide  a list and a customer stories card.
Copy is the review's own (sentence case). Every link is an existing page; where the review names a page the site
doesn't have yet, the link goes to the nearest existing page (see TODO below). Keeps the top row, the drawer and
the header engine from tools/nav_minimal.py. build_detail.py copies the header from about-us.html, so pages it
builds later get this menu too. Safe to run again.
usage: python -I tools/nav_review.py <site root> [page.html ...]"""
import re, sys, html, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import nav_minimal as NM

e = lambda s: html.escape(s, quote=True)
# TODO when the pages exist: Overview (new page), Coverage (new page), Lepide AI Shield, AD risk assessment, NIST.
OVERVIEW, COVERAGE, AI_SHIELD = 'lepide-platform.html', 'platforms.html', 'live-session-introducing-lepide-ai-shield.html'

IC = {   # 24px line icons, one per product so the three read as different things
  'dsp': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h3.2l3.3 6.2H7.3zM9.2 5h3.2l3.3 6.2h-3.2zM14.4 5h3.2l3.3 6.2h-3.2zM4 12.8h3.2l3.3 6.2H7.3zM9.2 12.8h3.2l3.3 6.2h-3.2zM14.4 12.8h3.2l3.3 6.2h-3.2z" fill="currentColor" stroke="none"/></svg>',
  'shield': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l7 2.8v5.4c0 4.4-2.9 8.2-7 9.8-4.1-1.6-7-5.4-7-9.8V5.8z"/><path d="M12 8.2l.9 2.3 2.3.9-2.3.9-.9 2.3-.9-2.3-2.3-.9 2.3-.9z" fill="currentColor"/></svg>',
  'self': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8" r="3.5"/><path d="M3 20c.8-3.6 3.2-5.5 6-5.5 1.3 0 2.5.4 3.5 1.1"/><circle cx="17" cy="15.5" r="2.6"/><path d="M17 18.1V21M17 21h1.8M17 19.6h1.4"/></svg>',
}
ARC = '<span class="nvx-arc" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M7 17L17 7M9 7h8v8"/></svg></span>'

PLATFORM = {
  'dsp': ('Lepide Data Security Platform', 'lepide-platform.html',
          'See how Lepide revolutionizes identity and data security to help you detect threats, achieve compliance, and deploy AI safely.'),
  'components': [('Lepide Auditor', 'Auditing and reporting', 'lepide-auditor.html'), ('Lepide Identify', 'Data classification', 'lepide-identify.html'),
                 ('Lepide Trust', 'Permissions analysis', 'lepide-trust.html'), ('Lepide Detect', 'Threat detection and response', 'lepide-detect.html'),
                 ('Lepide Protect', 'Access remediation', 'lepide-protect.html'), ('Lepide AI', 'AI security analytics', 'lepide-ai.html')],
  'others': [('shield', 'Lepide AI Shield', AI_SHIELD, 'Govern AI usage by controlling how your employees share sensitive content through ChatGPT, Claude, Copilot, and more.'),
             ('self', 'Lepide AD Self Service', 'active-directory-self-service.html', 'Delegate self-service password resets and account unlock tasks to your end users.')],
  'band': [('Overview', OVERVIEW), ('Coverage', COVERAGE)],
}
SOLUTIONS = [
  ('Identity security', [('Active Directory security', 'active-directory-security-tool.html'), ('Active Directory self service', 'active-directory-self-service.html'),
                         ('Inactive user management', 'active-directory-cleanup.html'), ('AD password expiry notifications', 'password-expiration-notification.html'),
                         ('Privileged access management', 'privileged-access-management.html')], None),
  ('Data security', [('Data security posture management', 'dspm.html'), ('Data classification', 'data-classification.html'),
                     ('Data access governance', 'data-access-governance.html'), ('File access monitoring', 'file-access-auditing-and-monitoring.html'),
                     ('Compliance and audit readiness', 'compliance.html'), ('Insider threat detection', 'detect-and-prevent-insider-threats.html'),
                     ('Microsoft 365 security and auditing', 'microsoft-365-security.html')], None),
  ('AI security', [('Shadow AI detection', 'shadow-ai-detection.html'), ('AI data loss prevention', 'ai-data-loss-prevention.html'),
                   ('Microsoft Copilot security', 'microsoft-365-copilot-security.html'), ('AI readiness', 'ai-security-readiness.html')], None),
  ('Auditing and reporting', [('For Active Directory', 'active-directory-auditing.html'), ('For Windows File Server', 'file-server-auditing.html'),
                              ('For Microsoft 365', 'microsoft-365-auditing.html'), ('For Microsoft Entra ID', 'entra-id-auditing.html'),
                              ('For SharePoint', 'sharepoint-auditing.html'), ('For SQL Server', 'sql-server-auditing.html')], ('See all platforms', 'platforms.html')),
]
SOL_BANDS = [
  ('By industry', [('Education', 'industry-education.html'), ('Finance', 'industry-finance.html'), ('Legal', 'industry-law-firms.html'),
                   ('Government', 'industry-government.html'), ('Healthcare', 'industry-healthcare.html')]),
  ('By compliance', [('HIPAA', 'hipaa-compliance.html'), ('GDPR', 'gdpr-compliance.html'), ('SOX', 'sox-compliance.html'), ('PCI DSS', 'pci-compliance.html'),
                     ('CCPA', 'ccpa-compliance.html'), ('CJIS', 'cjis-compliance.html'), ('FISMA', 'fisma-compliance.html'), ('NIST', 'compliance.html')]),
]
PARTNERS = [('Partner program', 'partners.html'), ('Locate a partner', 'find-a-partner.html'), ('Become a partner', 'become-a-partner.html'),
            ('Register a deal', 'register-a-deal.html'), ('Partner portal', 'partner-portal.html')]
RESOURCES = [
  ('Product resources', [('Knowledgebase', 'knowledgebase.html'), ('Datasheets', 'datasheets.html'), ('Policy templates', 'policy-templates.html')], None),
  ('Free tools', [('AI security readiness assessment', 'ai-readiness-assessment.html'), ('AD risk assessment', 'data-risk-assessment.html'),
                  ('AD account lockout examiner', 'freeware-account-lockout-examiner.html'), ('AD inactive user reporter', 'freeware-inactive-users-reporter.html'),
                  ('AD admin user reporter', 'freeware-ad-users-with-admin-privileges.html'), ('AD user status reporter', 'freeware-ad-user-account-status.html'),
                  ('Change reporter', 'freeware-lepide-change-reporter.html'), ('File server open shares reporter', 'freeware-find-open-shares.html')], ('All free tools', 'freeware.html')),
  ('Content', [('Live sessions', 'live-sessions.html'), ('Blog', 'blog.html'), ('Whitepapers', 'whitepapers.html'), ('eBooks', 'ebooks.html'),
               ('CISO Talks podcast', 'ciso-talks.html'), ('Cyber learning', 'cyber-learning.html')], None),
]
WHY = [('About us', 'about-us.html'), ('The identity-data disconnect', 'blog-the-identity-data-disconnect-and-why-data-centric-security-fails.html'),
       ('Compare Lepide', 'compare.html'), ('News', 'news.html'), ('Careers', 'careers.html')]
FACES = ['kevin-gallagher', 'drayke-jackson', 'agnel-dsilva', 'johnnie-ferguson', 'ricardo-lopez']   # real customer headshots used on the site

NM.MENU[0] = ('Platform',) + NM.MENU[0][1:]   # the first item: Platform, not Products
ARR = ' <span aria-hidden="true">→</span>'

def panel(here):
    cur = lambda h: ' aria-current="page"' if h == here else ''
    n = [0]
    def nx():
        n[0] += 1; return n[0] - 1
    def link(label, href, cls='nvx-a'):
        return f'<a class="{cls} nv-a" style="--n:{nx()}" href="{href}"{cur(href)}>{e(label)}</a>'
    def cols(groups):
        out = []
        for title, links, more in groups:
            a = ''.join(link(l, h) for l, h in links)
            if more: a += f'<a class="nvx-more" href="{more[1]}"{cur(more[1])}>{e(more[0])}{ARR}</a>'
            out.append(f'<div class="nvx-col">{f"<h4>{e(title)}</h4>" if title else ""}{a}</div>')
        return '<div class="nvx-cols">' + ''.join(out) + '</div>'
    def pills(items):
        return ''.join(f'<a class="nvx-pill" href="{h}"{cur(h)}>{e(l)}</a>' for l, h in items)

    pg = []
    # ---- Platform
    n[0] = 0
    name, href, desc = PLATFORM['dsp']
    comps = ''.join(f'<a class="nvx-comp nv-a" style="--n:{nx()}" href="{h}"{cur(h)}><b>{e(c)}</b><small>{e(s)}</small></a>' for c, s, h in PLATFORM['components'])
    others = ''.join(f'<a class="nvx-prod nv-a" style="--n:{nx()}" href="{h}"{cur(h)}><span class="nvx-ic">{IC[k]}</span>'
                     f'<span class="nvx-pt"><b>{e(t)}</b><span class="nvx-d">{e(d)}</span></span>{ARC}</a>' for k, t, h, d in PLATFORM['others'])
    band = (f'<div class="nvx-band"><span class="nvx-bl">Platform</span><span class="nvx-bp">{pills(PLATFORM["band"])}</span>'
            f'<span class="nvx-bact"><a class="nvx-btn" href="lepide-demo.html"{cur("lepide-demo.html")}>Book a demo</a>'
            f'<a class="nvx-btn nvx-btn-o" href="lepide-pricing.html"{cur("lepide-pricing.html")}>Request a quote</a></span></div>')
    pg.append(
        f'<div class="nvx nvx-plat" aria-label="Platform"><div class="nvx-in"><h4>Products</h4><div class="nvx-prods">'
        f'<div class="nvx-main"><a class="nvx-prod nvx-hero nv-a" style="--n:{nx()}" href="{href}"{cur(href)}><span class="nvx-ic">{IC["dsp"]}</span>'
        f'<span class="nvx-pt"><b>{e(name)}</b><span class="nvx-d">{e(desc)}</span></span>{ARC}</a>'
        f'<div class="nvx-comps"><small class="nvx-cl">Included in the platform</small><div class="nvx-cg">{comps}</div></div></div>'
        f'<div class="nvx-side">{others}</div></div></div>{band}</div>')
    # ---- Solutions
    n[0] = 0
    sb = ''.join(f'<div class="nvx-brow"><span class="nvx-bl">{e(t)}</span><span class="nvx-bp">{pills(items)}</span></div>' for t, items in SOL_BANDS)
    pg.append(f'<div class="nvx nvx-sol" aria-label="Solutions"><div class="nvx-in">{cols(SOLUTIONS)}</div><div class="nvx-band nvx-band2">{sb}</div></div>')
    # ---- Partners
    n[0] = 0
    pg.append(f'<div class="nvx nvx-par" aria-label="Partners"><div class="nvx-in">{cols([(None, PARTNERS, None)])}</div></div>')
    # ---- Resources
    n[0] = 0
    pg.append(f'<div class="nvx nvx-res" aria-label="Resources"><div class="nvx-in">{cols(RESOURCES)}</div></div>')
    # ---- Why Lepide
    n[0] = 0
    faces = ''.join(f'<img src="assets/testimonials/{f}.webp" alt="" width="40" height="40" loading="lazy" decoding="async">' for f in FACES)
    card = (f'<a class="nvx-story nv-a" style="--n:6" href="case-studies.html"{cur("case-studies.html")}><span class="nvx-faces">{faces}</span>'
            f'<b>Customer stories</b><span class="nvx-d">See why some of the biggest companies are choosing Lepide to secure their identities and data.</span>'
            f'<span class="nvx-more">Read customer stories{ARR}</span></a>')
    pg.append(f'<div class="nvx nvx-why" aria-label="Why Lepide"><div class="nvx-in nvx-split">{cols([("Why Lepide", WHY, None)])}{card}</div></div>')
    return '<div class="nv-panel">' + ''.join(f'<div class="nv-pg" id="nvp-{i}">{p}</div>' for i, p in enumerate(pg)) + '</div>'

CSS = '''
/* ---------- review menu (tools/nav_review.py): Platform with three products, Solutions and Resources in columns, blue bands ---------- */
.nvx{--nvx-band:linear-gradient(100deg,#163a86,#1C4599 55%,#2350B0)}
.nvx-in{padding:24px 28px 22px}
.nvx h4{margin:0 0 10px; font-size:14px; font-weight:700; letter-spacing:0; text-transform:none; color:var(--nv-blue)}
.nvx-cols{display:flex; gap:0}
.nvx-col{min-width:180px; padding:0 26px; border-left:1px dashed var(--nv-line2)}
.nvx-col:first-child{padding-left:0; border-left:0}
.nvx-col:last-child{padding-right:0}
.nvx-a{display:block; margin:0 -10px; padding:6px 10px; border-radius:9px; color:var(--nv-ink); text-decoration:none; font-size:13.5px; line-height:1.35; transition:background 160ms,color 160ms}
.nvx-a:hover,.nvx-a:focus-visible{background:var(--nv-tint); color:var(--nv-blue)}
.nvx-a[aria-current="page"]{color:var(--nv-blue); font-weight:600}
.nvx-more{display:inline-block; margin-top:8px; font-size:13px; font-weight:700; color:var(--nv-blue); text-decoration:none}
.nvx-more span{display:inline-block; transition:transform 200ms var(--nv-out)}
.nvx-more:hover span,a:hover > .nvx-more span{transform:translateX(3px)}
/* the blue band at the foot */
.nvx-band{display:flex; align-items:center; gap:14px 18px; flex-wrap:wrap; padding:16px 28px; background:var(--nvx-band); color:#fff}
.nvx-bl{flex:none; min-width:104px; font-size:13.5px; font-weight:700}
.nvx-bp{display:flex; flex-wrap:wrap; gap:8px}
.nvx-pill{display:inline-flex; align-items:center; height:30px; padding:0 15px; border-radius:50px; border:1px solid rgba(255,255,255,.45); color:#fff; font-size:12.5px; font-weight:600; text-decoration:none; transition:background 160ms,border-color 160ms}
.nvx-pill:hover,.nvx-pill:focus-visible,.nvx-pill[aria-current="page"]{background:rgba(255,255,255,.16); border-color:#fff}
.nvx-bact{display:flex; gap:8px; margin-left:auto}
.nvx-btn{display:inline-flex; align-items:center; height:34px; padding:0 17px; border-radius:50px; background:#fff; color:var(--nv-blue); font-size:13px; font-weight:700; text-decoration:none; transition:transform 200ms var(--nv-out),background 160ms}
.nvx-btn:hover{transform:translateY(-1px)}
.nvx-btn-o{background:transparent; color:#fff; border:1px solid rgba(255,255,255,.6)}
.nvx-btn-o:hover{background:rgba(255,255,255,.14)}
.nvx-band2{display:block; padding:6px 28px}
.nvx-brow{display:flex; align-items:center; gap:14px; padding:10px 0}
.nvx-brow + .nvx-brow{border-top:1px dashed rgba(255,255,255,.28)}
/* Platform: products first, components quieter inside the platform card */
.nvx-plat{width:820px}
.nvx-prods{display:grid; grid-template-columns:1.25fr 1fr; gap:0}
.nvx-main{padding-right:24px; border-right:1px dashed var(--nv-line2)}
.nvx-side{display:grid; align-content:start; padding-left:24px}
.nvx-side .nvx-prod + .nvx-prod{border-top:1px dashed var(--nv-line2)}
.nvx-prod{position:relative; display:grid; grid-template-columns:40px 1fr; gap:4px 14px; padding:14px 40px 14px 12px; margin:0 -12px; border-radius:14px; color:var(--nv-ink); text-decoration:none; transition:background 160ms}
.nvx-side .nvx-prod{margin:0 -12px 0 -12px}
.nvx-prod:hover,.nvx-prod:focus-visible{background:var(--nv-tint)}
.nvx-ic{display:grid; place-items:center; width:40px; height:40px; border-radius:11px; background:#E8F0FB; color:var(--nv-blue)}
.nvx-ic svg{width:22px; height:22px; fill:none; stroke:currentColor; stroke-width:1.6; stroke-linecap:round; stroke-linejoin:round}
.nvx-hero .nvx-ic{background:var(--nv-blue); color:#fff}
.nvx-pt b{display:block; font-size:15px; font-weight:700; line-height:1.3}
.nvx-hero .nvx-pt b{font-size:16.5px}
.nvx-d{display:block; margin-top:4px; font-size:13px; line-height:1.5; color:var(--nv-muted)}
.nvx-prod .nvx-arc{position:absolute; top:16px; right:10px}
.nvx-arc{display:grid; place-items:center; width:24px; height:24px; border-radius:50%; border:1px solid var(--nv-line2); color:var(--nv-blue); transition:background 200ms,color 200ms,border-color 200ms}
.nvx-arc svg{width:12px; height:12px; fill:none; stroke:currentColor; stroke-width:2; stroke-linecap:round; stroke-linejoin:round}
.nvx-prod:hover .nvx-arc,.nvx-prod:focus-visible .nvx-arc{background:var(--nv-blue); border-color:var(--nv-blue); color:#fff}
.nvx-comps{margin-top:8px; padding:12px 14px 10px; border-radius:14px; background:var(--nv-soft); box-shadow:inset 0 0 0 1px var(--nv-line)}
.nvx-cl{display:block; margin-bottom:6px; font-size:11.5px; font-weight:600; color:var(--nv-muted)}
.nvx-cg{display:grid; grid-template-columns:1fr 1fr; gap:0 12px}
.nvx-comp{display:block; margin:0 -8px; padding:6px 8px; border-radius:9px; color:var(--nv-ink); text-decoration:none; transition:background 160ms,color 160ms}
.nvx-comp b{display:block; font-size:13px; font-weight:600}
.nvx-comp small{display:block; font-size:12px; color:var(--nv-muted)}
.nvx-comp:hover,.nvx-comp:focus-visible{background:#fff; color:var(--nv-blue); box-shadow:0 0 0 1px var(--nv-line)}
.nvx-comp[aria-current="page"],.nvx-prod[aria-current="page"] b{color:var(--nv-blue)}
/* Why Lepide: a list and the customer stories card */
.nvx-split{display:flex; gap:28px; align-items:stretch}
.nvx-split .nvx-cols{padding-right:28px; border-right:1px dashed var(--nv-line2)}
.nvx-story{display:flex; flex-direction:column; width:260px; padding:16px 18px; border-radius:16px; background:var(--nv-tint); color:var(--nv-ink); text-decoration:none; transition:box-shadow 200ms}
.nvx-story:hover,.nvx-story:focus-visible{box-shadow:0 0 0 1px var(--nv-line2),0 12px 26px -14px rgba(16,36,71,.35)}
.nvx-faces{display:flex; margin-bottom:12px}
.nvx-faces img{width:40px; height:40px; border-radius:50%; object-fit:cover; border:2px solid #fff}
.nvx-faces img + img{margin-left:-10px}
.nvx-story b{font-size:15px; font-weight:700; color:var(--nv-blue)}
.nvx-story .nvx-more{margin-top:auto; padding-top:10px}
@media (max-width: 1120px){
  .nvx,.nvx-plat{width:auto}
  .nvx-in{padding:4px 0 8px}
  .nvx-cols,.nvx-prods,.nvx-split{display:flex; flex-direction:column; gap:16px}
  .nvx-col{padding:0; border:0}
  .nvx-main{padding:0; border:0}
  .nvx-side{padding:0}
  .nvx-prod,.nvx-side .nvx-prod{margin:0}
  .nvx-split .nvx-cols{padding:0; border:0}
  .nvx-story{width:auto}
  .nvx-band{border-radius:14px; padding:14px 16px}
  .nvx-band2{padding:4px 16px}
  .nvx-brow{flex-direction:column; align-items:flex-start; gap:8px}
  .nvx-bact{margin-left:0}
}
'''

if __name__ == '__main__':
    root = pathlib.Path(sys.argv[1]); n = 0
    css = root / 'assets/nav.css'; c = css.read_text(encoding='utf-8')
    mark = '\n/* ---------- review menu'
    if mark in c: c = c[:c.index(mark)]
    css.write_text(c.rstrip('\n') + '\n' + CSS, encoding='utf-8')
    only = set(sys.argv[2:])   # optional: just these pages (for a preview)
    for p in sorted(root.glob('*.html')):
        if only and p.name not in only: continue
        s = p.read_text(encoding='utf-8')
        m = re.search(r'<header class="nv" id="nv".*?</header>', s, re.S)
        if not m: continue
        h = m.group(0)
        h2 = re.sub(r'<ul class="nv-items">.*?</ul>(?=\s*</div>)', lambda _: NM.items(p.name), h, count=1, flags=re.S)
        h2 = re.sub(r'<div class="nv-panel">.*</div>(?=\s*</header>)', lambda _: panel(p.name), h2, count=1, flags=re.S)
        assert 'nvp-4' in h2 and 'nvp-5' not in h2 and '>Platform ' in h2, p.name
        if h2 != h: p.write_text(s[:m.start()] + h2 + s[m.end():], encoding='utf-8'); n += 1
    print(n, 'pages updated')
