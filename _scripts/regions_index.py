"""Write _book/regions/index.html, a list of the published regional editions."""
import glob, html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regional as R

regions = [json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(os.path.join(R.ROOT, 'regional', 'regions', '*.json')))]
items = []
for d in regions:
    folder = os.path.join(R.ROOT, '_book', 'regions', d['slug'])
    pdf = next(iter(glob.glob(os.path.join(folder, '*.pdf'))), '')
    pdf_link = f' · <a href="{d["slug"]}/{os.path.basename(pdf)}">PDF</a>' if pdf else ''
    items.append(f'<li><a href="{d["slug"]}/"><b>{html.escape(d["region"])} Edition</b></a>{pdf_link}<br>'
                 f'<span>{html.escape(d.get("instructor", ""))}, {html.escape(d.get("college", ""))}</span></li>')
page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Regional editions · Environmental Biology</title>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;700;800&display=swap" rel="stylesheet">
<style>body{{font-family:Archivo,Arial,sans-serif;background:#f7f8f6;color:#1f2a33;margin:0}}main{{max-width:760px;margin:0 auto;padding:40px 20px}}
h1{{font-size:28px;margin:0 0 6px}}p{{color:#5d6b75;line-height:1.5}}a{{color:#2f6ea5}}ul{{list-style:none;padding:0}}li{{background:#fff;border:1px solid #dbe1e4;
border-left:6px solid #4f7a3a;border-radius:12px;padding:14px 18px;margin:10px 0}}li span{{color:#5d6b75;font-size:14px}}
@media (prefers-color-scheme:dark){{body{{background:#141a1f;color:#e4e9ec}}li{{background:#1b2329;border-color:#2c3740}}a{{color:#7fb4e3}}p,li span{{color:#9fb0bb}}}}</style></head>
<body><main><h1>Regional editions</h1>
<p>Each edition shares the core text and yearly updates of <a href="../">Environmental Biology: Arizona Edition</a>, with local examples written by an instructor in that region.
Want one for your region? <a href="../builder/">Build a regional edition</a>.</p>
<ul>{''.join(items) or '<li>No regional editions yet.</li>'}</ul></main></body></html>'''
os.makedirs(os.path.join(R.ROOT, '_book', 'regions'), exist_ok=True)
open(os.path.join(R.ROOT, '_book', 'regions', 'index.html'), 'w', encoding='utf-8').write(page)
print(f'regions index: {len(regions)} editions')
