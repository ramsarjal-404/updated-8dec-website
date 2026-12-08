"""Swap the book-cover images for resource-type icons, site wide (manager feedback 04.12.26: the book images look
old fashioned; featured resources and the eBook, whitepaper, datasheet and policy template pages should use
relevant icons in company formatting).

Two book styles were in use:
  .b3  CSS 3D book: library tiles, the eBook promo in blog posts, the hero of each resource's own page
  .bk  small book cover: the featured resource on product, industry and compliance pages
They become:
  .ri      icon tile, same footprint as a .b3 (Lepide blue tile, white card, type icon)
  .rs-ico  96px icon card, the featured-resource style already used on the solutions pages

    python -I tools/resource_icons.py .        # safe to re-run; re-run after any builder writes book covers again
"""
import re, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.stdout.reconfigure(encoding='utf8')

O, A, F = '#1C4599', '#2E98D4', '#EEF5FC'   # outline, accent, fill
DOC = f'<path d="M12 6h17l7 7v29H12z" fill="{F}" stroke="{O}"/><path d="M29 6v7h7" stroke="{O}"/>'
ICONS = {
  'ebook': f'<path d="M24 13c-4.5-3-10.5-3.8-16-3v26c5.5-.8 11.5 0 16 3 4.5-3 10.5-3.8 16-3V10c-5.5-.8-11.5 0-16 3z" fill="{F}" stroke="{O}"/>'
           f'<path d="M24 13v26" stroke="{O}"/><path d="M12.5 18h7M12.5 23.5h7M28.5 18h7M28.5 23.5h7" stroke="{A}"/>',
  'whitepaper': DOC + f'<path d="M17 19h8" stroke="{O}" stroke-width="3"/><path d="M17 26h14M17 31h14M17 36h9" stroke="{A}"/>',
  'datasheet': f'<rect x="10" y="7" width="28" height="34" rx="3" fill="{F}" stroke="{O}"/><path d="M10 15h28" stroke="{O}"/>'
               f'<path d="M10 23.5h28M10 32h28M20 15v26" stroke="{A}"/>',
  'policy': DOC + f'<path d="M24 18l7 2.6v5c0 4.2-3 7.3-7 8.8-4-1.5-7-4.6-7-8.8v-5z" fill="#fff" stroke="{A}"/><path d="M21 26.2l2.2 2.2 4-4" stroke="{O}"/>',
  'research': f'<path d="M10 8h28v32H10z" fill="{F}" stroke="{O}"/><path d="M16 34V26M22 34V20M28 34V23M34 34V16" stroke="{A}" stroke-width="3"/><path d="M15 14h12" stroke="{O}"/>',
  'video': f'<rect x="6" y="10" width="36" height="24" rx="3" fill="{F}" stroke="{O}"/><path d="M21 17v10l8-5z" fill="{A}" stroke="{A}"/><path d="M16 40h16M24 34v6" stroke="{O}"/>',
  'guide': DOC + f'<path d="M17 21h14M17 27h14M17 33h9" stroke="{A}"/>',
}
LABEL = {'ebook': 'eBook', 'whitepaper': 'Whitepaper', 'datasheet': 'Datasheet', 'policy': 'Policy template',
         'research': 'Research', 'video': 'Recording', 'guide': 'Guide'}


def svg(kind):
    return f'<svg viewBox="0 0 48 48" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[kind]}</svg>'


def kind_of(text):
    t = text.lower()
    for key, k in (('policy', 'policy'), ('datasheet', 'datasheet'), ('whitepaper', 'whitepaper'), ('ebook', 'ebook'),
                   ('research', 'research'), ('live-session', 'video'), ('recording', 'video'), ('webinar', 'video'), ('blog-', 'guide')):
        if key in t:
            return k
    return 'guide'


def span_end(s, i):
    """Index just past the </span> that closes the <span opened at s[i]."""
    depth = 0
    for m in re.compile(r'<span\b|</span>').finditer(s, i):
        depth += 1 if m.group(0) == '<span' else -1
        if depth == 0:
            return m.end()
    raise ValueError('unbalanced span')


