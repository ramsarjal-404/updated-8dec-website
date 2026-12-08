"""Compare pages in the "spotlight and line-drawn" style of the resource cards (tools/resource_cards.py).

compare.html: the ten comparison cards become "shared light" cards (concept C in concepts/compare-cards.html). One
light moves across the whole grid, so the edges of nearby cards glow as the pointer passes; the two logos slide apart
on hover.

lepide-vs-*.html: the "at a glance" table (the Buying Priority table) becomes a stack of spotlight row cards that
share one light, and each row gets a line icon that draws itself on hover (both tables). The table markup stays a table.

    python -I tools/compare_spotlight.py .      # safe to re-run
"""
import re, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.stdout.reconfigure(encoding='utf8')


def svg(cls, d):
    paths = ''.join(f'<path pathLength="1" style="--d:{i}" d="{x}"/>' for i, x in enumerate(d.split('|')))
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{paths}</svg>'


ICONS = [  # first match wins
    (r'permission', 'M4 15.5a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0-7 0|M10 13 19.5 3.5|M16 7l3 3|M13.5 9.5l2 2'),
    (r'time', 'M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18|M12 7v5l3 2'),
    (r'licens', 'M3 12V4h8l10 10-8 8z|M7.5 7.5h.01'),
    (r'best for', 'M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18|M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8|M12 12h.01'),
    (r'visibility', 'M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z|M9 12a3 3 0 1 0 6 0a3 3 0 1 0-6 0'),
    (r'recover|rollback', 'M3 12a9 9 0 1 0 3-6.7|M3 4v5h5'),
    (r'operations', 'M3 12h4l3-8 4 16 3-8h4'),
    (r'context', 'M4 11a7 7 0 1 0 14 0a7 7 0 1 0-14 0|M16 16l4 4'),
    (r'sensitive|classif|discovery', 'M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3z|M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6|M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3'),
    (r'loss prevention', 'M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z|M10 11h4v4h-4z|M11 11V9.5a1 1 0 0 1 2 0V11'),
    (r'threat|incident', 'M12 3 2 20h20z|M12 10v4|M12 17h.01'),
    (r'compliance', 'M14 3H6v18h12V7z|M14 3v4h4|M9 14l2 2 4-4'),
    (r'provisioning', 'M7 8a3 3 0 1 0 6 0a3 3 0 1 0-6 0|M3 20c.8-3.5 3.5-5.5 7-5.5|M18 13v6|M15 16h6'),
    (r'management|administration', 'M4 7h9|M17 7h3|M4 17h3|M11 17h9|M15 5v4|M9 15v4'),
    (r'deploy|platform|beyond', 'M12 3l9 5-9 5-9-5z|M3 13l9 5 9-5'),
    (r'365', 'M7 18h10a4 4 0 0 0 .5-8A6 6 0 0 0 6 11a3.5 3.5 0 0 0 1 7z'),
    (r'file|nas', 'M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'),
    (r'active directory|entra', 'M9 8a3 3 0 1 0 6 0a3 3 0 1 0-6 0|M4 20c.8-3.5 4-5.5 8-5.5s7.2 2 8 5.5'),
    (r'microsoft', 'M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z|M9 12l2 2 4-4'),
]
LIST = 'M9 6h11|M9 12h11|M9 18h11|M4 6h.01|M4 12h.01|M4 18h.01'


def icon_for(label):
    for pat, d in ICONS:
        if re.search(pat, label, re.I):
            return d
    return LIST


# ---- compare.html ----
f = root / 'compare.html'
s = f.read_text(encoding='utf8')
s = s.replace('<div class="vs-grid">', '<div class="vs-grid vs-sl" data-sl=".vs-c">', 1)
f.write_text(s, encoding='utf8', newline='')
print('compare.html: shared light on', s.count('class="vs-c'), 'cards')

# ---- lepide-vs pages: both comparison tables (Buying Priority, Capability) ----
for f in sorted(root.glob('lepide-vs-*.html')):
    s = f.read_text(encoding='utf8')
    out = []
    for key in ('Buying Priority', 'Capability'):
        m = re.search(r'<div(?: [a-z-]+="[^"]*")* class="dx-cmp[^"]*cmp-fit[^"]*"[^>]*><table><thead><tr><th scope="col">' + key + r'</th>.*?</table>', s, re.S)
        if not m:
            out.append(f'no {key} table'); continue
        t = m.group(0)
        if 'cmp-sl' not in t.split('>', 1)[0]:
            head, rest = t.split('>', 1)  # (not merged yet: the class attribute comes first)
            t = head.replace('cmp-fit', 'cmp-fit cmp-sl', 1) + ' data-sl="tbody tr">' + rest
        t = re.sub(r'(<td data-label="' + key + r'">)(?!<span class="sl-ic")(<strong>(.*?)</strong>)',
                   lambda x: x.group(1) + f'<span class="sl-ic">{svg("dr", icon_for(x.group(3)))}</span>' + x.group(2), t)
        s = s[:m.start()] + t + s[m.end():]
        out.append(f"{key}: {t.count('class=\"sl-ic\"')} rows")
    f.write_text(s, encoding='utf8', newline='')
    print(f.name, '|', ', '.join(out))
