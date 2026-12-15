"""Search words for the post-index rows (assets/post-index.js), shared by build_index.py and one-off fixes.

A row's title, summary and topic are already on the page, so the script reads them from there. Only the words a
visitor can't see (the author, the end of a long summary) go in the row's data-x attribute. Writing the whole
search text into every row made the blog listing about 190 KB heavier.
`words` mirrors words() in post-index.js: same normalising and splitting, so set arithmetic here matches there.
"""
import re, unicodedata


def words(s):
    s = unicodedata.normalize('NFKD', s.lower())
    s = re.sub('[̀-ͯ]', '', s).replace('’', '').replace("'", '')
    return [w for w in re.split(r'[^a-z0-9#]+', s) if w]


def extra(search, *visible):
    """The words of `search` that none of the visible texts contain, once each, in order."""
    seen = set(words(' '.join(visible)))
    out = []
    for w in words(search):
        if w not in seen:
            seen.add(w); out.append(w)
    return ' '.join(out)