def swap(s):
    n = 0
    # .b3 3D books -> .ri icon tiles
    while (m := re.search(r'<span(?: aria-hidden="true")? class="b3 [^"]*"[^>]*>', s)):
        end = span_end(s, m.start())
        book = s[m.start():end]
        lab = re.search(r'class="b3-lab">([^<]*)', book)
        href = re.findall(r'href="([^"]+)"', s[max(0, m.start() - 600):m.start()])
        k = kind_of(lab.group(1) if lab else (href[-1] if href else ''))
        s = s[:m.start()] + f'<span class="ri ri-{k}" aria-hidden="true"><span class="ri-ic">{svg(k)}</span><span class="ri-lab">{LABEL[k]}</span></span>' + s[end:]
        n += 1
    # .bk small covers -> .rs-ico icon cards
    while (m := re.search(r'<span class="bk( cp-cover)?" aria-hidden="true">', s)):
        end = span_end(s, m.start())
        after = s[end:end + 3000]
        before = s[max(0, m.start() - 600):m.start()]
        link = re.search(r'<a class="pl-cover"[^>]*href="([^"]+)"[^>]*>\s*$', before)   # cover inside its link, else the button after it
        href = link.group(1) if link else (re.findall(r'href="([^"]+)"', after) or [''])[0]
        k = kind_of(href)
        extra = ' cp-cover' if m.group(1) else ''
        s = s[:m.start()] + f'<span class="rs-ico{extra}" aria-hidden="true">{svg(k)}</span>' + s[end:]
        # the link around a featured cover drops the book sizing
        s = re.sub(r'<a class="pl-cover"(\s+href="[^"]*"[^>]*>)(?=<span class="rs-ico)', r'<a class="pl-cover pl-ico"\1', s, count=1)
        n += 1
    return s, n


# topic badge on library tiles, from the topic printed under the tile
TOPIC = {
  'Active Directory': '<circle cx="12" cy="5" r="2.2"/><circle cx="5" cy="18" r="2.2"/><circle cx="19" cy="18" r="2.2"/><path d="M12 7.2v4.3M12 11.5l-6 4.6M12 11.5l6 4.6"/>',
  'Data Security': '<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
  'Compliance': '<path d="M9 4h6v3H9z"/><path d="M8 5.5H6v15h12v-15h-2"/><path d="M9 14l2 2 4-4"/>',
  'Data Sources': '<ellipse cx="12" cy="6" rx="7" ry="2.8"/><path d="M5 6v12c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8V6M5 12c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8"/>',
  'CISOs': '<circle cx="12" cy="8" r="3.5"/><path d="M5 20c.9-3.8 3.6-5.6 7-5.6s6.1 1.8 7 5.6"/>',
  'Cyber Attacks': '<path d="M12 4l9 16H3z"/><path d="M12 10v4.5M12 17.3v.2"/>',
  'Industry': '<path d="M4 20V9l5 3V9l5 3V5h6v15z"/><path d="M3 20h18"/>',
  'Management and Reporting': '<path d="M5 20V11M10 20V6M15 20v-7M20 20V9"/>',
  'Rollback and Restore': '<path d="M4 12a8 8 0 1 0 2.4-5.7"/><path d="M4 4v4.5h4.5"/>',
}


def badge(s):
    def add(m):
        tile, tail = m.group(1), m.group(2)
        tt = re.search(r'class="lib-tt">([^<]*)', tail)
        if 'ri-tp' in tile or not tt or tt.group(1) not in TOPIC:
            return m.group(0)
        b = (f'<span class="ri-tp" title="{tt.group(1)}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
             f'stroke-linecap="round" stroke-linejoin="round">{TOPIC[tt.group(1)]}</svg></span>')
        return tile.replace('</svg></span><span class="ri-lab">', '</svg>' + b + '</span><span class="ri-lab">', 1) + tail   # badge sits on the white card
    return re.sub(r'(<span class="ri ri-[a-z]+" aria-hidden="true">.*?</span></span>)(.{0,200})', add, s)


pages = total = 0
for f in sorted(root.glob('*.html')):
    s = f.read_text(encoding='utf8')
    if 'class="b3 ' not in s and 'class="bk' not in s and 'class="ri ' not in s:
        continue
    s2, n = swap(s)
    s2 = badge(s2)
    if s2 != s:
        f.write_text(s2, encoding='utf8', newline='')
        pages += 1
        total += n
print(f'{total} book covers swapped for icons on {pages} pages')
