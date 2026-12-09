"""Datasheet cards with their own marks (datasheets.html), instead of the same table icon on every card.

  Data sources   the source's own logo (assets/logos, assets/platforms)
  Compliance     the framework's name as a seal
  Lepide products and tools   their console icon, in the category colour; the platform datasheet shows the Lepide mark
The title moves "Lepide for" / "Lepide" to a small line, so the name people scan for is the big one.
Safe to run again: it redraws whatever mark a card has.

    python tools/datasheet_marks.py <project dir>
"""
import html, os, re, sys
from pathlib import Path

e = lambda s: html.escape(s, quote=True)
LOGOS = [  # (match in title, file); first match wins
    ('copilot', 'assets/logos/ms-copilot.png'), ('active directory', 'assets/logos/ad.svg'), ('file server', 'assets/logos/file-server.svg'),
    ('microsoft 365', 'assets/logos/365.svg'), ('exchange', 'assets/logos/exchange.svg'), ('netapp', 'assets/logos/netapp.png'),
    ('sql server', 'assets/logos/sql.svg'), ('sharepoint', 'assets/logos/sharepoint.png'), ('entra id', 'assets/logos/entra-id.svg'),
    ('nutanix', 'assets/logos/nutanix.png'), ('teams', 'assets/logos/ms-teams.png'), ('onedrive', 'assets/platforms/onedrive.svg'),
    ('amazon s3', 'assets/logos/aws3.png'), ('g suite', 'assets/logos/google-workspace.png'), ('dropbox', 'assets/logos/dropbox.png'),
    ('nasuni', 'assets/logos/nasuni1.png'),
]
GLYPHS = {  # 24px line icons, drawn like the console's sidebar icons
    'auditor': '<circle cx="7" cy="15.5" r="3.5"/><circle cx="17" cy="15.5" r="3.5"/><path d="M10.5 15.5h3M4.5 13l2.2-7h3.1l.9 5.5M19.5 13l-2.2-7h-3.1l-.9 5.5"/>',
    'trust': '<path d="M12 2.8l7.5 2.8v5.6c0 4.8-3.2 8.3-7.5 9.9-4.3-1.6-7.5-5.1-7.5-9.9V5.6z"/><path d="M8.6 12l2.4 2.4 4.6-4.8"/>',
    'detect': '<circle cx="12" cy="12" r="8"/><path d="M12 2.5v4M12 17.5v4M2.5 12h4M17.5 12h4"/><circle cx="12" cy="12" r="1.6"/>',
    'protect': '<path d="M3 7a2 2 0 0 1 2-2h4l2 2.4h8a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M12 10.5l3 1.1v2.3c0 1.9-1.3 3.2-3 3.8-1.7-.6-3-1.9-3-3.8v-2.3z"/>',
    'identify': '<circle cx="11" cy="11" r="7"/><path d="M16.2 16.2L21 21"/><circle cx="11" cy="9.6" r="2.1"/><path d="M7.6 14.6a3.9 3.9 0 0 1 6.8 0"/>',
    'ai': '<path d="M12 3l2 5.4 5.4 2-5.4 2-2 5.4-2-5.4-5.4-2 5.4-2z"/><path d="M18.5 15.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>',
    'gpo': '<path d="M6 2.8h8.2L19 7.6V21H6z"/><path d="M14 2.8v5h5"/><circle cx="12.5" cy="14.5" r="2.4"/><path d="M12.5 10.6v1.5M12.5 16.9v1.5M8.6 14.5h1.5M14.9 14.5h1.5"/>',
    'selfservice': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6.3 6.5-6.3 1.3 0 2.5.3 3.5.9"/><circle cx="17" cy="15" r="2.6"/><path d="M18.9 16.9l2.6 2.6M20.2 18.2l-1.1 1.1"/>',
    'cleaner': '<path d="M15.5 2.8L11 12"/><path d="M6 12h10l2 8.5H4z"/><path d="M8.5 16v4.5M12 16v4.5M15 16v4.5"/>',
    'elm': '<rect x="3.5" y="3.5" width="17" height="17" rx="2.5"/><path d="M7.5 8.5h.01M11 8.5h6M7.5 12h.01M11 12h6M7.5 15.5h.01M11 15.5h4"/>',
    'health': '<rect x="3" y="4" width="18" height="16" rx="2.5"/><path d="M3 12h4l2-4 3 8 2-4h7"/>',
    'restore': '<path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1"/><path d="M3.5 3.8v4.6h4.6"/><path d="M12 8v4.4l3 1.8"/>',
}
PRODUCT = [('auditor', 'auditor'), ('trust', 'trust'), ('detect', 'detect'), ('protect', 'protect'), ('identify', 'identify'),
           ('lepide ai', 'ai'), ('group policy', 'gpo'), ('self service', 'selfservice'), ('cleaner', 'cleaner'), ('event log', 'elm'),
           ('health', 'health'), ('restore', 'restore')]
