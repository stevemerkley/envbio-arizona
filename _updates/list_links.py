"""List every web link in the book, with where it appears, for the yearly link check.

Usage:  python3 _updates/list_links.py > links.md
"""
import re, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
seen = {}
for path in sorted(glob.glob(os.path.join(ROOT, 'ch[0-9][0-9].qmd'))) + [os.path.join(ROOT, 'index.qmd')]:
    name, sec = os.path.basename(path), ''
    for line in open(path, encoding='utf-8'):
        m = re.match(r'^#+\s+(\d+\.\d+)\s', line)
        if m: sec = m.group(1)
        for u in re.findall(r'<(https?://[^>\s]+)>|\]\((https?://[^)\s]+)\)', line):
            url = u[0] or u[1]
            seen.setdefault(url, []).append(f'{name} {sec}'.strip())
print(f'# Links in the book ({len(seen)})\n')
for url, where in sorted(seen.items(), key=lambda kv: kv[1][0]):
    print(f'- {url} — {", ".join(sorted(set(where)))}')
