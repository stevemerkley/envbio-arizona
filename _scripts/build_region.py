"""Build a regional edition from a region file made with the builder page.

Usage:  python3 _scripts/build_region.py regional/regions/<slug>.json [--html-only] [--dest DIR]

Copies the book to a temporary folder, swaps every slot for the region's text (a slot left blank is
left out), renames the edition, renders the website and the PDF, and copies the result to
_book/regions/<slug>/ (or DIR). It also writes a build report:
a list of places outside the slots that still mention Arizona, for the editor to look at.
(The report goes to regional/reports/<slug>-report.md; it is not published.)
"""
import json, os, re, shutil, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regional as R

LOCAL_WORDS = re.compile(r'Arizona|Cochise|Sonora|San Pedro|Tucson|Phoenix|Sierra Vista|Bisbee|Chiricahua|Huachuca|'
                         r'Sky Island|Tohono|Willcox|Douglas|Dragoon|Gila\b|Mount Graham|Navajo|Hopi|Apache\b|Yuma')
SKIP_COPY = {'_book', '.git', '.quarto', '_freeze', 'node_modules'}


def clean(s):
    return (s or '').strip()


def text_block(body):
    """Normalize the builder's text: keep paragraphs and simple lists; collapse stray blank lines."""
    body = clean(body).replace('\r\n', '\n')
    return re.sub(r'\n{3,}', '\n\n', body)


def box_md(label, title, body, sources):
    head = f'## {label}: {title}' if title else f'## {label}'
    out = ['::: {.callout-tip}', head, '', text_block(body)]
    if clean(sources):
        out += ['', f'*Sources: {clean(sources)}*']
    out += ['', ':::']
    return out


def plain_box(title, body):
    return ['::: {.callout-tip}', f'## {title}', '', text_block(body), '', ':::']


def esc_md(s):
    return clean(s).replace('\n', ' ')


def build_chapter(ch, lines, region, label, report):
    slots = region.get('slots', {})

    # 1. boxes, summaries, Apply it locally (work from the bottom up so indexes stay valid)
    for sid, a, b in reversed(R.box_spans(lines)):
        s = slots.get(sid, {})
        if sid.endswith('-summary'):
            new = plain_box('Summary of local connections', s.get('body')) if clean(s.get('body')) else []
        elif sid.endswith('-apply'):
            new = plain_box('Apply it locally', s.get('body')) if clean(s.get('body')) else []
        else:
            new = box_md(label, clean(s.get('title')), s.get('body'), s.get('sources')) if clean(s.get('body')) else []
        # drop the blank line after a removed block
        end = b + 1
        if not new and end < len(lines) and not lines[end].strip():
            end += 1
        lines[a:end] = new

    # 2. a whole local section (Ch 7.6)
    renumber = None
    for i, l in enumerate(list(lines)):
        m = re.search(r'\{slot="([^"]+)"\}', l)
        if m and l.startswith('## '):
            sid = m.group(1); a, b = R.section_span(lines, sid)
            s = slots.get(sid, {})
            sec = re.match(r'^## (\d+\.\d+)', l).group(1)
            if clean(s.get('body')):
                new = [f'## {sec} Case Study: {clean(s.get("title")) or region["region"]}', '', text_block(s['body'])]
                if clean(s.get('sources')):
                    new += ['', f'*Sources: {clean(s.get("sources"))}*']
                lines[a:b] = new + ['']
            else:
                lines[a:b] = []
                c, n = sec.split('.')
                renumber = (c, int(n))
            break
    if renumber:  # close the gap: 7.7 -> 7.6 in headings and question tags
        c, n = renumber
        for i, l in enumerate(lines):
            lines[i] = re.sub(rf'^## {c}\.{n + 1}(\s)', rf'## {c}.{n}\1', l)
            lines[i] = lines[i].replace(f'(Section {c}.{n + 1})', f'(Section {c}.{n})')

    # 3. local review questions
    lq = set(R.local_questions().get(ch, []))
    qs = R.questions(lines)
    key_i, key = R.answer_key(lines, ch)
    lo = R.first_added(ch)
    plan = []   # (old number, new block lines or None to keep, answer)
    for n in sorted(qs):
        if n < lo:
            continue
        a, b, stem, opts = qs[n]
        if n in lq:
            s = slots.get(f'{ch}-q{n}', {})
            if clean(s.get('stem')) and all(clean(o) for o in s.get('options', [])[:5]) and s.get('answer') in list('ABCDE'):
                tag = re.match(r'\(Section [\d.]+\)\s*', stem)
                plan.append((n, (tag.group(0) if tag else '') + esc_md(s['stem']), [esc_md(o) for o in s['options'][:5]], s['answer']))
            else:
                plan.append((n, None, None, None))      # left blank: remove
        else:
            plan.append((n, stem, opts, key.get(n)))     # not local: keep as is
    if plan:
        a0 = qs[plan[0][0]][0]
        b0 = qs[plan[-1][0]][1]
        new_lines, answers, num = [], [], lo
        for old, stem, opts, ans in plan:
            if stem is None:
                continue
            new_lines += [f'{num}\\. {stem}', '']
            for letter, o in zip('ABCDE', opts):
                new_lines += [f'{letter}\\. {o}', '']
            answers.append((num, ans)); num += 1
        last = num - 1
        # keep whatever followed the last question (blank line etc.)
        lines[a0:b0] = new_lines[:-1] if new_lines else []
        # answer key line and its heading
        key_i, _ = R.answer_key(lines, ch)
        if key_i is not None:
            if lines[key_i].startswith('*Answers to questions'):
                lines[key_i] = f'*Answers to questions {lo}–{last}: ' + ', '.join(f'{n}. {a}' for n, a in answers) + '*' \
                    if answers else ''
            else:
                lines[key_i] = '   '.join(f'{n}\\. {a}' if i == 0 else f'{n}. {a}' for i, (n, a) in enumerate(answers))
        for i, l in enumerate(lines):
            lines[i] = re.sub(r'(Answers to review questions )\d+–\d+', rf'\g<1>{lo}–{last}', l)
        report['questions'][ch] = {'kept_or_replaced': len(answers), 'removed': sum(1 for p in plan if p[1] is None)}

    # 4. leftover local mentions outside the slots (for the report)
    for i, l in enumerate(lines):
        if l.startswith(('::: {.callout-tip}', '#### Attribution', 'Page attribution')):
            continue
        if LOCAL_WORDS.search(l) and not l.startswith('*Sources'):
            report['leftovers'].append(f'{ch} line {i + 1}: {l[:160]}')
    return lines


