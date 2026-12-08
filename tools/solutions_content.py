"""Read a solutions page content doc (tools/solutions/<slug>.docx, as supplied by the content team) into a dict.

The docs share one shape (see "Solutions Page Template Updates (Ram) - 04.12.26"):
  hero (breadcrumb, H1, intro, two CTAs) -> problem (H2, intro, three titled boxes) -> functionality (H2, intro,
  four or five titled panels of two paragraphs) -> audiences (H2, three "For ..." cards) -> FAQs -> SEO handover
  notes (title, meta description, screenshot per panel, hero visual).
Some docs mark the parts with "SECTION n" lines and some do not, so parsing goes by that shape, not the markers.
"""
import re, zipfile, xml.etree.ElementTree as ET
from pathlib import Path

NL = chr(10)
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def paragraphs(docx):
    with zipfile.ZipFile(docx) as z:
        body = ET.fromstring(z.read('word/document.xml')).find(W + 'body')
    out = []
    for el in body:
        if el.tag == W + 'p':
            t = ''.join((x.text or '') if x.tag == W + 't' else NL for x in el.iter() if x.tag in (W + 't', W + 'br'))
            out += [l.strip() for l in t.split(NL) if l.strip()]   # a line break inside a paragraph starts a new line
        elif el.tag == W + 'tbl':
            for tr in el.iter(W + 'tr'):
                cells = [' '.join(''.join(x.text or '' for x in p.iter(W + 't')) for p in tc.iter(W + 'p')).strip() for tc in tr.iter(W + 'tc')]
                out.append(' | '.join(cells))
    return out


def is_title(s):
    return len(s) < 80 and s.endswith('.') and not s.startswith(('Primary', 'Secondary', 'Breadcrumb'))


def parse(docx):
    L = [l for l in paragraphs(docx) if not re.match(r'(SECTION \d|PAGE \d)', l)]
    end = next(i for i, l in enumerate(L) if l.startswith('SEO and design'))
    body, seo = L[:end], L[end:]
    i = next(i for i, l in enumerate(body) if l.startswith('Breadcrumb'))
    d = {'crumb': body[i].split(':', 1)[1].split('/')[-1].strip(), 'h1': body[i + 1], 'lede': body[i + 2]}
    j = i + 3
    ctas = []
    while body[j].startswith(('Primary CTA', 'Secondary CTA')):
        ctas.append(body[j].split(':', 1)[1].strip()); j += 1
    d['ctas'] = ctas
    # problem: H2, intro, three title/body pairs
    d['pb_h2'], d['pb_p'] = body[j], body[j + 1]; j += 2
    d['pb'] = []
    for _ in range(3):
        d['pb'].append((body[j], body[j + 1])); j += 2
    # functionality: H2, intro, panels until the audiences H2 (a title followed by a "For ..." card)
    d['st_h2'], d['st_p'] = body[j], body[j + 1]; j += 2
    d['st'] = []
    while not (is_title(body[j]) and body[j + 1].startswith('For ')):
        title, paras = body[j], []
        j += 1
        while not is_title(body[j]):
            paras.append(body[j]); j += 1
        d['st'].append((title, paras))
    d['lu_h2'] = body[j]; j += 1
    d['lu'] = []
    while body[j].startswith('For '):
        d['lu'].append((body[j], body[j + 1])); j += 2
    # FAQs
    j = next(k for k in range(j, len(body)) if body[k].startswith('Frequently asked'))
    j += 1
    if body[j].startswith('Still have'):
        j += 1
    d['faq'] = []
    while j < len(body):
        q, a = body[j], []
        j += 1
        while j < len(body) and not body[j].endswith('?'):
            a.append(body[j]); j += 1
        d['faq'].append((q, ' '.join(a)))
    # SEO handover: title and meta description, either as table rows or as "label:" then value lines
    for k, l in enumerate(seo):
        low = l.lower()
        if low.startswith('seo title'):
            d['title'] = l.split('|', 1)[1].strip() if '|' in l else seo[k + 1]
        elif low.startswith('meta description'):
            d['meta'] = l.split('|', 1)[1].strip() if '|' in l else seo[k + 1]
    return d


if __name__ == '__main__':
    import sys, json
    sys.stdout.reconfigure(encoding='utf8')
    for f in sorted(Path(sys.argv[1]).glob('*.docx')):
        d = parse(f)
        print(f'== {f.stem}: {d["h1"]} | ctas {d["ctas"]} | pb {len(d["pb"])} | st {len(d["st"])} ({",".join(str(len(p)) for _, p in d["st"])} paras) | lu {len(d["lu"])} | faq {len(d["faq"])} | title {d.get("title")} | meta {len(d.get("meta", ""))}')
        bad = [q for q, a in d['faq'] if not a]
        if bad: print('   empty answers:', bad)
