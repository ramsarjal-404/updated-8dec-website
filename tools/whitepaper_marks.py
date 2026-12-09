"""Whitepaper cards with their own marks (whitepapers.html), instead of the same page icon on every card.

Each mark comes from the whitepaper's title: its number ("10 Best Practices" shows 10), the regulation or term it covers
as a seal (CJIS, HIPAA, GLBA, PII, 2026), a real logo (Microsoft 365 Copilot), or an icon for its subject (malware, privilege,
the board, healthcare). Each topic has its own colour. Styles live in assets/library.css next to the datasheet marks.
Safe to run again: it redraws whatever mark a card has.

    python tools/whitepaper_marks.py <project dir>
"""
import html, os, re, sys
from pathlib import Path

e = lambda s: html.escape(s, quote=True)
G = {  # 24px line icons
    'bug': '<path d="M8.5 8.5a3.5 3.5 0 0 1 7 0"/><rect x="7" y="8.5" width="10" height="11" rx="5"/><path d="M12 12v7.5M7 13H3.5M20.5 13H17M7.5 17.5l-3 2M16.5 17.5l3 2M7.5 9.5L5 7M16.5 9.5L19 7"/>',
    'bugcoin': '<path d="M6.5 7.5a3 3 0 0 1 6 0"/><rect x="5" y="7.5" width="9" height="10" rx="4.5"/><path d="M9.5 10.5v7M5 12H2.5M14 12h1"/><circle cx="18" cy="16.5" r="3.6"/><path d="M18 14.8v3.4M16.9 15.6h1.7a.8.8 0 0 1 0 1.6h-1.4a.8.8 0 0 0 0 1.6h1.8"/>',
    'crown': '<path d="M3.5 8l4.2 4L12 5.5l4.3 6.5 4.2-4-1.8 10.5H5.3z"/><path d="M5.5 21h13"/>',
    'tree': '<rect x="9" y="2.5" width="6" height="5" rx="1.2"/><rect x="2.5" y="16.5" width="6" height="5" rx="1.2"/><rect x="15.5" y="16.5" width="6" height="5" rx="1.2"/><path d="M12 7.5V12M5.5 16.5V12h13v4.5"/>',
    'levelup': '<path d="M3.5 20.5h4v-5h4v-5h4v-5h5"/><path d="M15 3.5h5.5V9"/>',
    'database': '<ellipse cx="12" cy="5.5" rx="7.5" ry="3"/><path d="M4.5 5.5v13c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3v-13M4.5 12c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3"/>',
    'briefcase': '<rect x="3" y="7" width="18" height="13" rx="2.5"/><path d="M8.5 7V5.5A1.5 1.5 0 0 1 10 4h4a1.5 1.5 0 0 1 1.5 1.5V7M3 12.5h18M11 12.5v2h2v-2"/>',
    'eye': '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    'board': '<rect x="3" y="3.5" width="18" height="12" rx="1.5"/><path d="M7 12l3-3 2.5 2L17 7M12 15.5v5M8.5 20.5h7"/>',
    'privacy': '<path d="M12 2.8l7.5 2.8v5.6c0 4.8-3.2 8.3-7.5 9.9-4.3-1.6-7.5-5.1-7.5-9.9V5.6z"/><circle cx="12" cy="10" r="2.3"/><path d="M8.3 15.4a4.2 4.2 0 0 1 7.4 0"/>',
    'target': '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r=".8"/><path d="M15.5 8.5L21 3M17.5 3H21v3.5"/>',
    'ai': '<path d="M12 3l2 5.4 5.4 2-5.4 2-2 5.4-2-5.4-5.4-2 5.4-2z"/><path d="M18.5 15.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>',
    'terminal': '<rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="M6.5 9.5l3 2.5-3 2.5M12 15h5"/>',
    'link': '<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1.2 1.2"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1.2-1.2"/>',
    'insider': '<circle cx="10" cy="7.5" r="3.8"/><path d="M3 20.5c0-4 3.1-7 7-7 1.4 0 2.7.4 3.8 1"/><path d="M18.5 13v4M18.5 20.2v.1"/>',
    'trustx': '<circle cx="9.5" cy="7.5" r="3.8"/><path d="M2.5 20.5c0-4 3.1-7 7-7 1.6 0 3 .5 4.2 1.3"/><path d="M16 15l5 5M21 15l-5 5"/>',
    'log': '<rect x="3.5" y="3.5" width="17" height="17" rx="2.5"/><path d="M7.5 8.5h.01M11 8.5h6M7.5 12h.01M11 12h6M7.5 15.5h.01M11 15.5h4"/>',
    'cap': '<path d="M2 9.5L12 5l10 4.5-10 4.5z"/><path d="M6 11.3V16c0 1.5 2.7 3 6 3s6-1.5 6-3v-4.7M22 9.5v5"/>',
    'medical': '<rect x="3" y="3" width="18" height="18" rx="4"/><path d="M12 7.5v9M7.5 12h9"/>',
    'scales': '<path d="M12 3.5v17M7.5 20.5h9M5 6.5h14M5 6.5l-3 6.5a3 3 0 0 0 6 0zM19 6.5l-3 6.5a3 3 0 0 0 6 0z"/>',
}
RULES = [  # (match in title, kind, value); first match wins
    (r'state of active directory security.*2026', 'seal', '2026'),
    (r'^(\d{1,2})\b', 'num', None),
    (r'malware tool', 'gl', 'bug'), (r'business of malware', 'gl', 'bugcoin'), (r'privilege', 'gl', 'crown'),
    (r'basic principles', 'gl', 'tree'), (r'auditing to the next level', 'gl', 'levelup'), (r'data-centric', 'gl', 'database'),
    (r'business case', 'gl', 'briefcase'), (r'visibility', 'gl', 'eye'), (r'the board', 'gl', 'board'),
    (r'\bCJIS\b', 'seal', 'CJIS'), (r'\bHIPAA\b', 'seal', 'HIPAA'), (r'\bGLBA\b', 'seal', 'GLBA'), (r'\bPII\b', 'seal', 'PII'),
    (r'data privacy', 'gl', 'privacy'), (r'attack methods', 'gl', 'target'), (r'copilot', 'logo', 'assets/logos/ms-copilot.png'),
    (r'generative ai', 'gl', 'ai'), (r'penetration testing', 'gl', 'terminal'), (r'missing link', 'gl', 'link'),
    (r'malicious', 'gl', 'insider'), (r'trust isn', 'gl', 'trustx'), (r'siem', 'gl', 'log'), (r'zero trust', 'gl', 'cap'),
    (r'healthcare|\bPHI\b', 'gl', 'medical'), (r'legal', 'gl', 'scales'),
]
CAT = {'Active Directory': 'ad', 'CISOs': 'ciso', 'Compliance': 'comp', 'Cyber Attacks': 'atk', 'Data Security': 'data', 'Industry': 'ind'}

