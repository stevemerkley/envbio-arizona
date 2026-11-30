"""Start a new edition: update the edition label and dates, and open its section in the change log.

Usage:  python3 _updates/new_edition.py "Summer/Fall 2027" 2027-01-20

Changes: subtitle and date in _quarto.yml; "Data and sources are current as of …" in index.qmd;
adds "## Changes in the <label> edition" at the top of changes.qmd (once).
"""
import re, sys, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
label, iso = sys.argv[1], sys.argv[2]
d = datetime.date.fromisoformat(iso)
long = f'{d:%B} {d.day}, {d.year}'

def edit(name, fn):
    p = os.path.join(ROOT, name); t = open(p, encoding='utf-8').read(); n = fn(t)
    if n == t: print(f'{name}: no change')
    else: open(p, 'w', encoding='utf-8').write(n); print(f'{name}: updated')

edit('_quarto.yml', lambda t: re.sub(r'(?m)^(\s*date:\s*)"[^"]*"', rf'\g<1>"{iso}"',
                                     re.sub(r'(?m)^(\s*subtitle:\s*)"[^"]*"', rf'\g<1>"{label}"', t)))
edit('index.qmd', lambda t: re.sub(r'Data and sources are current as of [A-Z][a-z]+ \d{1,2}, \d{4}\.',
                                   f'Data and sources are current as of {long}.', t))
def add_section(t):
    head = f'## Changes in the {label} edition'
    if head in t: return t
    k = t.find('\n## ')
    sec = (f'\n{head}\n\n| **Section** | **What changed** | **Type** |\n|---|---|---|\n'
           f'| **Front** | Edition label and “current as of” date updated ({long}). | Update |\n')
    return t[:k].rstrip('\n') + '\n' + sec + t[k:]
edit('changes.qmd', add_section)
