"""Compare pages (manager feedback 04.12.26):
  compare.html        text-only banner (no screenshot) and a better looking grid of comparisons
  lepide-vs-*.html    comparison tables fit the screen (no sideways scroll) and stack on phones;
                      the customer quotes are tidied (bold words no longer break the line, consistent quote marks,
                      five cards set as three over two) and each quote is the customer's own case-study wording;
                      the Gartner review gets the same quote card the solutions pages use.

    python -I tools/compare_fix.py .      # safe to re-run
"""
import html, re, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.stdout.reconfigure(encoding='utf8')
DETAIL = 'detail.css?v=20261208e'
SOL = 'solutions.css?v=20261208c'

# ---------------------------------------------------------------- compare.html
c = root / 'compare.html'
s = c.read_text(encoding='utf8')
s = re.sub(r'\s*<figure class="ha-svg vs-art".*?</figure>', '', s, count=1, flags=re.S)
s = s.replace('<section class="au-hero dark-band sl-hero" id="top">', '<section class="au-hero dark-band sl-hero cv-text" id="top">')

# each card: both marks, the comparison, and what it compares (the topics from that page's own description)
def card(m):
    a, i = m.group(0), m.group(1)
    href = re.search(r'href="([^"]+)"', a).group(1)
    page = (root / href).read_text(encoding='utf8')
    desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', page).group(1))
    topics = re.search(r'.* for (.*?)\.?$', desc).group(1)   # the last "for ...": what the page compares
    topics = [t.strip() for t in re.split(r',\s*(?:and\s+)?', topics) if t.strip()]
    mk = re.search(r'<span class="vs-mk">.*?</span>(?=<span class="vs-t">)', a, re.S).group(0)
    title = re.search(r'<span class="vs-t">(.*?)</span>', a).group(1)
    chips = ''.join(f'<li>{html.escape(t[0].upper() + t[1:])}</li>' for t in topics)
    return (f'<a class="vs-c au-rv" style="--i:{int(i) % 4}" href="{href}">{mk}<span class="vs-t">{title}</span>'
            f'<ul class="vs-tp" aria-label="Compared on">{chips}</ul><span class="vs-go">See the comparison <span aria-hidden="true">→</span></span></a>')
s = re.sub(r'<a class="vs-c au-rv" style="--i:(\d+)".*?</a>', card, s)
s = re.sub(r'solutions\.css\?v=\w+', SOL, s)
c.write_text(s, encoding='utf8', newline='')
print('compare.html: text-only banner, new grid')

# ---------------------------------------------------------------- lepide-vs-*.html
# quotes as each customer's case study words them (same cards as the platform page ticker)
QUOTES = [
  ('drayke-jackson', 'Drayke Jackson', 'Security Engineer, Nuvance Health',
   'Lepide is straightforward to use and effective right off the bat. Plus, the level of patience, attentiveness and technical knowhow is far beyond most support and sales teams I’ve seen before.'),
  ('kevin-gallagher', 'Kevin Gallagher', 'Senior Systems Administrator, Edinburgh Napier University',
   'While price is always a factor, we ultimately chose Lepide as they were able to offer us threshold alerting, a decent way of separating out reporting duties to a web console, and a site licence with extended support and maintenance.'),
  ('agnel-dsilva', 'Agnel DSilva', 'IT Administrator, City of Danville',
   'Lepide is a perfect fit for our needs. It helps us cut out a lot of wasted time. But chiefly, we know we can be compliant with industry standards, and that we have a good handle on data security. Lepide were able to work within our budgets as well, which was a massive help.'),
  ('johnnie-ferguson', 'Johnnie Ferguson', 'Network Administrator, First State Bank &amp; Trust',
   'Lepide saved money and time. Their sales rep answered my questions quickly, and our examiners really like the solution. The solution itself is really easy to use, manage, and configure for our requirements. I’d give it a solid 9/10.'),
  ('ricardo-lopez', 'Ricardo López', 'Director of Compliance, Risks, and Control, Cecabank',
   'We were mainly interested in a solution that would allow us to collect evidence of the activity in our systems and our local network, not requiring to store a high volume of data but which could be easily accessible and indexed.'),
]
REVIEWS = '<div class="dx-rvs">' + ''.join(
    f'<figure class="dx-rv au-rv" style="--i:{i % 3}"><blockquote>“{q}”</blockquote><figcaption><img class="f" src="assets/testimonials/{img}.webp" alt="" '
    f'width="44" height="44" loading="lazy" decoding="async"><span><b>{n}</b><small>{r}</small></span></figcaption></figure>'
    for i, (img, n, r, q) in enumerate(QUOTES)) + '</div>'

GARTNER_LINK = {   # reviews we can link to (the same review the solutions pages quote)
  'Impressive Varonis competitor at a fraction of the cost.':
    'https://www.gartner.com/reviews/market/data-center-others/vendor/lepide/product/lepide-data-security-platform/review/view/1093086',
}


def review_card(m):
    ps = re.findall(r'<p class="dx-intro">(.*?)</p>', m.group(0), re.S)
    title = re.sub(r'</?strong>', '', ps[0]).strip()
    quote = ps[1].strip().strip('"“” ').strip()
    who = ps[2].strip()
    link = GARTNER_LINK.get(title)
    cap = f'<span>{who}</span>'
    if link:
        cap = (f'<span class="qt-stars" aria-hidden="true">★★★★★</span>{cap}<a class="arrow-link" href="{link}" rel="noopener">'
               f'Read the full review on Gartner <span aria-hidden="true">→</span></a>')
    return (f'<section class="section" id="s5" aria-label="Customer review" style="padding-top:0">\n    <div class="wrap">\n      '
            f'<figure class="qt dark-band au-rv"><img class="qt-logo" src="assets/lp/imagesrd/gartner-logo-white.png" alt="Gartner Peer Insights" '
            f'width="120" height="30" loading="lazy"><blockquote><p class="qt-h">{title}</p><p>“{quote}”</p></blockquote>'
            f'<figcaption>{cap}</figcaption></figure>\n    </div>\n  </section>')


def label_cells(m):
    t = m.group(0)
    heads = re.findall(r'<th scope="col">(.*?)</th>', t)
    def row(r):
        cells = iter(heads)
        return re.sub(r'<td(?: data-label="[^"]*")?>', lambda _: f'<td data-label="{next(cells, "")}">', r.group(0))
    return re.sub(r'<tr>.*?</tr>', row, t, flags=re.S)


for f in sorted(root.glob('lepide-vs-*.html')):
    s = f.read_text(encoding='utf8')
    s = re.sub(r'<div class="dx-rvs">.*?</figure></div>', lambda _: REVIEWS, s, count=1, flags=re.S)
    s = re.sub(r'<section class="section" id="s5"[^>]*>.*?</section>', review_card, s, count=1, flags=re.S) \
        if 'class="qt dark-band' not in s else s
    s = re.sub(r'<div class="dx-cmp[^"]*"([^>]*)><table>.*?</table>', label_cells, s, flags=re.S)
    s = s.replace('<div class="dx-cmp au-rv">', '<div class="dx-cmp cmp-fit au-rv">')
    s = re.sub(r'detail\.css\?v=\w+', DETAIL, s)
    f.write_text(s, encoding='utf8', newline='')
    print(f'{f.name}: tables fit, quotes tidied, Gartner card')