def mark(title):
    for rx, kind, val in RULES:
        m = re.search(rx, title, re.I)
        if not m: continue
        if kind == 'num': return f'<span class="ri-ic dsm dsm-seal dsm-num"><b>{e(m.group(1))}</b></span>'
        if kind == 'seal': return f'<span class="ri-ic dsm dsm-seal"><b>{e(val)}</b></span>'
        if kind == 'logo': return f'<span class="ri-ic dsm dsm-logo"><img src="{val}" alt="" width="34" height="34" loading="lazy" decoding="async"></span>'
        return ('<span class="ri-ic dsm dsm-gl"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
                f'stroke-linecap="round" stroke-linejoin="round">{G[val]}</svg></span>')
    return None

RI = re.compile(r'<span class="ri ri-whitepaper" aria-hidden="true">.*?<span class="ri-lab">[^<]*</span></span>', re.S)

def run(root):
    f = Path(root) / 'whitepapers.html'; s = f.read_text(encoding='utf-8'); missing = []
    def card(m):
        a = m.group(0)
        topic = re.search(r'data-topic="([^"]+)"', a).group(1)
        title = html.unescape(re.sub('<[^>]+>', '', re.search(r'<p class="lib-bt">(.*?)</p>', a, re.S).group(1))).strip()
        mk = mark(title)
        if not mk: missing.append(title); return a
        a = RI.sub(lambda _: f'<span class="ri ri-whitepaper" aria-hidden="true">{mk}<span class="ri-lab">Whitepaper</span></span>', a, count=1)
        return re.sub(r'<a class="lib-it lib-sp[^"]*"', f'<a class="lib-it lib-sp ds-{CAT.get(topic, "ad")}"', a, count=1)
    s, n = re.subn(r'<a class="lib-it lib-sp[^"]*".*?</a>', card, s, flags=re.S)
    def feat(m):
        a = m.group(0)
        topic = re.search(r'<p class="lib-tt">(.*?)</p>', a).group(1)
        title = html.unescape(re.search(r'<h2>(.*?)</h2>', a, re.S).group(1))
        mk = mark(title)
        if mk: a = RI.sub(lambda _: f'<span class="ri ri-whitepaper" aria-hidden="true">{mk}<span class="ri-lab">Whitepaper</span></span>', a, count=1)
        return re.sub(r'<a class="lib-feat[^"]*"', f'<a class="lib-feat ds-{CAT.get(topic, "ad")}"', a, count=1)
    s = re.sub(r'<a class="lib-feat[^"]*".*?</a>', feat, s, count=1, flags=re.S)
    tmp = f.with_suffix('.html.tmp'); tmp.write_text(s, encoding='utf-8'); os.replace(tmp, f)
    print(n, 'cards;', 'no mark for: ' + '; '.join(missing) if missing else 'all marked')

if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else '.')