CAT = {'Data Security': 'sec', 'Compliance': 'comp', 'Data Sources': 'src', 'Management and Reporting': 'mgmt', 'Rollback and Restore': 'rb'}

def mark(topic, title):
    t = title.lower()
    if topic == 'Compliance':
        parts = title.replace('-', ' ').split(' ', 1) if len(title) > 6 else [title]
        return '<span class="ri-ic dsm dsm-seal">' + ''.join(f'<b>{e(p)}</b>' for p in parts) + '</span>'
    if topic == 'Data Sources':
        for k, f in LOGOS:
            if k in t:
                return f'<span class="ri-ic dsm dsm-logo"><img src="{f}" alt="" width="34" height="34" loading="lazy" decoding="async"></span>'
    for k, g in PRODUCT:
        if k in t:
            return ('<span class="ri-ic dsm dsm-gl"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
                    f'stroke-linecap="round" stroke-linejoin="round">{GLYPHS[g]}</svg></span>')
    return '<span class="ri-ic dsm dsm-logo"><img src="assets/brand/lepide-mark.svg" alt="" width="34" height="34" decoding="async"></span>'

def title_html(topic, title):
    for pre in ('Lepide for ', 'Lepide '):
        if title.startswith(pre) and topic != 'Compliance':
            return f'<small>{pre.strip()}</small>{e(title[len(pre):])}'
    return e(title)

RI = re.compile(r'<span class="ri ri-datasheet" aria-hidden="true">.*?<span class="ri-lab">[^<]*</span></span>', re.S)

def run(root):
    f = Path(root) / 'datasheets.html'; s = f.read_text(encoding='utf-8')
    def card(m):
        a = m.group(0)
        topic = re.search(r'data-topic="([^"]+)"', a).group(1)
        bt = re.search(r'<p class="lib-bt">(.*?)</p>', a, re.S)
        title = html.unescape(re.sub(r'<small>(.*?)</small>', r'\1 ', bt.group(1))).strip()
        a = RI.sub(lambda _: f'<span class="ri ri-datasheet" aria-hidden="true">{mark(topic, title)}<span class="ri-lab">PDF</span></span>', a, count=1)
        a = a.replace(bt.group(0), f'<p class="lib-bt">{title_html(topic, title)}</p>', 1)
        a = re.sub(r'<a class="lib-it lib-sp[^"]*"', f'<a class="lib-it lib-sp ds-{CAT.get(topic, "sec")}"', a, count=1)
        a = re.sub(r'<span class="lib-rm">[^<]*<i', '<span class="lib-rm">Download datasheet <i', a, count=1)
        return a
    s, n = re.subn(r'<a class="lib-it lib-sp[^"]*".*?</a>', card, s, flags=re.S)
    # the featured card: the platform datasheet, with the Lepide mark
    def feat(m):
        a = RI.sub(lambda _: '<span class="ri ri-datasheet" aria-hidden="true"><span class="ri-ic dsm dsm-logo"><img src="assets/brand/lepide-mark.svg" alt="" '
                   'width="34" height="34" decoding="async"></span><span class="ri-lab">Datasheet · PDF</span></span>', m.group(0), count=1)
        return re.sub(r'<span class="lib-rm">[^<]*<i', '<span class="lib-rm">Download datasheet <i', a, count=1)
    s = re.sub(r'<a class="lib-feat".*?</a>', feat, s, count=1, flags=re.S)
    tmp = f.with_suffix('.html.tmp'); tmp.write_text(s, encoding='utf-8'); os.replace(tmp, f)
    print(n, 'cards')

if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else '.')
