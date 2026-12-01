"""Add (or update) a regional edition from a file an instructor sent you.

Usage:  python3 _scripts/add_region.py ~/Downloads/regional-edition-<slug>.json

Saves it as regional/regions/<slug>.json without the instructor's email (the repo is public),
and prints a short summary. Commit and push the new file to publish the edition.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regional as R

src = sys.argv[1]
d = json.load(open(src, encoding='utf-8'))
assert d.get('format') == 1 and d.get('slug') and d.get('region'), 'not a regional edition file'
contact = d.pop('contact', '')
if not d.get('license_agreed'):
    print('WARNING: the instructor did not tick the CC BY-NC 4.0 agreement; ask before publishing.')
known = {s['id']: s for c in R.collect_slots() for s in c['slots']}
unknown = [k for k in d['slots'] if k not in known]
for k in unknown: d['slots'].pop(k)
dest = os.path.join(R.ROOT, 'regional', 'regions', f"{d['slug']}.json")
os.makedirs(os.path.dirname(dest), exist_ok=True)
json.dump(d, open(dest, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
kinds = {}
for k in d['slots']: kinds[known[k]['kind']] = kinds.get(known[k]['kind'], 0) + 1
print(f"saved {dest}\n  {d['region']} Edition, {d.get('instructor')} ({d.get('college')})\n  written: {kinds}  of {len(known)} parts"
      + (f"\n  dropped {len(unknown)} parts that no longer exist in the book: {unknown}" if unknown else '')
      + (f"\n  instructor's email (not saved): {contact}" if contact else ''))
