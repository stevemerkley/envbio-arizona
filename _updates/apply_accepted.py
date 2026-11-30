"""Apply the accepted suggestions to the book and log them.

Usage:  python3 _updates/apply_accepted.py suggestions-YEAR.json decisions-YEAR.json "Summer/Fall 2027"

decisions-YEAR.json maps each suggestion id to {"decision": "accept"|"reject"|"", "note": "..."}
(exported from the review page's saved choices).
- Accepted items with no note are applied exactly: "old" must appear exactly once in the file
  (spaces and non-breaking spaces are treated alike). Items that can't be found are listed, not guessed.
- Accepted items WITH a note are listed for hand editing (the note asks for different wording).
- Each applied item adds its "log" row to the "Changes in the <label> edition" section of changes.qmd
  (run _updates/new_edition.py first so that section exists).
"""
import json, re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
items = json.load(open(sys.argv[1], encoding='utf-8'))
dec = json.load(open(sys.argv[2], encoding='utf-8'))
label = sys.argv[3]

def pat(o):
    return re.compile('[  ]+'.join(re.escape(p) for p in re.split(r' +', o)))

applied, missing, by_hand, rejected, undecided, rows = [], [], [], [], [], []
files = {}
for it in items:
    d = dec.get(it['id'], {})
    choice, note = d.get('decision', ''), (d.get('note') or '').strip()
    if choice == 'reject': rejected.append(it['id']); continue
    if choice != 'accept': undecided.append(it['id']); continue
    if note: by_hand.append((it['id'], note)); continue
    path = os.path.join(ROOT, it['file'])
    text = files.get(path) or open(path, encoding='utf-8').read()
    p = pat(it['old'])
    if len(p.findall(text)) != 1:
        missing.append((it['id'], len(p.findall(text)))); continue
    files[path] = p.sub(lambda m: it['new'], text)
    applied.append(it['id'])
    if it.get('log'):
        L = it['log']; rows.append(f"| **{L.get('section', it.get('section',''))}** | {L['text']} | {L.get('type','Update')} |")

for path, text in files.items():
    open(path, 'w', encoding='utf-8').write(text)

if rows:
    cpath = os.path.join(ROOT, 'changes.qmd'); c = open(cpath, encoding='utf-8').read()
    head = f'## Changes in the {label} edition'
    i = c.find(head)
    if i < 0: sys.exit(f'"{head}" not found in changes.qmd: run _updates/new_edition.py first')
    j = c.find('\n## ', i + len(head)); j = len(c) if j < 0 else j
    block = c[i:j].rstrip('\n') + '\n' + '\n'.join(rows) + '\n\n'
    open(cpath, 'w', encoding='utf-8').write(c[:i] + block + c[j:].lstrip('\n'))

print(f'applied {len(applied)}; rejected {len(rejected)}; undecided {len(undecided)}')
for i, n in missing: print(f'  NOT APPLIED {i}: text found {n} times (expected once); edit by hand')
for i, note in by_hand: print(f'  BY HAND {i}: {note}')
