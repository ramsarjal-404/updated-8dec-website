"""Policy template and eBook cards with their own marks (policy-templates.html, ebooks.html), in the style of the
datasheet and whitepaper marks: a real logo, a framework seal, or an icon for the subject, each in its subject's colour.
Safe to run again: it redraws whatever mark a card has.

    python tools/library_marks.py <project dir>
"""
import html, os, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from whitepaper_marks import G

G = dict(G, **{
    'access': '<path d="M3 7a2 2 0 0 1 2-2h4l2 2.4h8a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><circle cx="10.5" cy="13.5" r="2.2"/><path d="M12.7 13.5H18M16 13.5v2"/>',
    'dataprot': '<ellipse cx="10" cy="5.5" rx="6.5" ry="2.7"/><path d="M3.5 5.5v11c0 1.5 2.9 2.7 6.5 2.7M16.5 5.5V10M3.5 11c0 1.5 2.9 2.7 6.5 2.7"/><path d="M17.5 12.5l3.5 1.3v2.6c0 2.2-1.5 3.7-3.5 4.5-2-.8-3.5-2.3-3.5-4.5v-2.6z"/>',
    'ransom': '<rect x="4" y="10.5" width="16" height="10.5" rx="2.5"/><path d="M8 10.5V7a4 4 0 0 1 8 0v3.5M12 13.8v3M12 18.8v.1"/>',
})
CARDS = {  # title match -> (category class, kind, value)
    'active directory security policy': ('ad', 'logo', 'assets/logos/ad.svg'),
    'data access governance': ('data', 'gl', 'access'),
    'cjis': ('comp', 'seal', ['CJIS']),
    'nist cybersecurity framework': ('comp', 'seal', ['NIST', 'CSF']),
    'data protection': ('data', 'gl', 'dataprot'),
    'ransomware': ('atk', 'gl', 'ransom'),
}

def mark(kind, val):
    if kind == 'logo': return f'<span class="ri-ic dsm dsm-logo"><img src="{val}" alt="" width="34" height="34" loading="lazy" decoding="async"></span>'
    if kind == 'seal': return '<span class="ri-ic dsm dsm-seal">' + ''.join(f'<b>{html.escape(v)}</b>' for v in val) + '</span>'
    return ('<span class="ri-ic dsm dsm-gl"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{G[val]}</svg></span>')

def run(root):
    for name in ('policy-templates.html', 'ebooks.html'):
        f = Path(root) / name; s = f.read_text(encoding='utf-8'); miss = []
        def card(m):
            a = m.group(0)
            title = html.unescape(re.search(r'<p class="lib-bt">(.*?)</p>', a, re.S).group(1)).lower()
            hit = next((v for k, v in CARDS.items() if k in title), None)
            if not hit: miss.append(title); return a
            cat, kind, val = hit
            a = re.sub(r'(<span class="ri ri-[a-z]+" aria-hidden="true">).*?</span></span>', lambda r: r.group(1) + mark(kind, val) + '</span>', a, count=1, flags=re.S)
            return re.sub(r'<a class="lib-it lib-sp[^"]*"', f'<a class="lib-it lib-sp ds-{cat}"', a, count=1)
        s, n = re.subn(r'<a class="lib-it lib-sp[^"]*".*?</a>', card, s, flags=re.S)
        tmp = f.with_suffix('.html.tmp'); tmp.write_text(s, encoding='utf-8'); os.replace(tmp, f)
        print(name, n, 'cards', ('; no mark for: ' + '; '.join(miss)) if miss else '')

if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else '.')
