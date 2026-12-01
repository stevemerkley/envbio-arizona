"""Write the list of regional slots for the builder page, and copy the builder into the website.

Usage:  python3 _scripts/make_slots.py      (after quarto render; writes _book/builder/)
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regional as R

out = os.path.join(R.ROOT, '_book', 'builder')
os.makedirs(out, exist_ok=True)
data = {'format': 1, 'chapters': R.collect_slots()}
json.dump(data, open(os.path.join(out, 'slots.json'), 'w', encoding='utf-8'), ensure_ascii=False)
for page in ('index.html', 'ideas.html'):
    shutil.copy(os.path.join(R.ROOT, 'regional', 'builder', page), os.path.join(out, page))
ideas = os.path.join(R.ROOT, 'regional', 'ideas', 'ideas.json')
if os.path.exists(ideas):
    shutil.copy(ideas, os.path.join(out, 'ideas.json'))
n = sum(len(c['slots']) for c in data['chapters'])
print(f'builder: {n} slots in {len(data["chapters"])} chapters')
