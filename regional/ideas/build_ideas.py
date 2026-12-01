"""Compile regional/ideas/src/*.txt into regional/ideas/ideas.json for the builder page.

Each source block:  ### <slot id>   then one line per region:  key | title | idea | where to look
"""
import glob, json, os, re, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
R = runpy.run_path(os.path.join(HERE, 'src', 'regions.py'))
out = {'format': 1, 'regions': [{'id': k, **R['REGIONS'][k]} for k in R['ORDER']], 'ideas': {}}
problems = []
for path in sorted(glob.glob(os.path.join(HERE, 'src', 'ch*.txt'))):
    slot = None
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.strip()
        if not line: continue
        if line.startswith('### '):
            slot = line[4:].strip(); out['ideas'][slot] = {}; continue
        parts = [p.strip() for p in line.split(' | ')]
        if len(parts) != 4 or parts[0] not in R['REGIONS']:
            problems.append(f'{os.path.basename(path)}:{n}: {line[:80]}'); continue
        out['ideas'][slot][parts[0]] = {'title': parts[1], 'idea': parts[2], 'look': parts[3]}
for slot, d in out['ideas'].items():
    missing = [k for k in R['ORDER'] if k not in d]
    if missing: problems.append(f'{slot}: missing {missing}')
json.dump(out, open(os.path.join(HERE, 'ideas.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(f"{len(out['ideas'])} boxes x {len(out['regions'])} regions = {sum(len(v) for v in out['ideas'].values())} ideas")
for p in problems: print('PROBLEM', p)
