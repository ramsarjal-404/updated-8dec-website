"""Resource library cards: the "spotlight and line-drawn icon" design (concept 4 in concepts/resource-cards.html).

Every library card that shows a resource icon tile (.lib-it with a .ri: the eBook, whitepaper, datasheet and policy
template libraries, and the related-resource strips on whitepaper pages) becomes a white card: the type icon sits in a
small tile at the top, a soft light and a lit edge follow the pointer (assets/site.js), and the icon redraws itself
line by line on hover. Cards whose resource has a page of its own also carry that page's summary (its meta
description), so nothing is written for the card.

    python -I tools/resource_cards.py .      # safe to re-run
"""
import html, re, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.stdout.reconfigure(encoding='utf8')
DESC = {}


def summary(href):
    if href.startswith(('http', '#')) or not (root / href).exists():
        return ''
    if href not in DESC:
        m = re.search(r'<meta name="description" content="([^"]*)"', (root / href).read_text(encoding='utf8'))
        DESC[href] = m.group(1).strip() if m else ''
    return DESC[href]


def card(m):
    a = m.group(0)
    if 'lib-sp' not in a.split('>', 1)[0]:
        a = a.replace('class="lib-it', 'class="lib-it lib-sp', 1)
    # the type label (top right) is dropped where the topic line under it already says the same (eBook, Policy template)
    lab, tt = re.search(r'<span class="ri-lab">([^<]*)</span>', a), re.search(r'<p class="lib-tt">([^<]*)</p>', a)
    if lab and tt and lab.group(1).strip().lower() == html.unescape(tt.group(1)).strip().lower():
        a = a.replace(lab.group(0), '', 1)
    if 'class="lib-sum"' not in a:
        d = summary(m.group(1))
        if d:
            a = re.sub(r'(<p class="lib-bt">.*?</p>)', lambda x: x.group(1) + f'<p class="lib-sum">{d}</p>', a, count=1, flags=re.S)
    return a


pages = cards = 0
for f in sorted(root.glob('*.html')):
    s = f.read_text(encoding='utf8')
    if 'class="lib-it' not in s or 'class="ri ri-' not in s:
        continue
    s2, n = re.subn(r'<a class="lib-it[^"]*" href="([^"]+)"[^>]*><span class="ri ri-.*?</a>', card, s, flags=re.S)
    if s2 != s:
        f.write_text(s2, encoding='utf8', newline='')
        pages += 1
        cards += n
print(f'{cards} resource cards on {pages} pages')
