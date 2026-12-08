"""Industry and compliance pages: replace the made-up animated report beside the four or five steps
("How Lepide helps ...") with real console screenshots, one per step (manager feedback 04.12.26: the
screenshots on these pages aren't relevant to their sections; show the functionality each step describes).

The screenshots are the console library in assets/shots/ (see tools/console_shots.py). Each step is matched by
what it describes; the regulation tag the old board showed (e.g. §164.312(a)(1)) is kept on the card.
On wide screens the card stays beside the steps and follows the step in view; below 1000px each step shows its
own screenshot instead.

    python -I tools/compliance_shots.py .      # re-runnable: pages already converted are rebuilt from the same map
"""
import html, json, re, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.stdout.reconfigure(encoding='utf8')
V = '20261203w'

# what a step describes -> the report that shows it
THEME = {
  'excess':   'lepide-trust-2',                              # Lepide Trust: Excessive Permissions
  'priv':     'active-directory-auditing-1',                 # Lepide Auditor: Security Group Changes (AD)
  'admins':   'active-directory-auditing-2',                 # Lepide Auditor: Users with Admin Privileges (AD)
  'invest':   'lepide-auditor-1a',                           # Lepide Auditor: All File Server Interactions
  'detect':   'lepide-detect-1',                             # Lepide Detect: Anomaly Analysis
  'trail':    'detect-and-prevent-insider-threats-story-3',  # Lepide Auditor: All Environment Changes
  'exposure': 'file-server-auditing-4',                      # Lepide Identify: Sensitive Data by Type
  'ccpa':     'detect-and-prevent-insider-threats-story-5',  # Dashboards: CCPA Dashboard
  'ransom':   'ransomware-protection-solution-story-6',      # Dashboards: Anomaly Spotting
  'dormant':  'lepide-protect-2',                            # Lepide Protect: Inactive Users (AD)
  'client':   'lepide-trust-1',                              # Lepide Trust: Permissions by Object
  'sharing':  'microsoft-365-auditing-1',                    # Lepide Auditor: External Data Sharing (Microsoft 365)
}
COMPLIANCE = ['excess', 'priv', 'invest', 'trail', 'exposure']
PAGES = {
  'ccpa-compliance': ['excess', 'priv', 'invest', 'ccpa', 'exposure'],
  'cjis-compliance': COMPLIANCE, 'cmmc-compliance': COMPLIANCE, 'fisma-compliance': COMPLIANCE,
  'gdpr-compliance': COMPLIANCE, 'glba-compliance': COMPLIANCE, 'hipaa-compliance': COMPLIANCE,
  'iso-compliance': COMPLIANCE, 'pci-compliance': COMPLIANCE, 'sox-compliance': COMPLIANCE,
  'industry-education':  ['ransom', 'excess', 'trail', 'dormant'],
  'industry-finance':    ['admins', 'detect', 'excess', 'trail'],
  'industry-government': ['ransom', 'excess', 'detect', 'trail'],
  'industry-healthcare': ['ransom', 'excess', 'detect', 'trail'],
  'industry-law-firms':  ['client', 'detect', 'sharing', 'trail'],
}

ALT = {}


def alt(stem):
    if not ALT:
        for f in root.glob('*.html'):
            for m in re.finditer(r'src="assets/shots/([\w-]+)\.webp[^"]*"[^>]*?alt="([^"]+)"[^>]*?width="(\d+)" height="(\d+)"', f.read_text(encoding='utf8')):
                ALT.setdefault(m.group(1), m.groups()[1:])
    return ALT[stem]


def report_name(a):
    """'Screenshot of Lepide Trust: the Excessive Permissions report' -> 'Excessive Permissions'"""
    m = re.search(r': the (.*?)(?: report)?$', a)
    return m.group(1) if m else a


def img(stem, lazy=True):
    a, w, h = alt(stem)
    return (f'<img src="assets/shots/{stem}.webp?v={V}" alt="{a}" width="{w}" height="{h}"'
            f'{" loading=\"lazy\"" if lazy else ""} decoding="async">')


def convert(slug):
    f = root / f'{slug}.html'
    s = f.read_text(encoding='utf8')
    steps = re.findall(r'<div class="cp-step">(.*?)</div>', s)
    themes = PAGES[slug][:len(steps)]   # four-step pages leave out the last theme
    assert len(steps) == len(themes), (slug, len(steps), len(themes))
    # regulation tags from the old board (kept), else from the stored map
    tags = []
    m = re.search(r'<script type="application/json" id="cpViews">(.*?)</script>', s, re.S)
    if m:
        tags = [v.get('tag', '') for v in json.loads(m.group(1))]
    else:
        tags = [html.unescape(t) for t in re.findall(r'<figure class="cp-shot[^"]*" data-tag="([^"]*)"', s)]
    tags += [''] * (len(themes) - len(tags))

    figs = ''.join(
        f'<figure class="cp-shot{" on" if i == 0 else ""}" data-tag="{html.escape(tags[i])}"><figcaption><i></i><span>{html.escape(report_name(alt(THEME[t])[0]))}</span>'
        f'{f"<em>{html.escape(tags[i])}</em>" if tags[i] else ""}</figcaption>{img(THEME[t], lazy=i > 0)}</figure>'
        for i, t in enumerate(themes))
    board = f'<div class="cp-rep cp-shots" id="cpRep" aria-hidden="true">{figs}</div>'
    s = re.sub(r'<div class="cp-rep[^"]*" id="cpRep".*?(?=\s*<div class="cp-steps">)', lambda _: board, s, count=1, flags=re.S)
    s = re.sub(r'\s*<script type="application/json" id="cpViews">.*?</script>', '', s, count=1, flags=re.S)

    # each step also carries its own screenshot for narrow screens
    def step(m, it=iter(themes)):
        body = re.sub(r'<figure class="cp-step-shot">.*?</figure>', '', m.group(1))
        return f'<div class="cp-step">{body}<figure class="cp-step-shot">{img(THEME[next(it)])}</figure></div>'
    s = re.sub(r'<div class="cp-step">(.*?)</div>(?=\s*(?:<div class="cp-step">|</div>))', step, s)
    s = s.replace('compliance.css?v=20261201g', 'compliance.css?v=20261208a').replace('compliance.js?v=20261201g', 'compliance.js?v=20261208a')
    f.write_text(s, encoding='utf8', newline='')
    print(f'{slug}.html: {", ".join(THEME[t] for t in themes)}')


for slug in PAGES:
    convert(slug)
