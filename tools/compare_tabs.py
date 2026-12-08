"""Lepide vs pages: the two comparison tables ("at a glance" and "feature comparison") become one section with two
tabs (concept A in concepts/vs-tables.html). Both tables stay in the page as real tables; the switch (assets/site.js,
.cmp-seg) shows one at a time, and the column header with both logos sticks while the rows scroll.
Run after tools/compare_spotlight.py, which gives both tables their spotlight rows and line icons.

    python -I tools/compare_tabs.py .      # safe to re-run: pages already merged are left alone
"""
import re, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.stdout.reconfigure(encoding='utf8')

# each vendor's logo, as compare.html shows it
cmp = (root / 'compare.html').read_text(encoding='utf8')
LOGO = {m.group(1): m.group(2) for m in re.finditer(r'<a class="vs-c[^"]*"[^>]*href="([^"]+)"><span class="vs-mk">.*?<em>vs</em>(<b[^>]*>.*?</b>)', cmp, re.S)}
LEP = '<b class="cmp-lg cmp-lp"><img src="assets/brand/lepide-mark.svg" alt="" width="20" height="20"></b>'


def logo(html):
    html = re.sub(r'<b class="vs-lg( vs-fill)?">', lambda m: f'<b class="cmp-lg{" cmp-fill" if m.group(1) else ""}">', html)
    return html.replace('<b>', '<b class="cmp-lg">').replace(' width="24" height="24"', ' width="20" height="20"')


for f in sorted(root.glob('lepide-vs-*.html')):
    s = f.read_text(encoding='utf8')
    if 'class="cmp-seg"' in s:
        print(f.name, ': already merged'); continue
    a2 = s.index('<section class="section" id="s2"'); b2 = s.index('</section>', a2) + len('</section>')
    sec2 = s[a2:b2]
    t2 = re.search(r'<div class="dx-cmp cmp-fit[^>]*>.*?</table></div>', sec2, re.S).group(0)
    # drop the second section and its own line (indent and newline)
    a2 = s.rfind('\n', 0, a2)
    s = s[:a2] + s[b2:]
    a1 = s.index('<section class="section" id="s1"'); b1 = s.index('</section>', a1)
    sec1 = s[a1:b1]
    t1 = re.search(r'<div class="dx-cmp cmp-fit[^>]*>.*?</table></div>', sec1, re.S).group(0)
    vendor = re.search(r'<th scope="col">Lepide</th><th scope="col">([^<]*)</th>', t1).group(1)
    n1, n2 = t1.count('<tr>') - 1, t2.count('<tr>') - 1
    sec1 = re.sub(r'(id="s1T">Lepide vs .*?) at a glance\.', r'\1.', sec1, count=1)
    tabs = ('<div class="cmp-tabs au-rv"><div class="cmp-seg" role="tablist" aria-label="Comparison view"><span class="cmp-pill" aria-hidden="true"></span>'
            f'<button type="button" role="tab" id="cmpT0" aria-controls="cmpP0" aria-selected="true">At a glance <i>{n1}</i></button>'
            f'<button type="button" role="tab" id="cmpT1" aria-controls="cmpP1" aria-selected="false" tabindex="-1">Feature comparison <i>{n2}</i></button></div></div>')

    def pane(t, i):
        t = t.replace('<div class="dx-cmp', f'<div id="cmpP{i}" role="tabpanel" aria-labelledby="cmpT{i}" tabindex="0" class="dx-cmp cmp-pane', 1)
        lg = logo(LOGO.get(f.name, f'<b>{vendor[0]}</b>'))
        t = t.replace('<th scope="col">Lepide</th>', f'<th scope="col">{LEP}Lepide</th>', 1)
        return re.sub(r'(<th scope="col">)(' + re.escape(vendor) + r'</th>)', lambda m: m.group(1) + lg + m.group(2), t, count=1)

    sec1 = sec1.replace(t1, tabs + pane(t1, 0) + pane(t2, 1), 1)
    s = s[:a1] + sec1 + s[b1:]
    f.write_text(s, encoding='utf8', newline='')
    print(f.name, f': {n1} + {n2} rows, vendor {vendor}')