def main():
    args = sys.argv[1:]
    html_only = '--html-only' in args
    dest = None
    if '--dest' in args:
        dest = args[args.index('--dest') + 1]
    src = [a for a in args if a.endswith('.json')][0]
    region = json.load(open(src, encoding='utf-8'))
    slug = region['slug']
    assert re.fullmatch(r'[a-z0-9-]+', slug), 'slug must be lowercase letters, numbers and hyphens'
    name = clean(region['region'])
    edition = f'{name} Edition'
    label = clean(region.get('label')) or f'{name} connection'
    instructor, college = clean(region.get('instructor')), clean(region.get('college'))
    dest = dest or os.path.join(R.ROOT, '_book', 'regions', slug)

    work = tempfile.mkdtemp(prefix=f'region-{slug}-')
    for item in os.listdir(R.ROOT):
        if item in SKIP_COPY: continue
        s = os.path.join(R.ROOT, item); d = os.path.join(work, item)
        (shutil.copytree if os.path.isdir(s) else shutil.copy2)(s, d)
    report = {'questions': {}, 'leftovers': []}

    # edition settings for postrender.py and build_pdf.py
    pdf = 'Environmental-Biology-' + re.sub(r'[^A-Za-z0-9]+', '-', name).strip('-') + '-Edition.pdf'
    json.dump({
        'edition': edition, 'label': label, 'pdf': pdf, 'banner': '',
        'lineage': f'A {name} Edition of Matthew R. Fisher’s <i>Environmental Biology</i>, adapted from the Arizona Edition',
        'adapted_from': ('Adapted from <i>Environmental Biology: Arizona Edition</i>, edited by Steve Merkley (CC BY-NC 4.0), '
                         'which is adapted from <i>Environmental Biology</i> by Matthew R. Fisher (CC BY 4.0).'),
    }, open(os.path.join(work, 'edition.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    # _quarto.yml
    q = R.read(os.path.join(work, '_quarto.yml'))
    yq = lambda s: s.replace('\\', '\\\\').replace('"', '\\"')
    def setkey(text, pattern, value):
        return re.sub(pattern, lambda m: m.group(1) + '"' + yq(value) + '"', text, count=1)
    q = setkey(q, r'(?m)^(\s*title:\s*)"[^"]*"', f'Environmental Biology: {edition}')
    q = setkey(q, r'(?m)^(\s*-\s*name:\s*)"[^"]*"', f'{instructor}, editor')
    q = setkey(q, r'(?m)^(\s*affiliation:\s*)"[^"]*"', college)
    q = setkey(q, r'(?m)^(\s*description:\s*)"[^"]*"',
               f"A {name} edition of Matthew R. Fisher's Environmental Biology, adapted from the Arizona Edition.")
    q = re.sub(r'(?m)^(\s*site-url:\s*)"([^"]*)"', lambda m: f'{m.group(1)}"{m.group(2)}regions/{slug}/"', q, count=1)
    open(os.path.join(work, '_quarto.yml'), 'w', encoding='utf-8').write(q)

    # preface
    ix = R.read(os.path.join(work, 'index.qmd'))
    about = text_block(region.get('about')) or f'This edition is used in {clean(region.get("course")) or "biology courses"} at {college}.'
    lineage = (f'*Environmental Biology: {edition}* is prepared by {instructor} ({college}). It is adapted from '
               f'*Environmental Biology: Arizona Edition*, edited by Steve Merkley at Cochise College, which updates Matthew R. '
               f'Fisher\'s open textbook *Environmental Biology*. The core text and its yearly updates are shared with the Arizona '
               f'Edition; the green "{label}" boxes, the local review questions and the "Apply it locally" activities are written '
               f'for {name}.')
    m = re.search(r'## About the Arizona Edition\n(.*?)(\nData and sources are current as of[^\n]*\n)', ix, re.S)
    ix = ix[:m.start()] + f'## About the {edition}\n\n{about}\n\n{lineage}\n' + m.group(2) + ix[m.end():]
    ix = ix.replace('## Arizona connection\n\nGreen boxes add local examples from southeastern Arizona and Cochise County.',
                    f'## {label}\n\n{clean(region.get("key_text")) or "Green boxes add local examples from " + name + "."}')
    ix = ix.replace('followed by new Arizona Edition review questions', 'followed by new review questions')
    ix = ix.replace('It is adapted from *Environmental Biology* by Matthew R. Fisher',
                    'It is adapted from *Environmental Biology: Arizona Edition* (Steve Merkley, Cochise College, CC BY-NC 4.0), '
                    'which is adapted from *Environmental Biology* by Matthew R. Fisher')
    open(os.path.join(work, 'index.qmd'), 'w', encoding='utf-8').write(ix)

    # chapters
    for ch in R.CHAPTERS:
        p = os.path.join(work, f'{ch}.qmd')
        lines = R.read(p).split('\n')
        lines = build_chapter(ch, lines, region, label, report)
        open(p, 'w', encoding='utf-8').write('\n'.join(lines))

    # change log: drop the Arizona "Local addition" rows, add a note
    cpath = os.path.join(work, 'changes.qmd'); c = R.read(cpath)
    c = '\n'.join(l for l in c.split('\n') if not re.search(r'\|\s*Local addition\s*\|\s*$', l))
    note = (f'\n\n*In this {edition}, the Arizona Edition\'s local boxes, local review questions and activities are replaced '
            f'with examples for {name} by {instructor}; the rows about them are left out below.*\n')
    c = c.replace('{.unnumbered}\n', '{.unnumbered}\n' + note, 1)
    open(cpath, 'w', encoding='utf-8').write(c)

    # render
    env = dict(os.environ)
    subprocess.run(['quarto', 'render', '--to', 'html'], cwd=work, check=True, env=env)
    if not html_only:
        subprocess.run([sys.executable, os.path.join(work, '_scripts', 'build_pdf.py')], cwd=work, check=True, env=env)
    shutil.rmtree(os.path.join(work, '_book', '_print_img'), ignore_errors=True)
    if os.path.exists(dest): shutil.rmtree(dest)
    shutil.copytree(os.path.join(work, '_book'), dest)

    rep = [f'# Build report: {edition}\n',
           f'Region file: {os.path.basename(src)}. Slots filled: {sum(1 for v in region.get("slots", {}).values() if any(clean(x) if isinstance(x, str) else any(clean(y) for y in x) for x in v.values()))}.\n',
           '## Review questions\n'] + [f'- {ch}: {v["kept_or_replaced"]} kept or replaced, {v["removed"]} removed' for ch, v in report['questions'].items()] + \
          ['\n## Places outside the slots that still mention Arizona\n',
           'These are in the shared core text (or captions and figures) and are not replaced automatically. '
           'Most are fine (Fisher\'s text, cross-references, credits), but check any that read oddly for this region.\n'] + \
          [f'- {l}' for l in report['leftovers']]
    rdir = os.path.join(R.ROOT, 'regional', 'reports'); os.makedirs(rdir, exist_ok=True)
    rpath = os.path.join(rdir, f'{slug}-report.md')
    open(rpath, 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
    shutil.rmtree(work, ignore_errors=True)
    print(f'built {edition} -> {dest}  (report: regional/reports/{slug}-report.md)')


if __name__ == '__main__':
    main()
