"""Build the yearly review page from the suggestions file.

Usage:  python3 _updates/make_review.py suggestions-YEAR.json review-YEAR.html "Yearly update review 2027"

suggestions-YEAR.json is a list of items like:
  {"id": "u27-ch07-004", "file": "ch07.qmd", "section": "7.6", "cat": "event",
   "old": "exact text now in the book", "new": "replacement text",
   "why": "one or two sentences: what changed and why", "sources": [{"title": "...", "url": "https://..."}],
   "confidence": "high|medium|low", "origin": "fact check" or "issue #12",
   "log": {"section": "7.6", "text": "San Pedro box: ...", "type": "Update"}}
cat is one of: update, event, correction, suggestion, new, link, retire.
For new content, "old" is the sentence the new text goes after, and "new" repeats it followed by the addition.
"""
import json, re, sys, os, html as H

src, out, title = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else 'Yearly update review')
items = json.load(open(src, encoding='utf-8'))
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'review_template.html'), encoding='utf-8').read()

def plain(s):  # show markdown as readable text
    s = re.sub(r'\[([^\]]*)\]\{[^}]*\}', r'\1', s)
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)
    s = re.sub(r'~(\d)~', r'\1', s)
    return re.sub(r'\*{1,3}|\\', '', s)

def trim(old, new):  # keep the shared start and end as context; show only what differs
    a, b = re.findall(r'\S+\s*', plain(old)), re.findall(r'\S+\s*', plain(new))
    i = 0
    while i < min(len(a), len(b)) and a[i].strip() == b[i].strip(): i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[-1 - j].strip() == b[-1 - j].strip(): j += 1
    ctx = 18
    before = ''.join(a[max(0, i - ctx):i]); after = ''.join(a[len(a) - j:len(a) - j + ctx])
    return before, ''.join(a[i:len(a) - j]), ''.join(b[i:len(b) - j]), after

data = {}
for it in items:
    b, o, n, a = trim(it.get('old', ''), it.get('new', ''))
    card = {k: it.get(k) for k in ('id', 'section', 'cat', 'why', 'sources', 'confidence', 'origin')}
    card.update(kind='edit', before=b, old=o, new=n, after=a)
    key = it['file'][:4] if it.get('file', '').startswith('ch') else 'book'
    data.setdefault(key, []).append(card)
data = dict(sorted(data.items()))
blob = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
page = tpl.replace('__DATA__', blob).replace('__TITLE__', H.escape(title)).replace('__H1__', H.escape(title))
open(out, 'w', encoding='utf-8').write(page)
print(f'wrote {out}: {len(items)} suggestions in {len(data)} groups')
