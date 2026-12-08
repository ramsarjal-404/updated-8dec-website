"""Auditing pages: "What we audit" becomes scroll steps instead of an accordion (manager feedback 04.12.26: use the
same scroll down behaviour as the other pages). Each topic keeps its heading, icon, points and real console
screenshot; on wide screens the screenshot sticks beside the steps and follows the step in view.

    python -I tools/audit_steps.py .      # safe to re-run: pages already converted are left alone
"""
import re, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.stdout.reconfigure(encoding='utf8')
V = '20261208a'
PAGES = ['active-directory-auditing', 'entra-id-auditing', 'exchange-auditing', 'file-server-auditing',
         'microsoft-365-auditing', 'sharepoint-auditing', 'sql-server-auditing']


def div_end(s, i):
    """Index just past the </div> that closes the <div opened at s[i]."""
    depth = 0
    for m in re.compile(r'<div\b|</div>').finditer(s, i):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return m.end()
    raise ValueError('unbalanced div')


for slug in PAGES:
    f = root / f'{slug}.html'
    s = f.read_text(encoding='utf8')
    a = s.find('<div class="wa au-rv" id="waBox">')
    if a < 0:
        print(f'{slug}.html: already converted')
        continue
    b = div_end(s, a)
    box = s[a:b]
    items = re.findall(r'<div class="wa-item[^"]*">(.*?)</figure></div></div>', box, re.S)
    n = len(items)
    arts = []
    for i, it in enumerate(items):
        icon = re.search(r'<button[^>]*>(<svg.*?</svg>)', it, re.S).group(1)
        title = re.search(r'<span>(.*?)</span><i class="wa-pm"', it, re.S).group(1)
        lede = re.search(r'<p class="wa-lede">(.*?)</p>', it, re.S)
        pts = re.search(r'<ul class="wa-pts">(.*?)</ul>', it, re.S).group(1)
        pts = re.sub(r'<li style="--n:\d+">', '<li>', pts)
        img = re.search(r'<img [^>]*>', it).group(0).replace(' loading="lazy"', '' if i == 0 else ' loading="lazy"')
        arts.append(
            f'          <article class="st-i{" on" if i == 0 else ""}" data-i="{i}">\n'
            f'            <div class="st-h"><span class="st-ic">{icon}</span><span class="st-n">{i + 1:02d}<small>/{n:02d}</small></span></div>\n'
            f'            <h3>{title}</h3>{f"<p>{lede.group(1)}</p>" if lede else ""}<ul class="wa-pts">{pts}</ul>\n'
            f'            <div class="st-scene au-stage"><div class="cx"><figure class="au-shot st-shot">{img}</figure></div></div>\n'
            f'          </article>\n')
    steps = (f'<div class="st">\n        <div class="st-items">\n{"".join(arts)}        </div>\n'
             f'        <div class="st-stage au-stage" aria-hidden="true"><div class="st-count"><b>01</b> / {n:02d}</div><div class="cx st-view"></div></div>\n      </div>')
    s = s[:a] + steps + s[b:]
    if 'assets/steps.css' not in s:
        s = re.sub(r'(<link rel="stylesheet" href="assets/coverage\.css[^"]*">)', rf'\1\n<link rel="stylesheet" href="assets/steps.css?v={V}">', s, count=1)
        s = re.sub(r'(<script[^>]*src="assets/coverage\.js[^"]*"[^>]*></script>)', rf'\1\n<script defer src="assets/steps.js?v={V}"></script>', s, count=1)
    assert 'assets/steps.css' in s and 'assets/steps.js' in s, slug
    f.write_text(s, encoding='utf8', newline='')
    print(f'{slug}.html: {n} steps')
